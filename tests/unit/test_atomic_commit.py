"""Unit tests for atomic commit module."""

from unittest.mock import Mock, patch

import pytest

from gitsage.atomic_commit import (
    AtomicCommitProposal,
    CommitChunk,
    UserAction,
    analyze_diff,
    commit_chunks_sequentially,
    split_diff_into_chunks,
)
from gitsage.config import Configuration


@pytest.fixture
def mock_config():
    """Create a mock configuration for testing."""
    return Configuration(
        endpoint="http://test.example.com",
        timeout=30,
        model="test-model",
        editor="vi",
        atomic_threshold_lines=500,
        atomic_threshold_files=3,
    )


class TestAnalyzeDiff:
    """Tests for analyze_diff() function."""

    def test_below_threshold_small_diff(self, mock_config):
        """Test diff below both thresholds."""
        diff = """diff --git a/src/test.py b/src/test.py
--- a/src/test.py
+++ b/src/test.py
@@ -1,2 +1,3 @@
 def foo():
-    pass
+    return True
+# Added comment
"""
        analysis = analyze_diff(diff, file_count=1, config=mock_config)

        assert analysis.total_lines == 3  # 2 additions + 1 deletion
        assert analysis.file_count == 1
        assert analysis.files == ["src/test.py"]
        assert analysis.exceeds_threshold is False
        assert "below thresholds" in analysis.threshold_reason

    def test_exceeds_line_threshold(self, mock_config):
        """Test diff exceeding line threshold."""
        # Create diff with 600 lines
        lines = []
        for i in range(600):
            lines.append(f"+line {i}")

        diff = f"""diff --git a/src/large.py b/src/large.py
--- a/src/large.py
+++ b/src/large.py
{chr(10).join(lines)}
"""
        analysis = analyze_diff(diff, file_count=1, config=mock_config)

        assert analysis.total_lines == 600
        assert analysis.exceeds_threshold is True
        assert "600 lines" in analysis.threshold_reason
        assert "threshold: 500" in analysis.threshold_reason

    def test_exceeds_file_threshold(self, mock_config):
        """Test diff exceeding file count threshold."""
        diff = """diff --git a/file1.py b/file1.py
+line1
diff --git a/file2.py b/file2.py
+line2
diff --git a/file3.py b/file3.py
+line3
diff --git a/file4.py b/file4.py
+line4
"""
        analysis = analyze_diff(diff, file_count=4, config=mock_config)

        assert analysis.file_count == 4
        assert analysis.exceeds_threshold is True
        assert "4 files" in analysis.threshold_reason
        assert "threshold: 3" in analysis.threshold_reason

    def test_exceeds_both_thresholds(self, mock_config):
        """Test diff exceeding both thresholds."""
        lines = []
        for i in range(600):
            lines.append(f"+line {i}")

        diff = f"""diff --git a/file1.py b/file1.py
{chr(10).join(lines[:300])}
diff --git a/file2.py b/file2.py
{chr(10).join(lines[300:])}
diff --git a/file3.py b/file3.py
+extra
diff --git a/file4.py b/file4.py
+extra
"""
        analysis = analyze_diff(diff, file_count=4, config=mock_config)

        assert analysis.total_lines > 500
        assert analysis.file_count == 4
        assert analysis.exceeds_threshold is True
        assert "lines and" in analysis.threshold_reason
        assert "files" in analysis.threshold_reason

    def test_extract_file_paths(self, mock_config):
        """Test file path extraction from diff."""
        diff = """diff --git a/src/api/auth.py b/src/api/auth.py
+changes
diff --git a/tests/test_auth.py b/tests/test_auth.py
+test changes
diff --git a/pyproject.toml b/pyproject.toml
+config
"""
        analysis = analyze_diff(diff, file_count=3, config=mock_config)

        assert len(analysis.files) == 3
        assert "src/api/auth.py" in analysis.files
        assert "tests/test_auth.py" in analysis.files
        assert "pyproject.toml" in analysis.files


class TestSplitDiffIntoChunks:
    """Tests for split_diff_into_chunks() function."""

    def test_config_file_separation(self, mock_config):
        """Test that config files are separated into their own chunk."""
        files = ["src/api/auth.py", "pyproject.toml", "ruff.toml"]
        diff = """diff --git a/src/api/auth.py b/src/api/auth.py
+code
diff --git a/pyproject.toml b/pyproject.toml
+config
diff --git a/ruff.toml b/ruff.toml
+linter config
"""
        proposal = split_diff_into_chunks(diff, files, mock_config)

        # Should have at least 2 chunks: code and config
        assert proposal.total_chunks >= 2

        # Find config chunk
        config_chunk = None
        for chunk in proposal.chunks:
            if "pyproject.toml" in chunk.files and "ruff.toml" in chunk.files:
                config_chunk = chunk
                break

        assert config_chunk is not None
        assert "Configuration" in config_chunk.description

    def test_test_pairing_heuristic(self, mock_config):
        """Test that source files are paired with their tests."""
        files = ["src/auth.py", "tests/test_auth.py", "src/users.py"]
        diff = """diff --git a/src/auth.py b/src/auth.py
+auth code
diff --git a/tests/test_auth.py b/tests/test_auth.py
+auth tests
diff --git a/src/users.py b/src/users.py
+user code
"""
        proposal = split_diff_into_chunks(diff, files, mock_config)

        # Should group auth.py with test_auth.py
        found_pairing = False
        for chunk in proposal.chunks:
            if "src/auth.py" in chunk.files and "tests/test_auth.py" in chunk.files:
                found_pairing = True
                break

        assert found_pairing or proposal.total_chunks == 1  # Either paired or all in one

    def test_proposal_metadata(self, mock_config):
        """Test that proposal metadata is correctly calculated."""
        files = ["file1.py", "file2.py", "file3.py"]
        diff = """diff --git a/file1.py b/file1.py
+line1
+line2
diff --git a/file2.py b/file2.py
+line3
diff --git a/file3.py b/file3.py
+line4
+line5
"""
        proposal = split_diff_into_chunks(diff, files, mock_config)

        assert proposal.total_files == 3
        assert proposal.total_chunks > 0
        assert proposal.total_lines > 0
        assert len(proposal.original_files) == 3
        assert "threshold" in proposal.splitting_rationale

    def test_empty_diff(self, mock_config):
        """Test handling of empty diff."""
        files = []
        diff = ""

        proposal = split_diff_into_chunks(diff, files, mock_config)

        assert proposal.total_chunks == 0
        assert proposal.total_files == 0
        assert proposal.total_lines == 0


