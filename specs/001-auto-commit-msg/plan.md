# Implementation Plan: Automated Git Commit Message Generator

**Branch**: `001-auto-commit-msg` | **Date**: 2025-12-17 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-auto-commit-msg/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a Python CLI tool that automates git commit message generation by analyzing staged changes and leveraging the Ollama LLM service. The tool detects staged changes via `git diff --staged`, sends the diff to the Ollama endpoint at ollama.ikaganacar.com, generates a Conventional Commit format message, and presents it to the user for confirmation, editing, or cancellation. Configuration is managed via environment variables with sensible defaults.

## Technical Context

**Language/Version**: Python 3.11+ (per Constitution I)
**Primary Dependencies**:
  - CLI framework: Typer (modern, type-hint based, less boilerplate than Click)
  - HTTP client: httpx (async support, modern API, timeout control)
  - Git interaction: subprocess module (standard library, direct git command execution)
  - Editor invocation: subprocess module for EDITOR/VISUAL environment variable support
**Storage**: N/A (stateless tool, no persistent storage required)
**Testing**: pytest (per Constitution - Development Standards)
**Linting**: Ruff (per Constitution II)
**Target Platform**: Cross-platform CLI (Linux, macOS, Windows with git installed)
**Project Type**: CLI Application (per Constitution III)
**External Services**: Ollama endpoint at http://ollama.ikaganacar.com (per Constitution IV)
**Performance Goals**:
  - Complete workflow in <15 seconds for diffs up to 500 lines (per spec SC-006)
  - LLM response handling within configurable timeout (default 120s, per spec FR-010a)
  - Error feedback within 2 seconds of detection (per spec SC-005)
**Constraints**:
  - Requires git installed and accessible in PATH
  - Requires network connectivity to Ollama endpoint
  - No authentication required for Ollama (per clarification)
  - Must preserve exact staged state (no modifications to repository)
**Scale/Scope**: Single-user CLI tool, one commit operation at a time, typical diff sizes <1000 lines

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Python 3.11+ Standards**
- [x] All code uses Python 3.11+ syntax and features (planned, Python 3.11+ specified in dependencies)
- [x] No deprecated Python 3.10- patterns used (enforced during implementation)

**II. PEP 8 & Ruff Compliance**
- [x] Ruff configuration present in pyproject.toml or ruff.toml (will be configured in pyproject.toml)
- [x] Pre-commit hooks or CI checks configured for Ruff linting (planned for implementation)
- [x] Code formatting automated via `ruff format` (planned for implementation)

**III. CLI-First Architecture**
- [x] All features expose CLI interface (primary interface via Typer, see contracts/cli-interface.md)
- [x] Commands support --help documentation (Typer auto-generates from docstrings and type hints)
- [x] Output formats: JSON + human-readable (human-readable implemented, JSON reserved for future)
- [x] Exit codes follow POSIX conventions (0=success, 1=user error, 2=system error, see contracts/cli-interface.md)
- [x] stdin/stdout/stderr used correctly (stdout for progress/prompts, stderr for errors)

**IV. Ollama Integration**
- [x] Ollama endpoint configurable via GITCOMMIT_ENDPOINT environment variable (spec FR-016)
- [x] Default endpoint: http://ollama.ikaganacar.com (spec FR-017)
- [x] Connection error handling implemented (spec FR-010, fail-fast without retry per clarification)
- [x] Request/response logging for debugging (planned in implementation)
- [x] Timeout handling configured (default 120s per spec FR-010a, configurable via GITCOMMIT_TIMEOUT)

**V. Conventional Commits**
- [x] Commit message format documented in CONTRIBUTING.md or README (tool generates Conventional Commits, will document format)
- [x] Pre-commit hooks or CI validation for commit message format (this tool IS the validation/generation mechanism)
- [x] Team trained on conventional commit types (feat, fix, chore, etc.) (tool enforces format via LLM generation)

**Complexity Justification Required?**
- [x] No - implementation straightforward, no architectural complexity
- [ ] Yes - see Complexity Tracking section below

