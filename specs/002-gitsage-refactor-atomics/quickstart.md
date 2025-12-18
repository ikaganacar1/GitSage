# Quickstart Guide: GitSage Refactor and Atomic Commits

**Feature**: 002-gitsage-refactor-atomics
**Date**: 2025-12-18

## Overview

This guide demonstrates the key features and workflows for the GitSage refactor:
1. Renamed application (gitcommit → gitsage)
2. Clean LLM output (thinking tag removal)
3. Improved commit message quality (few-shot examples)
4. Atomic commits for large changesets

---

## 1. Installation and Migration

### Uninstall Old Version

```bash
pip uninstall gitcommit
```

### Install GitSage

```bash
pip install gitsage
```

### Update Aliases (Optional)

```bash
# If you used shell aliases
# Old: alias gc='gitcommit'
# New:
alias gc='gitsage'
```

### Environment Variables

**NEW**: `GITSAGE_*` variables (preferred)
```bash
export GITSAGE_ENDPOINT="http://ollama.ikaganacar.com"
export GITSAGE_TIMEOUT="120"
export GITSAGE_MODEL="codellama:7b"
export GITSAGE_ATOMIC_LINES="500"  # Threshold for line count
export GITSAGE_ATOMIC_FILES="3"    # Threshold for file count
```

**OLD**: `GITCOMMIT_*` variables (backward compatible)
```bash
# These still work for easy migration
export GITCOMMIT_ENDPOINT="http://ollama.ikaganacar.com"
export GITCOMMIT_TIMEOUT="120"
export GITCOMMIT_MODEL="codellama:7b"
```

**Note**: If both are set, `GITSAGE_*` takes precedence.

---

## 2. Basic Workflow (No Changes)

For small changesets (<500 lines, ≤3 files), the workflow remains the same:

```bash
# Make changes
echo "new feature" >> src/feature.py

# Stage changes
git add src/feature.py

# Generate commit message
gitsage

# Output:
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Generated commit message:
# ┌────────────────────────────────────────────────────────┐
# │ feat(feature): add new functionality                   │
# │                                                         │
# │ Implement new feature for improved user experience.    │
# └────────────────────────────────────────────────────────┘
#
# ✅ Message is valid (Conventional Commit format)
#
# Actions:
#   [c] Confirm and commit
#   [e] Edit message
#   [x] Cancel
#
# Choice: c

# Commit created: a1b2c3d
```

---

## 3. Thinking Tag Removal (NEW)

The system now automatically removes `<think>...</think>` tags from LLM output.

### Before (Feature 001)

LLM might output:
```
<think>The user added authentication, so this is a new feature...</think>
feat(api): add user authentication
```

**Problem**: Commit message included `<think>` tags, polluting git history.

### After (Feature 002)

Same LLM output, but system strips tags automatically:
```
feat(api): add user authentication
```

**Result**: Clean commit message, no manual editing needed.

### Debugging

If you want to see whether tags were removed:
```bash
# Enable debug logging (future feature)
export GITSAGE_DEBUG="1"
gitsage

# Output includes:
# [DEBUG] Thinking tags removed: True
# [DEBUG] Original response length: 145 chars
# [DEBUG] Cleaned response length: 42 chars
```

---

## 4. Improved Commit Message Quality (NEW)

Enhanced system prompt with few-shot examples improves format adherence.

### Example: Feature Addition

**Your changes**:
```diff
+ def authenticate_user(username: str, password: str) -> Token:
+     """Authenticate user and return JWT token."""
+     ...
```

**Generated message** (old prompt might produce):
```
Added user authentication

- Implement JWT authentication
- Add login endpoint
```
❌ Missing "feat:" prefix, not Conventional Commit format

**Generated message** (new prompt):
```
feat(api): add user authentication endpoint

Implement JWT-based authentication for /api/login and /api/refresh
endpoints. Includes token validation middleware and session
management with configurable expiry times.
```
✅ Proper format with type, scope, description, and body

### Example: Bug Fix

**Your changes**:
```diff
- if response is None:
+ if response is None or response.get("data") is None:
      raise ValueError("Invalid response")
```

**Generated message** (new prompt):
```
fix(parser): handle null data field in responses

Previously crashed when response object was present but data field
was null. Now validates both response and data field existence.
```
✅ Clear "fix:" type, explains what and why

