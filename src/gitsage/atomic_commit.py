"""Atomic commit proposal and execution logic.

Analyzes large changesets and proposes splitting into multiple logical commits
based on file relationships, directory structure, and chunk size constraints.
"""

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gitsage.config import Configuration
    from gitsage.llm_client import OllamaClient


class UserAction(Enum):
    """User's choice in interactive prompts.

    Values:
        CONFIRM: Confirm and commit (single commit workflow)
        EDIT: Edit message before committing
        CANCEL: Cancel operation
        ACCEPT_ALL: Accept all atomic chunks (commit sequentially)
        REVIEW_CHUNKS: Review chunks one by one before committing
        MERGE_ALL: Merge all chunks into one commit (override atomic mode)
    """

    CONFIRM = "c"
    EDIT = "e"
    CANCEL = "x"
    ACCEPT_ALL = "a"
    REVIEW_CHUNKS = "r"
    MERGE_ALL = "m"


@dataclass
class DiffAnalysis:
    """Analysis of staged diff to determine atomic commit eligibility.

    Attributes:
        total_lines: Total added + removed lines in diff
        file_count: Number of changed files
        files: List of file paths that changed
        exceeds_threshold: True if atomic split recommended
        threshold_reason: Why threshold exceeded (e.g., "723 lines (threshold: 500)")
    """

    total_lines: int
    file_count: int
    files: list[str]
    exceeds_threshold: bool
    threshold_reason: str


@dataclass
class CommitChunk:
    """A logical subset of staged changes for one atomic commit.

    Attributes:
        chunk_id: Sequential ID (0-indexed)
        files: Files included in this chunk
        line_count: Estimated lines in chunk
        description: Human-readable summary
        diff: Diff text for this chunk only
    """

    chunk_id: int
    files: list[str]
    line_count: int
    description: str
    diff: str


@dataclass
class AtomicCommitProposal:
    """Collection of commit chunks proposed to user for approval.

    Attributes:
        chunks: Ordered list of chunks
        total_chunks: Number of chunks
        total_lines: Total lines across all chunks
        total_files: Total files across all chunks
        splitting_rationale: Why split was triggered
        original_files: All files in original diff
    """

    chunks: list[CommitChunk]
    total_chunks: int
    total_lines: int
    total_files: int
    splitting_rationale: str
    original_files: list[str]


def analyze_diff(diff: str, file_count: int, config: "Configuration") -> DiffAnalysis:
    """Analyze diff to determine if atomic splitting is needed.

    Args:
        diff: Full staged diff from git diff --staged
        file_count: Number of files with changes
        config: Configuration with atomic_threshold_lines and atomic_threshold_files

    Returns:
        DiffAnalysis entity with threshold analysis results

    Algorithm:
        1. Parse diff to extract file paths (lines starting with "diff --git")
        2. Count total lines: count "+" lines and "-" lines (excluding markers)
        3. Check thresholds: exceeds if total_lines > threshold OR file_count > threshold
        4. Generate threshold_reason string
    """
    import re

    # Extract file paths from diff
    files = []
    for line in diff.split("\n"):
        if line.startswith("diff --git"):
            # Format: "diff --git a/path/to/file b/path/to/file"
            match = re.search(r"b/(.+)$", line)
            if match:
                files.append(match.group(1))

    # Count total lines (additions + deletions)
    total_additions = 0
    total_deletions = 0

    for line in diff.split("\n"):
        # Count added lines (exclude +++ marker)
        if line.startswith("+") and not line.startswith("+++"):
            total_additions += 1
        # Count removed lines (exclude --- marker)
        elif line.startswith("-") and not line.startswith("---"):
            total_deletions += 1

    total_lines = total_additions + total_deletions

    # Check thresholds
    exceeds_lines = total_lines > config.atomic_threshold_lines
    exceeds_files = file_count > config.atomic_threshold_files
    exceeds_threshold = exceeds_lines or exceeds_files

    # Generate threshold reason
    if exceeds_lines and exceeds_files:
        threshold_reason = (
            f"{total_lines} lines and {file_count} files "
            f"(thresholds: {config.atomic_threshold_lines} lines "
            f"or {config.atomic_threshold_files} files)"
        )
    elif exceeds_lines:
        threshold_reason = (
            f"{total_lines} lines (threshold: {config.atomic_threshold_lines})"
        )
    elif exceeds_files:
        threshold_reason = (
            f"{file_count} files (threshold: {config.atomic_threshold_files})"
        )
    else:
        threshold_reason = (
            f"{total_lines} lines, {file_count} files (below thresholds)"
        )

    return DiffAnalysis(
        total_lines=total_lines,
        file_count=file_count,
        files=files,
        exceeds_threshold=exceeds_threshold,
        threshold_reason=threshold_reason,
    )


