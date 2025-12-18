# Contract: Ollama API Integration

**Version**: 1.0.0
**Date**: 2025-12-17
**Purpose**: Define the interface contract between gitcommit tool and Ollama API

## Overview

This contract specifies the HTTP API interaction between the commit message generator CLI tool and the Ollama LLM service. The tool acts as an HTTP client making POST requests to Ollama's `/api/generate` endpoint.

## Endpoint

**Base URL**: Configurable via `GITCOMMIT_ENDPOINT` environment variable
**Default**: `http://ollama.ikaganacar.com`
**Path**: `/api/generate`
**Method**: `POST`
**Content-Type**: `application/json`

## Authentication

**None** - Ollama endpoint requires no authentication (per spec clarification).

## Request Contract

### Request Headers

```
Content-Type: application/json
Accept: application/json
```

### Request Body

**JSON Schema**:
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["model", "prompt", "system", "stream"],
  "properties": {
    "model": {
      "type": "string",
      "description": "Name of the LLM model to use for generation",
      "default": "codellama:7b",
      "examples": ["codellama:7b", "llama3:8b", "mistral:7b"]
    },
    "prompt": {
      "type": "string",
      "description": "Git diff content to analyze for commit message generation",
      "minLength": 1
    },
    "system": {
      "type": "string",
      "description": "System prompt instructing the LLM on output format (Conventional Commits)",
      "minLength": 1
    },
    "stream": {
      "type": "boolean",
      "description": "Whether to stream response (always false for this use case)",
      "const": false
    },
    "options": {
      "type": "object",
      "description": "LLM generation parameters",
      "properties": {
        "temperature": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 2.0,
          "default": 0.7,
          "description": "Controls randomness (lower = more deterministic)"
        },
        "top_p": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "default": 0.9,
          "description": "Nucleus sampling threshold"
        }
      }
    }
  }
}
```

### Example Request

```json
{
  "model": "codellama:7b",
  "prompt": "diff --git a/src/api/users.py b/src/api/users.py\nindex 1234567..abcdefg 100644\n--- a/src/api/users.py\n+++ b/src/api/users.py\n@@ -10,6 +10,12 @@ class UserAPI:\n     def get_user(self, user_id: int):\n         return self.db.query(User).filter(User.id == user_id).first()\n \n+    def authenticate_user(self, username: str, password: str):\n+        user = self.db.query(User).filter(User.username == username).first()\n+        if user and user.verify_password(password):\n+            return user\n+        return None\n+\n     def list_users(self):\n         return self.db.query(User).all()",
  "system": "You are an expert at writing git commit messages following the Conventional Commits specification.\n\nGiven a git diff, generate a commit message with this exact format:\n\n<type>[optional scope]: <description>\n\n[optional body]\n\n[optional footer]\n\nRules:\n- Type must be: feat, fix, docs, style, refactor, perf, test, chore, ci, or build\n- Description must be concise (max 100 chars), imperative mood, no period\n- Body should explain what and why (not how), wrapped at 72 chars\n- Footer for breaking changes: \"BREAKING CHANGE: <description>\"\n\nRespond with ONLY the commit message, no explanation or markdown formatting.",
  "stream": false,
  "options": {
    "temperature": 0.7,
    "top_p": 0.9
  }
}
```

## Response Contract

### Success Response (200 OK)

**JSON Schema**:
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["model", "created_at", "response", "done"],
  "properties": {
    "model": {
      "type": "string",
      "description": "Model name that generated the response"
    },
    "created_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp of response generation"
    },
    "response": {
      "type": "string",
      "description": "Generated commit message text (extract this field)",
      "minLength": 1
    },
    "done": {
      "type": "boolean",
      "description": "Whether generation completed (always true for non-streaming)",
      "const": true
    },
    "context": {
      "type": "array",
      "description": "Model context tokens (optional, not used by client)",
      "items": { "type": "integer" }
    },
    "total_duration": {
      "type": "integer",
      "description": "Total request duration in nanoseconds",
      "minimum": 0
    },
    "load_duration": {
      "type": "integer",
      "description": "Model load duration in nanoseconds",
      "minimum": 0
    },
    "prompt_eval_count": {
      "type": "integer",
      "description": "Number of tokens in prompt",
      "minimum": 0
    },
    "eval_count": {
      "type": "integer",
      "description": "Number of tokens in response",
      "minimum": 0
    }
  }
}
```

### Example Success Response

```json
{
  "model": "codellama:7b",
  "created_at": "2025-12-17T10:30:00.123456Z",
  "response": "feat(api): add user authentication method\n\nImplement authenticate_user method to verify username and password\ncombination against database records. Returns user object on success,\nNone on failure.",
  "done": true,
  "context": [1, 2, 3, 4, 5],
  "total_duration": 1234567890,
  "load_duration": 123456789,
  "prompt_eval_count": 250,
  "prompt_eval_duration": 500000000,
  "eval_count": 45,
  "eval_duration": 700000000
}
```

**Client Usage**:
```python
response_json = response.json()
commit_message = response_json["response"]  # Extract this field only
```

### Error Responses

#### 404 Not Found - Model Not Available

**Response**:
```json
{
  "error": "model 'invalid-model:7b' not found, try pulling it first"
}
```

**Client Handling**:
- Display error message to user
- Suggest checking available models with `ollama list`
- Exit with code 2 (system error)

#### 500 Internal Server Error

**Response**:
```json
{
  "error": "internal server error: [details]"
}
```

**Client Handling**:
- Display error message to user
- Suggest checking Ollama service status
- Exit with code 2 (system error)