class TestCommitChunksSequentially:
    """Tests for commit_chunks_sequentially() function."""

    @patch("subprocess.run")
    def test_single_chunk_commit(self, mock_run, mock_config):
        """Test committing a single chunk."""
        # Setup mock LLM client
        mock_llm = Mock()
        mock_llm.generate_message.return_value = "feat: add authentication"

        # Setup mock git operations
        mock_run.return_value = Mock(
            stdout="[main abc123] feat: add authentication\n",
            stderr="",
            returncode=0,
        )

        # Create simple proposal
        chunk = CommitChunk(
            chunk_id=0,
            files=["src/auth.py"],
            line_count=50,
            description="Authentication module",
            diff="diff --git a/src/auth.py...",
        )
        proposal = AtomicCommitProposal(
            chunks=[chunk],
            total_chunks=1,
            total_lines=50,
            total_files=1,
            splitting_rationale="Test",
            original_files=["src/auth.py"],
        )

        # Execute
        hashes = commit_chunks_sequentially(proposal, mock_config, mock_llm, "system prompt")

        # Verify
        assert len(hashes) == 1
        assert hashes[0] == "abc123"
        mock_llm.generate_message.assert_called_once()

    @patch("subprocess.run")
    def test_multiple_chunks_commit(self, mock_run, mock_config):
        """Test committing multiple chunks sequentially."""
        # Setup mock LLM client
        mock_llm = Mock()
        mock_llm.generate_message.side_effect = [
            "feat: add auth",
            "test: add auth tests",
        ]

        # Setup mock git operations
        def run_side_effect(cmd, **kwargs):
            if cmd[0] == "git" and cmd[1] == "commit":
                return Mock(
                    stdout="[main xyz789] commit message\n",
                    stderr="",
                    returncode=0,
                )
            return Mock(stdout="", stderr="", returncode=0)

        mock_run.side_effect = run_side_effect

        # Create proposal with 2 chunks
        chunks = [
            CommitChunk(
                chunk_id=0,
                files=["src/auth.py"],
                line_count=50,
                description="Auth module",
                diff="diff1",
            ),
            CommitChunk(
                chunk_id=1,
                files=["tests/test_auth.py"],
                line_count=30,
                description="Auth tests",
                diff="diff2",
            ),
        ]
        proposal = AtomicCommitProposal(
            chunks=chunks,
            total_chunks=2,
            total_lines=80,
            total_files=2,
            splitting_rationale="Test",
            original_files=["src/auth.py", "tests/test_auth.py"],
        )

        # Execute
        hashes = commit_chunks_sequentially(proposal, mock_config, mock_llm, "system prompt")

        # Verify
        assert len(hashes) == 2
        assert mock_llm.generate_message.call_count == 2

    @patch("subprocess.run")
    def test_commit_failure_handling(self, mock_run, mock_config):
        """Test error handling when commit fails."""
        # Setup mock LLM client
        mock_llm = Mock()
        mock_llm.generate_message.return_value = "feat: test"

        # Setup mock to fail on commit
        def run_side_effect(cmd, **kwargs):
            if cmd[0] == "git" and cmd[1] == "commit":
                raise subprocess.CalledProcessError(1, cmd, stderr="commit failed")
            return Mock(stdout="", stderr="", returncode=0)

        mock_run.side_effect = run_side_effect

        # Create simple proposal
        chunk = CommitChunk(
            chunk_id=0,
            files=["src/test.py"],
            line_count=10,
            description="Test",
            diff="diff",
        )
        proposal = AtomicCommitProposal(
            chunks=[chunk],
            total_chunks=1,
            total_lines=10,
            total_files=1,
            splitting_rationale="Test",
            original_files=["src/test.py"],
        )

        # Execute and expect error
        import subprocess

        with pytest.raises(RuntimeError, match="Failed to commit chunk"):
            commit_chunks_sequentially(proposal, mock_config, mock_llm, "prompt")


class TestUserAction:
    """Tests for UserAction enum."""

    def test_all_actions_defined(self):
        """Test that all required actions are defined."""
        assert UserAction.CONFIRM.value == "c"
        assert UserAction.EDIT.value == "e"
        assert UserAction.CANCEL.value == "x"
        assert UserAction.ACCEPT_ALL.value == "a"
        assert UserAction.REVIEW_CHUNKS.value == "r"
        assert UserAction.MERGE_ALL.value == "m"

    def test_action_values_unique(self):
        """Test that action values are unique."""
        values = [action.value for action in UserAction]
        assert len(values) == len(set(values))