def split_diff_into_chunks(
    diff: str, files: list[str], config: "Configuration"
) -> AtomicCommitProposal:
    """Split diff into logical chunks for atomic commits.

    Args:
        diff: Full staged diff
        files: List of changed file paths (from DiffAnalysis.files)
        config: Configuration (may include future chunking preferences)

    Returns:
        AtomicCommitProposal with ordered list of CommitChunk objects

    Algorithm:
        1. Group files by heuristics (test pairing, directory cohesion, config separation)
        2. Extract diff for each chunk
        3. Generate descriptions
        4. Return proposal
    """
    import os
    import re
    from collections import defaultdict

    # Parse diff into file-specific sections
    file_diffs = {}
    current_file = None
    current_diff_lines = []

    for line in diff.split("\n"):
        if line.startswith("diff --git"):
            # Save previous file's diff
            if current_file and current_diff_lines:
                file_diffs[current_file] = "\n".join(current_diff_lines)

            # Extract new file path
            match = re.search(r"b/(.+)$", line)
            if match:
                current_file = match.group(1)
                current_diff_lines = [line]
        elif current_file:
            current_diff_lines.append(line)

    # Save last file's diff
    if current_file and current_diff_lines:
        file_diffs[current_file] = "\n".join(current_diff_lines)

    # Count lines per file
    file_line_counts = {}
    for file_path, file_diff in file_diffs.items():
        line_count = 0
        for line in file_diff.split("\n"):
            if line.startswith("+") and not line.startswith("+++"):
                line_count += 1
            elif line.startswith("-") and not line.startswith("---"):
                line_count += 1
        file_line_counts[file_path] = line_count

    # Apply heuristics to group files
    chunks_data = []
    processed_files = set()

    # Heuristic 1: Config file separation
    config_files = [
        f
        for f in files
        if f.endswith((".toml", ".json", ".yml", ".yaml")) or f in [".gitignore", ".dockerignore"]
    ]
    if config_files:
        chunk_files = [f for f in config_files if f not in processed_files]
        if chunk_files:
            file_word = "files" if len(chunk_files) > 1 else "file"
            chunks_data.append(
                {
                    "files": chunk_files,
                    "description": f"Configuration updates ({len(chunk_files)} {file_word})",
                }
            )
            processed_files.update(chunk_files)

    # Heuristic 2: Test pairing
    for file_path in files:
        if file_path in processed_files:
            continue

        # Check if this is a source file with a corresponding test
        if file_path.startswith("src/") and file_path.endswith(".py"):
            # Look for test file
            filename = os.path.basename(file_path)
            full_test_paths = [
                f
                for f in files
                if f.endswith(f"test_{filename}")
                or f.endswith(f"test_{filename.replace('.py', '')}.py")
            ]

            paired_files = [file_path]
            if full_test_paths:
                paired_files.extend([f for f in full_test_paths if f not in processed_files])

            if paired_files:
                module_name = filename.replace(".py", "").replace("_", " ").title()
                file_word = "files" if len(paired_files) > 1 else "file"
                chunks_data.append(
                    {
                        "files": paired_files,
                        "description": f"{module_name} ({len(paired_files)} {file_word})",
                    }
                )
                processed_files.update(paired_files)

    # Heuristic 3: Directory cohesion for remaining files
    remaining_files = [f for f in files if f not in processed_files]
    if remaining_files:
        # Group by directory
        dir_groups = defaultdict(list)
        for file_path in remaining_files:
            directory = os.path.dirname(file_path) or "root"
            dir_groups[directory].append(file_path)

        # Create chunks per directory
        for directory, dir_files in dir_groups.items():
            # Check chunk size constraint (max 400 lines)
            total_lines = sum(file_line_counts.get(f, 0) for f in dir_files)
            if total_lines > 400 and len(dir_files) > 1:
                # Split into smaller chunks
                for file_path in dir_files:
                    chunks_data.append(
                        {
                            "files": [file_path],
                            "description": f"{os.path.basename(file_path)}",
                        }
                    )
            else:
                dir_name = directory.replace("/", " ").replace("_", " ").title()
                file_word = "files" if len(dir_files) > 1 else "file"
                chunks_data.append(
                    {
                        "files": dir_files,
                        "description": f"{dir_name} ({len(dir_files)} {file_word})",
                    }
                )

    # Build CommitChunk objects
    chunks = []
    for chunk_id, chunk_data in enumerate(chunks_data):
        chunk_files = chunk_data["files"]
        chunk_diff = "\n".join(file_diffs.get(f, "") for f in chunk_files)
        chunk_line_count = sum(file_line_counts.get(f, 0) for f in chunk_files)

        chunks.append(
            CommitChunk(
                chunk_id=chunk_id,
                files=chunk_files,
                line_count=chunk_line_count,
                description=chunk_data["description"],
                diff=chunk_diff,
            )
        )

    # Calculate totals
    total_lines = sum(file_line_counts.values())
    total_files = len(files)

    return AtomicCommitProposal(
        chunks=chunks,
        total_chunks=len(chunks),
        total_lines=total_lines,
        total_files=total_files,
        splitting_rationale=f"{total_files} files, {total_lines} lines (threshold: {config.atomic_threshold_lines} lines or {config.atomic_threshold_files} files)",
        original_files=files,
    )


