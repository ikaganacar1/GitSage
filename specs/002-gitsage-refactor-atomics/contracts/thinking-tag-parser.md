# Contract: Thinking Tag Parser

**Feature**: 002-gitsage-refactor-atomics
**Module**: `gitsage.tag_parser`
**Purpose**: Remove `<think>...</think>` tags from LLM output to ensure clean commit messages

---

## Function Signature

```python
def strip_thinking_tags(text: str) -> tuple[str, bool]:
    """Remove all <think>...</think> tags from text.

    Args:
        text: Raw LLM response potentially containing thinking tags

    Returns:
        Tuple of (cleaned_text, had_tags) where:
        - cleaned_text: Text with all thinking tags removed
        - had_tags: True if any tags were found and removed

    Examples:
        >>> strip_thinking_tags("feat: add feature")
        ("feat: add feature", False)

        >>> strip_thinking_tags("<think>reasoning</think>feat: add feature")
        ("feat: add feature", True)

        >>> strip_thinking_tags("<think>outer<think>nested</think></think>message")
        ("message", True)
    """
```

---

## Input Specification

**Valid Inputs**:
- Any string (including empty string)
- Strings with or without `<think>` tags
- Strings with nested tags: `<think>outer<think>inner</think>outer</think>`
- Strings with malformed tags: `<think>no closing tag`, `</think>no opening tag`
- Case variations: `<Think>`, `<THINK>`, `<ThInK>`

**Edge Cases**:
- Empty string → returns `("", False)`
- Only thinking tags, no content → returns `("", True)`
- Multiple separate tag blocks → removes all
- Tag content with newlines → removes entire block including newlines

---

## Output Specification

**Return Value**:
```python
(cleaned_text: str, had_tags: bool)
```

**cleaned_text**:
- All `<think>...</think>` blocks completely removed
- Surrounding whitespace trimmed (leading/trailing)
- Internal whitespace preserved
- Never contains `<think>` or `</think>` (even partial)

**had_tags**:
- `True` if one or more thinking tag blocks were removed
- `False` if no tags found (input unchanged)

---

## Behavior Specification

### Tag Removal Rules

1. **Complete Removal**: Both opening `<think>` and closing `</think>` removed along with all content between them
2. **Recursive Removal**: Nested tags processed iteratively until no tags remain
3. **Greedy Matching**: Matches shortest possible tag span (non-greedy regex: `.*?`)
4. **Case Insensitive**: Matches `<think>`, `<Think>`, `<THINK>`, etc.
5. **Multiline Support**: Tag content can span multiple lines (re.DOTALL flag)

### Malformed Tag Handling

| Input | Output | Rationale |
|-------|--------|-----------|
| `<think>no closing` | `<think>no closing` | Preserve malformed tags (LLM likely didn't intend as tag) |
| `no opening</think>` | `no opening</think>` | Preserve malformed tags |
| `<think></think>message` | `message` | Empty tag removed |
| `<think>a<think>b</think>c` | `<think>ac` | Inner tag removed first, outer remains malformed |

**Rationale**: Only remove well-formed tags. Malformed tags may be part of the actual commit message (e.g., XML example in documentation).

---

## Performance Contract

**Time Complexity**: O(n × d) where:
- n = length of input text
- d = maximum nesting depth of thinking tags

**Space Complexity**: O(n) for regex pattern matching

**Performance Targets**:
- Text ≤ 1KB (typical commit message): <5ms
- Text ≤ 10KB (large commit message): <20ms
- Text ≤ 100KB (edge case): <100ms

**Benchmarks** (required in tests):
- 100 iterations of 1KB text with 3 nested tags: avg <5ms per iteration

---

## Error Handling

**No Exceptions Raised**: Function is pure and handles all string inputs without errors.

**Guaranteed Behavior**:
- Never raises exception
- Always returns tuple of (str, bool)
- Always returns valid string (never None)

---

## Integration Points

### Called By:
- `llm_client.py`: After receiving response from Ollama API
- `main.py`: Before validating commit message

### Call Sequence:
```python
# In llm_client.generate_message():
raw_response = api_call(...)
cleaned_response, had_tags = strip_thinking_tags(raw_response)
return LLMResponse(
    response=raw_response,
    cleaned_response=cleaned_response,
    had_thinking_tags=had_tags
)
```

---

## Testing Contract

### Unit Tests Required

1. **No tags present**: Input without tags returns (input, False)
2. **Single tag**: `<think>x</think>message` → `("message", True)`
3. **Multiple tags**: `<think>a</think>msg<think>b</think>` → `("msg", True)`
4. **Nested tags**: `<think>outer<think>inner</think>outer</think>msg` → `("msg", True)`
5. **Empty tags**: `<think></think>message` → `("message", True)`
6. **Malformed tags**: `<think>no closing` → `("<think>no closing", False)`
7. **Case variations**: `<Think>x</Think>msg` → `("msg", True)`
8. **Multiline tags**: Tag spanning 3+ lines removed completely
9. **Only tags, no content**: `<think>only this</think>` → `("", True)`
10. **Whitespace handling**: `  <think>x</think>  message  ` → `("message", True)` (trimmed)

### Performance Tests Required

1. Benchmark 1KB text with 3 nested tags (100 iterations, avg <5ms)
2. Verify O(n×d) complexity with 10-depth nesting

### Integration Tests Required

1. End-to-end: LLM response with tags → cleaned commit message
2. Validation: Cleaned message passes Conventional Commit validation

---

## Example Implementations

### Regex-Based (Recommended)

```python
import re

THINKING_TAG_PATTERN = re.compile(
    r'<think>.*?</think>',
    re.DOTALL | re.IGNORECASE
)

def strip_thinking_tags(text: str) -> tuple[str, bool]:
    """Remove all <think>...</think> tags recursively."""
    original_text = text
    previous = None
    current = text

    # Iterate until no more tags found (handles nesting)
    while previous != current:
        previous = current
        current = THINKING_TAG_PATTERN.sub('', current)

    cleaned = current.strip()
    had_tags = cleaned != original_text.strip()

    return (cleaned, had_tags)
```

---

## Changelog

**Version 1.0** (2025-12-18):
- Initial contract definition
- Regex-based implementation specified
- Performance targets defined
