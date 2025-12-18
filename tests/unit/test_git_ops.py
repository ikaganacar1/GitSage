"""Unit tests for git operations module."""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from gitcommit.git_ops import (
    GitError,
    GitNotFoundError,
    NotAGitRepositoryError,
    StagedChanges,
    check_staged_changes,
    create_commit,
    get_staged_diff,
)


@patch("gitcommit.git_ops.subprocess.run")
def test_check_staged_changes_with_changes(mock_run):
    """Test checking staged changes when changes exist."""
    # Mock git diff --staged --quiet (exit code 1 = changes exist)
    mock_run_quiet = MagicMock(returncode=1, stderr="", stdout="")
    # Mock git diff --staged --name-only
    mock_run_files = MagicMock(
        returncode=0, stdout="file1.py\nfile2.py\n", stderr=""
    )

    mock_run.side_effect = [mock_run_quiet, mock_run_files]

    result = check_staged_changes()

    assert result.has_changes is True
    assert result.file_count == 2


@patch("gitcommit.git_ops.subprocess.run")
def test_check_staged_changes_no_changes(mock_run):
    """Test checking staged changes when no changes exist."""
    # Mock git diff --staged --quiet (exit code 0 = no changes)
    mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")

    result = check_staged_changes()

    assert result.has_changes is False
    assert result.file_count == 0


@patch("gitcommit.git_ops.subprocess.run")
def test_check_staged_changes_not_a_repo(mock_run):
    """Test check_staged_changes raises error when not in git repository."""
    mock_run.return_value = MagicMock(
        returncode=128,
        stderr="fatal: not a git repository",
        stdout="",
    )

    with pytest.raises(NotAGitRepositoryError):
        check_staged_changes()


@patch("gitcommit.git_ops.subprocess.run")
def test_check_staged_changes_git_not_found(mock_run):
    """Test check_staged_changes raises error when git not found."""
    mock_run.side_effect = FileNotFoundError()

    with pytest.raises(GitNotFoundError):
        check_staged_changes()


@patch("gitcommit.git_ops.subprocess.run")
def test_get_staged_diff_success(mock_run):
    """Test getting staged diff successfully."""
    expected_diff = """diff --git a/file.py b/file.py
index 1234567..abcdefg 100644
--- a/file.py
+++ b/file.py
@@ -1,3 +1,4 @@
 def hello():
+    print("world")
     pass
"""
    mock_run.return_value = MagicMock(
        returncode=0,
        stdout=expected_diff,
        stderr="",
    )

    result = get_staged_diff()

    assert result == expected_diff
    mock_run.assert_called_once()


@patch("gitcommit.git_ops.subprocess.run")
def test_get_staged_diff_not_a_repo(mock_run):
    """Test get_staged_diff raises error when not in git repository."""
    mock_run.side_effect = subprocess.CalledProcessError(
        128, "git", stderr="fatal: not a git repository"
    )

    with pytest.raises(NotAGitRepositoryError):
        get_staged_diff()


@patch("gitcommit.git_ops.subprocess.run")
def test_get_staged_diff_git_not_found(mock_run):
    """Test get_staged_diff raises error when git not found."""
    mock_run.side_effect = FileNotFoundError()

    with pytest.raises(GitNotFoundError):
        get_staged_diff()


@patch("gitcommit.git_ops.subprocess.run")
def test_create_commit_success(mock_run):
    """Test creating commit successfully."""
    # Mock git commit -m
    mock_commit = MagicMock(
        returncode=0,
        stdout="[main abc1234] feat: add feature\n 1 file changed",
        stderr="",
    )
    mock_run.return_value = mock_commit

    result = create_commit("feat: add feature")

    assert result == "abc1234"
    mock_run.assert_called_once()


@patch("gitcommit.git_ops.subprocess.run")
def test_create_commit_with_fallback_hash(mock_run):
    """Test creating commit with fallback hash retrieval."""
    # Mock git commit -m (no hash in output)
    mock_commit = MagicMock(
        returncode=0,
        stdout="Commit created\n",
        stderr="",
    )
    # Mock git rev-parse HEAD
    mock_revparse = MagicMock(
        returncode=0,
        stdout="abc123456789defgh\n",
        stderr="",
    )

    mock_run.side_effect = [mock_commit, mock_revparse]

    result = create_commit("feat: add feature")

    assert result == "abc1234"  # First 7 characters
    assert mock_run.call_count == 2


@patch("gitcommit.git_ops.subprocess.run")
def test_create_commit_not_a_repo(mock_run):
    """Test create_commit raises error when not in git repository."""
    mock_run.side_effect = subprocess.CalledProcessError(
        128, "git", stderr="fatal: not a git repository"
    )

    with pytest.raises(NotAGitRepositoryError):
        create_commit("feat: add feature")


@patch("gitcommit.git_ops.subprocess.run")
def test_create_commit_git_not_found(mock_run):
    """Test create_commit raises error when git not found."""
    mock_run.side_effect = FileNotFoundError()

    with pytest.raises(GitNotFoundError):
        create_commit("feat: add feature")


@patch("gitcommit.git_ops.subprocess.run")
def test_create_commit_hook_rejection(mock_run):
    """Test create_commit raises error when pre-commit hook rejects."""
    mock_run.side_effect = subprocess.CalledProcessError(
        1, "git", stderr="pre-commit hook failed"
    )

    with pytest.raises(GitError):
        create_commit("feat: add feature")


def test_staged_changes_dataclass():
    """Test StagedChanges dataclass construction."""
    changes = StagedChanges(has_changes=True, diff="some diff", file_count=3)

    assert changes.has_changes is True
    assert changes.diff == "some diff"
    assert changes.file_count == 3
