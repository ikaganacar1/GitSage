"""Git operations for staged changes detection and commit creation."""

import subprocess
from dataclasses import dataclass
from typing import Optional


@dataclass
class StagedChanges:
    """Represents the state of staged changes in git.

    Attributes:
        has_changes: Whether any changes are currently staged
        diff: The diff output if changes exist, None otherwise
        file_count: Number of files with staged changes
    """

    has_changes: bool
    diff: Optional[str] = None
    file_count: int = 0


class GitError(Exception):
    """Base exception for git operation errors."""

    pass


class NotAGitRepositoryError(GitError):
    """Raised when current directory is not a git repository."""

    pass


class GitNotFoundError(GitError):
    """Raised when git executable is not found in PATH."""

    pass


def check_staged_changes() -> StagedChanges:
    """Check if there are any staged changes in the current git repository.

    Returns:
        StagedChanges object with has_changes flag and file count

    Raises:
        GitNotFoundError: If git is not found in PATH
        NotAGitRepositoryError: If current directory is not a git repository
    """
    try:
        # Check if staged changes exist using --quiet flag
        # Exit code 0 = no changes, exit code 1 = changes exist
        result = subprocess.run(
            ["git", "diff", "--staged", "--quiet"],
            capture_output=True,
            text=True,
            check=False,
        )

        # Check if we're in a git repository
        if "not a git repository" in result.stderr.lower():
            raise NotAGitRepositoryError("Current directory is not a git repository")

        has_changes = result.returncode == 1

        if has_changes:
            # Count staged files
            count_result = subprocess.run(
                ["git", "diff", "--staged", "--name-only"],
                capture_output=True,
                text=True,
                check=True,
            )
            file_count = len([f for f in count_result.stdout.strip().split("\n") if f])
        else:
            file_count = 0

        return StagedChanges(has_changes=has_changes, file_count=file_count)

    except FileNotFoundError:
        raise GitNotFoundError("Git executable not found in PATH")


def get_staged_diff() -> str:
    """Get the diff of all staged changes.

    Returns:
        String containing the unified diff output

    Raises:
        GitNotFoundError: If git is not found in PATH
        NotAGitRepositoryError: If current directory is not a git repository
        GitError: If git command fails
    """
    try:
        result = subprocess.run(
            ["git", "diff", "--staged"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout

    except FileNotFoundError:
        raise GitNotFoundError("Git executable not found in PATH")
    except subprocess.CalledProcessError as e:
        if "not a git repository" in e.stderr.lower():
            raise NotAGitRepositoryError("Current directory is not a git repository")
        raise GitError(f"Failed to get staged diff: {e.stderr}")


def create_commit(message: str) -> str:
    """Create a git commit with the given message.

    Args:
        message: Commit message text

    Returns:
        Commit hash of the created commit

    Raises:
        GitNotFoundError: If git is not found in PATH
        NotAGitRepositoryError: If current directory is not a git repository
        GitError: If commit fails (e.g., pre-commit hook rejection)
    """
    try:
        # Create commit using git commit -m
        result = subprocess.run(
            ["git", "commit", "-m", message],
            capture_output=True,
            text=True,
            check=True,
        )

        # Extract commit hash from output (first line usually contains it)
        # Format: "[branch hash] commit message" or similar
        output_lines = result.stdout.strip().split("\n")
        if output_lines:
            # Try to extract hash from first line
            first_line = output_lines[0]
            if "[" in first_line and "]" in first_line:
                # Format: [branch hash] or [branch-name hash]
                hash_part = first_line.split("]")[0].split("[")[1].strip()
                # Hash part might be "main abc1234" or just "abc1234"
                parts = hash_part.split()
                if len(parts) >= 2:
                    commit_hash = parts[1]  # Second part is the hash
                elif len(parts) == 1:
                    commit_hash = parts[0]  # Only part is the hash
                else:
                    # Fallback to git rev-parse
                    hash_result = subprocess.run(
                        ["git", "rev-parse", "HEAD"],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    commit_hash = hash_result.stdout.strip()[:7]
            else:
                # Try to get hash with git rev-parse
                hash_result = subprocess.run(
                    ["git", "rev-parse", "HEAD"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                commit_hash = hash_result.stdout.strip()[:7]  # Short hash
        else:
            # Fallback: get hash with git rev-parse
            hash_result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
                check=True,
            )
            commit_hash = hash_result.stdout.strip()[:7]

        return commit_hash

    except FileNotFoundError:
        raise GitNotFoundError("Git executable not found in PATH")
    except subprocess.CalledProcessError as e:
        if "not a git repository" in e.stderr.lower():
            raise NotAGitRepositoryError("Current directory is not a git repository")
        raise GitError(f"Failed to create commit: {e.stderr}")
