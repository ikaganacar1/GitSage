# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.11+ (per Constitution I)
**Primary Dependencies**: [e.g., Click/Typer for CLI, httpx for Ollama, or NEEDS CLARIFICATION]
**Storage**: [if applicable, e.g., SQLite, JSON files, PostgreSQL or N/A]
**Testing**: pytest (per Constitution - Development Standards)
**Linting**: Ruff (per Constitution II)
**Target Platform**: [e.g., Linux server, cross-platform CLI, or NEEDS CLARIFICATION]
**Project Type**: CLI Application (per Constitution III)
**External Services**: Ollama endpoint at http://ollama.ikaganacar.com (per Constitution IV)
**Performance Goals**: [domain-specific, e.g., <1s response time, or NEEDS CLARIFICATION]
**Constraints**: [domain-specific, e.g., offline capability, memory limits, or NEEDS CLARIFICATION]
**Scale/Scope**: [domain-specific, e.g., concurrent users, data volume, or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Python 3.11+ Standards**
- [ ] All code uses Python 3.11+ syntax and features
- [ ] No deprecated Python 3.10- patterns used

**II. PEP 8 & Ruff Compliance**
- [ ] Ruff configuration present in pyproject.toml or ruff.toml
- [ ] Pre-commit hooks or CI checks configured for Ruff linting
- [ ] Code formatting automated via `ruff format`

**III. CLI-First Architecture**
- [ ] All features expose CLI interface
- [ ] Commands support --help documentation
- [ ] Output formats: JSON + human-readable
- [ ] Exit codes follow POSIX conventions
- [ ] stdin/stdout/stderr used correctly

**IV. Ollama Integration**
- [ ] Ollama endpoint configurable via OLLAMA_ENDPOINT environment variable
- [ ] Default endpoint: http://ollama.ikaganacar.com
- [ ] Connection error handling implemented
- [ ] Request/response logging for debugging
- [ ] Timeout handling configured (default 30s)

**V. Conventional Commits**
- [ ] Commit message format documented in CONTRIBUTING.md or README
- [ ] Pre-commit hooks or CI validation for commit message format
- [ ] Team trained on conventional commit types (feat, fix, chore, etc.)

**Complexity Justification Required?**
- [ ] No - implementation straightforward, no architectural complexity
- [ ] Yes - see Complexity Tracking section below

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
