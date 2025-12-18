# Contract: CLI Workflow Integration

**Feature**: 003-atomic-cli-integration
**Contract Type**: Process Flow
**Purpose**: Define the modified main.py workflow that integrates atomic commit logic

---

## Function: main() - Enhanced Workflow

**Purpose**: Main CLI entry point with atomic commit detection and routing

**Contract**:

```python
def main(
    model: str = "qwen2.5-coder:7b",
    endpoint: Optional[str] = None,
    quiet: bool = False
) -> None:
    """
    Generate AI-powered commit messages with automatic atomic commit detection.

    Args:
        model: Ollama model name for commit message generation
        endpoint: Ollama API endpoint (defaults to config or http://ollama.ikaganacar.com)
        quiet: Suppress informational output (errors still shown)

    Workflow:
        1. Load configuration
        2. Check git repository status
        3. Check for staged changes (exit if none)
        4. Get staged diff
        5. NEW: Analyze diff for atomic threshold detection
        6. NEW: Branch on exceeds_threshold:
           - False: Continue existing single-commit workflow
           - True: Display proposal, get user acceptance, execute atomic commits
        7. Display results (commit hashes or error)

    Exit Codes:
        0: Success (commits created)
        1: No staged changes
        2: Git operation error
        3: LLM service error
        4: User cancelled operation (rejected split proposal)

    Raises:
        RuntimeError: Git operations failed
        ConnectionError: LLM service unavailable
    """
```

**Preconditions**:
- Git repository initialized in current directory
- Git executable available in PATH
- Configuration file loaded successfully
- Ollama service reachable (if generating messages)

**Postconditions on Success**:
- One or more commits created in git history
- All staged changes committed
- Commit hashes displayed to user
- Working directory clean (no staged changes remain)

**Postconditions on Failure**:
- Staged changes preserved (not lost)
- Clear error message displayed
- User informed of current state
- Exit code indicates failure type

**Side Effects**:
- Creates git commits (persistent change to repository)
- Calls Ollama LLM service (network I/O)
- Writes to stdout/stderr
- May modify git staging area during atomic commit sequence

---

## Integration Point: Atomic Detection Branch

**Location**: After `get_staged_diff()`, before message generation

**Existing Flow**:
```python
# 1. Check staged changes
if not check_staged_changes():
    console.print("[yellow]No staged changes to commit.[/yellow]")
    raise typer.Exit(1)

# 2. Get diff
diff = get_staged_diff()
file_count = get_staged_file_count()

# 3. Generate message (EXISTING - remains for single commits)
message = generate_commit_message(client, diff, config)

# 4. Display and get user choice
display_message_box(message)
choice = get_user_choice()

# 5. Execute commit
if choice == 'c':
    commit_changes(message)
```

**Modified Flow**:
```python
# 1. Check staged changes (UNCHANGED)
if not check_staged_changes():
    console.print("[yellow]No staged changes to commit.[/yellow]")
    raise typer.Exit(1)

# 2. Get diff (UNCHANGED)
diff = get_staged_diff()
file_count = get_staged_file_count()

# 3. NEW: Analyze diff for atomic threshold
analysis = analyze_diff(diff, file_count, config)

# 4. NEW: Branch on threshold
if analysis.exceeds_threshold:
    # ATOMIC COMMIT PATH (NEW)
    proposal = split_diff_into_chunks(diff, file_count, config)
    display_split_proposal(proposal, analysis)

    user_response = get_split_acceptance()
    if user_response == UserResponseAction.REJECT:
        console.print("[yellow]Split proposal rejected. Changes remain staged.[/yellow]")
        raise typer.Exit(4)

    # Execute atomic commits
    result = commit_chunks_sequentially(proposal.chunks, client, config)
    display_commit_results(result)
else:
    # SINGLE COMMIT PATH (EXISTING - unchanged)
    message = generate_commit_message(client, diff, config)
    display_message_box(message)
    choice = get_user_choice()

    if choice == 'c':
        commit_changes(message)
    elif choice == 'e':
        # Edit flow...
    else:
        raise typer.Exit(4)
```

**Contract Requirements**:
- FR-001: `analyze_diff()` called immediately after `get_staged_diff()`
- FR-002: `analysis.exceeds_threshold` determines workflow path
- FR-006: Single-commit path completely unchanged for small changesets

---

## Contract: Display Functions

### display_split_proposal()

**Purpose**: Render atomic commit proposal as formatted table

**Signature**:
```python
def display_split_proposal(
    proposal: AtomicCommitProposal,
    analysis: DiffAnalysis
) -> None:
    """
    Display atomic commit proposal with Rich table formatting.

    Args:
        proposal: Complete split proposal with chunks
        analysis: Diff analysis containing threshold reason

    Output Format:
        1. Header section:
           - Emoji indicator (🔀)
           - Total files and lines
           - Threshold reason
        2. Table section:
           - Column headers: Chunk #, Files, Lines, Description
           - One row per chunk (multi-row for multi-file chunks)
           - Separator between chunks
        3. Footer prompt:
           - Acceptance question

    Side Effects:
        - Writes to stdout via rich.console.Console
        - No git operations
        - No user input collection (separate function)
    """
```

