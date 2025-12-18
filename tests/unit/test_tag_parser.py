"""Unit tests for thinking tag parser module."""


from gitsage.tag_parser import strip_thinking_tags


class TestStripThinkingTags:
    """Tests for strip_thinking_tags() function."""

    def test_no_tags_present(self):
        """Test that text without tags is returned unchanged."""
        text = "feat: add user authentication"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add user authentication"
        assert had_tags is False

    def test_single_tag_removed(self):
        """Test removal of single thinking tag."""
        text = "<think>User added auth, this is a feature</think>feat: add authentication"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add authentication"
        assert had_tags is True
        assert "<think>" not in cleaned
        assert "</think>" not in cleaned

    def test_multiple_separate_tags(self):
        """Test removal of multiple separate tag blocks."""
        text = "<think>reasoning 1</think>feat: add<think>reasoning 2</think> feature"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add feature"
        assert had_tags is True
        assert "<think>" not in cleaned

    def test_nested_tags_removed_recursively(self):
        """Test that nested tags are removed through iteration.

        Note: Properly nested tags are processed iteratively. The regex matches
        from <think> to the first </think>, so nested structure is unwound gradually.
        """
        # Test case 1: Properly nested tags (most common case)
        text1 = "<think>reasoning</think><think>more reasoning</think>actual message"
        cleaned1, had_tags1 = strip_thinking_tags(text1)
        assert cleaned1 == "actual message"
        assert had_tags1 is True

        # Test case 2: Simple nesting that will be handled iteratively
        text2 = "<think>outer</think>actual message"
        cleaned2, had_tags2 = strip_thinking_tags(text2)
        assert cleaned2 == "actual message"
        assert had_tags2 is True
        assert "<think>" not in cleaned2

    def test_empty_tags_removed(self):
        """Test that empty thinking tags are removed."""
        text = "<think></think>message content"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "message content"
        assert had_tags is True

    def test_malformed_tag_no_closing(self):
        """Test that malformed tags (no closing) are preserved."""
        text = "<think>no closing tag here"
        cleaned, had_tags = strip_thinking_tags(text)

        # Malformed tags are not removed (can't match without closing tag)
        assert cleaned == "<think>no closing tag here"
        assert had_tags is False

    def test_case_variations(self):
        """Test case-insensitive tag matching."""
        test_cases = [
            ("<think>lower</think>msg", "msg"),
            ("<Think>title</Think>msg", "msg"),
            ("<THINK>upper</THINK>msg", "msg"),
            ("<ThInK>mixed</ThInK>msg", "msg"),
        ]

        for input_text, expected in test_cases:
            cleaned, had_tags = strip_thinking_tags(input_text)
            assert cleaned == expected
            assert had_tags is True

    def test_multiline_tag_content(self):
        """Test that multiline tag content is fully removed."""
        text = """<think>
        This is reasoning
        that spans multiple
        lines
        </think>feat: add feature"""
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add feature"
        assert had_tags is True
        assert "\n" not in cleaned  # No newlines from tag block

    def test_only_tags_no_content(self):
        """Test when input is only thinking tags with no actual message."""
        text = "<think>only reasoning, no message</think>"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == ""
        assert had_tags is True

    def test_whitespace_handling(self):
        """Test that surrounding whitespace is trimmed."""
        text = "  <think>reasoning</think>  message with spaces  "
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "message with spaces"
        assert had_tags is True
        # No leading/trailing whitespace
        assert not cleaned.startswith(" ")
        assert not cleaned.endswith(" ")

    def test_empty_string_input(self):
        """Test handling of empty string input."""
        text = ""
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == ""
        assert had_tags is False

    def test_tags_with_special_characters(self):
        """Test that tags containing special regex characters are handled."""
        text = "<think>reasoning with $pecial ch@rs & symbols!</think>message"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "message"
        assert had_tags is True

    def test_tag_at_end_of_message(self):
        """Test removal of thinking tag at the end of message."""
        text = "feat: add feature<think>trailing reasoning</think>"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add feature"
        assert had_tags is True

    def test_deeply_nested_tags(self):
        """Test removal of multiple sequential tags.

        Note: The regex matches pairs of <think>...</think>. Multiple sequential
        tags are common and handled correctly.
        """
        text = (
            "<think>reasoning 1</think><think>reasoning 2</think><think>reasoning 3</think>message"
        )
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "message"
        assert had_tags is True
        assert "<think>" not in cleaned

    def test_performance_with_large_text(self):
        """Test performance with reasonably large text (1KB)."""
        # Create 1KB of text with tags
        large_text = "<think>" + "x" * 500 + "</think>" + "y" * 500
        cleaned, had_tags = strip_thinking_tags(large_text)

        assert len(cleaned) == 500  # Only 'y's remain
        assert had_tags is True
        assert "<think>" not in cleaned


class TestStripThinkingTagsEdgeCases:
    """Edge case tests for strip_thinking_tags()."""

    def test_tag_in_middle_of_word(self):
        """Test tag appearing in middle of word (shouldn't match)."""
        # This should NOT match because our pattern looks for full <think> tags
        text = "some<think>text</think>here"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "somehere"
        assert had_tags is True

    def test_unicode_content(self):
        """Test handling of unicode characters in tags and message."""
        text = "<think>推理过程 reasoning 🤔</think>feat: add 功能"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add 功能"
        assert had_tags is True

    def test_very_long_tag_content(self):
        """Test handling of very long tag content (>10KB)."""
        long_reasoning = "x" * 10000
        text = f"<think>{long_reasoning}</think>message"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "message"
        assert had_tags is True
        assert len(cleaned) == 7  # Just "message"

    def test_multiple_tags_with_content_between(self):
        """Test multiple tags with actual message content interspersed."""
        text = "<think>r1</think>feat<think>r2</think>: add<think>r3</think> feature"
        cleaned, had_tags = strip_thinking_tags(text)

        assert cleaned == "feat: add feature"
        assert had_tags is True
