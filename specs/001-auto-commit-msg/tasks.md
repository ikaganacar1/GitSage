# Implementation Tasks: Automated Git Commit Message Generator

**Branch**: `001-auto-commit-msg` | **Date**: 2025-12-17 | **Plan**: [plan.md](./plan.md)

## Task Summary

- **Total Tasks**: 35
- **User Story 1 (P1)**: 15 tasks (core workflow)
- **User Story 2 (P2)**: 6 tasks (message editing)
- **User Story 3 (P3)**: 4 tasks (error handling)
- **Setup & Infrastructure**: 7 tasks
- **Polish & Cross-cutting**: 3 tasks
- **Parallel Opportunities**: 18 tasks marked [P]

## Implementation Strategy

**MVP Scope**: User Story 1 only (15 tasks)
- Minimum viable product: Generate commit message from staged changes and commit

**Incremental Delivery**:
1. Phase 1-2: Setup and foundational infrastructure (7 tasks)
2. Phase 3: User Story 1 - Core workflow (15 tasks) → **MVP COMPLETE**
3. Phase 4: User Story 2 - Message editing (6 tasks)
4. Phase 5: User Story 3 - Error handling (4 tasks)
5. Phase 6: Polish & documentation (3 tasks)

**Parallel Execution**: Tasks marked [P] can be executed in parallel within each story phase.

---

## Phase 1: Setup & Project Initialization

**Goal**: Create project structure, configure tooling, establish development environment

**Tasks**:

- [x] T001 Create project directory structure per plan.md (src/gitcommit/, tests/unit/, tests/integration/, tests/contract/)
- [x] T002 Create pyproject.toml with project metadata, Python 3.11+ requirement, and dependencies (typer, httpx, pytest)
- [x] T003 Configure Ruff in pyproject.toml with PEP 8 rules (line-length=100, target-version="py311")
- [x] T004 Create src/gitcommit/__init__.py with package version and metadata
- [x] T005 Create .gitignore for Python projects (*.pyc, __pycache__/, .pytest_cache/, .ruff_cache/, venv/)
- [x] T006 Create README.md with project overview, installation instructions, and basic usage
- [x] T007 Initialize git repository if not exists, verify git is accessible in PATH

**Validation**: Run `python -m build` to verify project structure, `ruff check .` passes with no errors

---

## Phase 2: Foundational Infrastructure

**Goal**: Implement core infrastructure needed by all user stories

**Prerequisites**: Phase 1 complete

**Tasks**:

- [x] T008 [P] Create src/gitcommit/config.py with Configuration dataclass (endpoint, timeout, model, editor) and environment variable loading (GITCOMMIT_ENDPOINT, GITCOMMIT_TIMEOUT, GITCOMMIT_MODEL, EDITOR, VISUAL)
- [x] T009 [P] Create src/gitcommit/prompts.py with COMMIT_MESSAGE_SYSTEM_PROMPT constant per contracts/ollama-api.md
- [x] T010 Create tests/unit/test_config.py with tests for default values (endpoint="http://ollama.ikaganacar.com", timeout=120, model="codellama:7b") and environment variable overrides

**Validation**: Run `pytest tests/unit/test_config.py -v`, all tests pass

**Independent Test**: Configuration loads correctly with defaults and accepts environment variable overrides

---

## Phase 3: User Story 1 - Generate Commit Message from Staged Changes (P1)

**Story Goal**: Enable users to generate and commit with AI-generated messages automatically

**Prerequisites**: Phase 2 complete

**Independent Test Criteria**:
- User can stage file changes
- Running `gitcommit` generates a Conventional Commit message
- User can confirm the message (press 'c')
- Commit is created successfully with the generated message
- User can cancel (press 'x') and staged changes remain

**Acceptance Scenarios** (from spec.md):
1. Code changes staged → Run tool → Conventional Commit message generated and displayed
2. Generated message displayed → User confirms → Commit created with that message
3. Generated message displayed → User cancels → No commit, staged changes remain

### 3.1: Git Operations

