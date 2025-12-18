# Contract: User Input Validation

**Feature**: 003-atomic-cli-integration
**Contract Type**: Input Handling
**Purpose**: Define validation rules and behavior for split proposal acceptance prompt

---

## Function Contract: get_split_acceptance()

**Signature**:
```python
def get_split_acceptance() -> UserResponseAction:
    """
    Prompt user to accept or reject atomic commit split proposal.

    Returns:
        UserResponseAction.ACCEPT if user confirms (y/yes)
        UserResponseAction.REJECT if user declines (n/no)

    Raises:
        KeyboardInterrupt: User pressed Ctrl+C (propagated to caller)

    Side Effects:
        - Reads from stdin
        - Writes prompt to stdout
        - Loops until valid input received
    """
```

**Contract Requirements**:
- FR-004: Clear question format "Accept Split Strategy? (y/n):"
- Decision 2 (research.md): Case-insensitive validation with yes/no/y/n
- Must match existing `get_user_choice()` pattern from main.py

---

## Valid Input Specification

### Accept Inputs (case-insensitive)

**Exact Matches** (after strip() and lower()):
- `"y"`
- `"yes"`

**Examples of Valid Accept Inputs**:
- `y`
- `Y`
- `yes`
- `Yes`
- `YES`
- `  y  ` (leading/trailing whitespace stripped)
- `  YES  `

**Result**: Returns `UserResponseAction.ACCEPT`

---

### Reject Inputs (case-insensitive)

**Exact Matches** (after strip() and lower()):
- `"n"`
- `"no"`

**Examples of Valid Reject Inputs**:
- `n`
- `N`
- `no`
- `No`
- `NO`
- `  n  ` (leading/trailing whitespace stripped)
- `  NO  `

**Result**: Returns `UserResponseAction.REJECT`

---

### Invalid Inputs

**Any input not matching valid accept/reject patterns**, including:
- Empty string (`""`)
- Whitespace-only (`"   "`)
- Partial matches (`"ye"`, `"nope"`)
- Numeric (`"1"`, `"0"`)
- Other words (`"maybe"`, `"skip"`, `"cancel"`)
- Special characters (`"y!"`, `"n."`)

**Result**: Display error message, re-prompt

---

## Validation Algorithm

**Pseudocode**:
```python
def get_split_acceptance() -> UserResponseAction:
    while True:
        # Display prompt
        raw_input = input("Accept split strategy? (y/n): ")

        # Normalize
        normalized = raw_input.strip().lower()

        # Validate and return
        if normalized in ["y", "yes"]:
            return UserResponseAction.ACCEPT
        elif normalized in ["n", "no"]:
            return UserResponseAction.REJECT
        else:
            # Invalid input - loop continues
            print("Invalid input. Please enter 'y' or 'n'.")
            # Loop continues (no return, no raise)
```

**Contract Guarantees**:
1. Function ALWAYS returns valid UserResponseAction (never None, never invalid enum)
2. Function blocks until valid input received (infinite loop on invalid input)
3. Whitespace ignored (leading, trailing, internal whitespace NOT normalized)
4. Case insensitive (Y = y, YES = yes, NO = no)
5. Only exact matches accepted (no partial matching)

---

## Prompt Display Contract

### Initial Prompt

**Format**:
```
Accept split strategy? (y/n):
```

**Requirements**:
- Trailing space after colon for cursor positioning
- Question mark required
- Lowercase "y/n" (matches Unix convention)
- No default indicator (no [Y/n] or [y/N])
- Prompt displayed on same line as input cursor

**Implementation**:
```python
raw_input = input("Accept split strategy? (y/n): ")
```

---

### Invalid Input Feedback

**Format**:
```
Invalid input. Please enter 'y' or 'n'.
Accept split strategy? (y/n):
```

**Requirements**:
- Error message on separate line before re-prompt
- Use plain text (no color/formatting required, but Rich allowed)
- Re-display full prompt (not just cursor)
- No delay or pause between error and re-prompt

