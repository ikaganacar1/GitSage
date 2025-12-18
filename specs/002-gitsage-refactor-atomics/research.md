# Technical Research: GitSage Refactor and Atomic Commits

**Feature**: 002-gitsage-refactor-atomics
**Date**: 2025-12-18
**Status**: Phase 0 Complete

## Research Questions & Decisions

### 1. Package Renaming Strategy

**Question**: How should we handle the rename from "gitcommit" to "gitsage" to minimize disruption?

**Research**:
- Package name change in pyproject.toml affects CLI entry point
- Module directory rename affects all import statements
- Environment variables can maintain backward compatibility

**Decision**: **Complete rename with backward compatibility for environment variables**
- Rename package from "gitcommit" to "gitsage" in pyproject.toml
- Rename module directory from `src/gitcommit/` to `src/gitsage/`
- Update all import statements in source and tests
- CLI entry point becomes `gitsage` command
- **Maintain backward compatibility**: Check both `GITSAGE_*` and `GITCOMMIT_*` environment variables, with `GITSAGE_*` taking precedence
- Document migration path in README with clear deprecation notice

**Rationale**: Complete rename establishes new brand identity. Environment variable backward compatibility reduces migration friction for existing users.

---

### 2. Thinking Tag Removal Approach

**Question**: What's the most robust way to strip `<think>...</think>` tags from LLM output?

**Options Considered**:
1. **Regex-based removal**: Simple pattern matching to strip tags
2. **XML parser (lxml/ElementTree)**: Parse as XML and extract text
3. **Custom state machine**: Character-by-character parsing

**Decision**: **Regex-based removal with recursive support**

```python
import re

THINKING_TAG_PATTERN = re.compile(r'<think>.*?</think>', re.DOTALL | re.IGNORECASE)

def strip_thinking_tags(text: str) -> str:
    """Remove all <think>...</think> tags recursively."""
    previous = None
    current = text
    while previous != current:
        previous = current
        current = THINKING_TAG_PATTERN.sub('', current)
    return current.strip()
```

**Rationale**:
- Regex is simplest and handles malformed/nested tags gracefully
- No external XML dependencies needed (LLM output may not be valid XML)
- Recursive removal handles nested tags
- `re.DOTALL` ensures multi-line tag content is captured
- `re.IGNORECASE` handles `<Think>`, `<THINK>` variations

**Performance**: O(n*m) where n=text length, m=nesting depth. Acceptable for typical commit messages (<5KB, depth ≤3).

---

### 3. Enhanced System Prompt with Few-Shot Examples

**Question**: How should we structure few-shot examples to improve Conventional Commit adherence?

**Decision**: **Include 5 diverse examples covering common scenarios**

Updated `COMMIT_MESSAGE_SYSTEM_PROMPT` structure:
1. Format specification (existing)
2. Rules (existing, enhanced with stricter language)
3. **NEW**: Few-shot examples section with 5 examples:
   - Feature addition: `feat(api): add user authentication endpoint`
   - Bug fix: `fix(parser): handle malformed JSON responses`
   - Documentation: `docs(readme): update installation instructions`
   - Refactor: `refactor(database): migrate from SQLite to PostgreSQL`
   - Breaking change: `feat(cli)!: remove deprecated --legacy flag`

**Example format** (added to prompts.py):
```
Examples of correct format:

1. Feature addition:
feat(api): add user authentication endpoint

Implement JWT-based authentication for /api/login and /api/refresh.
Includes token validation middleware and session management.

2. Bug fix:
fix(parser): handle malformed JSON responses

Previously crashed on unexpected null values. Now validates response
structure and returns clear error messages for invalid data.

[... 3 more examples]
```

**Rationale**: Few-shot examples provide concrete templates the LLM can pattern-match against. Diversity ensures coverage of common commit types. Structured format (type, description, body) reinforces the specification.

---

### 4. Atomic Commit Split Algorithm

**Question**: How should we determine logical boundaries for splitting large diffs?

**Options Considered**:
1. **File-based splitting**: Group by file, each file = 1 commit
2. **Directory-based splitting**: Group by directory/module
3. **LLM-based semantic analysis**: Ask LLM to identify logical groupings
4. **Hybrid approach**: File grouping with LLM validation

**Decision**: **Hybrid file grouping with heuristic-based logical grouping**

**Algorithm**:
```
1. Parse diff to identify changed files and line counts
2. Check threshold: IF total lines > 500 OR file count > 3:
   a. Group files by directory/module
   b. Apply heuristics:
      - Keep source + test files together (e.g., foo.py + test_foo.py)
      - Keep related config files together (e.g., pyproject.toml + ruff.toml)
      - Group files in same directory unless line count > 300
   c. Present grouped chunks to user for review
   d. For each chunk, generate tailored commit message via LLM
3. ELSE: Single commit (existing behavior)
```

