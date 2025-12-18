# Implementation Plan: GitSage Refactor and Atomic Commits

**Branch**: `002-gitsage-refactor-atomics` | **Date**: 2025-12-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-gitsage-refactor-atomics/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Major refactor and feature enhancement to rename the application from "gitcommit" to "gitsage", fix critical bugs in LLM output parsing and format enforcement, and add intelligent atomic commit splitting for large changesets. The refactor includes complete package renaming with backward-compatible environment variables, regex-based thinking tag removal, enhanced system prompt with 7 few-shot examples, and heuristic-based diff analysis to propose multiple logical commits when changes exceed 500 lines or 3 files.

## Technical Context

**Language/Version**: Python 3.11+ (per Constitution I)
**Primary Dependencies**: Typer 0.9+ for CLI, httpx 0.25+ for Ollama, pytest for testing (existing), no new dependencies required
**Storage**: N/A (runtime data only, no persistence beyond git commits)
**Testing**: pytest (per Constitution - Development Standards)
**Linting**: Ruff (per Constitution II)
**Target Platform**: Cross-platform CLI (Linux, macOS, Windows)
**Project Type**: CLI Application (per Constitution III)
**External Services**: Ollama endpoint at http://ollama.ikaganacar.com (per Constitution IV)
**Performance Goals**: Thinking tag removal <10ms, diff parsing <100ms for 50 files, atomic commit workflow <2 min per chunk
**Constraints**: Must handle diffs up to 10,000 lines (~500KB), backward compatibility for GITCOMMIT_* environment variables
**Scale/Scope**: Single-user CLI tool, typical usage 1-10 commits per day, large changesets up to 50 files

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Python 3.11+ Standards**
- [x] All code uses Python 3.11+ syntax and features (existing codebase already compliant)
- [x] No deprecated Python 3.10- patterns used (refactor maintains compatibility)

**II. PEP 8 & Ruff Compliance**
- [x] Ruff configuration present in pyproject.toml or ruff.toml (existing, will be renamed)
- [x] Pre-commit hooks or CI checks configured for Ruff linting (existing)
- [x] Code formatting automated via `ruff format` (existing)

**III. CLI-First Architecture**
- [x] All features expose CLI interface (existing + new atomic commit options)
- [x] Commands support --help documentation (existing, will update for gitsage)
- [x] Output formats: JSON + human-readable (existing uses human-readable, atomic commits add structured output)
- [x] Exit codes follow POSIX conventions (existing 0/1/2, maintained)
- [x] stdin/stdout/stderr used correctly (existing)

**IV. Ollama Integration**
- [x] Ollama endpoint configurable via OLLAMA_ENDPOINT environment variable (now GITSAGE_ENDPOINT, backward compatible)
- [x] Default endpoint: http://ollama.ikaganacar.com (maintained)
- [x] Connection error handling implemented (existing)
- [x] Request/response logging for debugging (existing, enhanced with thinking tag detection)
- [x] Timeout handling configured (default 120s, maintained)

**V. Conventional Commits**
- [x] Commit message format documented in CONTRIBUTING.md or README (enhanced with few-shot examples)
- [x] Pre-commit hooks or CI validation for commit message format (validation in code, enhanced)
- [x] Team trained on conventional commit types (documentation updated with examples)

**Complexity Justification Required?**
- [x] No - implementation straightforward, no architectural complexity
- [ ] Yes - see Complexity Tracking section below

**Notes**: All constitution checks pass. This is a refactor/enhancement of existing Feature 001 codebase. No new architectural patterns introduced. Atomic commit logic uses simple heuristics (file grouping), not complex algorithms. Thinking tag removal is pure string processing. Few-shot examples are string constants.

## Project Structure

### Documentation (this feature)

