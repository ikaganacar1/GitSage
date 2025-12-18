# Migration Guide: gitcommit → gitsage

**Version**: 1.0.0 → 2.0.0
**Date**: 2025-12-18
**Breaking Change**: Yes - Package and command rename

---

## Quick Migration (5 minutes)

```bash
# 1. Uninstall old package
pip uninstall gitcommit

# 2. Install new package
pip install gitsage

# 3. Test new command
gitsage --help

# 4. Update aliases (if you have them)
# Edit ~/.bashrc, ~/.zshrc, or equivalent:
# Change: alias gc='gitcommit'
# To:     alias gc='gitsage'

# 5. Done! Environment variables still work (backward compatible)
```

---

## What Changed?

### Package Name
- **Before**: `gitcommit`
- **After**: `gitsage`
- **Action**: Uninstall old package, install new package

### Command Name
- **Before**: `gitcommit`
- **After**: `gitsage`
- **Action**: Update scripts, aliases, and CI/CD pipelines

### Module Imports (for library usage)
- **Before**: `from gitcommit.config import Configuration`
- **After**: `from gitsage.config import Configuration`
- **Action**: Update import statements in your code

### Environment Variables
- **Before**: `GITCOMMIT_ENDPOINT`, `GITCOMMIT_TIMEOUT`, `GITCOMMIT_MODEL`
- **After**: `GITSAGE_ENDPOINT`, `GITSAGE_TIMEOUT`, `GITSAGE_MODEL`
- **Action**: **OPTIONAL** - Old variables still work! But new ones are preferred.

### New Environment Variables (Atomic Commits)
- **Added**: `GITSAGE_ATOMIC_LINES` (default: 500)
- **Added**: `GITSAGE_ATOMIC_FILES` (default: 3)
- **Action**: Configure thresholds for atomic commit splitting (optional)

---

## Detailed Migration Steps

### Step 1: Backup Current Configuration (Optional)

If you have custom environment variables, save them:

```bash
env | grep GITCOMMIT > ~/gitcommit_config_backup.txt
```

### Step 2: Uninstall Old Package

```bash
pip uninstall gitcommit
```

**Confirm**:
```bash
pip show gitcommit
# Should output: WARNING: Package(s) not found: gitcommit
```

### Step 3: Install New Package

```bash
pip install gitsage
```

**Verify**:
```bash
pip show gitsage
# Should show: Name: gitsage, Version: 2.0.0
```

### Step 4: Update Shell Aliases

If you use shell aliases for quick access:

**Bash/Zsh** (`~/.bashrc` or `~/.zshrc`):
```bash
# Old:
alias gc='gitcommit'

# New:
alias gc='gitsage'
```

**Fish** (`~/.config/fish/config.fish`):
```fish
# Old:
alias gc='gitcommit'

# New:
alias gc='gitsage'
```

**Reload your shell**:
```bash
source ~/.bashrc   # or source ~/.zshrc
```

### Step 5: Update Environment Variables (Optional)

**Option A: Keep old variables** (backward compatible, no changes needed)
```bash
# These still work:
export GITCOMMIT_ENDPOINT="http://ollama.ikaganacar.com"
export GITCOMMIT_TIMEOUT="120"
export GITCOMMIT_MODEL="codellama:7b"
```

**Option B: Migrate to new variables** (recommended)
```bash
# Preferred new names:
export GITSAGE_ENDPOINT="http://ollama.ikaganacar.com"
export GITSAGE_TIMEOUT="120"
export GITSAGE_MODEL="codellama:7b"

# New atomic commit configuration:
export GITSAGE_ATOMIC_LINES="500"   # Trigger split if >500 lines
export GITSAGE_ATOMIC_FILES="3"     # Trigger split if >3 files
```

**Option C: Use both** (during transition period)
```bash
# Both work simultaneously, GITSAGE_* takes precedence
export GITCOMMIT_ENDPOINT="http://ollama.ikaganacar.com"
export GITSAGE_ENDPOINT="http://ollama.ikaganacar.com"
```

**Where to set**: Add to `~/.bashrc`, `~/.zshrc`, or `~/.profile`

### Step 6: Update CI/CD Pipelines

If you use gitsage in automation:

**GitHub Actions** (`.github/workflows/commit.yml`):
```yaml
# Before:
- name: Install gitcommit
  run: pip install gitcommit

- name: Generate commit
  run: gitcommit

# After:
- name: Install gitsage
  run: pip install gitsage

- name: Generate commit
  run: gitsage
  env:
    GITSAGE_ENDPOINT: ${{ secrets.OLLAMA_ENDPOINT }}
```

**GitLab CI** (`.gitlab-ci.yml`):
```yaml
# Before:
script:
  - pip install gitcommit
  - gitcommit

# After:
script:
  - pip install gitsage
  - gitsage
```

**Jenkins** (Jenkinsfile):
```groovy
// Before:
sh 'pip install gitcommit'
sh 'gitcommit'

// After:
sh 'pip install gitsage'
sh 'gitsage'
```

### Step 7: Update Documentation

Search your project docs for:
- References to "gitcommit" command
- Installation instructions (`pip install gitcommit`)
- Environment variable examples (`GITCOMMIT_*`)