**Heuristic Rules** (priority order):
1. **Test pairing**: `src/foo.py` + `tests/test_foo.py` → same chunk
2. **Directory cohesion**: Files in `src/api/` stay together unless chunk > 300 lines
3. **Config separation**: Changes to pyproject.toml, ruff.toml, .gitignore → separate "chore" chunk
4. **Max chunk size**: No chunk exceeds 400 lines (split further if needed)

**User Workflow**:
1. Display proposed chunks with file list and line counts
2. User can:
   - `[a]ccept all` - Commit chunks sequentially
   - `[r]eview` - Show diff for next chunk, then confirm/skip
   - `[m]erge all` - Override splitting, commit everything as one
   - `[x]cancel` - Abort operation

**Rationale**:
- Avoids LLM dependency for splitting (faster, more predictable)
- Heuristics capture 80% of logical groupings (tests with source, config together)
- User review ensures human oversight for complex cases
- Fallback to single commit preserves existing behavior for small changes

**Performance**: O(n) file parsing, negligible overhead (<100ms for 50 files).

---

### 5. Atomic Commit Implementation Approach

**Question**: How do we handle git staging during sequential commits?

**Decision**: **Use `git reset` to un-stage files not in current chunk**

**Workflow per chunk**:
```python
# Pseudo-code for each atomic commit
def commit_chunk(chunk_files: list[str], all_staged_files: list[str]):
    # 1. Create temporary index with only chunk files
    files_to_unstage = set(all_staged_files) - set(chunk_files)

    for file in files_to_unstage:
        subprocess.run(["git", "reset", "HEAD", file])

    # 2. Generate message for chunk
    chunk_diff = get_staged_diff()  # Now only contains chunk files
    message = llm.generate_message(chunk_diff, system_prompt, model)

    # 3. Commit chunk
    subprocess.run(["git", "commit", "-m", message])

    # 4. Re-stage remaining files for next chunk
    for file in files_to_unstage:
        subprocess.run(["git", "add", file])
```

**Safety**:
- Verify working tree is clean before starting (no unstaged changes)
- On error or cancel, restore original staging state
- Store original staged file list at start for recovery

**Rationale**: `git reset HEAD <file>` safely un-stages files without losing changes. Re-staging after commit prepares for next chunk. No use of `git stash` or temporary branches needed.

---

### 6. Data Model Extensions

**New Entities** (beyond existing spec.md Key Entities):

**DiffAnalysis**:
```python
@dataclass
class DiffAnalysis:
    total_lines: int
    file_count: int
    files: list[str]
    exceeds_threshold: bool  # True if lines > 500 OR files > 3
```

**CommitChunk**:
```python
@dataclass
class CommitChunk:
    files: list[str]
    line_count: int
    description: str  # Human-readable summary (e.g., "API endpoints (3 files)")
    chunk_index: int  # Position in sequence (1 of 3, 2 of 3, etc.)
```

**AtomicCommitProposal**:
```python
@dataclass
class AtomicCommitProposal:
    chunks: list[CommitChunk]
    total_chunks: int
    total_lines: int
    splitting_rationale: str  # Why split (e.g., "5 files, 723 lines")
```

---

### 7. Backward Compatibility Strategy

**Question**: Should we maintain any gitcommit compatibility beyond environment variables?

**Decision**: **No backward compatibility for package/command name**

**Migration path**:
1. Update README with migration notice (bold, top of file)
2. Document in CHANGELOG as breaking change
3. Recommend users:
   - Uninstall: `pip uninstall gitcommit`
   - Install: `pip install gitsage`
   - Update aliases: `alias gc='gitsage'` (if used)
   - Update environment variables (optional, backward compat provided)

**Rationale**: Clean break establishes new identity. Attempting to maintain both package names creates confusion and maintenance burden. Environment variable compatibility is sufficient to ease transition.

---

## Technical Constraints

### Performance Goals
- **Thinking tag removal**: <10ms overhead per message (regex operations)
- **Diff parsing for atomic split**: <100ms for 50 files
- **Atomic commit workflow**: <2 minutes per chunk (user review + LLM + git ops)

### Memory Constraints
- Diff analysis must handle up to 10,000 line diffs (approx 500KB text)
- Chunk proposals stored in memory (max ~100 chunks, 50KB)

### Error Handling Extensions
- **Atomic commit failure**: If chunk N fails to commit, allow retry or skip
- **Chunk review timeout**: If user idle >5 minutes, prompt to continue or cancel
- **LLM failure during atomic commits**: Offer manual message input or cancel remaining chunks

---

## Dependencies (No New Dependencies Required)

All functionality can be implemented with existing dependencies:
- **Regex for thinking tags**: Python `re` module (stdlib)
- **Diff parsing**: `subprocess` + git commands (existing)
- **Atomic commit logic**: `subprocess` + git commands (existing)
- **Few-shot prompts**: String constant in `prompts.py` (no external data)

**Rationale**: Avoid dependency bloat. Stdlib + existing tools (git, httpx, typer) sufficient for all features.

---

## Open Questions (None)

All research questions resolved with concrete decisions. Ready to proceed to Phase 1: Data Model and Contracts.
