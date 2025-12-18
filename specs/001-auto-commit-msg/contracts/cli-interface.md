# Contract: CLI Interface

**Version**: 1.0.0
**Date**: 2025-12-17
**Purpose**: Define the command-line interface contract for the gitcommit tool

## Overview

This contract specifies the CLI interface, command syntax, arguments, options, exit codes, and output formats for the automated git commit message generator tool.

## Command Name

**Primary**: `gitcommit`
**Alternative**: Users may create git aliases (e.g., `git commit-ai`) but tool is standalone

## Installation

```bash
# Via pip (future)
pip install gitcommit

# Via pipx (recommended for CLI tools)
pipx install gitcommit

# Development install
pip install -e .
```

## Command Syntax

```bash
gitcommit [OPTIONS]
```

**No positional arguments** - Tool operates on current git repository's staged changes.

## Options

### --endpoint

**Type**: String (URL)
**Default**: `http://ollama.ikaganacar.com`
**Environment Variable**: `GITCOMMIT_ENDPOINT`
**Description**: Ollama API endpoint URL
**Validation**: Must be valid HTTP/HTTPS URL

**Examples**:
```bash
gitcommit --endpoint http://localhost:11434
gitcommit --endpoint https://ollama.example.com
export GITCOMMIT_ENDPOINT=http://10.0.1.100:11434
gitcommit
```

### --timeout

**Type**: Integer (seconds)
**Default**: `120`
**Environment Variable**: `GITCOMMIT_TIMEOUT`
**Description**: LLM request timeout in seconds
**Validation**: Must be positive integer, recommended range 10-300

**Examples**:
```bash
gitcommit --timeout 60
gitcommit --timeout 180
export GITCOMMIT_TIMEOUT=90
gitcommit
```

### --model

**Type**: String
**Default**: `codellama:7b`
**Environment Variable**: `GITCOMMIT_MODEL`
**Description**: Ollama model name for message generation
**Validation**: Non-empty string (model availability checked at runtime)

**Examples**:
```bash
gitcommit --model llama3:8b
gitcommit --model mistral:7b
export GITCOMMIT_MODEL=codellama:13b
gitcommit
```

### --help

**Type**: Flag
**Description**: Display help message and exit
**Exit Code**: 0

**Output**:
```
Usage: gitcommit [OPTIONS]

  Generate AI-powered commit messages for staged git changes.

  Analyzes staged changes using 'git diff --staged', sends to Ollama LLM
  for Conventional Commit message generation, and presents for user
  confirmation, editing, or cancellation.

Options:
  --endpoint TEXT   Ollama API endpoint URL
                    [env var: GITCOMMIT_ENDPOINT]
                    [default: http://ollama.ikaganacar.com]

  --timeout INTEGER LLM request timeout in seconds
                    [env var: GITCOMMIT_TIMEOUT]
                    [default: 120]

  --model TEXT      Ollama model name for message generation
                    [env var: GITCOMMIT_MODEL]
                    [default: codellama:7b]

  --help            Show this message and exit.

Examples:
  gitcommit
  gitcommit --model llama3:8b --timeout 60
  export GITCOMMIT_ENDPOINT=http://localhost:11434 && gitcommit

For more information: https://github.com/yourusername/gitcommit
```

### --version (future enhancement)

**Type**: Flag
**Description**: Display version and exit
**Exit Code**: 0

## Exit Codes

Following POSIX conventions (per Constitution III):

| Code | Meaning | Examples |
|------|---------|----------|
| 0 | Success | Commit created successfully |
| 1 | User error / cancellation | No staged changes, user cancelled, invalid usage |
| 2 | System error | Git not found, LLM connection failure, editor failure, commit hook rejection |

### Detailed Exit Code Scenarios

**Exit 0 - Success**:
- Commit created with generated message (user confirmed)
- Commit created with edited message (user edited and confirmed)

**Exit 1 - User Errors**:
- No staged changes detected
- User cancelled at message review prompt
- User cancelled in editor (exited without saving)
- Current directory not a git repository (user error)

**Exit 2 - System Errors**:
- Git executable not found in PATH
- LLM connection timeout
- LLM connection refused / network error
- LLM model not found (404)
- LLM server error (500)
- Editor command not found
- Editor exited with error code
- Git commit failed (pre-commit hook rejection, disk full, etc.)

