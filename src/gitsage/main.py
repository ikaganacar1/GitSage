"""Main CLI application for gitsage tool."""

import httpx
import typer
from rich import box
from rich.console import Console
from rich.table import Table

from gitsage.atomic_commit import (
    analyze_diff,
    commit_chunks_sequentially,
    split_diff_into_chunks,
)
from gitsage.config import Configuration
from gitsage.git_ops import (
    GitNotFoundError,
    NotAGitRepositoryError,
    check_staged_changes,
    create_commit,
    get_staged_diff,
)
from gitsage.llm_client import OllamaClient
from gitsage.message_validator import validate_conventional_commit
from gitsage.models import UserResponseAction
from gitsage.prompts import COMMIT_MESSAGE_SYSTEM_PROMPT

app = typer.Typer(help="GitSage - AI-powered git commit message generator with atomic commits")


def display_message_box(message: str, warning: str = None):
    """Display commit message in a simple box with optional warning.

    Args:
        message: Commit message to display
        warning: Optional warning message to display below the box
    """
    lines = message.split("\n")
    max_width = max(len(line) for line in lines)
    box_width = min(max_width + 4, 100)  # Max 100 chars wide

    # Top border
    typer.echo("┌" + "─" * (box_width - 2) + "┐")

    # Message lines
    for line in lines:
        padding = " " * (box_width - len(line) - 4)
        typer.echo(f"│ {line}{padding} │")

    # Bottom border
    typer.echo("└" + "─" * (box_width - 2) + "┘")

    # Warning if present
    if warning:
        typer.secho(f"\n⚠️  Warning: {warning}", fg=typer.colors.YELLOW)


def get_user_choice() -> str:
    """Get user's choice from prompt.

    Returns:
        Single character: 'c' for confirm, 'e' for edit, 'x' for cancel
    """
    typer.echo("\nWhat would you like to do?")
    typer.echo("  [c] Confirm and commit")
    typer.echo("  [e] Edit message")
    typer.echo("  [x] Cancel")

    while True:
        choice = typer.prompt("Choice", type=str).strip().lower()
        if choice in ["c", "e", "x"]:
            return choice
        typer.secho("Invalid choice. Please enter 'c', 'e', or 'x'.", fg=typer.colors.RED)


def display_split_proposal(proposal, analysis):
    """Display atomic commit proposal with Rich table formatting.

    Args:
        proposal: AtomicCommitProposal with chunks to display
        analysis: DiffAnalysis with threshold reason
    """
    console = Console()

    # Header
    console.print("\n🔀 [bold]Large changeset detected[/bold]")
    console.print(f"   Total: {proposal.total_files} files, {proposal.total_lines} lines")
    console.print(f"   Reason: {analysis.threshold_reason}")
    console.print("\n[bold]Proposed atomic commits:[/bold]\n")

    # Table setup
    table = Table(
        box=box.ROUNDED,
        show_header=True,
        header_style="bold cyan",
        border_style="blue",
        expand=False,
        padding=(0, 1),
    )

    # Add columns
    table.add_column("Chunk #", justify="center", style="bold", width=9, no_wrap=True)
    table.add_column("Files", justify="left", max_width=50, overflow="fold")
    table.add_column("Lines", justify="right", width=8, no_wrap=True)
    table.add_column("Description", justify="left", max_width=40, overflow="fold")

    # Populate rows
    for chunk_index, chunk in enumerate(proposal.chunks):
        # First file row - all columns populated
        table.add_row(str(chunk.chunk_id), chunk.files[0], str(chunk.line_count), chunk.description)

        # Additional file rows - only Files column populated
        for file_path in chunk.files[1:]:
            table.add_row("", file_path, "", "")

        # Separator between chunks (except after last chunk)
        if chunk_index < len(proposal.chunks) - 1:
            table.add_section()

    # Render table
    console.print(table)
    console.print()


def get_split_acceptance() -> UserResponseAction:
    """Prompt user to accept or reject atomic commit split proposal.

    Returns:
        UserResponseAction.ACCEPT if user confirms (y/yes)
        UserResponseAction.REJECT if user declines (n/no)
    """
    console = Console()

    while True:
        try:
            raw_input = input("Accept split strategy? (y/n): ")
        except EOFError:
            console.print("\n[yellow]EOF detected. Treating as rejection.[/yellow]")
            return UserResponseAction.REJECT

        normalized = raw_input.strip().lower()

        if normalized in ["y", "yes"]:
            return UserResponseAction.ACCEPT
        elif normalized in ["n", "no"]:
            return UserResponseAction.REJECT
        else:
            console.print("[yellow]Invalid input. Please enter 'y' or 'n'.[/yellow]")


