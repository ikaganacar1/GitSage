# Contract: Atomic Commit Workflow

**Feature**: 002-gitsage-refactor-atomics
**Module**: `gitsage.atomic_commit`
**Purpose**: Split large diffs into logical atomic commits with user approval

---

## Overview

When staged changes exceed configured thresholds (default: 500 lines OR 3 files), the system proposes splitting the diff into multiple atomic commits. Each commit represents a logical unit of change.

---

## Module Interface

### Primary Functions

```python
def analyze_diff(diff: str, file_count: int, config: Configuration) -> DiffAnalysis:
    """Analyze diff to determine if atomic splitting is needed."""

def split_diff_into_chunks(
    diff: str,
    files: list[str],
    config: Configuration
) -> AtomicCommitProposal:
    """Split diff into logical chunks for atomic commits."""

def commit_chunks_sequentially(
    proposal: AtomicCommitProposal,
    config: Configuration,
    llm_client: OllamaClient
) -> list[str]:
    """Execute atomic commits sequentially, return commit hashes."""
```

---

## Function Contracts

### 1. analyze_diff()

**Purpose**: Determine if diff should be split into atomic commits

**Signature**:
```python
def analyze_diff(diff: str, file_count: int, config: Configuration) -> DiffAnalysis
```

**Input**:
- `diff`: Full staged diff from `git diff --staged`
- `file_count`: Number of files with changes
- `config`: Configuration with `atomic_threshold_lines` and `atomic_threshold_files`

**Output**: `DiffAnalysis` entity with:
- `total_lines`: Count of added + removed lines (from diff stats)
- `file_count`: Number of changed files
- `files`: List of file paths extracted from diff
- `exceeds_threshold`: `True` if `total_lines > threshold_lines OR file_count > threshold_files`
- `threshold_reason`: Human-readable explanation (e.g., "723 lines (threshold: 500)")

**Algorithm**:
```python
1. Parse diff to extract file paths (lines starting with "diff --git")
2. Count total lines: count "+" lines minus "---" and "+++" markers
3. Count "-" lines, sum additions + deletions
4. Check thresholds:
   exceeds = (total_lines > config.atomic_threshold_lines) or
             (file_count > config.atomic_threshold_files)
5. Generate threshold_reason string
6. Return DiffAnalysis
```

**Example**:
```python
# Input: 723-line diff across 5 files
analysis = analyze_diff(diff, 5, config)
# Output:
# DiffAnalysis(
#     total_lines=723,
#     file_count=5,
#     files=["src/api/auth.py", "src/api/users.py", ...],
#     exceeds_threshold=True,
#     threshold_reason="723 lines (threshold: 500)"
# )
```

---

### 2. split_diff_into_chunks()

**Purpose**: Group files into logical chunks for atomic commits

**Signature**:
```python
def split_diff_into_chunks(
    diff: str,
    files: list[str],
    config: Configuration
) -> AtomicCommitProposal
```

**Input**:
- `diff`: Full staged diff
- `files`: List of changed file paths (from `DiffAnalysis.files`)
- `config`: Configuration (may include future chunking preferences)

**Output**: `AtomicCommitProposal` with ordered list of `CommitChunk` objects

**Chunking Algorithm** (Heuristic-Based):

```python
1. Initialize empty chunks list
2. Group files by heuristics (priority order):

   a. Test Pairing Heuristic:
      - If "src/foo.py" and "tests/test_foo.py" both in files:
        → Group them together in same chunk

   b. Directory Cohesion Heuristic:
      - Files in same directory stay together
      - UNLESS chunk exceeds 300 lines, then split

   c. Config Separation Heuristic:
      - Config files (pyproject.toml, ruff.toml, .gitignore) → separate chunk
      - Label as "chore: update configuration"

   d. Max Chunk Size Constraint:
      - No chunk > 400 lines
      - If chunk exceeds 400 lines, split by file

3. For each chunk, extract relevant diff:
   - Parse full diff to isolate sections for chunk's files
   - Store in CommitChunk.diff

4. Generate descriptions:
   - "Authentication API (2 files)"
   - "Configuration updates (3 files)"
   - "User management module (4 files)"

5. Return AtomicCommitProposal with all chunks
```

**Heuristic Details**:

