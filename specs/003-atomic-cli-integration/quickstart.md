# Quickstart Guide: Atomic Commits CLI Integration

**Feature**: 003-atomic-cli-integration
**Date**: 2025-12-18
**Purpose**: Integration scenarios and example usage for atomic commit CLI workflow

---

## Overview

This feature enhances the GitSage CLI to automatically detect large changesets and offer atomic commit splitting. The workflow seamlessly integrates with existing single-commit functionality.

**Key Behaviors**:
- Small changesets (<500 lines, ≤3 files): Work exactly as before
- Large changesets (>500 lines OR >3 files): Display split proposal, ask for acceptance
- User controls: Accept split → multiple commits, Reject split → exit without committing

---

## Scenario 1: Small Changeset (Existing Workflow Unchanged)

**Context**: Developer made a small bug fix affecting 2 files with 80 lines total.

### Setup

```bash
# Make changes
echo "fix: auth token validation" >> src/auth.py
echo "test: add auth token test" >> tests/test_auth.py

# Stage changes
git add src/auth.py tests/test_auth.py

# Check status
git diff --cached --stat
```

**Output**:
```
 src/auth.py       | 50 ++++++++++++++++++++++++++++++++++++++++++++
 tests/test_auth.py| 30 +++++++++++++++++++++++++
 2 files changed, 80 insertions(+)
```

### Execution

```bash
gitsage
```

**CLI Output**:
```
✓ Analyzing staged changes...
✓ Generating commit message...

┌─────────────────────────────────────────────────────────────┐
│ Proposed Commit Message                                      │
├─────────────────────────────────────────────────────────────┤
│ fix: add token expiration check to auth validation          │
│                                                              │
│ - Add token expiration timestamp validation                 │
│ - Raise TokenExpiredError for expired tokens                │
│ - Add comprehensive test coverage for token edge cases      │
└─────────────────────────────────────────────────────────────┘

What would you like to do? [c] Commit [e] Edit [x] Exit (c):
```

**User Action**: Press `c` (or Enter for default)

**Result**:
```
✓ Commit created: abc123f
```

**Verification**:
```bash
git log -1 --oneline
# abc123f fix: add token expiration check to auth validation
```

**Key Points**:
- No atomic split analysis shown to user (happens silently in background)
- Workflow identical to existing experience
- Single commit created as expected
- SC-002 validated: 100% of small changesets use existing workflow

---

## Scenario 2: Large Changeset - Accept Split (Atomic Commit Flow)

**Context**: Developer implemented a new feature affecting 5 files with 800 lines total.

### Setup

```bash
# Make changes (simulated)
# - src/api/auth.py: 150 lines
# - tests/test_auth.py: 80 lines
# - src/api/users.py: 200 lines
# - tests/test_users.py: 120 lines
# - pyproject.toml: 250 lines (new dependencies)

# Stage all changes
git add src/api/auth.py tests/test_auth.py src/api/users.py tests/test_users.py pyproject.toml

# Check status
git diff --cached --stat
```

**Output**:
```
 src/api/auth.py      | 150 ++++++++++++++++++++++++++++++++++++++
 tests/test_auth.py   |  80 ++++++++++++++++++++
 src/api/users.py     | 200 ++++++++++++++++++++++++++++++++++++++++++++
 tests/test_users.py  | 120 ++++++++++++++++++++++++++++
 pyproject.toml       | 250 +++++++++++++++++++++++++++++++++++++++++++++++++
 5 files changed, 800 insertions(+)
```

### Execution

```bash
gitsage
```

**CLI Output**:

```
✓ Analyzing staged changes...

🔀 Large changeset detected
   Total: 5 files, 800 lines
   Reason: 5 files, 800 lines (threshold: 500 lines or 3 files)

Proposed atomic commits:

╭─────────┬──────────────────────────────────┬────────┬────────────────────────╮
│ Chunk # │ Files                            │  Lines │ Description            │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    1    │ src/api/auth.py                  │    230 │ Authentication API     │
│         │ tests/test_auth.py               │        │                        │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    2    │ src/api/users.py                 │    320 │ User management API    │
│         │ tests/test_users.py              │        │                        │
├─────────┼──────────────────────────────────┼────────┼────────────────────────┤
│    3    │ pyproject.toml                   │    250 │ Configuration updates  │
╰─────────┴──────────────────────────────────┴────────┴────────────────────────╯

Accept split strategy? (y/n):
```