```text
specs/002-gitsage-refactor-atomics/
├── plan.md                          # This file (/speckit.plan command output)
├── research.md                      # Phase 0 output (technical decisions)
├── data-model.md                    # Phase 1 output (entities and relationships)
├── quickstart.md                    # Phase 1 output (user guide)
├── contracts/                       # Phase 1 output (interface contracts)
│   ├── thinking-tag-parser.md       # Contract for tag removal function
│   ├── atomic-commit-workflow.md    # Contract for atomic commit logic
│   └── enhanced-system-prompt.md    # Contract for few-shot prompt
├── checklists/                      # Validation checklists
│   └── requirements.md              # Spec quality checklist (complete)
└── tasks.md                         # Phase 2 output (/speckit.tasks command - NOT created yet)
```

### Source Code (repository root)

**BEFORE** (Feature 001 - gitcommit):
```text
src/gitcommit/
├── __init__.py
├── config.py              # Configuration from environment
├── prompts.py             # System prompt constant
├── git_ops.py             # Git operations (check, diff, commit)
├── message_validator.py   # Conventional Commit validation
├── llm_client.py          # Ollama API client
└── main.py                # CLI entry point

tests/
├── unit/
│   ├── test_config.py
│   ├── test_git_ops.py
│   ├── test_message_validator.py
│   └── test_llm_client.py (skipped)
├── integration/ (skipped)
└── contract/ (skipped)

pyproject.toml             # Package metadata (name: gitcommit)
README.md                  # Documentation
```

**AFTER** (Feature 002 - gitsage):
```text
src/gitsage/               # RENAMED from src/gitcommit/
├── __init__.py            # Updated version and package name
├── config.py              # EXTENDED: +atomic_threshold_lines, +atomic_threshold_files, backward compat for GITCOMMIT_*
├── prompts.py             # REPLACED: New system prompt with 7 few-shot examples
├── tag_parser.py          # NEW: Thinking tag removal (strip_thinking_tags function)
├── git_ops.py             # UNCHANGED: Existing functions work as-is
├── message_validator.py   # UNCHANGED: Existing validation logic
├── llm_client.py          # EXTENDED: +cleaned_response, +had_thinking_tags, calls tag_parser
├── atomic_commit.py       # NEW: Diff analysis and chunking logic (analyze_diff, split_diff_into_chunks, commit_chunks_sequentially)
└── main.py                # EXTENDED: +atomic commit workflow, updated help text for "gitsage"

tests/
├── unit/
│   ├── test_config.py            # EXTENDED: Test backward compat for GITCOMMIT_*
│   ├── test_git_ops.py           # UNCHANGED
│   ├── test_message_validator.py # EXTENDED: Test validation of few-shot examples
│   ├── test_tag_parser.py        # NEW: Test thinking tag removal (10 test cases)
│   ├── test_atomic_commit.py     # NEW: Test diff analysis and chunking heuristics
│   └── test_llm_client.py        # EXTENDED: Test tag removal integration
├── integration/
│   └── test_atomic_workflow.py   # NEW: End-to-end atomic commit test
└── contract/
    └── test_cli_interface.py     # EXTENDED: Test "gitsage" command, new options

pyproject.toml             # UPDATED: name: gitsage, entry_points: gitsage = gitsage.main:app
README.md                  # UPDATED: All references to "gitsage", migration guide
CHANGELOG.md               # NEW: Document breaking changes
```

**Structure Decision**: Single project structure (Option 1). This is a CLI application with no frontend, backend, or mobile components. All source code in `src/gitsage/` (renamed from `src/gitcommit/`). Tests organized by type (unit, integration, contract) as per Constitution. Key changes:
- **3 new modules**: tag_parser.py, atomic_commit.py, CHANGELOG.md
- **4 extended modules**: config.py, prompts.py, llm_client.py, main.py
- **3 unchanged modules**: git_ops.py, message_validator.py, __init__.py (version bump only)
- **Package rename**: gitcommit → gitsage (breaking change)

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations**. All Constitution checks passed. No complexity justification required.

This implementation maintains simplicity:
- No new architectural patterns (no repositories, factories, abstract base classes)
- Direct function calls for all operations (no dependency injection, no service containers)
- Simple heuristics for atomic commit splitting (file grouping, not ML/AI-based analysis)
- Pure string processing for thinking tag removal (regex, not XML parser library)
- No new external dependencies (uses stdlib + existing Typer/httpx)