---

## 5. Atomic Commits for Large Changes (NEW FEATURE)

When staged changes exceed thresholds (500 lines OR 3 files), the system proposes splitting into atomic commits.

### Scenario: Large Refactor

**Your changes**:
```bash
git add src/api/auth.py          # 150 lines
git add tests/test_auth.py       # 80 lines
git add src/api/users.py         # 200 lines
git add tests/test_users.py      # 120 lines
git add pyproject.toml           # 173 lines (added httpx-auth)
```

**Total**: 5 files, 723 lines (exceeds both thresholds)

### Run GitSage

```bash
gitsage
```

### Atomic Commit Proposal

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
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

Splitting rationale: 5 files, 723 lines (threshold: 500 lines or 3 files)

Actions:
  [a] Accept all - Commit chunks sequentially
  [r] Review - Review each chunk before committing
  [m] Merge - Commit everything as one (override split)
  [x] Cancel - Abort operation

Choice:
```

### Option A: Accept All

```
Choice: a

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Committing chunk 1 of 3...

Generated message:
┌────────────────────────────────────────────────────────┐
│ feat(api): add JWT authentication endpoint             │
│                                                         │
│ Implement JWT-based authentication for /api/login and  │
│ /api/refresh endpoints. Includes token validation      │
│ middleware and session management.                     │
└────────────────────────────────────────────────────────┘

✅ Committed: a1b2c3d

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Committing chunk 2 of 3...

Generated message:
┌────────────────────────────────────────────────────────┐
│ feat(api): add user management endpoints               │
│                                                         │
│ Implement CRUD operations for user resources including │
│ create, read, update, and delete. Includes validation  │
│ and comprehensive test coverage.                       │
└────────────────────────────────────────────────────────┘

✅ Committed: e4f5g6h

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Committing chunk 3 of 3...

Generated message:
┌────────────────────────────────────────────────────────┐
│ chore(deps): add httpx-auth dependency                 │
│                                                         │
│ Add httpx-auth library for JWT token handling in API   │
│ authentication. Required for new authentication        │
│ endpoints.                                             │
└────────────────────────────────────────────────────────┘

✅ Committed: i7j8k9l

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ All 3 chunks committed successfully!

Git log:
  i7j8k9l - chore(deps): add httpx-auth dependency
  e4f5g6h - feat(api): add user management endpoints
  a1b2c3d - feat(api): add JWT authentication endpoint
```

### Option R: Review Each Chunk

```
Choice: r

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Chunk 1 of 3: Authentication API (2 files, 230 lines)

Files:
  • src/api/auth.py
  • tests/test_auth.py

Generated message:
┌────────────────────────────────────────────────────────┐
│ feat(api): add JWT authentication endpoint             │
│                                                         │
│ Implement JWT-based authentication for /api/login and  │
│ /api/refresh endpoints. Includes token validation      │
│ middleware and session management.                     │
└────────────────────────────────────────────────────────┘

Actions:
  [c] Commit this chunk
  [e] Edit message
  [s] Skip this chunk
  [x] Cancel all remaining

Choice: c

✅ Committed: a1b2c3d

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Chunk 2 of 3: User management API (2 files, 320 lines)
[...]
```

### Option M: Merge All (Override Split)

```
Choice: m

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Merging all changes into single commit...

Generated message:
┌────────────────────────────────────────────────────────┐
│ feat(api): add authentication and user management      │
│                                                         │
│ Implement JWT authentication endpoints (/api/login,    │
│ /api/refresh) and user CRUD operations. Add httpx-auth │
│ dependency for token handling. Includes comprehensive  │
│ test coverage for all endpoints.                       │
└────────────────────────────────────────────────────────┘

Actions:
  [c] Confirm and commit
  [e] Edit message
  [x] Cancel

Choice: c