**Contract Requirements**:
- FR-003: Table shows chunk number, files, line count, description
- FR-009: Header shows total files, lines, threshold reason
- SC-005: No text truncation in table display

**Output Example**:
```
🔀 Large changeset detected
   Total: 5 files, 723 lines
   Reason: 5 files, 723 lines (threshold: 500 lines or 3 files)

Proposed atomic commits:

┌─────────┬──────────────────────────────────┬────────┬────────────────────────┐
│ Chunk # │ Files                            │  Lines │ Description            │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    1    │ src/api/auth.py                  │    150 │ Authentication API     │
│         │ tests/test_auth.py               │     80 │                        │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    2    │ src/api/users.py                 │    200 │ User management API    │
│         │ tests/test_users.py              │    120 │                        │
└─────────┴──────────────────────────────────┴────────┴────────────────────────┘
```

---

### get_split_acceptance()

**Purpose**: Prompt user for split proposal acceptance

**Signature**:
```python
def get_split_acceptance() -> UserResponseAction:
    """
    Prompt user to accept or reject split proposal.

    Returns:
        UserResponseAction.ACCEPT if user confirms
        UserResponseAction.REJECT if user declines

    Behavior:
        - Displays prompt: "Accept split strategy? (y/n): "
        - Loops until valid input received
        - Case-insensitive matching
        - Accepts: yes, y, YES, Y, Yes
        - Rejects: no, n, NO, N, No

    Side Effects:
        - Reads from stdin
        - Writes prompt to stdout
        - May loop multiple times for invalid input
    """
```

**Contract Requirements**:
- FR-004: Clear question format with y/n options
- Decision 2 (research.md): Case-insensitive, loop on invalid input
- Matches existing `get_user_choice()` pattern

**Invalid Input Handling**:
```
Accept split strategy? (y/n): maybe
Invalid input. Please enter 'y' or 'n'.
Accept split strategy? (y/n):
```

---

### display_commit_results()

**Purpose**: Show results of atomic commit execution

**Signature**:
```python
def display_commit_results(result: CommitSequenceResult) -> None:
    """
    Display atomic commit execution results.

    Args:
        result: Execution tracking with hashes, errors, state

    Output (Success):
        ✅ Successfully created 3 atomic commits:
           1. abc123f - Authentication API
           2. def456g - User management API
           3. ghi789h - Configuration updates

    Output (Partial Failure):
        ⚠️  Atomic commit sequence interrupted
           ✅ Chunk 1 committed: abc123f
           ✅ Chunk 2 committed: def456g
           ❌ Chunk 3 failed: Permission denied

           Remaining files still staged:
           - pyproject.toml

           Run 'git status' to review current state.

    Side Effects:
        - Writes to stdout
        - Uses color formatting (green=success, red=error, yellow=warning)
    """
```

**Contract Requirements**:
- FR-011: Display commit hashes for verification
- SC-007: Clear state indication on errors
- Decision 4 (research.md): Show what succeeded, what failed, what remains

---

## Contract: Error Handling

**Error Scenarios**:

1. **Analysis Fails** (analyze_diff raises exception)
   - Fallback: Treat as single commit
   - Log warning but proceed with existing workflow
   - User sees: "[yellow]Unable to analyze diff for atomic splitting. Proceeding with single commit.[/yellow]"

2. **Split Generation Fails** (split_diff_into_chunks raises exception)
   - Fallback: Single commit workflow
   - User sees: "[yellow]Unable to generate split proposal. Proceeding with single commit.[/yellow]"

3. **User Rejects Proposal**
   - Exit code: 4
   - User sees: "[yellow]Split proposal rejected. Changes remain staged. Run 'git status' to review.[/yellow]"
   - Side effect: None (staged changes preserved)

4. **Chunk N Commit Fails** (commit_chunks_sequentially raises RuntimeError)
   - Display partial success state
   - Exit code: 2
   - User sees commit hashes for chunks 1 to N-1, error for chunk N, remaining file list
   - Recommendation: "Run 'git status' to review current state"

5. **Git Staging Error Mid-Sequence**
   - Handled within commit_chunks_sequentially()
   - Returned in CommitSequenceResult with failed_chunk_id and error_message
   - Display shows which chunks succeeded before failure

**Contract Requirements**:
- FR-012: Preserve existing error handling (no staged changes, git not found, etc.)
- Decision 4 (research.md): Add atomic-specific errors with state clarity
- SC-007: Error messages explain current state

---

## Backward Compatibility Guarantees

**Zero Breaking Changes**:
1. Small changesets (<500 lines, ≤3 files) experience identical workflow
2. No new required command-line arguments
3. Configuration object extended additively (atomic thresholds have defaults)
4. Existing imports unchanged
5. Help text extended but command structure unchanged
6. Exit codes extended (added code 4) but existing codes preserved

**Testing Validation**:
- All existing 112 tests must pass unchanged
- Small changeset test: 2 files, 100 lines → no proposal UI shown
- Large changeset test: 5 files, 800 lines → proposal displayed
- Rejection test: staged changes preserved, exit code 4
- Acceptance test: multiple commits created with hashes displayed

**Contract Requirements**:
- Decision 6 (research.md): Backward compatibility approach
- SC-006: Maintain >95% existing commit success rate
