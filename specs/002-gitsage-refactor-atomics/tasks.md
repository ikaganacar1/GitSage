# Implementation Tasks: GitSage Refactor and Atomic Commits

**Branch**: `002-gitsage-refactor-atomics` | **Date**: 2025-12-18 | **Plan**: [plan.md](./plan.md)

## Task Summary

- **Total Tasks**: 38
- **User Story 1 (P1)**: 9 tasks (application renaming)
- **User Story 2 (P2)**: 6 tasks (thinking tag removal)
- **User Story 3 (P3)**: 4 tasks (enhanced prompt)
- **User Story 4 (P4)**: 12 tasks (atomic commits)
- **Setup & Infrastructure**: 4 tasks
- **Polish & Cross-cutting**: 3 tasks
- **Parallel Opportunities**: 22 tasks marked [P]

## Implementation Strategy

**MVP Scope**: User Story 1 + User Story 2 (15 tasks)
- Minimum viable product: Rename application and fix thinking tag bug

**Incremental Delivery**:
1. Phase 1: Setup and preparation (4 tasks)
2. Phase 2: User Story 1 - Application Renaming (9 tasks) → **Breaking change, must complete first**
3. Phase 3: User Story 2 - Thinking tag removal (6 tasks) → **Critical bug fix**
4. Phase 4: User Story 3 - Enhanced prompt (4 tasks) → **Quality improvement**
5. Phase 5: User Story 4 - Atomic commits (12 tasks) → **New feature**
6. Phase 6: Polish & documentation (3 tasks)

**Parallel Execution**: Tasks marked [P] can be executed in parallel within each story phase.

---

## Phase 1: Setup & Preparation

**Goal**: Prepare for breaking change, backup existing state, plan migration

**Tasks**:

- [x] T001 Create CHANGELOG.md documenting breaking changes (package rename from gitcommit to gitsage, command rename, environment variable changes with backward compatibility)
- [x] T002 [P] Create feature branch 002-gitsage-refactor-atomics if not exists, verify git status clean
- [x] T003 [P] Document migration path in specs/002-gitsage-refactor-atomics/MIGRATION.md (uninstall gitcommit, install gitsage, update aliases, optional env var updates)
- [x] T004 Run existing tests from Feature 001 to establish baseline (pytest tests/unit/ -v), capture results as reference

**Validation**: All setup tasks complete, baseline test results captured, migration docs ready

---

## Phase 2: User Story 1 - Application Renaming (P1)

**Story Goal**: Rename application from "gitcommit" to "gitsage" for consistent branding

**Prerequisites**: Phase 1 complete

**Independent Test Criteria**:
- User can install package under new name "gitsage"
- Running `gitsage` command executes successfully
- Importing `import gitsage` works correctly
- All module imports use "gitsage" namespace
- pyproject.toml shows package name as "gitsage"

**Acceptance Scenarios** (from spec.md):
1. Application installed → Run `gitsage` command → Tool executes successfully
2. Import in Python → Use `import gitsage` → All modules accessible under new name
3. Check package metadata → pyproject.toml shows "gitsage" not "gitcommit"

**Tasks**:

### 2.1: Package Metadata

- [x] T005 [US1] Update pyproject.toml: Change name from "gitcommit" to "gitsage", update entry point to "gitsage = gitsage.main:app"
- [x] T006 [US1] Update pyproject.toml: Bump version to 2.0.0 (breaking change), update description to reference "GitSage"

### 2.2: Module Renaming

- [x] T007 [US1] Rename directory src/gitcommit/ to src/gitsage/ using git mv command
- [x] T008 [US1] Update src/gitsage/__init__.py: Change package name metadata to "gitsage", version "2.0.0"

### 2.3: Import Statement Updates

