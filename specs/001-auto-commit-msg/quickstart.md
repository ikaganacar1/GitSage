# Quickstart: Automated Git Commit Message Generator

**Last Updated**: 2025-12-17
**Estimated Reading Time**: 5 minutes

## What This Tool Does

The `gitcommit` tool automates git commit message generation by:
1. Detecting your staged changes
2. Analyzing them with an AI language model (Ollama)
3. Generating a commit message in Conventional Commit format
4. Letting you confirm, edit, or cancel before committing

**Result**: Consistent, well-formatted commit messages with minimal effort.

## Prerequisites

Before using `gitcommit`, ensure you have:

- **Python 3.11+** installed
- **Git** installed and in your PATH
- **Ollama service** accessible (default: `http://ollama.ikaganacar.com`)
- **Text editor** configured (`EDITOR` or `VISUAL` environment variable, or system default)

## Quick Installation

```bash
# Install via pip (when published)
pip install gitcommit

# OR install via pipx (recommended for CLI tools)
pipx install gitcommit

# OR development install from source
git clone https://github.com/yourusername/gitcommit.git
cd gitcommit
pip install -e .
```

## Your First Commit

### Step 1: Stage Your Changes

```bash
# Make some changes to your files
echo "# My Project" > README.md

# Stage the changes
git add README.md
```

### Step 2: Run gitcommit

```bash
gitcommit
```

### Step 3: Review the Generated Message

The tool will:
1. Check for staged changes ✓
2. Send the diff to Ollama 🤖
3. Display the generated message

```
Proposed commit message:
┌────────────────────────────────────────────────────────────┐
│ docs: add initial README                                   │
│                                                            │
│ Create project README with title.                         │
└────────────────────────────────────────────────────────────┘

What would you like to do?
  [c] Confirm and commit
  [e] Edit message
  [x] Cancel
Choice:
```

### Step 4: Choose Your Action

- **Press `c`** to confirm and commit immediately
- **Press `e`** to edit the message in your editor
- **Press `x`** to cancel (changes stay staged)

**Done!** Your commit is created with a well-formatted message.

## Configuration

### Environment Variables

Configure `gitcommit` behavior via environment variables:

```bash
# Custom Ollama endpoint (e.g., local instance)
export GITCOMMIT_ENDPOINT=http://localhost:11434

# Increase timeout for slow connections
export GITCOMMIT_TIMEOUT=180

# Use a different model
export GITCOMMIT_MODEL=llama3:8b

# Set your preferred editor
export EDITOR=nano
```

Add these to your `~/.bashrc` or `~/.zshrc` for permanent configuration.

### Command-Line Options

Override environment variables with CLI flags:

```bash
# Use custom endpoint for this commit only
gitcommit --endpoint http://10.0.1.100:11434

# Use faster model with shorter timeout
gitcommit --model codellama:7b --timeout 60

# Combine multiple options
gitcommit --model mistral:7b --timeout 90
```

## Common Workflows

### Workflow 1: Quick Commit (Default)

```bash
git add .
gitcommit
# Press 'c' to confirm
```

**Use when**: Generated message looks good as-is.

### Workflow 2: Edit Before Committing

```bash
git add .
gitcommit
# Press 'e' to edit
# Make changes in your editor
# Save and close
```

**Use when**: You want to add details or adjust wording.

### Workflow 3: Cancel and Rework

```bash
git add .
gitcommit
# Press 'x' to cancel
# Make more changes
git add .
gitcommit
```

**Use when**: You realize you need to change the code before committing.

## Understanding Conventional Commits

The tool generates messages in **Conventional Commit** format:

```
<type>[optional scope]: <description>

[optional body]

[optional footer]
```

### Common Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style/formatting (no logic change)
- `refactor`: Code restructuring (no behavior change)
- `test`: Adding or updating tests
- `chore`: Maintenance tasks (dependencies, config)

### Examples

**Simple feature**:
```
feat: add user login page
```

**Bug fix with scope**:
```
fix(auth): correct password validation logic
```

**Breaking change**:
```
feat(api)!: change user endpoint response format

BREAKING CHANGE: User endpoint now returns array instead of object
```

## Troubleshooting

### No Staged Changes Error

```
❌ Error: No staged changes found
```

**Solution**: Stage your changes first with `git add <files>`.

### Connection Timeout

```
❌ Error: LLM request timed out after 120 seconds
```

**Solutions**:
- Increase timeout: `export GITCOMMIT_TIMEOUT=180`
- Check Ollama service status
- Use a faster model: `gitcommit --model codellama:7b`

### Connection Refused

```
❌ Error: Failed to connect to http://ollama.ikaganacar.com
```

**Solutions**:
- Check network connectivity
- Verify Ollama service is running
- Use local endpoint: `export GITCOMMIT_ENDPOINT=http://localhost:11434`

### Model Not Found

```
❌ Error: Model 'my-model:7b' not found
```

**Solution**: Pull the model first:
```bash
ollama pull my-model:7b
gitcommit --model my-model:7b
```

### Editor Not Found

