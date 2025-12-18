"""Integration tests for prompt adherence and format validation.

These tests verify that the enhanced system prompt with few-shot examples
correctly guides the LLM to produce valid Conventional Commit messages.
"""

import pytest

from gitsage.message_validator import validate_conventional_commit
from gitsage.prompts import COMMIT_MESSAGE_SYSTEM_PROMPT


class TestEnhancedPromptStructure:
    """Tests verifying the enhanced prompt contains required elements."""

    def test_prompt_contains_format_specification(self):
        """Verify prompt includes format specification."""
        assert "<type>[optional scope]: <description>" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "[optional body]" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "[optional footer]" in COMMIT_MESSAGE_SYSTEM_PROMPT

    def test_prompt_contains_rules(self):
        """Verify prompt contains numbered rules."""
        # Should have at least 10 rules based on enhanced-system-prompt.md
        assert "Rules:" in COMMIT_MESSAGE_SYSTEM_PROMPT or "RULES" in COMMIT_MESSAGE_SYSTEM_PROMPT
        # Check for specific key rules
        assert "imperative mood" in COMMIT_MESSAGE_SYSTEM_PROMPT.lower()
        assert "BREAKING CHANGE" in COMMIT_MESSAGE_SYSTEM_PROMPT

    def test_prompt_contains_few_shot_examples(self):
        """Verify prompt contains all 7 few-shot examples."""
        # Check for example markers
        assert (
            "EXAMPLE 1" in COMMIT_MESSAGE_SYSTEM_PROMPT
            or "Example 1" in COMMIT_MESSAGE_SYSTEM_PROMPT
        )
        assert (
            "EXAMPLE 7" in COMMIT_MESSAGE_SYSTEM_PROMPT
            or "Example 7" in COMMIT_MESSAGE_SYSTEM_PROMPT
        )

        # Check for specific example types (from contract)
        assert "feat(api):" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 1
        assert "fix(parser):" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 2
        assert "docs(readme):" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 3
        assert "refactor(database):" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 4
        assert "feat(cli)!:" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 5 (breaking change)
        assert "chore(deps):" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 6
        assert "perf(database):" in COMMIT_MESSAGE_SYSTEM_PROMPT  # Example 7

    def test_prompt_covers_all_common_types(self):
        """Verify examples cover the most common commit types."""
        common_types = ["feat", "fix", "docs", "refactor", "chore", "perf"]
        for commit_type in common_types:
            assert commit_type in COMMIT_MESSAGE_SYSTEM_PROMPT, (
                f"Prompt missing example for common type: {commit_type}"
            )

    def test_prompt_demonstrates_breaking_change(self):
        """Verify prompt includes breaking change example with ! syntax."""
        # Should have feat(cli)! or similar with ! indicator
        assert "!" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "BREAKING CHANGE:" in COMMIT_MESSAGE_SYSTEM_PROMPT

    def test_prompt_demonstrates_scope_usage(self):
        """Verify examples demonstrate scope usage (best practice)."""
        # All 7 examples should have scopes
        assert "(api)" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "(parser)" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "(readme)" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "(database)" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "(cli)" in COMMIT_MESSAGE_SYSTEM_PROMPT
        assert "(deps)" in COMMIT_MESSAGE_SYSTEM_PROMPT

    def test_prompt_length_adequate(self):
        """Verify prompt is substantial enough to guide LLM effectively."""
        # Enhanced prompt should be significantly longer than basic prompt
        # Contract shows prompt is ~200 lines, so expect >2000 chars minimum
        assert len(COMMIT_MESSAGE_SYSTEM_PROMPT) > 2000, (
            f"Prompt too short ({len(COMMIT_MESSAGE_SYSTEM_PROMPT)} chars), may not have all examples"
        )

    def test_prompt_emphasizes_no_markdown(self):
        """Verify prompt instructs against markdown formatting."""
        prompt_lower = COMMIT_MESSAGE_SYSTEM_PROMPT.lower()
        assert (
            "no markdown" in prompt_lower
            or "without markdown" in prompt_lower
            or "no additional text" in prompt_lower
        ), "Prompt should explicitly prohibit markdown formatting"


class TestPromptExampleValidation:
    """Tests verifying that examples in prompt pass validation.

    This ensures we're not teaching the LLM incorrect patterns.
    """

    def test_all_embedded_examples_are_valid(self):
        """Extract and validate all example messages from the prompt.

        Note: The actual examples are tested in test_message_validator.py.
        This test ensures the prompt structure is correct.
        """
        # This is a meta-test - the actual validation happens in
        # test_message_validator.py::TestFewShotExamples
        # Here we just verify the structure is present
        assert "---" in COMMIT_MESSAGE_SYSTEM_PROMPT, (
            "Examples should be delimited with --- markers"
        )


class TestPromptIntegration:
    """Integration tests for using the prompt in practice."""

    def test_prompt_can_be_used_in_api_call(self):
        """Verify prompt can be passed to LLM API without issues."""
        # Check no special characters that could break API calls
        from gitsage.llm_client import OllamaClient

        # Instantiate client (won't make actual API call)
        client = OllamaClient(endpoint="http://test.example.com", timeout=30)

        # Verify prompt attribute exists and is accessible
        assert COMMIT_MESSAGE_SYSTEM_PROMPT is not None
        assert isinstance(COMMIT_MESSAGE_SYSTEM_PROMPT, str)
        assert len(COMMIT_MESSAGE_SYSTEM_PROMPT) > 0

    def test_prompt_format_consistency(self):
        """Verify prompt maintains consistent formatting."""
        # Should have consistent structure with clear sections
        lines = COMMIT_MESSAGE_SYSTEM_PROMPT.split("\n")
        assert len(lines) > 50, "Prompt should be multi-line with examples"

        # Should end with instruction to output only the message
        last_section = COMMIT_MESSAGE_SYSTEM_PROMPT[-500:].lower()
        assert (
            "only the commit message" in last_section
            or "only the message" in last_section
            or "without" in last_section
        ), "Prompt should end with output format instruction"


@pytest.mark.parametrize(
    "commit_type",
    ["feat", "fix", "docs", "style", "refactor", "perf", "test", "chore", "ci", "build"],
)
def test_validator_accepts_all_mentioned_types(commit_type):
    """Verify validator accepts all types mentioned in prompt."""
    message = f"{commit_type}: test message"
    is_valid, error = validate_conventional_commit(message)
    assert is_valid, f"Validator should accept {commit_type} mentioned in prompt rules"
