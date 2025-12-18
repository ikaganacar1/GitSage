# gitcommit - AI-Powered Git Commit Message Generator

Automate your git commit messages with AI. `gitcommit` analyzes your staged changes and generates well-formatted Conventional Commit messages using Ollama.

## Features

- 🤖 **AI-Generated Messages**: Leverages Ollama LLM to analyze code changes
- 📝 **Conventional Commits**: Generates messages following the Conventional Commits specification
- ⚡ **Fast & Simple**: One command to generate and commit
- 🎨 **Editable**: Review and edit messages before committing
- ⚙️ **Configurable**: Customize endpoint, timeout, and model via environment variables

## Prerequisites

- Python 3.11 or later
- Git installed and in your PATH
- Ollama service accessible (default: `http://ollama.ikaganacar.com`)

## Installation

```bash
# Install from source
git clone https://github.com/yourusername/gitcommit.git
cd gitcommit
pip install -e .

# Or install from PyPI (when published)
pip install gitcommit
```

## Quick Start

1. Make changes to your code
2. Stage your changes:
   ```bash
   git add .
   ```

3. Generate and commit:
   ```bash
   gitcommit
   ```

4. Review the generated message and choose:
   - **[c]** Confirm and commit
   - **[e]** Edit message in your editor
   - **[x]** Cancel

## Configuration

Configure via environment variables:

```bash
# Custom Ollama endpoint
export GITCOMMIT_ENDPOINT=http://localhost:11434

# Increase timeout (default: 120 seconds)
export GITCOMMIT_TIMEOUT=180

# Use different model (default: codellama:7b)
export GITCOMMIT_MODEL=llama3:8b

# Set preferred editor
export EDITOR=nano
```

Or use command-line options:

```bash
gitcommit --endpoint http://localhost:11434 --timeout 180 --model llama3:8b
```

## Usage Examples

### Basic Usage

```bash
# Stage changes and generate commit message
git add src/api/users.py tests/test_users.py
gitcommit
```

### Edit Before Committing

```bash
gitcommit
# Press 'e' when prompted
# Edit message in your editor
# Save and close to commit
```

### Cancel

```bash
gitcommit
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

- Issues: https://github.com/yourusername/gitcommit/issues
- Documentation: See [quickstart.md](specs/001-auto-commit-msg/quickstart.md)
