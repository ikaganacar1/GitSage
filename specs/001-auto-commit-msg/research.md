# Research: Automated Git Commit Message Generator

**Date**: 2025-12-17
**Purpose**: Resolve technical unknowns and establish best practices for implementation

## 1. Typer CLI Framework

### Decision
Use **Typer** as the CLI framework for the commit message generator.

### Rationale
- **Type-hint driven**: Typer automatically generates CLI interfaces from Python type hints, reducing boilerplate
- **Modern Python**: Built on top of Click but designed for Python 3.6+ with better type support
- **Automatic help**: Generates `--help` documentation from docstrings and type hints
- **Validation**: Built-in parameter validation via type annotations
- **Less code**: Compared to Click, Typer requires ~40% less code for equivalent functionality
- **Rich integration**: Works well with Rich library for colored terminal output

### Alternatives Considered
- **Click**: More established, larger community, but requires more boilerplate and manual type validation
  - Rejected because: Typer provides better developer experience with type hints and less code
- **argparse**: Standard library, no dependencies
  - Rejected because: Verbose API, poor type support, manual help text generation
- **Fire**: Minimal code, automatic CLI from any Python object
  - Rejected because: Less control over interface, harder to validate inputs, less predictable behavior

### Implementation Notes
```python
import typer
app = typer.Typer()

@app.command()
def commit(
    timeout: int = typer.Option(120, "--timeout", envvar="GITCOMMIT_TIMEOUT", help="LLM request timeout in seconds"),
    endpoint: str = typer.Option("http://ollama.ikaganacar.com", "--endpoint", envvar="GITCOMMIT_ENDPOINT", help="Ollama API endpoint"),
    model: str = typer.Option("codellama:7b", "--model", envvar="GITCOMMIT_MODEL", help="LLM model name"),
):
    """Generate and commit with AI-generated commit message."""
    pass
```

**Key features to use**:
- `typer.Option()` with `envvar` parameter for environment variable support (FR-016)
- Exit via `raise typer.Exit(code=1)` for non-zero exit codes (FR-014)
- `typer.echo()` for output to stdout
- `typer.secho()` for colored error messages to stderr

---

## 2. httpx for Ollama API Communication

### Decision
Use **httpx** with synchronous client for Ollama API communication.

### Rationale
- **Modern API**: More intuitive than requests, better async support if needed later
- **Timeout control**: First-class timeout support with granular configuration (connect, read, write, pool timeouts)
- **HTTP/2 support**: Future-proof if Ollama adopts HTTP/2
- **Type hints**: Better type annotation support than requests
- **Maintained**: Active development, modern codebase

### Alternatives Considered
- **requests**: Industry standard, widely used
  - Rejected because: httpx offers better timeout control and modern API while being equally stable
- **aiohttp**: Async-first HTTP client
  - Rejected because: Async not required for this use case (single sequential workflow), adds complexity
- **urllib**: Standard library
  - Rejected because: Low-level API, manual JSON handling, poor error messages

### Implementation Notes
```python
import httpx

def generate_commit_message(diff: str, timeout: int, endpoint: str, model: str) -> str:
    client = httpx.Client(timeout=httpx.Timeout(timeout))
    try:
        response = client.post(
            f"{endpoint}/api/generate",
            json={
                "model": model,
                "prompt": diff,
                "system": "Generate a Conventional Commit message...",
                "stream": False
            }
        )
        response.raise_for_status()
        return response.json()["response"]
    except httpx.TimeoutException:
        raise TimeoutError(f"LLM request timed out after {timeout}s")
    except httpx.ConnectError:
        raise ConnectionError(f"Failed to connect to {endpoint}")
    finally:
        client.close()
```

**Key configuration**:
- Use `httpx.Timeout(timeout)` to set global timeout (FR-010a)
- Handle `httpx.TimeoutException` and `httpx.ConnectError` separately (FR-010)
- Use context manager or explicit `client.close()` for cleanup
- `raise_for_status()` to convert HTTP errors to exceptions

---

## 3. Conventional Commit Format Validation

### Decision
Implement **regex-based validation** for Conventional Commit format with clear error messages.

### Rationale
- **Simplicity**: Regex is sufficient for validating the format structure
- **No dependencies**: Can use standard library `re` module
- **Fast**: Regex validation is O(n) and suitable for commit message sizes
- **Clear feedback**: Can extract matched groups to provide specific feedback on malformed messages

### Alternatives Considered
- **commitizen library**: Full-featured Conventional Commits toolkit
  - Rejected because: Overkill for validation-only use case, adds dependency
