"""Main CLI application for gitsage tool."""


import httpx
import typer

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
    """Generate AI-powered commit messages for staged git changes.

    Analyzes staged changes using 'git diff --staged', sends to Ollama LLM
    for Conventional Commit message generation, and presents for user
    confirmation, editing, or cancellation.

    Examples:
        gitcommit
        gitcommit --model llama3:8b --timeout 60
        export GITCOMMIT_ENDPOINT=http://localhost:11434 && gitcommit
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

        # Step 3: Generate message with LLM
        typer.echo("🤖 Generating commit message...")
        ollama = OllamaClient(config.endpoint, config.timeout)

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
            typer.echo(
                "  • Try a smaller/faster model: gitcommit --model codellama:7b\n", err=True
            )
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