def display_commit_results(result):
    """Display atomic commit execution results.

    Args:
        result: CommitSequenceResult with execution tracking
    """
    console = Console()

    if result.failed_chunk_id is None:
        # Success case - all chunks committed
        console.print(
            f"\n✅ [bold green]Successfully created {result.total_chunks} "
            "atomic commits:[/bold green]"
        )
        for idx, commit_hash in enumerate(result.commit_hashes, 1):
            console.print(f"   {idx}. {commit_hash}")
    else:
        # Partial failure case
        console.print("\n⚠️  [bold yellow]Atomic commit sequence interrupted[/bold yellow]\n")

        # Show succeeded chunks
        if result.completed_chunks > 0:
            console.print("✅ [green]Successfully committed chunks:[/green]")
            for idx in range(result.completed_chunks):
                console.print(f"   Chunk {idx + 1}: {result.commit_hashes[idx]}")
            console.print()

        # Show failed chunk
        console.print(f"❌ [red]Chunk {result.failed_chunk_id} failed:[/red]")
        console.print(f"   {result.error_message}\n")

        # Show remaining files
        if result.remaining_files:
            console.print("📋 [yellow]Remaining staged files:[/yellow]")
            for file_path in result.remaining_files:
                console.print(f"   - {file_path}")
            console.print()

        console.print("[yellow]Run 'git status' to review current state.[/yellow]")