- **LLM-based validation**: Ask LLM to validate its own output
  - Rejected because: Adds latency, costs, unreliable (LLM might hallucinate validation)
- **Parse with formal grammar**: Use parsing library like pyparsing
  - Rejected because: Over-engineered for simple format validation

### Implementation Notes
```python
import re
from typing import Optional

CONVENTIONAL_COMMIT_PATTERN = re.compile(
    r"^(?P<type>feat|fix|docs|style|refactor|perf|test|chore|ci|build)"
    r"(?:\((?P<scope>[a-z0-9-]+)\))?"
    r"(?P<breaking>!)?"
    r": "
    r"(?P<description>.{1,100})"
    r"(?:\n\n(?P<body>.+))?"
    r"(?:\n\n(?P<footer>.+))?$",
    re.DOTALL | re.MULTILINE
)

def validate_conventional_commit(message: str) -> tuple[bool, Optional[str]]:
    """
    Validate Conventional Commit format.

    Returns:
        (is_valid, error_message)
    """
    match = CONVENTIONAL_COMMIT_PATTERN.match(message.strip())
    if not match:
        # Provide specific feedback
        if not message.strip():
            return False, "Message is empty"
        if not any(message.startswith(t) for t in ["feat", "fix", "docs", "style", "refactor", "perf", "test", "chore", "ci", "build"]):
            return False, "Message must start with a valid type (feat, fix, docs, etc.)"
        if ": " not in message.split("\n")[0]:
            return False, "Missing colon and space after type/scope"
        return False, "Message does not match Conventional Commit format"

    description = match.group("description")
    if len(description) > 100:
        return False, f"Description too long ({len(description)} chars, max 100)"

    return True, None
```

**Validation rules** (per Conventional Commits spec):
- Type must be one of: feat, fix, docs, style, refactor, perf, test, chore, ci, build
- Scope is optional, lowercase alphanumeric with hyphens
- Breaking change indicator `!` is optional
- Description is required, max 100 characters
- Body and footer are optional, separated by blank lines

**Handling invalid messages** (per clarification):
- Display message with warning (FR-012a)
- Allow user to edit or cancel (FR-12b)
- Do not auto-reject

---

## 4. Cross-Platform Editor Invocation

### Decision
Use **subprocess.run()** with EDITOR/VISUAL environment variable fallback chain.

### Rationale
- **Cross-platform**: Works on Linux, macOS, Windows
- **Standard behavior**: Follows Unix conventions (VISUAL > EDITOR > fallback)
- **Simple**: Standard library, no dependencies
- **Reliable**: subprocess is battle-tested

### Alternatives Considered
- **click.edit()**: Built-in editor function from Click library
  - Rejected because: We're using Typer, and subprocess is equally simple
- **python-editor library**: Dedicated editor invocation library
  - Rejected because: Adds dependency for minimal value over subprocess
- **tempfile + os.system()**: Legacy approach
  - Rejected because: subprocess is safer and more modern

### Implementation Notes
```python
import subprocess
import tempfile
import os
from pathlib import Path

def edit_message(initial_message: str) -> Optional[str]:
    """
    Open editor for user to edit commit message.

    Returns:
        Edited message, or None if user cancelled (empty file or no changes).
    """
    # Determine editor with fallback chain
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR")

    if not editor:
        # Platform-specific fallbacks
        if os.name == "nt":  # Windows
            editor = "notepad"
        else:  # Unix-like
            editor = "vi"

    # Create temp file with initial message
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as tf:
        tf.write(initial_message)
        temp_path = tf.name

    try:
        # Open editor
        result = subprocess.run([editor, temp_path], check=False)

        if result.returncode != 0:
            raise RuntimeError(f"Editor exited with code {result.returncode}")

        # Read edited message
        with open(temp_path, "r") as f:
            edited = f.read().strip()

        # Return None if empty or unchanged
        if not edited or edited == initial_message.strip():
            return None

        return edited
    finally:
        # Cleanup temp file
        Path(temp_path).unlink(missing_ok=True)
```

**Fallback chain**:
1. `$VISUAL` environment variable
2. `$EDITOR` environment variable
3. Platform default: `vi` (Unix) or `notepad` (Windows)

**Error handling**:
- Non-zero exit code from editor: Treat as cancellation (per spec user story 2, scenario 3)
- Empty file after editing: Treat as cancellation
- Editor not found: Display clear error and exit

---

## 5. Ollama API Request/Response Format

### Decision
Use **Ollama `/api/generate` endpoint** with streaming disabled for simplicity.