- [x] T009 [P] [US1] Update all import statements in src/gitsage/*.py: Replace "from gitcommit" with "from gitsage" (config.py, prompts.py, git_ops.py, message_validator.py, llm_client.py, main.py)
- [x] T010 [P] [US1] Update all import statements in tests/unit/*.py: Replace "from gitcommit" with "from gitsage" or "import gitcommit" with "import gitsage"
- [x] T011 [P] [US1] Rename tests directory structure if needed: Update any references to gitcommit in test file paths or module imports

### 2.4: Documentation Updates

- [x] T012 [P] [US1] Update README.md: Replace all "gitcommit" references with "gitsage", add migration section at top linking to MIGRATION.md
- [x] T013 [P] [US1] Update all docstrings and comments in src/gitsage/*.py: Replace "gitcommit" with "gitsage" where referencing package name

**Phase 2 Validation**:
- Run `pytest tests/unit/ -v` after renaming, all tests pass (imports work under new name)
- Manual test: Install package with `pip install -e .`, verify `gitsage --help` works
- Manual test: Python REPL `import gitsage`, verify module accessible

**Story 1 Parallel Execution Example**:
```bash
# After T007-T008 (rename complete), these can run in parallel:
T009 (update src/ imports) || T010 (update tests/ imports) || T011 (test structure) || T012 (README) || T013 (docstrings)
```

---

## Phase 3: User Story 2 - Clean LLM Output Parsing (P2)

**Story Goal**: Automatically strip `<think>...</think>` tags from LLM output for clean commit messages

**Prerequisites**: Phase 2 (User Story 1) complete

**Independent Test Criteria**:
- LLM response with `<think>` tags → tags completely removed before validation
- Nested thinking tags → all levels removed recursively
- Clean message without tags → message unchanged
- Malformed tags → handled gracefully without crash

**Acceptance Scenarios** (from spec.md):
1. LLM outputs `<think>reasoning here</think>actual message` → Only "actual message" retained
2. LLM outputs multiple thinking blocks → All thinking tags and content completely removed
3. LLM outputs clean message without thinking tags → Message unchanged

**Tasks**:

### 3.1: Thinking Tag Parser Implementation

- [x] T014 [P] [US2] Create src/gitsage/tag_parser.py with strip_thinking_tags(text: str) -> tuple[str, bool] function per contract specs/002-gitsage-refactor-atomics/contracts/thinking-tag-parser.md
- [x] T015 [P] [US2] Implement regex pattern for thinking tag removal: re.compile(r'<think>.*?</think>', re.DOTALL | re.IGNORECASE) with recursive removal logic

### 3.2: Integration with LLM Client

- [x] T016 [US2] Extend src/gitsage/llm_client.py: Import tag_parser, call strip_thinking_tags() on response before returning, track had_thinking_tags flag
- [x] T017 [US2] Update LLMResponse dataclass in llm_client.py: Add cleaned_response: str and had_thinking_tags: bool fields

### 3.3: Testing

- [x] T018 [P] [US2] Create tests/unit/test_tag_parser.py with 10 test cases per contract: no tags, single tag, multiple tags, nested tags, empty tags, malformed tags, case variations, multiline tags, only tags/no content, whitespace handling
- [x] T019 [US2] Run pytest tests/unit/test_tag_parser.py -v, verify all 10 tests pass, verify performance <5ms for 1KB text

**Phase 3 Validation**:
- All 10 tag parser tests pass
- Integration test: Mock LLM response with tags, verify cleaned output
- Manual test: Generate commit message, check for any `<think>` artifacts in output

**Story 2 Parallel Execution Example**:
```bash
# T014-T015 can run in parallel (same file but independent logic):
T014 (create module) → T015 (implement regex) → T016-T017 (integrate) → T018-T019 (test)

# Or with parallel test creation:
(T014 → T015 → T016 → T017) || T018 (create tests in parallel while implementing)
```

---

## Phase 4: User Story 3 - Strict Conventional Commit Enforcement (P3)

**Story Goal**: Improve LLM message format adherence with few-shot examples in system prompt

**Prerequisites**: Phase 3 (User Story 2) complete

**Independent Test Criteria**:
- Generate 100 messages from diverse diffs
- Measure type correctness ≥95% (has feat:, fix:, docs:, etc.)
- Measure format validation pass rate ≥90%
- System prompt includes 7 few-shot examples

**Acceptance Scenarios** (from spec.md):
1. Feature addition in diff → LLM generates message starting with "feat:" prefix
2. Bug fix in diff → LLM generates message starting with "fix:" prefix
3. Documentation changes → LLM generates message starting with "docs:" prefix
4. System prompt requested → Few-shot examples included showing correct format

**Tasks**:

### 4.1: Enhanced System Prompt

- [x] T020 [P] [US3] Replace COMMIT_MESSAGE_SYSTEM_PROMPT in src/gitsage/prompts.py with enhanced prompt per contract specs/002-gitsage-refactor-atomics/contracts/enhanced-system-prompt.md (includes 7 few-shot examples)
- [x] T021 [P] [US3] Verify all 7 examples in new prompt pass validate_conventional_commit() from message_validator.py (run validation test)

### 4.2: Validation Testing

- [x] T022 [P] [US3] Extend tests/unit/test_message_validator.py: Add tests for all 7 few-shot examples to ensure they validate successfully
- [x] T023 [US3] Create tests/integration/test_prompt_adherence.py: Generate sample messages with new prompt, measure type correctness and format validity (if full integration test desired)

**Phase 4 Validation**:
- All 7 few-shot examples pass validation
- Manual test: Generate 5-10 commit messages for varied diffs, verify format quality improved
- Success criteria: Observe fewer format warnings than with old prompt

**Story 3 Parallel Execution Example**:
```bash
# All tasks can run in parallel (different concerns):
T020 (update prompt) || T021 (validate examples) || T022 (extend unit tests) || T023 (integration test)
```

---

## Phase 5: User Story 4 - Atomic Commits for Large Changes (P4)

**Story Goal**: Automatically propose splitting large changesets into logical atomic commits

**Prerequisites**: Phase 4 (User Story 3) complete

**Independent Test Criteria**:
- Stage 5 files (>500 lines or >3 files) → System proposes atomic commit breakdown
- Each proposed chunk represents logical grouping (source + test, config separate)
- User can accept all, review individually, or merge into one commit
- After committing chunk 1, remaining changes stay staged for chunk 2
- System detects when changes below threshold → single commit mode (existing behavior)

**Acceptance Scenarios** (from spec.md):
1. Staged changes exceed 500 lines → System analyzes diff and proposes multiple atomic commits
2. Staged changes span >3 files → System groups related files into logical commit chunks
3. Multiple atomic commits proposed, user confirms first commit → Remaining changes stay staged for subsequent commits
4. Proposed atomic commits reviewed → Each commit represents single logical change (feature, fix, refactor)
5. Atomic commit mode active, user rejects split → Option to commit all changes as one available

**Tasks**:

### 5.1: Configuration Extension

- [x] T024 [P] [US4] Extend src/gitsage/config.py: Add atomic_threshold_lines: int = 500 and atomic_threshold_files: int = 3 to Configuration dataclass
- [x] T025 [P] [US4] Update Configuration.from_environment() in config.py: Load GITSAGE_ATOMIC_LINES and GITSAGE_ATOMIC_FILES environment variables, parse as integers with defaults

### 5.2: Data Model Entities

- [x] T026 [P] [US4] Create data model classes in src/gitsage/atomic_commit.py: DiffAnalysis, CommitChunk, AtomicCommitProposal dataclasses per data-model.md
- [x] T027 [P] [US4] Extend UserAction enum in main.py or create in atomic_commit.py: Add ACCEPT_ALL, REVIEW_CHUNKS, MERGE_ALL values for atomic commit workflow

### 5.3: Diff Analysis Logic

- [x] T028 [US4] Implement analyze_diff(diff, file_count, config) in src/gitsage/atomic_commit.py per contract specs/002-gitsage-refactor-atomics/contracts/atomic-commit-workflow.md: Parse diff for file paths and line counts, check thresholds, return DiffAnalysis
- [x] T029 [US4] Implement split_diff_into_chunks(diff, files, config) in atomic_commit.py per contract: Apply heuristics (test pairing, directory cohesion, config separation, max chunk size 400 lines), return AtomicCommitProposal

### 5.4: Atomic Commit Execution

- [x] T030 [US4] Implement commit_chunks_sequentially(proposal, config, llm_client) in atomic_commit.py per contract: Manage git staging (reset/add for each chunk), generate messages per chunk, commit sequentially, return list of commit hashes
- [x] T031 [US4] Add error handling to commit_chunks_sequentially(): Handle chunk commit failures, provide retry/skip/abort options, restore staging state on abort

### 5.5: CLI Integration

- [ ] T032 [US4] Extend src/gitsage/main.py workflow: After check_staged_changes(), call analyze_diff() to determine if atomic split needed
- [ ] T033 [US4] Add atomic commit proposal display in main.py: Show breakdown with file lists, line counts, actions [a]ccept/[r]eview/[m]erge/[x]cancel per quickstart.md UI
- [ ] T034 [US4] Implement atomic commit workflows in main.py: Handle accept all (call commit_chunks_sequentially), review mode (per-chunk confirmation with edit option), merge mode (single commit override)

### 5.6: Testing

- [x] T035 [P] [US4] Create tests/unit/test_atomic_commit.py: Test analyze_diff() for below/above threshold, test split_diff_into_chunks() for heuristics (test pairing, config separation, chunk size limit), mock git operations

**Phase 5 Validation**:
- Run pytest tests/unit/test_atomic_commit.py -v, all tests pass
- Manual test: Stage 5 files (800 lines total), run `gitsage`, verify atomic proposal displayed
- Manual test: Accept all chunks, verify 3 separate commits created with appropriate messages
- Manual test: Review mode, edit message for chunk 2, verify customization persists
- Manual test: Merge override, verify single commit created despite exceeding threshold

**Story 4 Parallel Execution Example**:
```bash
# Initial parallel tasks (different files):
T024 (config.py) || T025 (config env vars) || T026 (data models) || T027 (UserAction enum) || T035 (create tests)

# Sequential after T026-T027 complete:
T028 (analyze_diff) → T029 (split_diff_into_chunks) → T030 (commit_chunks_sequentially) → T031 (error handling)

# Parallel CLI integration after T030-T031:
T032 (main.py workflow) || T033 (display) || T034 (interaction)
```

---

## Phase 6: Polish & Cross-Cutting Concerns

**Goal**: Documentation updates, backward compatibility verification, final validation

**Prerequisites**: All user stories (Phase 2-5) complete

**Tasks**:

- [x] T036 [P] Verify backward compatibility: Test GITCOMMIT_* environment variables still work alongside GITSAGE_*, verify GITSAGE_* takes precedence when both set
- [x] T037 [P] Update README.md with complete feature documentation: Add atomic commits section, thinking tag removal note, enhanced prompt quality mention, environment variable reference table
- [x] T038 Run full test suite and format check: `pytest tests/ -v && ruff check . && ruff format .`, verify all tests pass, zero linting errors

**Phase 6 Validation**:
- All tests pass (unit + integration if present)
- Ruff check passes with zero errors
- README.md fully documents new features
- Manual end-to-end test: Stage mixed changes (config + source + tests), verify full workflow

---

## Dependency Graph (User Story Completion Order)

```
Setup (Phase 1)
    ↓
User Story 1 - Renaming (Phase 2) ← **MUST complete first (breaking change)**
    ↓
User Story 2 - Thinking Tags (Phase 3) ← **Critical bug fix**
    ↓
User Story 3 - Enhanced Prompt (Phase 4) ← **Quality improvement**
    ↓
User Story 4 - Atomic Commits (Phase 5) ← **New feature**
    ↓
Polish (Phase 6)
```

**Key Dependencies**:
- **User Story 1 (P1)** is foundational - MUST complete before any other stories (breaking change affects all code)
- **User Story 2 (P2)** should follow US1 - bug fix that affects message quality
- **User Story 3 (P3)** builds on US2 - enhances prompt after tag removal is working
- **User Story 4 (P4)** is independent feature - could technically run after US1, but benefits from US2+US3 quality improvements
- **Phase 6 (Polish)** should wait until all user stories complete

**Recommended Order**: US1 → US2 → US3 → US4 → Polish (sequential, ensures quality at each step)

**Alternative (Faster)**: US1 → US2 → (US3 || US4) → Polish (parallel US3+US4 after critical fixes)

---

## Parallel Execution Opportunities

**Within Phase 2 (US1)**: 5 parallelizable tasks
- After T007-T008 (directory rename), T009-T013 operate on different files

**Within Phase 3 (US2)**: 3 parallelizable tasks
- T014-T015 (tag_parser.py), T018 (test file) can be created in parallel

**Within Phase 4 (US3)**: 4 parallelizable tasks
- T020-T023 all operate independently (prompts.py, validation tests)

**Within Phase 5 (US4)**: 6 parallelizable tasks initially
- T024-T027, T035 operate on different files before sequential logic tasks

**Parallel Execution Benefits**:
- Reduces total implementation time by ~30% with 2-3 parallel workers
- Each parallel task is self-contained and testable independently
- No merge conflicts expected (different files or independent sections)

---

## Task Format Validation

✅ All 38 tasks follow required format:
- [x] Checkbox prefix `- [ ]`
- [x] Sequential Task ID (T001-T038)
- [x] [P] marker for parallelizable tasks (22 tasks)
- [x] [US1], [US2], [US3], [US4] labels for user story tasks (31 tasks)
- [x] Clear description with file paths
- [x] Organized by user story phase

---

## Quick Reference

**MVP Scope** (US1 + US2): Tasks T001-T019 (19 tasks including setup)

**Critical Path** (Breaking Change + Bug Fixes): Tasks T001-T023 (23 tasks through US3)

**Complete Implementation**: Tasks T001-T038 (38 tasks all features)

**First Task**: T001 - Create CHANGELOG.md documenting breaking changes

**Key Milestones**:
- After T013: Application renamed, all imports updated, package installable as "gitsage"
- After T019: Thinking tags removed from LLM output, commit messages clean
- After T023: Enhanced prompt with few-shot examples, improved format quality
- After T035: Atomic commits functional, large changesets split intelligently
- After T038: All features complete, tested, documented, ready for release

---

## Notes

- **Breaking Change**: User Story 1 (renaming) affects all users. Migration documentation critical.
- **Tests**: Unit tests included for all new modules (tag_parser, atomic_commit). Integration tests optional but recommended.
- **Backward Compatibility**: GITCOMMIT_* environment variables maintained alongside GITSAGE_* for smooth migration.
- **Performance**: Tag removal <10ms, diff parsing <100ms per design goals in plan.md.
- **No New Dependencies**: All functionality uses Python stdlib + existing Typer/httpx/pytest.

**Ready for implementation**: Start with T001 and proceed sequentially through user stories, or parallelize within each phase using [P] markers.