@app.command()
def commit(
    endpoint: str = typer.Option(
        None,
        "--endpoint",
        envvar="GITCOMMIT_ENDPOINT",
        help="Ollama API endpoint URL",
    ),
    timeout: int = typer.Option(
        None,
        "--timeout",
        envvar="GITCOMMIT_TIMEOUT",
        help="LLM request timeout in seconds",
    ),
    model: str = typer.Option(
        None,
        "--model",
        envvar="GITCOMMIT_MODEL",
        help="Ollama model name for message generation",
    ),
):
    """Generate AI-powered commit messages with automatic atomic commit detection.

    Analyzes staged changes using 'git diff --staged'. For small changesets
    (≤500 lines, ≤3 files), generates a single commit message. For large
    changesets, proposes splitting into multiple logical atomic commits.

    Atomic Commit Workflow:
        - Automatically detects large changesets
        - Displays proposal showing how changes will be split
        - User can accept (create multiple commits) or reject (keep changes staged)
        - Each atomic commit gets its own AI-generated message

    Examples:
        gitsage
        gitsage --model llama3:8b --timeout 60
        export GITCOMMIT_ENDPOINT=http://localhost:11434 && gitsage

    Thresholds:
        Default atomic thresholds: 500 lines or 3 files
        Configure via GITSAGE_ATOMIC_LINES and GITSAGE_ATOMIC_FILES
    """
    # Load configuration
    config = Configuration.from_environment()

    # Override with CLI options if provided
    if endpoint:
        config.endpoint = endpoint
    if timeout:
        config.timeout = timeout
    if model:
        config.model = model

    try:
        # Step 1: Check for staged changes
        typer.echo("🔍 Checking for staged changes...")
        staged = check_staged_changes()

        if not staged.has_changes:
            typer.secho("\n❌ Error: No staged changes found\n", fg=typer.colors.RED, err=True)
            typer.echo(
                "Use 'git add <files>' to stage changes before running gitcommit.\n", err=True
            )
            typer.echo("Example:", err=True)
            typer.echo("  git add .", err=True)
            typer.echo("  gitcommit\n", err=True)
            raise typer.Exit(code=1)

        typer.secho(
            f"✓ Found staged changes in {staged.file_count} file(s)\n", fg=typer.colors.GREEN
        )

        # Step 2: Get diff
        diff = get_staged_diff()

        # Step 2.5: Initialize LLM client (needed for both workflows)
        ollama = OllamaClient(config.endpoint, config.timeout)

        # Step 2.6: Analyze diff for atomic threshold detection
        try:
            analysis = analyze_diff(diff, staged.file_count, config)
        except Exception as e:
            # If analysis fails, fallback to single-commit workflow with warning
            typer.secho(
                f"⚠️  Warning: Unable to analyze diff for atomic splitting: {e}",
                fg=typer.colors.YELLOW,
            )
            typer.echo("Proceeding with single commit workflow...\n")
            analysis = None

        # Step 2.7: Branch based on threshold
        if analysis and analysis.exceeds_threshold:
            # Atomic commit path (User Stories 2 & 3)
            try:
                proposal = split_diff_into_chunks(diff, staged.file_count, config)
            except Exception as e:
                # If split generation fails, fallback to single commit
                typer.secho(
                    f"⚠️  Warning: Unable to generate split proposal: {e}",
                    fg=typer.colors.YELLOW,
                )
                typer.echo("Proceeding with single commit workflow...\n")
            else:
                # Display the proposal
                display_split_proposal(proposal, analysis)

                # Get user acceptance
                response = get_split_acceptance()

                if response == UserResponseAction.REJECT:
                    # User rejected - exit gracefully
                    typer.secho(
                        "\n❌ Split proposal rejected. Changes remain staged.",
                        fg=typer.colors.YELLOW,
                    )
                    typer.echo("Run 'git status' to review your staged changes.")
                    typer.echo(
                        "You can commit manually or modify your changes and run gitsage again.\n"
                    )
                    raise typer.Exit(code=4)

                # User accepted - execute atomic commits
                try:
                    result = commit_chunks_sequentially(proposal.chunks, ollama, config)
                    display_commit_results(result)

                    # Atomic commits completed (success or partial failure)
                    # Exit appropriately
                    if result.failed_chunk_id is None:
                        raise typer.Exit(code=0)  # Full success
                    else:
                        raise typer.Exit(code=2)  # Partial failure (git error)
                except Exception as e:
                    typer.secho(
                        f"\n❌ Error during atomic commit execution: {e}",
                        fg=typer.colors.RED,
                        err=True,
                    )
                    raise typer.Exit(code=2)

        # Step 3: Generate message with LLM (existing single-commit workflow)
        typer.echo("🤖 Generating commit message...")

        try:
            message = ollama.generate_message(diff, COMMIT_MESSAGE_SYSTEM_PROMPT, config.model)
            typer.secho("✓ Message generated\n", fg=typer.colors.GREEN)
        except httpx.TimeoutException:
            typer.secho(
                f"\n❌ Error: LLM request timed out after {config.timeout} seconds\n",
                fg=typer.colors.RED,
                err=True,
            )
            typer.echo(
                "The Ollama service did not respond within the configured timeout.\n", err=True
            )
            typer.echo("Suggestions:", err=True)
            typer.echo("  • Increase timeout: export GITCOMMIT_TIMEOUT=180", err=True)
            typer.echo("  • Check Ollama service status", err=True)
            typer.echo("  • Try a smaller/faster model: gitcommit --model codellama:7b\n", err=True)
            raise typer.Exit(code=2)
        except httpx.ConnectError:
            typer.secho(
                f"\n❌ Error: Failed to connect to {config.endpoint}\n",
                fg=typer.colors.RED,
                err=True,
            )
            typer.echo("Cannot reach Ollama API endpoint.\n", err=True)
            typer.echo("Suggestions:", err=True)
            typer.echo("  • Check network connectivity", err=True)
            typer.echo("  • Verify Ollama service is running", err=True)
            typer.echo(
                "  • Use custom endpoint: export GITCOMMIT_ENDPOINT=http://localhost:11434\n",
                err=True,
            )
            raise typer.Exit(code=2)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                error_data = e.response.json() if e.response.text else {}
                error_msg = error_data.get("error", "Model not found")
                typer.secho(
                    f"\n❌ Error: Model '{config.model}' not found\n",
                    fg=typer.colors.RED,
                    err=True,
                )
                typer.echo(f"{error_msg}\n", err=True)
                typer.echo(f"Try: ollama pull {config.model}\n", err=True)
            else:
                typer.secho(
                    f"\n❌ Error: Ollama API error ({e.response.status_code})\n",
                    fg=typer.colors.RED,
                    err=True,
                )
                typer.echo(f"{e.response.text}\n", err=True)
            raise typer.Exit(code=2)
        except ValueError as e:
            typer.secho(f"\n❌ Error: Malformed API response: {e}\n", fg=typer.colors.RED, err=True)
            raise typer.Exit(code=2)

        # Step 4: Validate message
        is_valid, validation_error = validate_conventional_commit(message)

        # Step 5: Display message
        typer.echo("Proposed commit message:")
        display_message_box(
            message,
            warning=validation_error if not is_valid else None,
        )

        if not is_valid:
            typer.echo("You can still edit or use this message.\n")

        # Step 6: Get user action
        choice = get_user_choice()

        if choice == "c":
            # Confirm and commit
            typer.echo("\n📝 Creating commit...")
            commit_hash = create_commit(message)
            typer.secho("✓ Commit created successfully\n", fg=typer.colors.GREEN)
            typer.echo(f"Commit hash: {commit_hash}")
            raise typer.Exit(code=0)

        elif choice == "e":
            # TODO: Implement edit functionality (User Story 2)
            typer.secho(
                "\n❌ Edit functionality not yet implemented (User Story 2)\n",
                fg=typer.colors.RED,
                err=True,
            )
            raise typer.Exit(code=1)

        elif choice == "x":
            # Cancel
            typer.secho(
                "\n❌ Cancelled. Staged changes remain uncommitted.", fg=typer.colors.YELLOW
            )
            raise typer.Exit(code=1)

    except NotAGitRepositoryError:
        typer.secho("\n❌ Error: Not a git repository\n", fg=typer.colors.RED, err=True)
        typer.echo("Current directory is not a git repository.\n", err=True)
        typer.echo(
            "Run 'git init' to initialize a repository or navigate to an existing one.\n", err=True
        )
        raise typer.Exit(code=1)
    except GitNotFoundError:
        typer.secho("\n❌ Error: Git executable not found in PATH\n", fg=typer.colors.RED, err=True)
        typer.echo("The 'git' command is required but not available.\n", err=True)
        typer.echo("Suggestions:", err=True)
        typer.echo("  • Install git: https://git-scm.com/downloads", err=True)
        typer.echo("  • Ensure git is in your PATH environment variable\n", err=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