def commit_chunks_sequentially(
    proposal: AtomicCommitProposal,
    config: "Configuration",
    llm_client: "OllamaClient",
    system_prompt: str,
) -> list[str]:
    """Execute atomic commits sequentially, managing git staging.

    Args:
        proposal: Approved AtomicCommitProposal from user
        config: Configuration for LLM and git operations
        llm_client: Initialized OllamaClient for message generation
        system_prompt: System prompt for commit message generation

    Returns:
        List of commit hashes (one per chunk successfully committed)

    Raises:
        RuntimeError: If git operations fail or chunk commit fails

    Algorithm:
        1. Store original staged files
        2. For each chunk:
           a. Unstage files not in chunk
           b. Generate commit message for chunk
           c. Commit chunk
           d. Re-stage remaining files
        3. Return list of commit hashes
    """
    import subprocess

    commit_hashes = []
    original_files = proposal.original_files.copy()

    try:
        for chunk_idx, chunk in enumerate(proposal.chunks):
            # Step 1: Isolate this chunk in staging area
            files_to_unstage = [f for f in original_files if f not in chunk.files]

            for file_path in files_to_unstage:
                try:
                    subprocess.run(
                        ["git", "reset", "HEAD", file_path],
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                except subprocess.CalledProcessError as e:
                    raise RuntimeError(f"Failed to unstage {file_path}: {e.stderr}") from e

            # Step 2: Generate commit message for this chunk
            try:
                commit_message = llm_client.generate_message(
                    diff=chunk.diff,
                    system_prompt=system_prompt,
                    model=config.model,
                )
            except Exception as e:
                # Re-stage files before raising
                for file_path in files_to_unstage:
                    subprocess.run(
                        ["git", "add", file_path],
                        check=False,
                        capture_output=True,
                    )
                raise RuntimeError(
                    f"Failed to generate commit message for chunk {chunk_idx + 1}: {e}"
                ) from e

            # Step 3: Commit this chunk
            try:
                result = subprocess.run(
                    ["git", "commit", "-m", commit_message],
                    check=True,
                    capture_output=True,
                    text=True,
                )

                # Extract commit hash from output
                # Format: "[branch hash] message"
                import re

                match = re.search(r"\[.+\s+([a-f0-9]+)\]", result.stdout)
                if match:
                    commit_hash = match.group(1)
                else:
                    # Fallback: get latest commit hash
                    hash_result = subprocess.run(
                        ["git", "rev-parse", "HEAD"],
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                    commit_hash = hash_result.stdout.strip()

                commit_hashes.append(commit_hash)

            except subprocess.CalledProcessError as e:
                # Re-stage files before raising
                for file_path in files_to_unstage:
                    subprocess.run(
                        ["git", "add", file_path],
                        check=False,
                        capture_output=True,
                    )
                raise RuntimeError(f"Failed to commit chunk {chunk_idx + 1}: {e.stderr}") from e

            # Step 4: Re-stage remaining files for next iteration
            for file_path in files_to_unstage:
                try:
                    subprocess.run(
                        ["git", "add", file_path],
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                except subprocess.CalledProcessError:
                    # Non-critical error, continue
                    pass

        return commit_hashes

    except Exception:
        # Attempt to restore original staging state on error
        try:
            # Reset all files
            subprocess.run(
                ["git", "reset", "HEAD"],
                check=False,
                capture_output=True,
            )
            # Re-stage original files
            for file_path in original_files:
                subprocess.run(
                    ["git", "add", file_path],
                    check=False,
                    capture_output=True,
                )
        except Exception:
            # Best effort restore, ignore errors
            pass

        raise