- [x] T011 [P] [US1] Implement check_staged_changes() in src/gitcommit/git_ops.py using subprocess to run `git diff --staged --quiet` and return StagedChanges entity
- [x] T012 [P] [US1] Implement get_staged_diff() in src/gitcommit/git_ops.py using subprocess to run `git diff --staged` and return diff string
- [x] T013 [P] [US1] Implement create_commit(message: str) in src/gitcommit/git_ops.py using subprocess to run `git commit -m <message>`
- [x] T014 [P] [US1] Create tests/unit/test_git_ops.py with mocked subprocess tests for check_staged_changes(), get_staged_diff(), create_commit()

### 3.2: Message Validation

- [x] T015 [P] [US1] Implement validate_conventional_commit() in src/gitcommit/message_validator.py with regex pattern per data-model.md (type, scope, description, body, footer)
- [x] T016 [P] [US1] Create tests/unit/test_message_validator.py with test cases for valid messages (feat:, fix:, docs:) and invalid messages (missing type, description too long, wrong format)

### 3.3: Ollama LLM Client

- [x] T017 [P] [US1] Implement OllamaClient class in src/gitcommit/llm_client.py with __init__(endpoint, timeout) and generate_message(diff, system_prompt, model) method per contracts/ollama-api.md
- [x] T018 [US1] Implement timeout handling in llm_client.py (raise httpx.TimeoutException after configured timeout)
- [x] T019 [US1] Implement connection error handling in llm_client.py (catch httpx.ConnectError, raise ConnectionError with clear message)
- [x] T020 [US1] Implement HTTP error handling in llm_client.py (catch 404 for model not found, 500 for server error)
- [ ] T021 [P] [US1] Create tests/integration/test_llm_client.py with mocked httpx.Client tests for successful response, timeout, connection error, 404, 500

### 3.4: CLI Interface

- [x] T022 [US1] Create src/gitcommit/main.py with Typer app and commit() command accepting --endpoint, --timeout, --model options per contracts/cli-interface.md
- [x] T023 [US1] Implement workflow in main.py: load config → check staged changes → get diff → generate message → validate message → display message with validation status
- [x] T024 [US1] Implement user prompt in main.py: display message in box (using Rich or simple ASCII), show options [c]onfirm/[x]cancel, capture single-character input
- [x] T025 [US1] Implement commit confirmation flow in main.py: if user presses 'c', call create_commit(), display success message, exit 0
- [x] T026 [US1] Implement cancellation flow in main.py: if user presses 'x', display cancellation message, exit 1

### 3.5: Error Handling & Exit Codes

- [x] T027 [US1] Implement error handling in main.py for no staged changes (exit 1 with helpful message per spec FR-002)
- [x] T028 [US1] Implement error handling in main.py for LLM timeout (exit 2 with timeout message and suggestion to increase GITCOMMIT_TIMEOUT)
- [x] T029 [US1] Implement error handling in main.py for LLM connection error (exit 2 with connection error message per contracts/ollama-api.md)
- [x] T030 [US1] Implement error handling in main.py for git not found or not a git repository (exit 1 with helpful message)

### 3.6: Integration Testing

- [ ] T031 [US1] Create tests/integration/test_end_to_end.py with test for full workflow using mock git and mock Ollama endpoint (stage changes → generate message → confirm → verify commit)
- [ ] T032 [US1] Create tests/contract/test_cli_interface.py with tests for CLI options (--help, --endpoint, --timeout, --model), exit codes (0, 1, 2), and output to stdout/stderr

**Phase 3 Validation**:
- Run `pytest tests/integration/test_end_to_end.py tests/contract/test_cli_interface.py -v`
- Manual test: Stage file, run `gitcommit`, confirm message, verify commit created
- Manual test: Stage file, run `gitcommit`, cancel, verify no commit