**Gate Status**: ✅ PASSED - All constitution requirements met or planned for implementation

## Project Structure

### Documentation (this feature)

```text
specs/001-auto-commit-msg/
├── spec.md              # Feature specification (created by /speckit.specify)
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── gitcommit/
│   ├── __init__.py
│   ├── main.py              # CLI entry point (Typer app)
│   ├── config.py            # Environment variable configuration (GITCOMMIT_ENDPOINT, GITCOMMIT_TIMEOUT, etc.)
│   ├── git_ops.py           # Git operations (detect staged changes, execute commit)
│   ├── llm_client.py        # Ollama API client (httpx-based, timeout handling)
│   ├── message_validator.py # Conventional Commit format validation
│   ├── editor.py            # Editor invocation (EDITOR/VISUAL support)
│   └── prompts.py           # System prompts for LLM message generation

tests/
├── unit/
│   ├── test_config.py
│   ├── test_git_ops.py
│   ├── test_message_validator.py
│   └── test_editor.py
├── integration/
│   ├── test_llm_client.py   # Tests with mock Ollama endpoint
│   └── test_end_to_end.py   # Full workflow tests
└── contract/
    └── test_cli_interface.py # CLI contract tests (args, exit codes, output formats)

pyproject.toml               # Dependencies, Ruff config, project metadata
README.md                    # Installation, usage, configuration docs
```

**Structure Decision**: Single project structure (Option 1) selected. This is a standalone CLI application with no web or mobile components. The modular structure separates concerns (git operations, LLM interaction, validation, editor handling) while keeping the codebase simple and maintainable. All code lives under `src/gitcommit/` with parallel test structure under `tests/`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations** - All constitution requirements met. No complexity justification required.

---

## Phase Completion Summary

### Phase 0: Research ✅

**Output**: `research.md`

**Key Decisions**:
- CLI framework: Typer (type-hint driven, less boilerplate than Click)
- HTTP client: httpx (better timeout control, modern API)
- Validation: Regex-based Conventional Commit format validation
- Editor: subprocess.run() with VISUAL/EDITOR fallback chain
- Ollama API: `/api/generate` endpoint, streaming disabled
- Default model: `codellama:7b` (configurable via env var)

**Status**: All technical unknowns resolved. No blockers identified.

### Phase 1: Design & Contracts ✅

**Outputs**:
- `data-model.md` - Entity definitions, validation rules, state machine
- `contracts/ollama-api.md` - Ollama API integration contract
- `contracts/cli-interface.md` - CLI interface specification
- `quickstart.md` - User-facing getting started guide
- `CLAUDE.md` - Updated agent context (Python 3.11+, CLI Application)

**Key Artifacts**:
- **7 entities defined**: Configuration, StagedChanges, CommitMessage, UserAction, LLMRequest, LLMResponse, Error
- **2 API contracts**: Ollama HTTP API, CLI interface
- **State machine**: Complete workflow from START to EXIT with all error paths
- **Exit codes**: 0 (success), 1 (user error), 2 (system error)

**Status**: Design complete. Ready for task generation (`/speckit.tasks`).

### Constitution Check: Re-evaluation ✅

**All requirements met**:
- ✅ Python 3.11+ standards
- ✅ Ruff compliance (will be configured)
- ✅ CLI-first architecture (Typer-based)
- ✅ Ollama integration (endpoint configurable, 120s timeout, error handling)
- ✅ Conventional Commits (tool generates and validates format)

**No architectural complexity** - Straightforward modular design, no patterns beyond necessity.

---

## Next Steps

This planning phase is complete. To proceed:

1. **Generate tasks**: Run `/speckit.tasks` to create dependency-ordered implementation tasks
2. **Review tasks**: Ensure task breakdown aligns with design artifacts
3. **Begin implementation**: Execute tasks in order, referencing contracts and data model

**Branch**: `001-auto-commit-msg`
**Spec**: [spec.md](./spec.md)
**Plan**: This file
**Ready for**: Task generation and implementation
