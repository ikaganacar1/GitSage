<!--
═══════════════════════════════════════════════════════════════════════════════
SYNC IMPACT REPORT
═══════════════════════════════════════════════════════════════════════════════

Version Change: NEW → 1.0.0
  Rationale: Initial constitution ratification. This is the first formal version
  establishing core principles for Python 3.11+ CLI development with Ollama.

Modified Principles: N/A (initial creation)

Added Sections:
  - Core Principles (5 principles)
    I. Python 3.11+ Standards
    II. PEP 8 & Ruff Compliance
    III. CLI-First Architecture
    IV. Ollama Integration
    V. Conventional Commits
  - Development Standards
  - Governance

Removed Sections: N/A (initial creation)

Templates Requiring Updates:
  ✅ .specify/templates/plan-template.md
     - Constitution Check section will reference Python 3.11+, PEP 8, Ruff, CLI
     - Technical Context should default to Python 3.11+, pytest

  ✅ .specify/templates/spec-template.md
     - No changes required (technology-agnostic by design)

  ✅ .specify/templates/tasks-template.md
     - Path conventions align with single project structure
     - Test tasks should reference pytest
     - Linting tasks should reference Ruff

Follow-up TODOs:
  - None. All placeholders filled with concrete values.

═══════════════════════════════════════════════════════════════════════════════
-->

# DummyProject Constitution

## Core Principles

### I. Python 3.11+ Standards

All code MUST be written in Python 3.11 or later. This ensures access to modern language features including:
- Enhanced error messages and exception groups
- Type hinting improvements (Self, TypeVarTuple)
- Performance optimizations from CPython 3.11+

**Rationale**: Python 3.11+ provides significant performance improvements (10-60% faster than 3.10) and developer experience enhancements. The 3.11 baseline ensures consistent tooling and runtime behavior across all environments.

### II. PEP 8 & Ruff Compliance

Code style MUST strictly adhere to PEP 8 conventions and MUST pass Ruff linting without warnings.

**Non-negotiable rules**:
- Ruff is the primary linter and formatter
- All code MUST pass `ruff check` before commit
- Code formatting MUST be handled by `ruff format`
- No style violations permitted in production code
- Configuration files (`pyproject.toml` or `ruff.toml`) MUST be maintained in repository root

**Rationale**: Ruff provides 10-100x faster linting than legacy tools while enforcing PEP 8. Consistent style eliminates bikeshedding and improves code review quality. Single-tool approach reduces configuration complexity.

### III. CLI-First Architecture

Every feature MUST expose functionality through a command-line interface.

**Required patterns**:
- Text-based I/O: stdin/arguments → stdout, errors → stderr
- Structured output: Support both JSON and human-readable formats
- Exit codes: Follow POSIX conventions (0=success, non-zero=failure)
- Help text: All commands MUST provide `--help` documentation
- Composability: CLI tools MUST be pipeable and scriptable

**Rationale**: CLI-first design ensures automation capability, reproducibility, and debugging transparency. Text I/O enables testing without UI dependencies and facilitates integration with CI/CD pipelines.

### IV. Ollama Integration

All LLM interactions MUST use the custom Ollama endpoint at `http://ollama.ikaganacar.com`.

**Requirements**:
- Endpoint URL MUST be configurable via environment variable (`OLLAMA_ENDPOINT`)
- Default fallback: `http://ollama.ikaganacar.com`
- Connection errors MUST be handled gracefully with clear user messaging
- API interactions MUST log request/response metadata for debugging
- Timeout handling: Network requests MUST implement reasonable timeout values (configurable, default 30s)

**Rationale**: Centralized Ollama endpoint ensures model versioning consistency and resource management. Environment variable configuration allows for local development and testing flexibility while maintaining production endpoint consistency.

### V. Conventional Commits

All commits MUST strictly follow the Conventional Commits specification.

**Commit format** (MANDATORY):
```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Allowed types**:
- `feat`: New feature
- `fix`: Bug fix
- `chore`: Maintenance (dependencies, config, tooling)
- `docs`: Documentation only
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `test`: Adding or modifying tests
- `perf`: Performance improvement
- `ci`: CI/CD configuration changes
- `build`: Build system or external dependency changes

**Enforcement**:
- Commit messages MUST use lowercase type
- Breaking changes MUST include `!` after type/scope or `BREAKING CHANGE:` in footer
- Scope is optional but SHOULD be used for clarity (e.g., `feat(api):`, `fix(cli):`)
- Description MUST be present tense, imperative mood ("add feature" not "added feature")

**Rationale**: Conventional Commits enable automated changelog generation, semantic versioning, and clear project history. Strict adherence facilitates release automation and improves team communication about change impact.

## Development Standards

### Code Quality Gates

Before any commit reaches the repository:
1. Ruff linting MUST pass (`ruff check .`)
2. Ruff formatting MUST be applied (`ruff format .`)
3. Type checking SHOULD pass (recommended: `mypy` or `pyright`)
4. Tests MUST pass if test suite exists (pytest)

### Testing Approach

- **Unit tests**: SHOULD use pytest framework
- **Integration tests**: MUST verify Ollama endpoint interactions
- **Contract tests**: SHOULD validate CLI input/output contracts
- **Test organization**: Follow `tests/unit/`, `tests/integration/`, `tests/contract/` structure

Testing is strongly encouraged but NOT mandatory unless specified in feature requirements.

### Dependency Management

- Use `pyproject.toml` for dependency declaration (PEP 621)
- Pin production dependencies to specific versions or narrow ranges
- Separate development dependencies from runtime dependencies
- Document external service dependencies (e.g., Ollama endpoint availability)

### Documentation Requirements

- All public functions and classes SHOULD include docstrings (Google or NumPy style)
- CLI commands MUST provide `--help` text
- README MUST document Ollama endpoint configuration
- Breaking changes MUST be documented in CHANGELOG.md

## Governance

### Constitution Authority

This constitution supersedes all other development practices and guidelines. Any conflict between this document and other project documentation MUST be resolved in favor of the constitution.

### Amendment Process

1. Amendments MUST be proposed via pull request with rationale
2. Changes to Core Principles require explicit team approval
3. Each amendment MUST include:
   - Clear justification for change
   - Migration plan if breaking existing code
   - Updated version number (see Versioning Policy)
4. Amendments take effect immediately upon merge to main branch

### Versioning Policy

Constitution versions follow semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR**: Backward-incompatible changes to Core Principles (removal, redefinition)
- **MINOR**: New principles added, sections materially expanded
- **PATCH**: Clarifications, wording improvements, typo fixes

### Compliance Review

- All pull requests MUST verify compliance with Core Principles
- Code review SHOULD include constitution adherence check
- Violations MAY be accepted only with documented justification in PR description
- Repeated violations without justification grounds for PR rejection

### Complexity Justification

Any deviation from simplicity (e.g., introducing architectural patterns beyond direct implementation) MUST be justified in the implementation plan's "Complexity Tracking" section with:
- Specific problem being solved
- Why simpler alternatives are insufficient
- Long-term maintenance implications

**Version**: 1.0.0 | **Ratified**: 2025-12-17 | **Last Amended**: 2025-12-17