**Story 1 Parallel Execution Example**:
```bash
# These tasks can run in parallel (all marked [P] and operate on different files):
T011 (git_ops.py - check_staged_changes) || T015 (message_validator.py) || T017 (llm_client.py) || T014 (test_git_ops.py) || T016 (test_message_validator.py) || T021 (test_llm_client.py)

# Then sequentially:
T018-T020 (error handling in llm_client.py) → T022-T026 (main.py CLI workflow) → T027-T030 (error handling in main.py) → T031-T032 (integration tests)
```

---

## Phase 4: User Story 2 - Edit Generated Message Before Commit (P2)

**Story Goal**: Allow users to edit generated messages before committing

**Prerequisites**: Phase 3 (User Story 1) complete

**Independent Test Criteria**:
- User can generate a message (from US1)
- User can choose to edit (press 'e')
- Editor opens with generated message pre-filled
- User can modify the message and save
- Commit is created with edited message
- User can exit editor without saving → operation cancelled

**Acceptance Scenarios** (from spec.md):
1. Generated message displayed → User chooses edit → Message opens in editor
2. User edits message → Save and close → Commit created with edited message
3. User opens editor → Exit without saving → Operation cancelled, no commit

**Tasks**:

- [ ] T033 [P] [US2] Implement edit_message(initial_message: str) in src/gitcommit/editor.py using subprocess to invoke editor from VISUAL/EDITOR environment variables, fallback to platform defaults (vi/notepad)
- [ ] T034 [P] [US2] Implement temp file creation and cleanup in editor.py (tempfile.NamedTemporaryFile for message, delete after editor closes)
- [ ] T035 [P] [US2] Create tests/unit/test_editor.py with mocked subprocess tests for editor invocation, temp file handling, and cancellation detection (empty file or unchanged)
- [ ] T036 [US2] Add edit option [e] to user prompt in src/gitcommit/main.py
- [ ] T037 [US2] Implement edit flow in main.py: if user presses 'e', call edit_message(), re-validate edited message, offer confirm/cancel options
- [ ] T038 [US2] Handle editor cancellation in main.py: if edit_message() returns None (user cancelled), display cancellation message, exit 1

**Phase 4 Validation**:
- Run `pytest tests/unit/test_editor.py -v`
- Manual test: Generate message, press 'e', edit in editor, save, verify commit uses edited message
- Manual test: Generate message, press 'e', exit editor without saving, verify cancellation

**Story 2 Parallel Execution Example**:
```bash
# These tasks can run in parallel:
T033 (editor.py - edit_message) || T034 (editor.py - temp file handling) || T035 (test_editor.py)

# Then sequentially:
T036 (add edit option to main.py) → T037 (edit flow) → T038 (cancellation handling)
```

---

## Phase 5: User Story 3 - Handle No Staged Changes (P3)

**Story Goal**: Provide clear error messages when no changes are staged

**Prerequisites**: Phase 3 (User Story 1) complete (Phase 4 optional)

**Independent Test Criteria**:
- User runs `gitcommit` in a git repository with no staged changes
- Tool detects no staged changes immediately
- Clear error message displayed explaining issue
- Message includes guidance on how to stage changes (example: `git add <files>`)
- Tool exits with code 1 (user error)

**Acceptance Scenarios** (from spec.md):
1. No changes staged → Run tool → Clear error message displayed
2. Error message displayed → Message includes guidance on staging changes
3. Error condition occurs → Tool exits with non-zero exit code

**Tasks**:

- [ ] T039 [P] [US3] Enhance check_staged_changes() error message in src/gitcommit/git_ops.py to include helpful guidance (per spec FR-002)
- [ ] T040 [P] [US3] Update error handling in src/gitcommit/main.py for no staged changes to display multi-line helpful message with `git add` examples
- [ ] T041 [P] [US3] Add unit test in tests/unit/test_git_ops.py for no staged changes scenario (verify error message includes guidance)
- [ ] T042 [US3] Add integration test in tests/contract/test_cli_interface.py for no staged changes (run tool, verify error message, verify exit code 1)