**Implementation**:
```python
console.print("[yellow]Invalid input. Please enter 'y' or 'n'.[/yellow]")
# OR plain print:
print("Invalid input. Please enter 'y' or 'n'.")
```

---

## Edge Case Handling

### Empty Input (User Presses Enter)

**Input**: `""` (empty string)
**Behavior**: Treat as invalid, re-prompt
**Rationale**: Explicit confirmation required for atomic commit execution

**Example Session**:
```
Accept split strategy? (y/n):
Invalid input. Please enter 'y' or 'n'.
Accept split strategy? (y/n): y
```

---

### Whitespace-Only Input

**Input**: `"   "` (spaces/tabs only)
**Behavior**: After strip(), becomes `""`, treat as invalid
**Rationale**: No meaningful input provided

---

### Keyboard Interrupt (Ctrl+C)

**Input**: User presses Ctrl+C during prompt
**Behavior**: Propagate `KeyboardInterrupt` exception to caller
**Rationale**: User wants to exit immediately, don't suppress

**Implementation**:
```python
def get_split_acceptance() -> UserResponseAction:
    try:
        while True:
            raw_input = input("Accept split strategy? (y/n): ")
            # validation logic...
    except KeyboardInterrupt:
        # Don't catch - let it propagate
        raise
```

**Caller Handling**:
```python
try:
    response = get_split_acceptance()
except KeyboardInterrupt:
    console.print("\n[yellow]Operation cancelled by user.[/yellow]")
    raise typer.Exit(4)
```

---

### EOF (Ctrl+D / End of File)

**Input**: `EOFError` raised when stdin closed
**Behavior**: Treat as rejection (exit gracefully)
**Rationale**: Non-interactive environment or pipe closed

**Implementation**:
```python
def get_split_acceptance() -> UserResponseAction:
    while True:
        try:
            raw_input = input("Accept split strategy? (y/n): ")
        except EOFError:
            console.print("\n[yellow]EOF detected. Treating as rejection.[/yellow]")
            return UserResponseAction.REJECT

        # validation logic...
```

---

### Case Variations

**Input**: `"YeS"`, `"nO"`, `"Y"`, `"N"`
**Behavior**: All normalized to lowercase before matching
**Result**: Valid input, processed correctly

**Test Cases**:
```python
assert validate_input("y") == UserResponseAction.ACCEPT
assert validate_input("Y") == UserResponseAction.ACCEPT
assert validate_input("yes") == UserResponseAction.ACCEPT
assert validate_input("YES") == UserResponseAction.ACCEPT
assert validate_input("YeS") == UserResponseAction.ACCEPT
assert validate_input("n") == UserResponseAction.REJECT
assert validate_input("N") == UserResponseAction.REJECT
assert validate_input("no") == UserResponseAction.REJECT
assert validate_input("NO") == UserResponseAction.REJECT
```

---

### Leading/Trailing Whitespace

**Input**: `"  y  "`, `"\tyes\n"`, `" NO "`
**Behavior**: Stripped before matching
**Result**: Valid input

**Test Cases**:
```python
assert validate_input("  y  ") == UserResponseAction.ACCEPT
assert validate_input("\tyes\n") == UserResponseAction.ACCEPT
assert validate_input(" NO ") == UserResponseAction.REJECT
```

---

### Partial Matches (Invalid)

**Input**: `"ye"`, `"yeah"`, `"nope"`, `"nah"`
**Behavior**: Do NOT match, treat as invalid
**Rationale**: Strict validation prevents ambiguous inputs

**Test Cases**:
```python
assert is_invalid_input("ye")
assert is_invalid_input("yeah")
assert is_invalid_input("nope")
assert is_invalid_input("nah")
assert is_invalid_input("y!")
```

---

## Integration with Existing Pattern

**Reference**: `main.py:get_user_choice()` function

