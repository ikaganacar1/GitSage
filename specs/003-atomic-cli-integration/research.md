# Research: Atomic Commits CLI Integration

**Feature**: 003-atomic-cli-integration
**Date**: 2025-12-18
**Purpose**: Resolve technical decisions for integrating atomic_commit.py logic into main.py CLI workflow

---

## Decision 1: Table Display Library

**Decision**: Use Rich library for terminal table formatting

**Rationale**:
- Rich provides sophisticated table rendering with automatic column sizing, alignment, and text wrapping
- Already Python 3.11+ compatible with mature API
- Supports ANSI colors and formatting for improved readability
- Handles edge cases (long file paths, varied line counts) gracefully
- Minimal learning curve - simple Table API for basic use case
- Widely adopted in Python CLI ecosystem (20M+ downloads/month)

**Alternatives Considered**:
1. **Tabulate**: Simpler but less feature-rich, no color support, less active maintenance
2. **PrettyTable**: Older API, slower performance, less flexible styling
3. **Manual formatting**: Error-prone, difficult to handle edge cases like text wrapping and alignment
4. **Typer built-ins**: No table formatting capabilities - only basic text output

**Implementation Notes**:
- Add `rich>=13.0.0` to pyproject.toml dependencies
- Use `rich.table.Table` with `rich.console.Console` for rendering
- Configure table with: border style (box), header style (bold), column overflow handling
- No need for advanced Rich features (progress bars, panels) - just tables

---

## Decision 2: User Input Validation Approach

**Decision**: Use case-insensitive input validation with explicit yes/no/y/n acceptance

**Rationale**:
- Matches existing pattern in main.py's `get_user_choice()` function
- Clear, unambiguous response options reduce user error
- Case-insensitive handling improves UX (accepts "Yes", "YES", "y", "Y")
- Binary choice (accept/reject) is appropriate for this decision point
- Consistent with Unix CLI conventions for confirmation prompts

**Alternatives Considered**:
1. **Default to "yes" on Enter**: Too risky for multi-commit operation, could result in unintended commits
2. **Three-option menu**: Unnecessary complexity - only two outcomes needed (proceed or cancel)
3. **Typer confirmation prompt**: Less flexible for custom messaging, harder to test

**Implementation Notes**:
- Accept: "yes", "y" (any case)
- Reject: "no", "n" (any case)
- Loop until valid input received (same pattern as existing `get_user_choice()`)
- Display clear prompt: "Accept split strategy? (y/n): "

---

## Decision 3: Integration Point in main.py Workflow

**Decision**: Insert diff analysis immediately after `get_staged_diff()` call, before message generation

**Rationale**:
- Natural workflow progression: check changes → analyze size → decide workflow path
- Minimal disruption to existing code structure
- Allows atomic split detection before expensive LLM call
- Error handling already in place (no staged changes, git errors) runs before analysis
- Clean separation of concerns: git operations → analysis → user interaction → commit execution

**Workflow Sequence**:
1. Check staged changes (`check_staged_changes()`) - EXISTING
2. Get staged diff (`get_staged_diff()`) - EXISTING
3. **NEW**: Analyze diff (`analyze_diff(diff, file_count, config)`)
4. **NEW**: Branch on `exceeds_threshold`:
   - False: Continue existing workflow (generate message, prompt, commit)
   - True: Display proposal, get acceptance, execute atomic commits
5. Display results - EXISTING (extended for atomic mode)

**Alternatives Considered**:
1. **Analyze before get_staged_diff()**: Not possible - need diff content to analyze
2. **Analyze inside LLM client**: Wrong layer - analysis is workflow logic, not LLM concern
3. **Separate command (e.g., `gitsage --atomic`)**: Forces user to know changeset size in advance, poor UX

---

## Decision 4: Error Handling Strategy

**Decision**: Preserve existing error handling, add atomic-specific error messages with state clarity

**Rationale**:
- Existing error handling covers: no git, not a repo, no staged changes, LLM failures
- Atomic mode adds new error scenarios: partial commit failures, git staging errors mid-sequence
- User needs to know "what succeeded, what failed, what's still staged" when errors occur
- Consistent error message format improves user experience

