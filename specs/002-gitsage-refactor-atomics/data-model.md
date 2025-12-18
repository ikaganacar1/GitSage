# Data Model: GitSage Refactor and Atomic Commits

**Feature**: 002-gitsage-refactor-atomics
**Date**: 2025-12-18

## Overview

This document defines the data entities for the GitSage refactor, including new entities for thinking tag removal and atomic commit splitting. Existing entities from Feature 001 are included where relevant, with extensions noted.

---

## Core Entities

### 1. Configuration (Extended)

**Purpose**: System configuration from environment variables and defaults

**Attributes**:
```python
@dataclass
class Configuration:
    endpoint: str                    # Ollama API endpoint URL
    timeout: int                     # Request timeout in seconds
    model: str                       # LLM model name
    editor: str                      # Editor command for message editing
    atomic_threshold_lines: int = 500    # NEW: Line count threshold for atomic split
    atomic_threshold_files: int = 3      # NEW: File count threshold for atomic split
```

**Environment Variables** (backward compatible):
- `GITSAGE_ENDPOINT` or `GITCOMMIT_ENDPOINT` (default: `http://ollama.ikaganacar.com`)
- `GITSAGE_TIMEOUT` or `GITCOMMIT_TIMEOUT` (default: `120`)
- `GITSAGE_MODEL` or `GITCOMMIT_MODEL` (default: `codellama:7b`)
- `EDITOR` or `VISUAL` (default: platform-specific)
- `GITSAGE_ATOMIC_LINES` (default: `500`)
- `GITSAGE_ATOMIC_FILES` (default: `3`)

**Validation**:
- `endpoint` must be valid HTTP/HTTPS URL
- `timeout` must be positive integer
- `atomic_threshold_lines` must be ≥ 100
- `atomic_threshold_files` must be ≥ 2

**Notes**: Backward compatibility for `GITCOMMIT_*` variables eases migration. `GITSAGE_*` takes precedence if both are set.

---

### 2. StagedChanges (Existing, No Changes)

**Purpose**: Represents staged git changes state

**Attributes**:
```python
@dataclass
class StagedChanges:
    has_changes: bool               # Whether any changes are staged
    diff: Optional[str] = None      # Full diff text
    file_count: int = 0             # Number of files with changes
```

**Usage**: Returned by `check_staged_changes()` in git_ops.py

---

### 3. CommitMessage (Extended)

**Purpose**: Generated or edited commit message with validation status

**Attributes**:
```python
@dataclass
class CommitMessage:
    text: str                           # Raw message text
    is_valid: bool                      # Passes Conventional Commit validation
    validation_errors: list[str]        # Specific validation failures
    has_thinking_tags: bool = False     # NEW: Whether <think> tags were present
    original_text: Optional[str] = None # NEW: Text before tag removal
```

**Validation Rules** (from message_validator.py):
- Type must be one of: feat, fix, docs, style, refactor, perf, test, chore, ci, build
- Description required, max 100 characters
- Optional scope in parentheses after type
- Optional breaking change indicator (`!`)
- Optional body and footer sections

**Notes**: `has_thinking_tags` flag allows logging/debugging to track tag removal frequency. `original_text` preserved for debugging.

---

### 4. DiffAnalysis (NEW)

**Purpose**: Analysis of staged diff to determine atomic commit eligibility

**Attributes**:
```python
@dataclass
class DiffAnalysis:
    total_lines: int                    # Total added + removed lines
    file_count: int                     # Number of changed files
    files: list[str]                    # List of file paths
    exceeds_threshold: bool             # True if atomic split recommended
    threshold_reason: str               # Why threshold exceeded (e.g., "723 lines (threshold: 500)")
```

**Thresholds**:
- `exceeds_threshold = True` if:
  - `total_lines > atomic_threshold_lines` (default 500), OR
  - `file_count > atomic_threshold_files` (default 3)

**Example**:
```python
DiffAnalysis(
    total_lines=723,
    file_count=5,
    files=["src/api/auth.py", "src/api/users.py", "tests/test_auth.py", ...],
    exceeds_threshold=True,
    threshold_reason="723 lines (threshold: 500)"
)
```

---

### 5. CommitChunk (NEW)

**Purpose**: A logical subset of staged changes for one atomic commit

**Attributes**:
```python
@dataclass
class CommitChunk:
    chunk_id: int                       # Sequential ID (0-indexed)
    files: list[str]                    # Files included in this chunk
    line_count: int                     # Estimated lines in chunk
    description: str                    # Human-readable summary
    diff: str                           # Diff text for this chunk only
```

**Generation**:
- Created by `split_diff_into_chunks()` in new `atomic_commit.py` module
- Heuristic grouping based on directory, test pairing, config separation

**Example**:
```python
CommitChunk(
    chunk_id=0,
    files=["src/api/auth.py", "tests/test_auth.py"],
    line_count=234,
    description="Authentication API (2 files)",
    diff="diff --git a/src/api/auth.py ..."
)
```

---

### 6. AtomicCommitProposal (NEW)

**Purpose**: Collection of commit chunks proposed to user for approval

**Attributes**:
```python
@dataclass
class AtomicCommitProposal:
    chunks: list[CommitChunk]           # Ordered list of chunks
    total_chunks: int                   # Number of chunks
    total_lines: int                    # Total lines across all chunks
    total_files: int                    # Total files across all chunks
    splitting_rationale: str            # Why split was triggered
    original_files: list[str]           # All files in original diff
```

**Workflow**:
1. User stages large changeset
2. System generates `AtomicCommitProposal`
3. User reviews proposal and chooses action
4. System commits chunks sequentially