**User Action**: Type `y` and press Enter

**CLI Output**:
```
✓ Generating commit message for chunk 1...
✓ Committing chunk 1/3...
✓ Generating commit message for chunk 2...
✓ Committing chunk 2/3...
✓ Generating commit message for chunk 3...
✓ Committing chunk 3/3...

✅ Successfully created 3 atomic commits:
   1. def456a - feat: add JWT-based authentication API
   2. ghi789b - feat: implement user management endpoints
   3. jkl012c - build: add FastAPI and PyJWT dependencies
```

**Verification**:

```bash
git log --oneline -3
```

**Output**:
```
jkl012c build: add FastAPI and PyJWT dependencies
ghi789b feat: implement user management endpoints
def456a feat: add JWT-based authentication API
```

**Key Points**:
- Threshold exceeded (5 files > 3 files, 800 lines > 500 lines)
- Split proposal clearly shows grouping (source+test pairs, config separate)
- User accepted → 3 commits created automatically
- Each commit has semantically appropriate message
- FR-003, FR-004, FR-005, FR-011 validated
- SC-003, SC-004, SC-005 validated

---

## Scenario 3: Large Changeset - Reject Split (User Cancellation)

**Context**: Same setup as Scenario 2, but user wants to commit manually.

### Execution

```bash
gitsage
```

**CLI Output**: (same proposal as Scenario 2)

```
🔀 Large changeset detected
   Total: 5 files, 800 lines
   Reason: 5 files, 800 lines (threshold: 500 lines or 3 files)

Proposed atomic commits:

[table displayed]

Accept split strategy? (y/n):
```

**User Action**: Type `n` and press Enter

**CLI Output**:
```
Split proposal rejected. Changes remain staged.

Run 'git status' to review your staged changes.
You can commit manually or modify your changes and run gitsage again.
```

**Verification**:

```bash
git status
```

**Output**:
```
On branch feature/new-api
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
        modified:   src/api/auth.py
        modified:   tests/test_auth.py
        modified:   src/api/users.py
        modified:   tests/test_users.py
        modified:   pyproject.toml
```

**Manual Commit Option**:
```bash
# User can commit manually with their own message
git commit -m "feat: add authentication and user management APIs"
```

**Key Points**:
- User rejected split → no commits created
- Staged changes preserved (not lost)
- Clear exit message with recovery instructions
- Exit code 4 (user cancelled)
- FR-010 validated

---

## Scenario 4: Invalid Input Handling

**Context**: User provides invalid input to acceptance prompt.

### Execution

```bash
gitsage
```

**CLI Output**: (proposal displayed)

```
Accept split strategy? (y/n): maybe
Invalid input. Please enter 'y' or 'n'.
Accept split strategy? (y/n): sure
Invalid input. Please enter 'y' or 'n'.
Accept split strategy? (y/n): yes
```

**User Actions**:
1. Types `maybe` → Invalid, re-prompt
2. Types `sure` → Invalid, re-prompt
3. Types `yes` → Valid, proceed

**Key Points**:
- Strict validation: only y/yes/n/no accepted
- Loop until valid input
- Clear error message
- User not blocked (can Ctrl+C to exit)
- Decision 2 (research.md) validated

---

## Scenario 5: Keyboard Interrupt (Ctrl+C)

**Context**: User wants to exit during proposal acceptance.

### Execution

```bash
gitsage
```

**CLI Output**: (proposal displayed)

```
Accept split strategy? (y/n):
```

**User Action**: Press `Ctrl+C`

**CLI Output**:
```
^C
Operation cancelled by user.
```

**Exit Code**: 4 (user cancelled)