## Output Formats

### Standard Output (stdout)

Used for:
- Progress messages during workflow
- Generated commit message display
- User prompts

**Format**: Human-readable text, color-coded when terminal supports it

**Example successful flow**:
```
🔍 Checking for staged changes...
✓ Found staged changes in 3 files

🤖 Generating commit message...
✓ Message generated in 3.2s

Proposed commit message:
┌────────────────────────────────────────────────────────────┐
│ feat(api): add user authentication endpoint                │
│                                                            │
│ Implement JWT-based authentication with password hashing  │
│ and token generation. Includes login and token validation │
│ endpoints for secure user access.                         │
└────────────────────────────────────────────────────────────┘

⚠️  Warning: Message format validation failed
    Description exceeds 100 characters (currently 52 chars)
    This is acceptable but not ideal.

What would you like to do?
  [c] Confirm and commit
  [e] Edit message
  [x] Cancel
Choice:
```

**Example cancellation**:
```
🔍 Checking for staged changes...
✓ Found staged changes in 2 files

🤖 Generating commit message...
✓ Message generated in 2.8s

Proposed commit message:
┌────────────────────────────────────────────────────────────┐
│ fix(auth): correct password hashing salt generation       │
└────────────────────────────────────────────────────────────┘

What would you like to do?
  [c] Confirm and commit
  [e] Edit message
  [x] Cancel
Choice: x

❌ Cancelled. Staged changes remain uncommitted.
```

### Standard Error (stderr)

Used for:
- Error messages
- Warnings
- Debug information (if verbose mode added later)

**Format**: Human-readable text, red color for errors

**Example error outputs**:

**No staged changes**:
```
❌ Error: No staged changes found

Use 'git add <files>' to stage changes before running gitcommit.

Example:
  git add .
  gitcommit
```

**LLM timeout**:
```
❌ Error: LLM request timed out after 120 seconds

The Ollama service did not respond within the configured timeout.

Suggestions:
  • Increase timeout: export GITCOMMIT_TIMEOUT=180
  • Check Ollama service status
  • Try a smaller/faster model: gitcommit --model codellama:7b
```

**Connection error**:
```
❌ Error: Failed to connect to http://ollama.ikaganacar.com

Cannot reach Ollama API endpoint.

Suggestions:
  • Check network connectivity
  • Verify Ollama service is running
  • Use custom endpoint: export GITCOMMIT_ENDPOINT=http://localhost:11434
```

**Git not found**:
```
❌ Error: Git executable not found in PATH

The 'git' command is required but not available.

Suggestions:
  • Install git: https://git-scm.com/downloads
  • Ensure git is in your PATH environment variable
```

**Not a git repository**:
```
❌ Error: Not a git repository

Current directory is not a git repository.

Run 'git init' to initialize a repository or navigate to an existing one.
```

## Interactive Workflow

### Step 1: Check Staged Changes

**Output**:
```
🔍 Checking for staged changes...
```

**Success**:
```
✓ Found staged changes in N files
```

**Failure** (exit 1):
```
❌ Error: No staged changes found
[help message]
```

### Step 2: Generate Message

**Output**:
```
🤖 Generating commit message...
```

**Success**:
```
✓ Message generated in X.Xs
```

**Timeout** (exit 2):
```
❌ Error: LLM request timed out after N seconds
[help message]
```

**Connection error** (exit 2):
```
❌ Error: Failed to connect to [endpoint]
[help message]
```

### Step 3: Display and Validate Message

**Valid message**:
```
Proposed commit message:
┌────────────────────────────────────────────────────────────┐
│ [commit message]                                           │
└────────────────────────────────────────────────────────────┘

What would you like to do?
  [c] Confirm and commit
  [e] Edit message
  [x] Cancel
Choice:
```

**Invalid message**:
```
Proposed commit message:
┌────────────────────────────────────────────────────────────┐
│ [commit message]                                           │
└────────────────────────────────────────────────────────────┘

⚠️  Warning: Message format validation failed
    [specific validation error]
    You can still edit or use this message.

What would you like to do?
  [c] Confirm and commit (use message as-is)
  [e] Edit message
  [x] Cancel
Choice:
```