| Heuristic | Pattern | Example | Chunk |
|-----------|---------|---------|-------|
| Test Pairing | `src/X.py` + `tests/test_X.py` | `src/api/auth.py`, `tests/test_auth.py` | Same chunk |
| Directory Cohesion | Same directory | `src/api/auth.py`, `src/api/users.py` | Same chunk (if <300 lines total) |
| Config Separation | `*.toml`, `.gitignore`, `*.json` | `pyproject.toml`, `ruff.toml` | Separate chunk labeled "chore" |
| Max Chunk Size | Any chunk >400 lines | 5 files, 450 lines total | Split into 2 chunks |

**Example**:
```python
# Input: 5 files, 723 lines
files = [
    "src/api/auth.py",           # 150 lines
    "tests/test_auth.py",        # 80 lines
    "src/api/users.py",          # 200 lines
    "tests/test_users.py",       # 120 lines
    "pyproject.toml"             # 173 lines (added httpx-auth)
]

proposal = split_diff_into_chunks(diff, files, config)

# Output:
# AtomicCommitProposal(
#     chunks=[
#         CommitChunk(
#             chunk_id=0,
#             files=["src/api/auth.py", "tests/test_auth.py"],
#             line_count=230,
#             description="Authentication API (2 files)",
#             diff="..."
#         ),
#         CommitChunk(
#             chunk_id=1,
#             files=["src/api/users.py", "tests/test_users.py"],
#             line_count=320,
#             description="User management API (2 files)",
#             diff="..."
#         ),
#         CommitChunk(
#             chunk_id=2,
#             files=["pyproject.toml"],
#             line_count=173,
#             description="Configuration updates (1 file)",
#             diff="..."
#         )
#     ],
#     total_chunks=3,
#     total_lines=723,
#     total_files=5,
#     splitting_rationale="5 files, 723 lines (threshold: 500 lines or 3 files)",
#     original_files=files
# )
```

---

### 3. commit_chunks_sequentially()

**Purpose**: Execute atomic commits one by one, managing git staging

**Signature**:
```python
def commit_chunks_sequentially(
    proposal: AtomicCommitProposal,
    config: Configuration,
    llm_client: OllamaClient
) -> list[str]:
    """Commit chunks sequentially, return list of commit hashes."""
```

**Input**:
- `proposal`: Approved `AtomicCommitProposal` from user
- `config`: Configuration for LLM and git operations
- `llm_client`: Initialized `OllamaClient` for message generation

**Output**: List of commit hashes (one per chunk successfully committed)

**Algorithm**:
```python
1. Store original staged files: original_files = get_staged_files()
2. For each chunk in proposal.chunks:

   a. Isolate chunk in staging area:
      - Files to unstage = original_files - chunk.files
      - For each file in files_to_unstage:
        → Run: git reset HEAD <file>

   b. Generate commit message for chunk:
      - Get chunk-specific diff: diff = chunk.diff
      - Generate message: llm_client.generate_message(diff, prompt, model)
      - Validate message (optional warning if invalid)

   c. Display message to user (optional review step)

   d. Commit chunk:
      - Run: git commit -m "<message>"
      - Capture commit hash
      - Append hash to results list

   e. Re-stage remaining files:
      - For each file in files_to_unstage:
        → Run: git add <file>

   f. Update original_files for next iteration:
      - Remove chunk.files from original_files

3. Return list of commit hashes

Error Handling:
- If chunk commit fails:
  - Log error with chunk details
  - Prompt user: [r]etry chunk, [s]kip chunk, [a]bort all
  - Restore staging state if abort selected
```

**Git State Management**:

| Step | Staged Files | Working Tree |
|------|--------------|--------------|
| Initial | A, B, C, D, E | Clean |
| Chunk 1 (A, B) | A, B (C, D, E unstaged) | Clean |
| After Commit 1 | C, D, E (A, B committed) | Clean |
| Chunk 2 (C, D) | C, D (E unstaged) | Clean |
| After Commit 2 | E (C, D committed) | Clean |
| Chunk 3 (E) | E | Clean |
| After Commit 3 | (all committed) | Clean |

**Safety Guarantees**:
- Working tree must be clean before starting (no unstaged changes)
- If error occurs, restore original staging state
- Never loses user's staged changes