**Verification**:
```bash
echo $?
# 4

git status
# Changes still staged
```

**Key Points**:
- Immediate exit on Ctrl+C
- Staged changes preserved
- Clean exit with message
- Edge case handling validated

---

## Scenario 6: Partial Commit Failure (Error Handling)

**Context**: Developer has large changeset, accepts split, but chunk 2 commit fails due to hook error.

### Setup

```bash
# Simulate pre-commit hook that fails on chunk 2
# (In real scenario, could be linting error, test failure, etc.)
```

### Execution

```bash
gitsage
```

**CLI Output**:

```
✓ Analyzing staged changes...
[proposal displayed]

Accept split strategy? (y/n): y

✓ Generating commit message for chunk 1...
✓ Committing chunk 1/3...
✓ Generating commit message for chunk 2...
✗ Committing chunk 2/3... FAILED

⚠️  Atomic commit sequence interrupted

✅ Chunk 1 committed successfully:
   abc123f - feat: add authentication API

❌ Chunk 2 failed:
   Error: pre-commit hook rejected changes
   Linting errors found in src/api/users.py

📋 Current state:
   - Chunk 1: Committed (abc123f)
   - Chunk 2: Failed (files still staged)
   - Chunk 3: Not attempted (files still staged)

Remaining staged files:
  - src/api/users.py
  - tests/test_users.py
  - pyproject.toml

Next steps:
  1. Run 'git status' to review current state
  2. Fix issues in failed chunk files
  3. Run 'gitsage' again to retry
```

**Verification**:

```bash
git log --oneline -1
# abc123f feat: add authentication API

git status
# Changes to be committed:
#   src/api/users.py
#   tests/test_users.py
#   pyproject.toml
```

**Key Points**:
- Partial success preserved (chunk 1 committed)
- Clear error explanation
- Current state transparency
- Remaining files identified
- Recovery instructions provided
- SC-007 validated: "Error messages clearly indicate current state"
- Decision 4 (research.md) error handling validated

---

## Scenario 7: LLM Service Unavailable (Graceful Degradation)

**Context**: Ollama service is down when generating commit messages during atomic sequence.

### Execution

```bash
gitsage
```

**CLI Output**:

```
✓ Analyzing staged changes...
[proposal displayed]

Accept split strategy? (y/n): y

✗ Generating commit message for chunk 1... FAILED

❌ Error: Unable to connect to Ollama service
   Endpoint: http://ollama.ikaganacar.com
   Error: Connection refused

No commits were created.
All changes remain staged.

Troubleshooting:
  1. Check if Ollama service is running
  2. Verify endpoint configuration: echo $OLLAMA_ENDPOINT
  3. Run 'git status' to review staged changes
  4. Retry when service is available
```

**Exit Code**: 3 (LLM service error)

**Verification**:
```bash
git status
# All 5 files still staged (no partial commits)
```

**Key Points**:
- Error detected before any commits made
- No partial state (all or nothing for LLM errors)
- Clear error message with troubleshooting
- Staged changes preserved
- Existing error handling preserved (FR-012)

---

## Scenario 8: EOF Handling (Non-Interactive Environment)

**Context**: GitSage run in non-interactive environment (e.g., CI pipeline, piped input).

### Setup

```bash
# Simulate EOF by piping empty input
echo "" | gitsage
```

**CLI Output**:

```
✓ Analyzing staged changes...
[proposal displayed]

Accept split strategy? (y/n):
EOF detected. Treating as rejection.

Split proposal rejected. Changes remain staged.
```

**Exit Code**: 4 (user cancelled)

**Key Points**:
- EOF treated as rejection (safe default)
- No infinite loop in non-interactive mode
- Graceful handling
- Edge case from contracts/user-input-validation.md validated

---

## Integration Testing Checklist

**Backward Compatibility**:
- [ ] Small changeset (2 files, 100 lines) → single commit workflow, no proposal shown
- [ ] Existing 112 tests pass without modification
- [ ] Exit codes preserved for existing scenarios
- [ ] Configuration loading unchanged