### Rationale
- **Official API**: Documented Ollama endpoint for text generation
- **Simple response**: Non-streaming mode returns complete response in single JSON object
- **Compatible**: Works with all Ollama models (llama3, codellama, mistral, etc.)
- **Sufficient**: Streaming not needed for commit message generation (responses are short)

### API Format
**Request** (POST to `/api/generate`):
```json
{
  "model": "codellama:7b",
  "prompt": "<git diff content>",
  "system": "You are a commit message generator. Generate a Conventional Commit format message...",
  "stream": false,
  "options": {
    "temperature": 0.7,
    "top_p": 0.9
  }
}
```

**Response** (200 OK):
```json
{
  "model": "codellama:7b",
  "created_at": "2025-12-17T10:30:00Z",
  "response": "feat(api): add user authentication endpoint\n\nImplement JWT-based authentication...",
  "done": true,
  "context": [...],
  "total_duration": 1234567890,
  "load_duration": 123456789,
  "prompt_eval_count": 100,
  "eval_count": 50
}
```

**Error Responses**:
- `404`: Model not found (invalid model name)
- `500`: Internal server error
- Timeout: No response within configured timeout
- Connection error: Cannot reach endpoint

### System Prompt Design
```text
You are an expert at writing git commit messages following the Conventional Commits specification.

Given a git diff, generate a commit message with this exact format:

<type>[optional scope]: <description>

[optional body]

[optional footer]

Rules:
- Type must be: feat, fix, docs, style, refactor, perf, test, chore, ci, or build
- Description must be concise (max 100 chars), imperative mood, no period
- Body should explain what and why (not how), wrapped at 72 chars
- Footer for breaking changes: "BREAKING CHANGE: <description>"

Respond with ONLY the commit message, no explanation or markdown formatting.
```

**Implementation approach**:
- Store system prompt in `prompts.py` module for easy editing
- Include git diff as the `prompt` field
- Set `stream: false` for simplicity
- Parse `response` field from JSON
- Handle 404 as "model not found" error with helpful message

---

## 6. Model Selection for Commit Message Generation

### Decision
Default to **codellama:7b** with configuration via GITCOMMIT_MODEL environment variable.

### Rationale
- **Code-specialized**: CodeLlama is fine-tuned for code understanding
- **Size balance**: 7B model provides good quality without excessive resource requirements
- **Fast inference**: Smaller model size means faster responses (important for <15s workflow goal)
- **Available**: Common model on Ollama deployments
- **Configurable**: Users can override for their specific Ollama setup

### Alternatives Considered
- **llama3:8b**: General-purpose model, good quality
  - Considered: Good alternative, slightly larger
- **mistral:7b**: Fast, efficient general-purpose model
  - Considered: Also good option, less code-specialized
- **codellama:13b**: Larger code model, better quality
  - Rejected: Slower inference, may exceed performance goals on some hardware
- **codellama:34b**: Highest quality code model
  - Rejected: Too slow for interactive use case

### Configuration Support
Allow model override via:
1. `--model` CLI flag (highest priority)
2. `GITCOMMIT_MODEL` environment variable
3. Default: `codellama:7b`

**Example**:
```bash
# Use default (codellama:7b)
gitcommit

# Override with flag
gitcommit --model llama3:8b

# Override with env var
export GITCOMMIT_MODEL=mistral:7b
gitcommit
```

### Prompt Optimization
- Keep diff context focused (first 500 lines if very large)
- Include file paths to give model context
- Request concise output (commit messages should be brief)
- Use low temperature (0.7) for more deterministic output

---

## Summary of Research Findings

All technical unknowns from the Technical Context have been resolved:

| Unknown | Decision | Key Rationale |
|---------|----------|---------------|
| CLI framework (Typer vs Click) | **Typer** | Type-hint driven, less boilerplate, modern Python support |
| HTTP client for Ollama | **httpx** (sync) | Better timeout control, modern API, sufficient for use case |
| Commit format validation | **Regex-based** | Simple, no dependencies, fast, sufficient for format validation |
| Editor invocation | **subprocess.run()** with VISUAL/EDITOR fallback | Cross-platform, standard library, follows Unix conventions |
| Ollama API format | **/api/generate endpoint, streaming disabled** | Official API, simple response handling, sufficient for use case |
| Default LLM model | **codellama:7b** (configurable) | Code-specialized, fast inference, good size/quality balance |

**No blockers identified.** All dependencies are stable, well-documented libraries with proven track records. Implementation can proceed to Phase 1 (Design & Contracts).