✅ Committed: a1b2c3d
```

---

## 6. Configuration Options

### Adjust Atomic Commit Thresholds

**Default**: 500 lines OR 3 files

**Increase thresholds** (trigger less often):
```bash
export GITSAGE_ATOMIC_LINES="1000"  # Split only if >1000 lines
export GITSAGE_ATOMIC_FILES="5"     # Split only if >5 files
```

**Decrease thresholds** (trigger more often):
```bash
export GITSAGE_ATOMIC_LINES="200"   # Split if >200 lines
export GITSAGE_ATOMIC_FILES="2"     # Split if >2 files
```

**Disable atomic commits** (set very high thresholds):
```bash
export GITSAGE_ATOMIC_LINES="999999"
export GITSAGE_ATOMIC_FILES="999999"
```

---

## 7. Troubleshooting

### "Command not found: gitsage"

**Solution**: Ensure installed and in PATH
```bash
pip show gitsage  # Verify installation
which gitsage     # Verify PATH
```

### Thinking Tags Still Appearing

**Diagnosis**: Very unlikely with new parser, but if it happens:
```bash
# Check for malformed tags
cat commit_message.txt | grep -E "<think|</think"

# Report issue with LLM output sample
```

**Workaround**: Edit message manually with `[e]` option

### Atomic Split Not Triggered

**Check thresholds**:
```bash
# See current configuration
gitsage --show-config  # Future feature

# Manually check staged changes
git diff --staged --stat

# Output:
# src/api/auth.py       | 150 +++++++++++++
# tests/test_auth.py    |  80 +++++++
# 2 files changed, 230 insertions(+)
```

If below threshold (default: 500 lines OR 3 files), single commit mode used.

### Commit Failed During Atomic Sequence

**Scenario**: Chunk 2 of 3 fails to commit (e.g., pre-commit hook rejection)

**System Response**:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❌ Chunk 2 commit failed:
   Pre-commit hook rejected commit (ruff check failed)

Chunks committed so far: 1 of 3

Actions:
  [r] Retry this chunk
  [s] Skip this chunk, continue with chunk 3
  [a] Abort, restore staging state

Choice:
```

**Recovery**:
- `[r] Retry`: Fix issue (run `ruff check --fix`), then retry commit
- `[s] Skip`: Chunk 2 stays staged, commit chunk 3, then manually handle chunk 2
- `[a] Abort`: Restore original staging state (all 3 chunks staged again)

---

## 8. Migration Checklist

- [ ] Uninstall `gitcommit` package
- [ ] Install `gitsage` package
- [ ] Update shell aliases (optional)
- [ ] Update CI/CD scripts using `gitcommit` command
- [ ] Update documentation referencing `gitcommit`
- [ ] (Optional) Rename environment variables from `GITCOMMIT_*` to `GITSAGE_*`
- [ ] Test basic workflow: stage changes, run `gitsage`, commit
- [ ] Test atomic commit workflow: stage 5+ files, review proposal
- [ ] Verify LLM output is clean (no thinking tags)

---

## 9. Key Differences from Feature 001

| Aspect | Feature 001 (gitcommit) | Feature 002 (gitsage) |
|--------|-------------------------|------------------------|
| **Command** | `gitcommit` | `gitsage` |
| **Package** | `gitcommit` | `gitsage` |
| **Thinking Tags** | Not removed (polluted commits) | Automatically stripped |
| **Format Quality** | ~70% correct type prefix | 95%+ correct type prefix |
| **Large Changesets** | Single monolithic commit | Atomic commit proposals |
| **Few-Shot Examples** | None (basic rules only) | 7 examples in prompt |
| **Thresholds** | N/A | Configurable (500 lines, 3 files) |

---

## 10. Next Steps

After mastering GitSage:
1. **Customize thresholds**: Tune `GITSAGE_ATOMIC_LINES` and `GITSAGE_ATOMIC_FILES` for your workflow
2. **Integrate with pre-commit**: Add `gitsage` to pre-commit hooks for automated message generation
3. **Share with team**: Document GitSage usage in your team's CONTRIBUTING.md
4. **Provide feedback**: Report issues or suggest improvements at [project repository]

---

## Quick Reference Card

```bash
# Installation
pip install gitsage

# Basic usage
git add <files>
gitsage

# Configuration
export GITSAGE_ENDPOINT="http://ollama.ikaganacar.com"
export GITSAGE_TIMEOUT="120"
export GITSAGE_MODEL="codellama:7b"
export GITSAGE_ATOMIC_LINES="500"
export GITSAGE_ATOMIC_FILES="3"

# Actions in prompts
[c] Confirm/Commit
[e] Edit message
[x] Cancel
[a] Accept all (atomic commits)
[r] Review chunks (atomic commits)
[m] Merge all (override split)
[s] Skip chunk (atomic commits review)
```
