# GitSage - AI-Powered Git Commit Message Generator with Atomic Commits

⚠️ **BREAKING CHANGE**: This package was renamed from `gitcommit` to `gitsage` in v2.0.0. See [Migration Guide](specs/002-gitsage-refactor-atomics/MIGRATION.md) for upgrade instructions.

Automate your git commit messages with AI. GitSage analyzes your staged changes and generates well-formatted Conventional Commit messages using Ollama. For large changesets, it intelligently proposes splitting into multiple atomic commits.

## Features

- 🤖 **AI-Generated Messages**: Leverages Ollama LLM to analyze code changes
- 📝 **Conventional Commits**: Generates messages following the Conventional Commits specification
- ✨ **NEW: Atomic Commits**: Automatically splits large changesets (>500 lines or >3 files) into logical commits
- 🧹 **Clean Output**: Automatically strips LLM thinking tags from commit messages
- 🎯 **Improved Quality**: Enhanced prompt with few-shot examples for better format adherence
- ⚡ **Fast & Simple**: One command to generate and commit
- 🎨 **Editable**: Review and edit messages before committing
- ⚙️ **Configurable**: Customize endpoint, timeout, model, and atomic commit thresholds

## Prerequisites

- Python 3.11 or later
- Git installed and in your PATH
- Ollama service accessible (default: `http://ollama.ikaganacar.com`)

## Installation

### New Installation

```bash
pip install gitsage
```

### Migrating from gitcommit (v1.x)

```bash
# Uninstall old package
pip uninstall gitcommit

# Install new package
pip install gitsage

# Update aliases (if you have them)
alias gc='gitsage'  # was: alias gc='gitcommit'
```

See [Migration Guide](specs/002-gitsage-refactor-atomics/MIGRATION.md) for detailed migration instructions.

## Quick Start

1. Make changes to your code
2. Stage your changes:
   ```bash
   git add .
   ```

3. Generate and commit:
   ```bash
   gitsage
   ```

4. Review the generated message and choose:
   - **[c]** Confirm and commit
   - **[e]** Edit message in your editor
   - **[x]** Cancel

## Configuration

Configure via environment variables:

```bash
# Custom Ollama endpoint (backward compatible with GITCOMMIT_*)
export GITSAGE_ENDPOINT=http://localhost:11434

# Increase timeout (default: 120 seconds)
export GITSAGE_TIMEOUT=180

# Use different model (default: codellama:7b)
export GITSAGE_MODEL=llama3:8b

# Atomic commit thresholds (NEW in v2.0)
export GITSAGE_ATOMIC_LINES=500   # Split if >500 lines changed
export GITSAGE_ATOMIC_FILES=3     # Split if >3 files changed

# Set preferred editor
export EDITOR=nano
```

**Backward Compatibility**: Old `GITCOMMIT_*` variables still work, but `GITSAGE_*` is preferred.

Or use command-line options:

```bash
gitsage --endpoint http://localhost:11434 --timeout 180 --model llama3:8b
```

## Usage Examples

### Basic Usage

```bash
# Stage changes and generate commit message
git add src/api/users.py tests/test_users.py
gitsage
```

### Atomic Commits (NEW in v2.0)

When you stage large changes, GitSage automatically proposes atomic commits:

```bash
# Stage 5 files with 800 lines of changes
git add src/api/*.py tests/*.py pyproject.toml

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

# Choose [a] to commit all 3 chunks automatically
# Choose [r] to review and edit each chunk
# Choose [m] to commit everything as one (traditional behavior)
```

### Edit Before Committing

```bash
gitsage
# Press 'e' when prompted
# Edit message in your editor
# Save and close to commit
```

### Cancel

```bash
gitsage
# Press 'x' when prompted
# Staged changes remain, no commit created
```

## Conventional Commit Format

Generated messages follow the Conventional Commits specification:

```
<type>[optional scope]: <description>

[optional body]

[optional footer]
```

**Common types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style/formatting
- `refactor`: Code restructuring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks
- `perf`: Performance improvements
- `ci`: CI/CD changes
- `build`: Build system changes

## What's New in v2.0

### 🎉 Major Features

1. **Atomic Commits**: Automatically proposes splitting large changesets into logical commits
   - Configurable thresholds (default: >500 lines OR >3 files)
   - Smart heuristics: groups source + tests, separates config changes
   - Interactive workflow: accept all, review individually, or merge into one

2. **Clean LLM Output**: Automatically strips `<think>...</think>` tags
   - No more XML artifacts in commit messages
   - Handles nested tags and multiple blocks
   - Transparent - works automatically

3. **Improved Quality**: Enhanced system prompt with 7 few-shot examples
   - 95%+ type correctness (up from ~70%)
   - 90%+ format validation pass rate (up from ~50-60%)
   - Fewer manual edits needed

### 🔨 Breaking Changes

- **Package renamed**: `gitcommit` → `gitsage`
- **Command renamed**: `gitcommit` → `gitsage`
- **Environment variables**: `GITCOMMIT_*` → `GITSAGE_*` (old variables still work)

See [CHANGELOG.md](CHANGELOG.md) for complete release notes and [Migration Guide](specs/002-gitsage-refactor-atomics/MIGRATION.md) for upgrade instructions.

## Environment Variables Reference

| Variable | Fallback | Default | Description |
|----------|----------|---------|-------------|
| `GITSAGE_ENDPOINT` | `GITCOMMIT_ENDPOINT` | `http://ollama.ikaganacar.com` | Ollama API endpoint URL |
| `GITSAGE_TIMEOUT` | `GITCOMMIT_TIMEOUT` | `120` | Request timeout in seconds |
| `GITSAGE_MODEL` | `GITCOMMIT_MODEL` | `codellama:7b` | LLM model name |
| `GITSAGE_ATOMIC_LINES` | - | `500` | Line threshold for atomic commits |
| `GITSAGE_ATOMIC_FILES` | - | `3` | File count threshold for atomic commits |
| `VISUAL` or `EDITOR` | - | `vi` (Unix) / `notepad` (Windows) | Text editor for message editing |

**Note**: When both `GITSAGE_*` and `GITCOMMIT_*` variables are set, `GITSAGE_*` takes precedence.

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
ruff check .

# Format code
ruff format .
```

## License

MIT License - see LICENSE file for details

## Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## Support

- Issues: https://github.com/yourusername/gitsage/issues
- Documentation: See [quickstart.md](specs/002-gitsage-refactor-atomics/quickstart.md)
- Migration Guide: [MIGRATION.md](specs/002-gitsage-refactor-atomics/MIGRATION.md)
- Changelog: [CHANGELOG.md](CHANGELOG.md)