**Error Scenarios & Handling**:
1. **Analysis fails**: Treat as single-commit (graceful degradation) - warn user but proceed
2. **Split generation fails**: Fallback to single commit with warning message
3. **User rejects split**: Exit gracefully, display "Changes remain staged. Run `git status` to review."
4. **Chunk N commit fails**: Display "Chunks 1-{N-1} committed successfully. Chunk {N} failed: {error}. Remaining chunks still staged."
5. **Git staging operation fails**: Display specific error, current state, suggest `git status` for recovery

**Implementation Notes**:
- Wrap `commit_chunks_sequentially()` in try/except to catch RuntimeError
- Display commit hashes for successful chunks before reporting failure
- Provide git status command suggestion in error messages
- Log detailed error information for debugging (timestamp, chunk ID, file list, error message)

---

## Decision 5: Display Formatting Standards

**Decision**: Use consistent formatting with Rich Table features: box borders, bold headers, right-aligned numbers

**Rationale**:
- Professional appearance builds user trust in tool
- Right-aligned numbers improve readability for line counts
- Box borders clearly separate proposal from surrounding output
- Bold headers make table structure immediately clear
- Consistent with modern CLI tool aesthetics (e.g., GitHub CLI, Vercel CLI)

**Table Structure**:
```
┌─────────┬──────────────────────────────────┬────────┬────────────────────────┐
│ Chunk # │ Files                            │  Lines │ Description            │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    1    │ src/api/auth.py                  │    150 │ Authentication API     │
│         │ tests/test_auth.py               │     80 │                        │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    2    │ src/api/users.py                 │    200 │ User management API    │
│         │ tests/test_users.py              │    120 │                        │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    3    │ pyproject.toml                   │    173 │ Configuration updates  │
└─────────┴──────────────────────────────────┴────────┴────────────────────────┘
```

**Header Information** (displayed above table):
```
🔀 Large changeset detected
   Total: 5 files, 723 lines
   Reason: 5 files, 723 lines (threshold: 500 lines or 3 files)

Proposed atomic commits:
```

**Implementation Notes**:
- Use Rich's `Table.add_row()` for each chunk
- Multiple files per chunk: Add subsequent files on new rows with empty chunk # cell
- Center-align chunk numbers, left-align files/descriptions, right-align line counts
- Add separator row between chunks for visual clarity
- Display total summary above table

---

## Decision 6: Backward Compatibility Approach

**Decision**: Zero breaking changes - atomic mode is purely additive

**Rationale**:
- Small changesets (<500 lines, ≤3 files) experience identical workflow as before
- No new command-line flags required (automatic threshold detection)
- No configuration changes mandatory (atomic thresholds already have defaults)
- Error handling preserved for all existing scenarios
- Success Criterion SC-006 requires >95% existing commit success rate maintained

**Compatibility Guarantees**:
- Existing single-commit workflow unchanged when thresholds not exceeded
- Configuration object extension is additive (new fields with defaults)
- Import of atomic_commit module doesn't affect existing imports
- No changes to existing CLI command structure or arguments
- Help text extended but existing commands unchanged

**Testing Requirements**:
- Regression test suite: Run existing 112 tests, verify 100% pass
- Small changeset test: Stage 2 files/100 lines, verify no proposal UI shown
- Large changeset test: Stage 5 files/800 lines, verify proposal displayed
- Rejection test: Reject proposal, verify changes remain staged
- Acceptance test: Accept proposal, verify multiple commits created

---

## Best Practices: CLI User Experience

**Research Source**: Unix philosophy, modern CLI tool design patterns (GitHub CLI, Vercel CLI, Stripe CLI)

**Pattern 1: Progressive Disclosure**
- Show minimal information initially (threshold detection status)
- Reveal details only when needed (proposal table only for large changesets)
- Don't clutter output for common case (small commits)

**Pattern 2: Clear Action Prompts**
- Use explicit question format: "Accept split strategy? (y/n):"
- Provide context before asking (show proposal first)
- Confirm user understands consequences (multiple commits will be created)

**Pattern 3: State Transparency**
- Always tell user what happened after action
- Display commit hashes for verification
- On errors, explain current state ("Chunk 1 committed, chunk 2 failed")

**Pattern 4: Escape Hatches**
- Allow user to reject and maintain status quo
- Preserve staged changes on rejection
- Provide recovery suggestions on errors

**Implementation**:
- Display emoji indicators for visual clarity (🔀 for split detection)
- Use color sparingly: green for success, yellow for warnings, red for errors
- Maintain quiet mode compatibility (respect --quiet flag if added later)
- Keep output parseable (consider future --json flag for automation)