**Atomic Commit Flow**:
- [ ] Large changeset (5 files, 800 lines) → proposal displayed
- [ ] Accept split → multiple commits created with correct messages
- [ ] Reject split → no commits, staged changes preserved
- [ ] Commit hashes displayed after successful execution

**Error Handling**:
- [ ] Invalid input (3+ attempts) → re-prompt with clear error
- [ ] Ctrl+C during prompt → exit code 4, changes staged
- [ ] EOF in non-interactive → treated as rejection
- [ ] Chunk N commit fails → chunks 1 to N-1 preserved, clear state message
- [ ] LLM service down → no commits, all changes staged, error message

**UI/UX**:
- [ ] Table renders correctly in 80-column terminal
- [ ] Long file paths wrap without truncation
- [ ] Multi-file chunks display correctly (blank cells for continuation rows)
- [ ] Header shows total files, lines, threshold reason
- [ ] Chunk separators visible between chunks

**Performance**:
- [ ] Small changeset completes in <5 seconds (single commit)
- [ ] Large changeset analysis completes in <3 seconds
- [ ] Proposal display renders in <1 second
- [ ] User can view proposal and decide in <10 seconds (SC-001)

---

## Configuration Reference

**Atomic Thresholds** (from Configuration object):

```python
# Default values (configured in atomic_commit.py)
atomic_threshold_lines: int = 500  # Line count threshold
atomic_threshold_files: int = 3    # File count threshold

# Both thresholds use OR logic:
# If (total_lines > 500) OR (file_count > 3) → atomic split proposed
```

**Override Example** (if configuration file supports it):

```toml
# config.toml or similar
[atomic]
threshold_lines = 300  # Lower threshold for stricter splitting
threshold_files = 2    # Propose split for >2 files
```

**Environment Variables** (if implemented):

```bash
# Override thresholds via environment
export GITSAGE_ATOMIC_LINES=300
export GITSAGE_ATOMIC_FILES=2

gitsage
```

---

## Common Issues and Solutions

### Issue 1: Proposal Not Displayed for Large Changeset

**Symptom**: Staged 6 files, 900 lines, but no proposal shown.

**Possible Causes**:
1. Thresholds configured too high
2. File count calculation incorrect
3. analyze_diff() returning exceeds_threshold=False incorrectly

**Debug Steps**:
```bash
# Check configuration
gitsage --show-config  # (if implemented)

# Check staged changes
git diff --cached --stat

# Enable debug mode (if available)
GITSAGE_DEBUG=1 gitsage
```

---

### Issue 2: Table Display Garbled in Terminal

**Symptom**: Table borders or alignment broken.

**Possible Causes**:
1. Terminal doesn't support box-drawing characters
2. Terminal width <80 columns
3. ANSI color codes not supported

**Solutions**:
```bash
# Check terminal width
echo $COLUMNS

# Resize terminal to at least 80 columns
# Or use plain output mode (if implemented)
GITSAGE_PLAIN=1 gitsage
```

---

### Issue 3: Chunks Not Grouped Logically

**Symptom**: Test files separated from source files in different chunks.

**Explanation**: This is controlled by atomic_commit.py logic (not part of this feature). CLI integration only displays the proposal generated by `split_diff_into_chunks()`.

**Resolution**: File issue for atomic_commit.py enhancement to improve chunk grouping logic.

---

## Next Steps After Integration

**User Documentation**:
- Add atomic commits section to README.md
- Update CLI help text with threshold information
- Create user-facing quickstart guide

**Configuration**:
- Consider adding `--atomic-lines` and `--atomic-files` CLI flags
- Add threshold configuration to config file
- Document configuration options

**Observability**:
- Add debug logging for threshold detection
- Track atomic vs single commit usage metrics
- Add `--dry-run` flag to preview split without committing

**Future Enhancements**:
- Interactive chunk editing before acceptance
- Chunk reordering before commit
- Custom chunk descriptions via LLM
- Automatic conventional commit type detection per chunk
