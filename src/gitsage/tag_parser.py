"""Thinking tag parser for cleaning LLM output.

Removes <think>...</think> tags that some LLM models include in their responses
to show reasoning. These tags should not appear in final commit messages.
"""

import re

# Regex pattern for thinking tags (case-insensitive, multiline)
THINKING_TAG_PATTERN = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


def strip_thinking_tags(text: str) -> tuple[str, bool]:
    """Remove all <think>...</think> tags from text recursively.

    Handles nested tags, multiple blocks, and case variations (think, Think, THINK).
    Uses non-greedy matching to handle multiple separate tag blocks.

    Args:
        text: Raw text potentially containing thinking tags

    Returns:
        Tuple of (cleaned_text, had_tags) where:
        - cleaned_text: Text with all thinking tags removed, leading/trailing whitespace stripped
        - had_tags: True if any tags were found and removed, False otherwise

    Examples:
        >>> strip_thinking_tags("feat: add feature")
        ("feat: add feature", False)

        >>> strip_thinking_tags("<think>reasoning</think>feat: add feature")
        ("feat: add feature", True)

        >>> strip_thinking_tags("<think>outer<think>nested</think></think>message")
        ("message", True)

        >>> strip_thinking_tags("<Think>CASE VARIATION</Think>text")
        ("text", True)
    """
    if not text:
        return ("", False)

    original_text = text.strip()
    previous = None
    current = text

    # Iterate until no more tags found (handles nested tags)
    while previous != current:
        previous = current
        current = THINKING_TAG_PATTERN.sub("", current)

    cleaned = current.strip()
    had_tags = cleaned != original_text

    return (cleaned, had_tags)
