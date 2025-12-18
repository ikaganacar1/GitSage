# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2025-12-18

### BREAKING CHANGES

#### Package and Command Rename
- **Package name changed**: `gitcommit` → `gitsage`
  - Uninstall old version: `pip uninstall gitcommit`
  - Install new version: `pip install gitsage`
- **Command name changed**: `gitcommit` → `gitsage`
  - Update any shell aliases or scripts using the old command
  - Example: `alias gc='gitsage'` (update from `gitcommit`)

#### Environment Variables
- **New preferred variables**: `GITSAGE_*` (replaces `GITCOMMIT_*`)
  - `GITSAGE_ENDPOINT` (replaces `GITCOMMIT_ENDPOINT`)
  - `GITSAGE_TIMEOUT` (replaces `GITCOMMIT_TIMEOUT`)
  - `GITSAGE_MODEL` (replaces `GITCOMMIT_MODEL`)
- **Backward compatibility**: Old `GITCOMMIT_*` variables still work
  - If both are set, `GITSAGE_*` takes precedence
  - No immediate action required, but migration recommended

### Added

#### Thinking Tag Removal (Bug Fix)
- **Automatic tag stripping**: LLM-generated `<think>...</think>` tags now automatically removed from commit messages
- Handles nested tags, multiple blocks, and case variations
- Prevents XML-like artifacts from polluting git history
- No configuration required - works transparently

#### Enhanced Conventional Commit Format (Quality Improvement)
- **Few-shot examples in system prompt**: 7 carefully crafted examples improve LLM format adherence
- Examples cover: feat, fix, docs, refactor, breaking changes, chore, perf
- Expected improvement: 95%+ type correctness (up from ~70%)
- Expected improvement: 90%+ format validation pass rate (up from ~50-60%)

#### Atomic Commits for Large Changesets (New Feature)
- **Intelligent diff splitting**: Automatically proposes multiple logical commits for large changes
- **Thresholds** (configurable):
  - Default: >500 lines OR >3 files triggers atomic commit mode
  - Set via `GITSAGE_ATOMIC_LINES` and `GITSAGE_ATOMIC_FILES`
- **Smart heuristics**:
  - Groups source files with their tests (e.g., `foo.py` + `test_foo.py`)
  - Separates configuration changes into dedicated commits
  - Keeps directory modules together (unless chunk too large)
- **User workflow**:
  - `[a]` Accept all - Commit chunks sequentially without review
  - `[r]` Review - Review and edit each chunk before committing
  - `[m]` Merge - Override split and commit everything as one
  - `[x]` Cancel - Abort atomic commit operation
- **Safety**:
  - Preserves staging state on errors
  - Each chunk generates tailored commit message
  - Sequential commit workflow (chunk 1, then 2, then 3, ...)

### Fixed
- **Thinking tags bug**: LLM reasoning tags no longer appear in commit messages
- **Format adherence**: Improved Conventional Commit prefix usage (feat:, fix:, etc.)

### Changed
- All Python module imports: `from gitcommit` → `from gitsage`
- Package entry point: `gitcommit.main:app` → `gitsage.main:app`
- CLI command: `gitcommit` → `gitsage`

### Deprecated
- `GITCOMMIT_*` environment variables (use `GITSAGE_*` instead, but backward compatibility maintained)

### Migration Guide

#### Step 1: Uninstall Old Package
```bash
pip uninstall gitcommit
```

#### Step 2: Install New Package
```bash
pip install gitsage
```

#### Step 3: Update Shell Aliases (if used)
```bash
# Old:
alias gc='gitcommit'

# New:
alias gc='gitsage'
```

#### Step 4: Update Environment Variables (optional, backward compatible)
```bash
# Preferred (new):
export GITSAGE_ENDPOINT="http://ollama.ikaganacar.com"
export GITSAGE_TIMEOUT="120"
export GITSAGE_MODEL="codellama:7b"
export GITSAGE_ATOMIC_LINES="500"
export GITSAGE_ATOMIC_FILES="3"

# Still works (old):
export GITCOMMIT_ENDPOINT="http://ollama.ikaganacar.com"
export GITCOMMIT_TIMEOUT="120"
export GITCOMMIT_MODEL="codellama:7b"
```

#### Step 5: Update CI/CD Scripts
- Search for `gitcommit` command in scripts and replace with `gitsage`
- Update any `pip install gitcommit` to `pip install gitsage`

#### Step 6: Test New Installation
```bash
# Verify command works
gitsage --help

# Test basic workflow
git add <file>
gitsage
```

### New Features Documentation

#### Atomic Commits Example

```bash
# Stage large changes (5 files, 800 lines)
git add src/api/*.py tests/test_*.py pyproject.toml

# Run gitsage
gitsage

# Output:
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Large changeset detected: 5 files, 800 lines
# Threshold: 500 lines OR 3 files
#
# Proposed atomic commits (3 chunks):
#
#   [1/3] Authentication API (2 files, 230 lines)
#     • src/api/auth.py
#     • tests/test_auth.py
#
#   [2/3] User management API (2 files, 320 lines)
#     • src/api/users.py
#     • tests/test_users.py
#
#   [3/3] Configuration updates (1 file, 250 lines)
#     • pyproject.toml
#
# Actions:
#   [a] Accept all - Commit chunks sequentially
#   [r] Review - Review each chunk before committing
#   [m] Merge - Commit everything as one (override split)
#   [x] Cancel - Abort operation
```

#### Thinking Tag Removal (Transparent)

This happens automatically - you won't see `<think>` tags in your commits anymore:

```
# Before (Feature 001):
<think>The user added authentication, so this is feat...</think>
feat(api): add user authentication

# After (Feature 002):
feat(api): add user authentication
```

---

## [1.0.0] - 2025-12-17 (Feature 001 - gitcommit)

### Added
- Initial release of automated git commit message generator
- Ollama LLM integration for message generation
- Conventional Commit format validation
- Interactive CLI with confirm/edit/cancel options
- Environment variable configuration
- Error handling for git operations and LLM timeouts

### Features
- Generate commit messages from staged git changes
- Edit messages before committing
- Validate against Conventional Commit specification
- Configurable LLM endpoint, timeout, and model
- Exit codes following POSIX conventions (0=success, 1=user error, 2=system error)

---

## Links
- [Migration Guide](specs/002-gitsage-refactor-atomics/MIGRATION.md)
- [Feature Specification](specs/002-gitsage-refactor-atomics/spec.md)
- [Implementation Plan](specs/002-gitsage-refactor-atomics/plan.md)