```
❌ Error: Editor 'vim' not found
```

**Solution**: Set a valid editor:
```bash
export EDITOR=nano  # or code, emacs, etc.
gitcommit
```

### Invalid Message Format Warning

```
⚠️  Warning: Message format validation failed
    Description exceeds 100 characters
```

**What it means**: The generated message doesn't perfectly match Conventional Commit format.

**What to do**: You can still use it (press `c`) or edit it (press `e`) to fix the issue.

## Advanced Usage

### Working with Large Diffs

For very large changesets (1000+ lines), consider:

1. **Break into smaller commits**:
   ```bash
   git add feature1/
   gitcommit
   git add feature2/
   gitcommit
   ```

2. **Increase timeout**:
   ```bash
   gitcommit --timeout 300
   ```

### Using Different Models

Try different models for different use cases:

```bash
# Fast, code-specialized (default)
gitcommit --model codellama:7b

# General-purpose, good quality
gitcommit --model llama3:8b

# Smaller, faster for simple changes
gitcommit --model mistral:7b

# Larger, higher quality for complex changes
gitcommit --model codellama:13b
```

### Integration with Git Aliases

Create a git alias for convenience:

```bash
git config --global alias.ai '!gitcommit'
```

Then use:
```bash
git ai
```

### Pre-commit Hook Integration (Future)

While `gitcommit` is meant to be run manually, you can integrate it into your workflow:

```bash
# In .git/hooks/prepare-commit-msg
#!/bin/bash
# Generate message suggestion in comment
gitcommit --dry-run >> $1  # (future feature)
```

## Best Practices

### DO

✅ **Review generated messages** - AI isn't perfect; always read before confirming
✅ **Edit when needed** - Add context the AI might miss
✅ **Stage related changes together** - Helps AI generate focused messages
✅ **Use for routine commits** - Great for straightforward changes
✅ **Configure your environment** - Set defaults that match your workflow

### DON'T

❌ **Commit unreviewed changes** - Always understand what you're committing
❌ **Stage unrelated changes** - One logical change per commit
❌ **Rely 100% on AI** - Use as a starting point, not a replacement for thought
❌ **Skip reading the message** - You're responsible for your commit history
❌ **Commit sensitive data** - Tool doesn't detect secrets; review diffs manually

## Performance Tips

**Target**: Complete workflow in < 15 seconds for typical changes

To stay within this target:

1. **Use recommended models**: `codellama:7b` or `mistral:7b`
2. **Keep diffs focused**: < 500 lines per commit
3. **Use local Ollama**: Reduces network latency
4. **Adjust timeout**: Don't wait too long for slow models

## Getting Help

### Built-in Help

```bash
gitcommit --help
```

### Check Configuration

```bash
# View current environment variables
env | grep GITCOMMIT

# Test connection to Ollama
curl http://ollama.ikaganacar.com/api/tags
```

### Debug Mode (Future Feature)

```bash
# Enable verbose logging
gitcommit --verbose  # (future feature)
```

## What's Next?

After mastering the basics:

1. **Customize your setup** - Configure models, timeouts, endpoints
2. **Create aliases** - Make `gitcommit` fit your workflow
3. **Share with your team** - Standardize commit messages across your project
4. **Explore advanced features** - Edit messages, handle edge cases

## Example Session

Here's a complete example session:

```bash
# Start a new feature
git checkout -b feature/user-profile

# Make changes
echo "def get_user_profile(user_id): ..." > api/profile.py
echo "def test_get_user_profile(): ..." > tests/test_profile.py

# Stage changes
git add api/profile.py tests/test_profile.py

# Generate and commit
gitcommit

# Output:
# 🔍 Checking for staged changes...
# ✓ Found staged changes in 2 files
#
# 🤖 Generating commit message...
# ✓ Message generated in 3.4s
#
# Proposed commit message:
# ┌────────────────────────────────────────────────────────────┐
# │ feat(api): add user profile endpoint                      │
# │                                                            │
# │ Implement get_user_profile function to retrieve user      │
# │ profile data by ID. Includes unit tests.                  │
# └────────────────────────────────────────────────────────────┘
#
# What would you like to do?
#   [c] Confirm and commit
#   [e] Edit message
#   [x] Cancel
# Choice: c
#
# 📝 Creating commit...
# ✓ Commit created successfully
#
# Commit hash: a1b2c3d

# Verify
git log -1 --oneline
# a1b2c3d feat(api): add user profile endpoint
```

## Summary

**Three steps to better commits**:

1. `git add <files>` - Stage your changes
2. `gitcommit` - Generate message with AI
3. Press `c`, `e`, or `x` - Confirm, edit, or cancel

That's it! You're now ready to use `gitcommit` to streamline your git workflow.

---

**Need more details?** See the full documentation:
- [contracts/cli-interface.md](./contracts/cli-interface.md) - Complete CLI reference
- [contracts/ollama-api.md](./contracts/ollama-api.md) - API integration details
- [data-model.md](./data-model.md) - Data structures and validation
- [research.md](./research.md) - Technology decisions and rationale