**Example**:
```python
hashes = commit_chunks_sequentially(proposal, config, llm_client)
# Output: ["a1b2c3d", "e4f5g6h", "i7j8k9l"]
# 3 commits created successfully
```

---

## User Interaction Flow

### Proposal Display

When atomic commit is triggered, display:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Large changeset detected: 5 files, 723 lines
Threshold: 500 lines OR 3 files

Proposed atomic commits (3 chunks):

  [1/3] Authentication API (2 files, 230 lines)
    • src/api/auth.py
    • tests/test_auth.py

  [2/3] User management API (2 files, 320 lines)
    • src/api/users.py
    • tests/test_users.py

  [3/3] Configuration updates (1 file, 173 lines)
    • pyproject.toml

Actions:
  [a] Accept all - Commit chunks sequentially
  [r] Review - Review each chunk before committing
  [m] Merge - Commit everything as one (override split)
  [x] Cancel - Abort operation

Choice:
```

### Review Mode (if user selects 'r')

For each chunk, display:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Chunk 1 of 3: Authentication API (2 files, 230 lines)

Files:
  • src/api/auth.py
  • tests/test_auth.py

Generated message:
┌─────────────────────────────────────────────────────────┐
│ feat(api): add JWT authentication endpoint              │
│                                                          │
│ Implement /api/login and /api/refresh endpoints with    │
│ token validation middleware. Includes comprehensive     │
│ test coverage for authentication flows.                 │
└─────────────────────────────────────────────────────────┘

Actions:
  [c] Commit this chunk
  [e] Edit message
  [s] Skip this chunk
  [x] Cancel all remaining

Choice:
```

---

## Error Handling

### Errors During Chunking

| Error | Cause | Recovery |
|-------|-------|----------|
| `ATOMIC_SPLIT_FAILED` | Cannot parse diff or extract files | Fall back to single commit |
| `ATOMIC_SPLIT_FAILED` | All files ignored by heuristics | Fall back to single commit |

### Errors During Commit

| Error | Cause | Recovery |
|-------|-------|----------|
| `CHUNK_COMMIT_FAILED` | git commit failed (hook rejection) | Prompt user: retry, skip, abort |
| `LLM_TIMEOUT` | Message generation timed out | Use fallback message or retry |
| `LLM_CONNECTION` | Ollama unreachable | Prompt for manual message or abort |

**State Restoration**: If abort selected, restore original staging:
```python
# Restore original state
subprocess.run(["git", "reset", "HEAD"])  # Unstage all
for file in original_files:
    subprocess.run(["git", "add", file])  # Re-stage original files
```

---

## Performance Targets

| Operation | Target | Measurement |
|-----------|--------|-------------|
| `analyze_diff()` | <50ms | 50 files, 2000 lines |
| `split_diff_into_chunks()` | <100ms | 50 files, 2000 lines |
| `commit_chunks_sequentially()` | <2 min per chunk | Including LLM generation + user review |

---

## Testing Contract

### Unit Tests

1. **analyze_diff()**: Below threshold → `exceeds_threshold=False`
2. **analyze_diff()**: Above line threshold → `exceeds_threshold=True`, correct reason
3. **analyze_diff()**: Above file threshold → `exceeds_threshold=True`, correct reason
4. **split_diff_into_chunks()**: Test pairing heuristic groups correctly
5. **split_diff_into_chunks()**: Config files separated into own chunk
6. **split_diff_into_chunks()**: Chunk exceeding 400 lines splits further
7. **commit_chunks_sequentially()**: Mock git commands, verify staging/unstaging sequence
8. **commit_chunks_sequentially()**: Error on chunk 2, verify chunks 1 committed, 3 skipped

### Integration Tests

1. End-to-end: Stage 5 files (800 lines), accept all chunks, verify 3 commits created
2. Review mode: Stage 4 files, select review, edit message on chunk 2, verify customization
3. Merge override: Stage 6 files, select merge, verify single commit created
4. Error recovery: Mock commit failure on chunk 2, select retry, verify success

---

## Changelog

**Version 1.0** (2025-12-18):
- Initial contract definition
- Heuristic-based chunking algorithm specified
- Git staging state management defined
- User interaction flows documented