### Step 4: User Action

**Option [c] - Confirm**:
```
Choice: c

📝 Creating commit...
✓ Commit created successfully

Commit hash: abc123def
```

**Option [e] - Edit**:
```
Choice: e

✏️  Opening editor...
[editor launches]

[after editor closes with changes]
📝 Creating commit with edited message...
✓ Commit created successfully

Commit hash: abc123def
```

**Option [e] - Edit (cancelled in editor)**:
```
Choice: e

✏️  Opening editor...
[editor launches]

[user exits without saving]
❌ Cancelled. No changes made to the message.
```

**Option [x] - Cancel**:
```
Choice: x

❌ Cancelled. Staged changes remain uncommitted.
```

## Environment Variables

All options can be configured via environment variables:

| Variable | Purpose | Default | Validation |
|----------|---------|---------|------------|
| `GITCOMMIT_ENDPOINT` | Ollama API URL | `http://ollama.ikaganacar.com` | Valid HTTP/HTTPS URL |
| `GITCOMMIT_TIMEOUT` | Request timeout (seconds) | `120` | Positive integer |
| `GITCOMMIT_MODEL` | LLM model name | `codellama:7b` | Non-empty string |
| `EDITOR` | Text editor for message editing | Platform default | Executable command |
| `VISUAL` | Text editor (higher priority than EDITOR) | Platform default | Executable command |

**Priority**: CLI flags > Environment variables > Defaults

**Example configuration**:
```bash
# In ~/.bashrc or ~/.zshrc
export GITCOMMIT_ENDPOINT=http://localhost:11434
export GITCOMMIT_TIMEOUT=90
export GITCOMMIT_MODEL=llama3:8b
export EDITOR=nano

# Then just run
gitcommit
```

## Input Constraints

### Git Diff Size

**Typical**: 100-2000 lines, 5-100 KB
**Maximum recommended**: 1000 lines (per spec assumption)
**Behavior for large diffs**: No automatic truncation, but may exceed performance goals or timeout

### Commit Message Size

**Generated**: Typically 50-300 characters for description, 100-500 total with body
**Maximum**: No hard limit enforced by tool (git has 72-char line width convention)
**Validation**: Description should be ≤100 chars (Conventional Commit recommendation)

## Non-Interactive Mode (Future Enhancement)

Not implemented in v1.0.0, but reserved for future:

```bash
# Auto-confirm generated message (no user prompt)
gitcommit --yes

# Output message to stdout without committing
gitcommit --dry-run

# Accept message from stdin
echo "feat: add feature" | gitcommit --message-stdin
```

## Testing Contract

### CLI Contract Tests

**Test scenarios**:
1. `gitcommit --help` → Exit 0, help text displayed
2. `gitcommit` with no staged changes → Exit 1, error message
3. `gitcommit` with staged changes → Interactive prompt appears
4. `gitcommit --timeout invalid` → Exit 2, validation error
5. `gitcommit --endpoint invalid-url` → Exit 2, validation error
6. User chooses [c] → Exit 0, commit created
7. User chooses [e] and saves → Exit 0, commit created
8. User chooses [e] and cancels → Exit 1
9. User chooses [x] → Exit 1

### Exit Code Verification

```bash
# Success case
gitcommit && echo "Success (exit 0)"

# User error case
gitcommit || [ $? -eq 1 ] && echo "User error (exit 1)"

# System error case (e.g., disconnect network)
gitcommit || [ $? -eq 2 ] && echo "System error (exit 2)"
```

### Output Format Tests

Verify:
- Progress messages appear on stdout
- Error messages appear on stderr
- Colors applied when terminal supports it
- Box drawing characters render correctly
- Prompt accepts single-character input

## Accessibility

- **Screen reader compatible**: All prompts use clear text
- **Keyboard only**: No mouse required
- **Color optional**: Information not conveyed by color alone (symbols used: ✓, ❌, ⚠️)
- **Clear language**: Error messages include actionable suggestions

## Changelog

**v1.0.0** (2025-12-17):
- Initial CLI contract definition
- Command syntax and options
- Exit code specification
- Interactive workflow
- Environment variable configuration
- Output format standards