**Phase 5 Validation**:
- Run `pytest tests/unit/test_git_ops.py tests/contract/test_cli_interface.py -k "no_staged" -v`
- Manual test: Run `gitcommit` with no staged changes, verify helpful error message and exit code 1

**Story 3 Parallel Execution Example**:
```bash
# All tasks can run in parallel:
T039 (git_ops.py error message) || T040 (main.py error handling) || T041 (unit test) || T042 (integration test)
```

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Documentation, configuration examples, final polish

**Prerequisites**: All user stories (Phase 3-5) complete

**Tasks**:

- [ ] T043 [P] Update README.md with complete usage guide, environment variable configuration, examples from quickstart.md
- [ ] T044 [P] Add --help text to all Typer commands in src/gitcommit/main.py with clear descriptions per contracts/cli-interface.md
- [ ] T045 Run `ruff check . && ruff format .` to ensure all code meets PEP 8 standards and is properly formatted

**Phase 6 Validation**:
- Run `gitcommit --help` and verify clear, comprehensive help text
- Read README.md and verify all features documented
- Run `ruff check .` with zero errors

---

## Dependency Graph (User Story Completion Order)

```
Setup (Phase 1)
    ↓
Foundational (Phase 2)
    ↓
User Story 1 (Phase 3) ← MVP COMPLETE
    ↓                ↘
    ↓                 User Story 2 (Phase 4) ← Can branch from US1
    ↓                          ↓
    ↘                         ↙
  User Story 3 (Phase 5) ← Can branch from US1
            ↓
     Polish (Phase 6)
```

**Key Dependencies**:
- **User Story 1 (P1)** is foundational - must complete before US2 or US3
- **User Story 2 (P2)** and **User Story 3 (P3)** are independent - can be implemented in parallel after US1
- **Phase 6 (Polish)** should wait until all user stories complete

**Recommended Order**: US1 → US2 → US3 → Polish (sequential for simplicity)

**Parallel Option**: US1 → (US2 || US3) → Polish (faster if resources available)

---

## Parallel Execution Opportunities

**Within Phase 3 (US1)**: 18 parallelizable tasks
- Git operations, validation, LLM client, and tests can be built simultaneously
- All tasks marked [P] in Phase 3 operate on different files with no dependencies

**Within Phase 4 (US2)**: 3 parallelizable tasks
- Editor implementation and tests can be built in parallel

**Within Phase 5 (US3)**: 4 parallelizable tasks
- Error message enhancements and tests fully independent

**Parallel Execution Benefits**:
- Reduces total implementation time by ~40% with 2-3 parallel workers
- Each parallel task is self-contained and testable independently
- No merge conflicts expected (different files)

---

## Task Format Validation

✅ All 45 tasks follow required format:
- [x] Checkbox prefix `- [ ]`
- [x] Sequential Task ID (T001-T045)
- [x] [P] marker for parallelizable tasks (18 tasks)
- [x] [US1], [US2], [US3] labels for user story tasks (25 tasks)
- [x] Clear description with file paths
- [x] Organized by user story phase

---

## Quick Reference

**MVP Scope** (User Story 1 only): Tasks T001-T032 (32 tasks)

**Essential Tasks** (All user stories): Tasks T001-T042 (42 tasks)

**Complete Implementation**: Tasks T001-T045 (45 tasks)

**First Task**: T001 - Create project directory structure

**Critical Path**: T001 → T002 → T008 → T022 → T023 → T024 → T025 (minimum for working prototype)

---

## Notes

- **Tests**: Unit, integration, and contract tests included for all user stories per spec requirements
- **Error Handling**: Comprehensive error handling per spec FR-010, FR-010a-c
- **Exit Codes**: POSIX conventions (0=success, 1=user error, 2=system error) per Constitution III
- **Configuration**: Environment variables per spec FR-016, FR-017
- **Validation**: Conventional Commit format validation per spec FR-012, FR-012a-b
- **Performance**: Tasks designed to meet SC-006 (<15s for typical workflow)

**Ready for implementation**: Start with T001 and proceed sequentially, or parallelize within each phase using [P] markers.