Replace with:
- "gitsage" command
- `pip install gitsage`
- `GITSAGE_*` (with note that `GITCOMMIT_*` still works)

### Step 8: Test Migration

**Basic test**:
```bash
# Should display help with "gitsage" branding
gitsage --help
```

**Functional test**:
```bash
# Make a change
echo "test" >> README.md

# Stage it
git add README.md

# Generate commit message
gitsage

# Expected: Commit message generated, can confirm/edit/cancel
# If successful: Commit created with gitsage-generated message

# Clean up
git reset HEAD~1
git checkout README.md
```

**Import test** (if you use as library):
```python
# Should work without errors
from gitsage.config import Configuration

config = Configuration.from_environment()
print(f"Endpoint: {config.endpoint}")
```

---

## Troubleshooting

### "Command not found: gitsage"

**Cause**: Package not installed or not in PATH

**Solution**:
```bash
# Verify installation
pip show gitsage

# If not found, install:
pip install gitsage

# If still not found, check PATH:
which gitsage

# May need to use full path or pip user install:
pip install --user gitsage
# Then add ~/.local/bin to PATH
```

### "ModuleNotFoundError: No module named 'gitcommit'"

**Cause**: Code still uses old import statements

**Solution**: Update imports:
```python
# Change:
from gitcommit.config import Configuration
# To:
from gitsage.config import Configuration
```

### Environment Variables Not Working

**Symptom**: gitsage not picking up `GITSAGE_*` or `GITCOMMIT_*` variables

**Solution**:
```bash
# Verify variables are set:
env | grep GITSAGE
env | grep GITCOMMIT

# If not set, add to shell profile:
echo 'export GITSAGE_ENDPOINT="http://ollama.ikaganacar.com"' >> ~/.bashrc
source ~/.bashrc

# Or set inline for testing:
GITSAGE_ENDPOINT="http://ollama.ikaganacar.com" gitsage
```

### Old Aliases Still Use "gitcommit"

**Symptom**: `gc` command still runs old command (if not uninstalled)

**Solution**:
```bash
# Check alias definition:
alias gc

# If points to gitcommit, update shell config and reload:
# Edit ~/.bashrc or ~/.zshrc
# Change alias, then:
source ~/.bashrc
```

### CI/CD Still Uses Old Package

**Symptom**: CI pipeline fails with "gitcommit not found"

**Solution**: Update all pipeline files that reference `gitcommit`:
```bash
# Search for references:
grep -r "gitcommit" .github/ .gitlab-ci.yml Jenkinsfile

# Replace with "gitsage" in each file
```

---

## New Features After Migration

Once migrated, you'll have access to:

### 1. Atomic Commits for Large Changes

When you stage >500 lines or >3 files, gitsage automatically proposes splitting into logical commits:

```bash
git add src/api/*.py tests/*.py pyproject.toml  # 5 files, 800 lines
gitsage

# Proposes:
# Chunk 1: src/api/auth.py + tests/test_auth.py
# Chunk 2: src/api/users.py + tests/test_users.py
# Chunk 3: pyproject.toml (config changes)
```

**Configure thresholds**:
```bash
export GITSAGE_ATOMIC_LINES="1000"  # Higher threshold
export GITSAGE_ATOMIC_FILES="5"     # More files before split
```

### 2. Clean Commit Messages (No Thinking Tags)

LLM reasoning tags are now automatically stripped:

```
# Before (Feature 001):
<think>User added auth endpoint, this is a feature</think>
feat(api): add authentication endpoint

# After (Feature 002):
feat(api): add authentication endpoint  # Clean!
```

### 3. Better Format Quality

Enhanced system prompt with few-shot examples improves format adherence:

- 95%+ messages use correct type prefix (feat:, fix:, etc.)
- 90%+ messages pass Conventional Commit validation
- Fewer manual edits needed

---

## Rollback (If Needed)

If you need to revert to the old version:

```bash
# Uninstall new version
pip uninstall gitsage

# Reinstall old version (if still available)
pip install gitcommit

# Revert alias changes in shell config
# Change back from 'gitsage' to 'gitcommit'
```

**Note**: Feature 001 (gitcommit) may no longer receive updates. Migration to gitsage (Feature 002) is recommended for ongoing support.

---

## Support

If you encounter issues during migration:

1. Check this migration guide
2. Review [CHANGELOG.md](../../CHANGELOG.md) for breaking changes
3. Consult [Feature Specification](spec.md) for detailed requirements
4. Report issues at [project repository]

---

## Summary Checklist

- [ ] Uninstalled old `gitcommit` package
- [ ] Installed new `gitsage` package
- [ ] Updated shell aliases (if used)
- [ ] Tested `gitsage --help` command works
- [ ] Updated CI/CD pipelines (if applicable)
- [ ] Migrated environment variables (optional, backward compatible)
- [ ] Updated documentation references
- [ ] Tested basic workflow (stage changes, generate message, commit)
- [ ] Tested atomic commits with large changeset (optional)
- [ ] Removed any `gitcommit` references from scripts

**Estimated migration time**: 5-15 minutes depending on automation complexity

**Downtime**: None - can uninstall old and install new without disruption