#### Connection Timeout

**No Response** (httpx.TimeoutException raised)

**Client Handling**:
- Display message: "LLM request timed out after {timeout} seconds"
- Suggest increasing `GITCOMMIT_TIMEOUT` environment variable
- Exit with code 2 (system error)

#### Connection Refused / Network Error

**No Response** (httpx.ConnectError raised)

**Client Handling**:
- Display message: "Failed to connect to {endpoint}"
- Suggest checking network connectivity and Ollama service availability
- Exit with code 2 (system error)

## Timeout Configuration

**Request Timeout**: Configurable via `GITCOMMIT_TIMEOUT` environment variable
**Default**: 120 seconds (per spec FR-010a)
**Implementation**: `httpx.Timeout(timeout_seconds)`

**Timeout applies to**:
- Connection establishment
- Reading response
- Total request duration

**No retries**: On timeout or connection error, fail immediately (per spec clarification)

## Error Handling Contract

| Error Condition | HTTP Status / Exception | Client Action | Exit Code |
|-----------------|-------------------------|---------------|-----------|
| Model not found | 404 | Display error, suggest pulling model | 2 |
| Server error | 500 | Display error, suggest checking Ollama | 2 |
| Timeout | TimeoutException | Display timeout message, suggest increasing timeout | 2 |
| Connection refused | ConnectError | Display connection error, suggest network check | 2 |
| Invalid JSON response | JSONDecodeError | Display parse error, log response | 2 |
| Missing 'response' field | KeyError | Display malformed response error | 2 |

## Performance Expectations

**Target Latency** (per spec SC-006):
- Total workflow < 15 seconds for diffs up to 500 lines
- Typical LLM response time: 2-8 seconds (depends on model size and hardware)
- Network latency: < 1 second (local/LAN deployment)

**Request Size**:
- Typical git diff: 100-2000 lines, 5-100 KB
- Large diff (1000+ lines): May exceed performance target, consider truncating

**Response Size**:
- Typical commit message: 50-300 characters, < 1 KB
- Should always be < 10 KB

## Client Implementation Requirements

### Required Python Code

```python
import httpx
from typing import Dict, Any

class OllamaClient:
    def __init__(self, endpoint: str, timeout: int):
        self.endpoint = endpoint.rstrip('/')
        self.timeout = httpx.Timeout(timeout)

    def generate_commit_message(
        self,
        diff: str,
        system_prompt: str,
        model: str = "codellama:7b"
    ) -> str:
        """
        Generate commit message from git diff.

        Args:
            diff: Git diff content
            system_prompt: System prompt for message format
            model: LLM model name

        Returns:
            Generated commit message text

        Raises:
            httpx.TimeoutException: Request exceeded timeout
            httpx.ConnectError: Failed to connect to endpoint
            httpx.HTTPStatusError: Non-2xx HTTP response
            ValueError: Malformed response or missing 'response' field
        """
        url = f"{self.endpoint}/api/generate"
        payload = {
            "model": model,
            "prompt": diff,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9
            }
        }

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()  # Raises HTTPStatusError for 4xx/5xx

            data = response.json()
            if "response" not in data:
                raise ValueError("Missing 'response' field in Ollama API response")

            return data["response"]
```

### Error Handling Example

```python
try:
    message = ollama_client.generate_commit_message(diff, system_prompt, model)
except httpx.TimeoutException:
    typer.secho(
        f"LLM request timed out after {timeout} seconds. "
        f"Try increasing GITCOMMIT_TIMEOUT environment variable.",
        fg=typer.colors.RED,
        err=True
    )
    raise typer.Exit(code=2)
except httpx.ConnectError:
    typer.secho(
        f"Failed to connect to {endpoint}. "
        f"Check network connectivity and Ollama service status.",
        fg=typer.colors.RED,
        err=True
    )
    raise typer.Exit(code=2)
except httpx.HTTPStatusError as e:
    if e.response.status_code == 404:
        error_msg = e.response.json().get("error", "Model not found")
        typer.secho(
            f"Model '{model}' not found: {error_msg}\n"
            f"Try: ollama pull {model}",
            fg=typer.colors.RED,
            err=True
        )
    else:
        typer.secho(
            f"Ollama API error ({e.response.status_code}): {e.response.text}",
            fg=typer.colors.RED,
            err=True
        )
    raise typer.Exit(code=2)
except ValueError as e:
    typer.secho(f"Malformed API response: {e}", fg=typer.colors.RED, err=True)
    raise typer.Exit(code=2)
```

## Testing Contract

### Unit Tests

Mock `httpx.Client` to test:
- Successful response parsing
- 404 error handling
- 500 error handling
- Timeout exception
- Connection error
- Invalid JSON response
- Missing 'response' field

### Integration Tests

**Prerequisites**: Ollama service running with `codellama:7b` model available

Test scenarios:
1. Valid diff → Valid commit message
2. Empty diff → Error response (should be caught before API call)
3. Very large diff (10,000 lines) → Response within timeout or timeout error
4. Invalid model name → 404 error handling
5. Ollama service stopped → Connection error handling

### Contract Tests

Verify actual Ollama API conforms to contract:
1. POST `/api/generate` returns expected JSON structure
2. `response` field contains non-empty string
3. `done` field is boolean
4. Error responses include `error` field

## Changelog

**v1.0.0** (2025-12-17):
- Initial contract definition
- `/api/generate` endpoint specification
- Request/response schemas
- Error handling requirements
- Timeout configuration (120s default, configurable)
- No authentication required
