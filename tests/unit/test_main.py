"""Unit tests for main CLI module."""

import pytest
from unittest.mock import MagicMock, patch

from gitsage.atomic_commit import DiffAnalysis
from gitsage.config import Configuration


class TestUserStory1ThresholdDetection:
    """Tests for User Story 1: Threshold detection and branching."""

    def test_analyze_diff_below_threshold(self):
        """Test analyze_diff returns exceeds_threshold=False for small changesets."""
        from gitsage.atomic_commit import analyze_diff

        config = Configuration(
            endpoint="http://test.com",
            timeout=120,
            model="test-model",
            editor="vi",
            atomic_threshold_lines=500,
            atomic_threshold_files=3,
        )

        # Small changeset: 2 files, 100 lines (50 additions, 50 deletions)
        diff = """diff --git a/file1.py b/file1.py
index abc123..def456 100644
--- a/file1.py
+++ b/file1.py
@@ -1,10 +1,10 @@
""" + "\n".join(["+added line" for _ in range(50)]) + "\n" + \
               "\n".join(["-removed line" for _ in range(50)])

        file_count = 2

        analysis = analyze_diff(diff, file_count, config)

        assert analysis.exceeds_threshold is False
        assert analysis.total_lines == 100
        assert analysis.file_count == 2

    def test_existing_workflow_preserved(self):
        """Verify existing single-commit path unchanged when threshold not exceeded."""
        # This test verifies the branching logic in main()
        # When analysis.exceeds_threshold == False, should continue to existing path
        # Will be implemented after main() integration is complete
        pytest.skip("Test will be implemented after US1 main() integration")


class TestUserStory2ProposalDisplay:
    """Tests for User Story 2: Split proposal display."""

    @patch("gitsage.main.Console")
    def test_display_split_proposal(self, mock_console_class):
        """Test display_split_proposal creates Rich table with correct structure."""
        from gitsage.atomic_commit import AtomicCommitProposal, CommitChunk, DiffAnalysis
        from gitsage.main import display_split_proposal

        # Create mock console instance
        mock_console = MagicMock()
        mock_console_class.return_value = mock_console

        # Create test data
        chunks = [
            CommitChunk(
                chunk_id=1,
                files=["src/auth.py", "tests/test_auth.py"],
                line_count=230,
                description="Authentication API",
                diff="diff content 1",
            ),
            CommitChunk(
                chunk_id=2,
                files=["src/users.py"],
                line_count=200,
                description="User management API",
                diff="diff content 2",
            ),
        ]

        proposal = AtomicCommitProposal(
            chunks=chunks,
            total_chunks=2,
            total_lines=430,
            total_files=3,
            splitting_rationale="Test rationale",
            original_files=["src/auth.py", "tests/test_auth.py", "src/users.py"],
        )

        analysis = DiffAnalysis(
            total_lines=430,
            file_count=3,
            files=["src/auth.py", "tests/test_auth.py", "src/users.py"],
            exceeds_threshold=True,
            threshold_reason="430 lines, 3 files",
        )

        # Execute
        display_split_proposal(proposal, analysis)

        # Verify console.print was called (table was rendered)
        assert mock_console.print.called
        # Verify header text was printed
        calls = [str(call) for call in mock_console.print.call_args_list]
        assert any("Large changeset detected" in str(call) for call in calls)

    @pytest.mark.skip(reason="Integration test - will implement after display function complete")
    def test_large_changeset_shows_proposal(self):
        """Test staging 5 files/800 lines shows proposal table."""
        pass

    def test_multi_file_chunk_display(self):
        """Verify chunks with multiple files show continuation rows with blank cells."""
        # This will be validated by inspecting the Table object structure
        # For now, defer to manual/integration testing
        pytest.skip("Defer to manual testing - requires inspecting Rich Table internals")


class TestUserStory3AcceptanceFlow:
    """Tests for User Story 3: Acceptance and execution."""

    @patch("builtins.input")
    def test_get_split_acceptance_valid_accept_y(self, mock_input):
        """Test 'y' returns ACCEPT."""
        from gitsage.main import get_split_acceptance
        from gitsage.models import UserResponseAction

        mock_input.return_value = "y"
        result = get_split_acceptance()
        assert result == UserResponseAction.ACCEPT

    @patch("builtins.input")
    def test_get_split_acceptance_valid_accept_yes(self, mock_input):
        """Test 'yes' returns ACCEPT."""
        from gitsage.main import get_split_acceptance
        from gitsage.models import UserResponseAction

        mock_input.return_value = "yes"
        result = get_split_acceptance()
        assert result == UserResponseAction.ACCEPT

    @patch("builtins.input")
    def test_get_split_acceptance_valid_reject_n(self, mock_input):
        """Test 'n' returns REJECT."""
        from gitsage.main import get_split_acceptance
        from gitsage.models import UserResponseAction

        mock_input.return_value = "n"
        result = get_split_acceptance()
        assert result == UserResponseAction.REJECT

    @patch("builtins.input")
    def test_get_split_acceptance_case_insensitive(self, mock_input):
        """Test case-insensitive input handling."""
        from gitsage.main import get_split_acceptance
        from gitsage.models import UserResponseAction

        # Test uppercase
        mock_input.return_value = "YES"
        result = get_split_acceptance()
        assert result == UserResponseAction.ACCEPT

        mock_input.return_value = "NO"
        result = get_split_acceptance()
        assert result == UserResponseAction.REJECT

    @patch("gitsage.main.Console")
    @patch("builtins.input")
    def test_get_split_acceptance_invalid_input_retry(self, mock_input, mock_console_class):
        """Test invalid input re-prompts with error message."""
        from gitsage.main import get_split_acceptance
        from gitsage.models import UserResponseAction

        # First call returns invalid, second returns valid
        mock_input.side_effect = ["maybe", "yes"]
        result = get_split_acceptance()
        assert result == UserResponseAction.ACCEPT

    @patch("builtins.input")
    def test_get_split_acceptance_eof_returns_reject(self, mock_input):
        """Test EOFError returns REJECT."""
        from gitsage.main import get_split_acceptance
        from gitsage.models import UserResponseAction

        mock_input.side_effect = EOFError()
        result = get_split_acceptance()
        assert result == UserResponseAction.REJECT

    def test_get_split_acceptance_keyboard_interrupt_propagates(self):
        """Test KeyboardInterrupt propagates (not caught)."""
        from gitsage.main import get_split_acceptance

        with patch("builtins.input", side_effect=KeyboardInterrupt()):
            with pytest.raises(KeyboardInterrupt):
                get_split_acceptance()