**Example**:
```python
AtomicCommitProposal(
    chunks=[chunk1, chunk2, chunk3],
    total_chunks=3,
    total_lines=723,
    total_files=5,
    splitting_rationale="5 files, 723 lines (threshold: 500 lines or 3 files)",
    original_files=["src/api/auth.py", "src/api/users.py", ...]
)
```

---

### 7. UserAction (Extended)

**Purpose**: User's choice in interactive prompts

**Values**:
```python
class UserAction(Enum):
    CONFIRM = "c"           # Confirm and commit
    EDIT = "e"              # Edit message
    CANCEL = "x"            # Cancel operation
    ACCEPT_ALL = "a"        # NEW: Accept all atomic chunks
    REVIEW_CHUNKS = "r"     # NEW: Review chunks one by one
    MERGE_ALL = "m"         # NEW: Merge all chunks into one commit
```

**Usage**:
- Single commit workflow: CONFIRM, EDIT, CANCEL
- Atomic commit workflow: ACCEPT_ALL, REVIEW_CHUNKS, MERGE_ALL, CANCEL

---

### 8. LLMRequest (Existing, Extended)

**Purpose**: Request payload for Ollama API

**Attributes**:
```python
@dataclass
class LLMRequest:
    model: str                      # Model name (e.g., "codellama:7b")
    prompt: str                     # Git diff or user input
    system: str                     # System prompt with rules + few-shot examples
    stream: bool = False            # Always False for commit messages
    options: dict = field(default_factory=lambda: {"temperature": 0.7, "top_p": 0.9})
```

**Changes**:
- `system` now includes few-shot examples (enhanced prompt from research.md)
- No structural changes to dataclass

---

### 9. LLMResponse (Extended)

**Purpose**: Response from Ollama API

**Attributes**:
```python
@dataclass
class LLMResponse:
    response: str                       # Raw LLM output
    cleaned_response: str               # NEW: After thinking tag removal
    had_thinking_tags: bool = False     # NEW: Whether tags were removed
    model: str = ""                     # Model that generated response
    total_duration: int = 0             # Generation time in nanoseconds
```

**Processing Pipeline**:
1. Receive raw `response` from Ollama API
2. Apply `strip_thinking_tags()` to get `cleaned_response`
3. Set `had_thinking_tags = True` if tags were found
4. Use `cleaned_response` for validation and commit

---

### 10. Error (Extended)

**Purpose**: Structured error information with context

**Attributes**:
```python
@dataclass
class Error:
    type: ErrorType                     # Category of error
    message: str                        # User-facing error message
    details: Optional[str] = None       # Technical details for debugging
    exit_code: int = 1                  # POSIX exit code
    recovery_hint: Optional[str] = None # Suggested action for user
```

**ErrorType Enum** (extended):
```python
class ErrorType(Enum):
    NO_STAGED_CHANGES = "no_staged_changes"
    GIT_NOT_FOUND = "git_not_found"
    NOT_A_REPOSITORY = "not_a_repository"
    LLM_TIMEOUT = "llm_timeout"
    LLM_CONNECTION = "llm_connection"
    LLM_HTTP_ERROR = "llm_http_error"
    VALIDATION_FAILED = "validation_failed"
    EDITOR_FAILED = "editor_failed"
    COMMIT_FAILED = "commit_failed"
    ATOMIC_SPLIT_FAILED = "atomic_split_failed"  # NEW
    CHUNK_COMMIT_FAILED = "chunk_commit_failed"  # NEW
```

---

## Entity Relationships

```
Configuration
    ↓ (used by)
OllamaClient → LLMRequest → LLMResponse → CommitMessage
    ↓ (generates)
CommitMessage
    ↓ (validated via)
message_validator.py

StagedChanges → DiffAnalysis → AtomicCommitProposal
    ↓ (contains)
CommitChunk[] → LLMRequest (per chunk) → CommitMessage (per chunk)
    ↓ (commits)
git_ops.create_commit()

UserAction
    ↓ (controls)
Workflow (single commit OR atomic commits)
```

---

## Data Validation Rules

### Configuration
- All thresholds must be positive integers
- Endpoint must be parseable URL
- Editor must be non-empty string

### CommitMessage
- Text must be non-empty
- If `is_valid = False`, `validation_errors` must be non-empty

### CommitChunk
- `chunk_id` must be unique within proposal
- `files` must be non-empty
- `line_count` must be ≥ 0
- `diff` must be valid git diff format

### AtomicCommitProposal
- `total_chunks` must equal `len(chunks)`
- Sum of chunk line counts should approximate `total_lines`
- All chunk files must be in `original_files`

---

## Storage and Persistence

**No persistent storage required**. All entities are runtime data structures:
- Configuration loaded at startup from environment
- Diff analysis performed on-demand from git staging area
- Atomic commit state discarded after workflow completes
- Commit messages stored in git history (not application data)

---

## Migration from Feature 001

**Renamed entities**: None (all entities keep same names)

**Extended entities**:
- `Configuration`: +2 attributes (atomic thresholds)
- `CommitMessage`: +2 attributes (thinking tag tracking)
- `LLMResponse`: +2 attributes (cleaned response, tag flag)
- `UserAction`: +3 enum values (atomic commit actions)
- `Error` / `ErrorType`: +2 error types (atomic split, chunk commit)

**New entities**:
- `DiffAnalysis`
- `CommitChunk`
- `AtomicCommitProposal`

**Backward compatibility**: All existing code continues to work. New attributes have defaults. Atomic commit features are opt-in (triggered only when thresholds exceeded).