**Existing Pattern**:
```python
def get_user_choice() -> str:
    """Get user's choice for commit action."""
    while True:
        choice = Prompt.ask(
            "\nWhat would you like to do?",
            choices=["c", "e", "x"],
            default="c"
        )
        if choice.lower() in ["c", "e", "x"]:
            return choice.lower()
```

**Atomic Acceptance Pattern** (similar structure):
```python
def get_split_acceptance() -> UserResponseAction:
    """Get user's acceptance of split proposal."""
    while True:
        try:
            raw_input = input("Accept split strategy? (y/n): ")
        except EOFError:
            console.print("\n[yellow]EOF detected. Treating as rejection.[/yellow]")
            return UserResponseAction.REJECT

        normalized = raw_input.strip().lower()

        if normalized in ["y", "yes"]:
            return UserResponseAction.ACCEPT
        elif normalized in ["n", "no"]:
            return UserResponseAction.REJECT
        else:
            console.print("[yellow]Invalid input. Please enter 'y' or 'n'.[/yellow]")
```

**Similarities**:
- Infinite loop until valid input
- Case normalization
- Clear validation logic
- Uses existing Rich console for messages

**Differences**:
- Returns enum instead of string (type safety)
- Uses `input()` instead of `Prompt.ask()` (simpler, matches research decision)
- No default value (explicit confirmation required)
- Handles EOF explicitly

---

## Testing Contract

**Unit Tests Required**:

1. **test_accept_lowercase_y**:
   - Input: `"y"`
   - Expected: `UserResponseAction.ACCEPT`

2. **test_accept_uppercase_y**:
   - Input: `"Y"`
   - Expected: `UserResponseAction.ACCEPT`

3. **test_accept_lowercase_yes**:
   - Input: `"yes"`
   - Expected: `UserResponseAction.ACCEPT`

4. **test_accept_mixed_case_yes**:
   - Input: `"YeS"`
   - Expected: `UserResponseAction.ACCEPT`

5. **test_accept_with_whitespace**:
   - Input: `"  y  "`
   - Expected: `UserResponseAction.ACCEPT`

6. **test_reject_lowercase_n**:
   - Input: `"n"`
   - Expected: `UserResponseAction.REJECT`

7. **test_reject_uppercase_no**:
   - Input: `"NO"`
   - Expected: `UserResponseAction.REJECT`

8. **test_reject_with_whitespace**:
   - Input: `"\tno\n"`
   - Expected: `UserResponseAction.REJECT`

9. **test_invalid_empty_string**:
   - Input: `""`
   - Expected: Re-prompt (function loops)

10. **test_invalid_partial_match**:
    - Input: `"ye"`
    - Expected: Re-prompt

11. **test_invalid_other_word**:
    - Input: `"maybe"`
    - Expected: Re-prompt

12. **test_eof_handling**:
    - Input: `EOFError` raised
    - Expected: `UserResponseAction.REJECT`

13. **test_keyboard_interrupt_propagates**:
    - Input: `KeyboardInterrupt` raised
    - Expected: Exception propagates (not caught)

---

## Performance Contract

**Maximum Response Time**: <100ms for validation logic
- Input normalization: O(n) where n = input length (typically <10 chars)
- Dictionary lookup: O(1)
- Total: Negligible, dominated by I/O wait

**Memory Usage**: <1KB per function call
- Input string: typically <100 bytes
- Normalized string: same
- No accumulation between iterations

**Blocking Behavior**: Function blocks indefinitely until valid input
- Expected: User responds within seconds
- Timeout: NOT implemented (intentional - user can Ctrl+C)

---

## Accessibility Contract

**Screen Reader Compatibility**:
- Prompt text is semantic (question format)
- Error messages are descriptive
- No reliance on visual formatting for meaning

**Keyboard-Only Operation**:
- Fully keyboard-accessible (no mouse required)
- Standard text input

**Color Blindness**:
- Error message uses text ("Invalid input"), not just color
- Color enhancement only (yellow), not critical
