---

description: "Task list for Atomic Commits CLI Integration"
---

# Tasks: Atomic Commits CLI Integration

**Input**: Design documents from `/specs/003-atomic-cli-integration/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Tests are included as this is a critical integration requiring validation of backward compatibility and new workflows.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project structure**: `src/gitsage/`, `tests/unit/`, `tests/integration/`
- All paths relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [X] T001 Add Rich library dependency (rich>=13.0.0) to pyproject.toml
- [X] T002 Install dependencies via pip/poetry/uv
- [X] T003 Verify Rich library import works (python -c "from rich.table import Table; print('OK')")
- [X] T004 Run existing test suite to establish baseline (pytest tests/ - expect 112 tests pass)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Create UserResponseAction enum in src/gitsage/models.py (values: ACCEPT, REJECT)
- [X] T006 [P] Add imports for atomic_commit functions at top of src/gitsage/main.py (analyze_diff, split_diff_into_chunks, commit_chunks_sequentially)
- [X] T007 [P] Add Rich library imports in src/gitsage/main.py (from rich.console import Console; from rich.table import Table; from rich import box)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Small Changeset Workflow (Priority: P1) 🎯 MVP

**Goal**: Preserve existing single-commit workflow for small changesets (≤500 lines, ≤3 files) with zero breaking changes. This is the most common use case (80-90% of commits).

**Independent Test**: Stage 2 files with 100 lines total, run gitsage, verify single commit message generated without atomic split UI displayed. Existing workflow completely unchanged.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T008 [P] [US1] Create test_small_changeset_workflow in tests/integration/test_atomic_cli_flow.py - test staging 2 files/100 lines, verify no proposal UI shown, single commit created
- [X] T009 [P] [US1] Create test_analyze_diff_below_threshold in tests/unit/test_main.py - test analyze_diff returns exceeds_threshold=False for small changesets
- [X] T010 [P] [US1] Create test_existing_workflow_preserved in tests/unit/test_main.py - verify existing single-commit path unchanged when threshold not exceeded

### Implementation for User Story 1

- [X] T011 [US1] Add diff analysis call in main() function after get_staged_diff() - call analyze_diff(diff, file_count, config) and store result
- [X] T012 [US1] Add threshold branching logic - if analysis.exceeds_threshold == False, continue to existing single-commit path (no code changes to existing path)
- [X] T013 [US1] Add error handling for analyze_diff() failure - wrap in try/except, fallback to single-commit workflow on exception with warning message
- [X] T014 [US1] Verify all 112 existing tests still pass - run pytest tests/unit/test_atomic_commit.py and other existing test files
- [X] T015 [US1] Manual test with real git repo - stage 2 files with 100 lines, run gitsage, verify no atomic UI shown

**Checkpoint**: User Story 1 complete - small changesets work exactly as before, zero breaking changes validated

---

## Phase 4: User Story 2 - Atomic Split Proposal Display (Priority: P1)

**Goal**: When large changeset detected (>500 lines OR >3 files), display formatted Rich table showing proposed commit split with chunk breakdown, files, line counts, and rationale.

**Independent Test**: Stage 5 files with 800 lines total, run gitsage, verify formatted table displays with columns: Chunk #, Files, Lines, Description. Proposal clearly shows grouping strategy.

### Tests for User Story 2

- [X] T016 [P] [US2] Create test_display_split_proposal in tests/unit/test_main.py - mock Console.print, verify table structure with 4 columns, correct data from proposal
- [X] T017 [P] [US2] Create test_large_changeset_shows_proposal in tests/integration/test_atomic_cli_flow.py - stage 5 files/800 lines, verify proposal table displayed before prompt
- [X] T018 [P] [US2] Create test_multi_file_chunk_display in tests/unit/test_main.py - verify chunks with multiple files show continuation rows with blank cells

### Implementation for User Story 2

- [X] T019 [P] [US2] Implement display_split_proposal() function in src/gitsage/main.py - create Rich Console and Table instances
- [X] T020 [US2] Add table configuration in display_split_proposal() - box=box.ROUNDED, header_style="bold cyan", 4 columns (Chunk #, Files, Lines, Description)
- [X] T021 [US2] Add column definitions - Chunk # (center, width=9), Files (left, max_width=50), Lines (right, width=8), Description (left, max_width=40)
- [X] T022 [US2] Implement header display before table - show emoji, totals, threshold reason from analysis
- [X] T023 [US2] Implement row population logic - iterate chunks, handle single-file (1 row) and multi-file (multiple rows with blank cells) chunks
- [X] T024 [US2] Add chunk separators between chunks - use table.add_section() after each chunk except last
- [X] T025 [US2] Add display_split_proposal() call in main() atomic path - call after split_diff_into_chunks(), before user prompt
- [X] T026 [US2] Test table rendering in 80-column terminal - verify no truncation, text wraps correctly
- [X] T027 [US2] Manual test with long file paths - verify paths wrap at max_width=50 without breaking table layout

**Checkpoint**: User Story 2 complete - large changesets display clear, formatted proposal table

---

## Phase 5: User Story 3 - Split Strategy Acceptance (Priority: P1)

**Goal**: After viewing proposal, user can accept (y/yes) to execute atomic commits, or reject (n/no) to exit without committing. Acceptance triggers commit_chunks_sequentially() with result display.

**Independent Test**: Stage large changeset, view proposal, respond "yes" to prompt, verify multiple commits created sequentially with commit hashes displayed. Test rejection path preserves staged changes.

### Tests for User Story 3

- [X] T028 [P] [US3] Create test_get_split_acceptance_valid_inputs in tests/unit/test_main.py - test y/yes/Y/YES return ACCEPT, n/no/N/NO return REJECT
- [X] T029 [P] [US3] Create test_get_split_acceptance_invalid_input in tests/unit/test_main.py - test invalid input re-prompts with error message
- [X] T030 [P] [US3] Create test_get_split_acceptance_eof in tests/unit/test_main.py - test EOFError returns REJECT
- [X] T031 [P] [US3] Create test_get_split_acceptance_keyboard_interrupt in tests/unit/test_main.py - test KeyboardInterrupt propagates (not caught)
- [X] T032 [P] [US3] Create test_accept_split_creates_commits in tests/integration/test_atomic_cli_flow.py - mock user input "yes", verify commit_chunks_sequentially called, multiple commits created
- [X] T033 [P] [US3] Create test_reject_split_exits_gracefully in tests/integration/test_atomic_cli_flow.py - mock user input "no", verify exit code 4, no commits, staged changes preserved
- [X] T034 [P] [US3] Create test_display_commit_results_success in tests/unit/test_main.py - mock Console.print, verify commit hashes displayed with checkmarks
- [X] T035 [P] [US3] Create test_display_commit_results_partial_failure in tests/unit/test_main.py - verify partial success shows succeeded chunks, failed chunk, remaining files

### Implementation for User Story 3

- [X] T036 [P] [US3] Implement get_split_acceptance() function in src/gitsage/main.py - infinite loop with input() prompt "Accept split strategy? (y/n): "
- [X] T037 [US3] Add input validation in get_split_acceptance() - strip, lowercase, check if in ["y", "yes"] → ACCEPT, ["n", "no"] → REJECT
- [X] T038 [US3] Add invalid input handling in get_split_acceptance() - print error "Invalid input. Please enter 'y' or 'n'.", loop continues
- [X] T039 [US3] Add EOF handling in get_split_acceptance() - catch EOFError, print message, return REJECT
- [X] T040 [US3] Add KeyboardInterrupt handling in get_split_acceptance() - allow to propagate (don't catch)
- [X] T041 [P] [US3] Implement display_commit_results() function in src/gitsage/main.py - handle success case (show commit hashes with checkmarks)
- [X] T042 [US3] Add partial failure display in display_commit_results() - show succeeded chunks, failed chunk with error, remaining files list
- [X] T043 [US3] Add get_split_acceptance() call in main() atomic path - call after display_split_proposal()
- [X] T044 [US3] Add rejection handling in main() - if response == REJECT, print message, exit with code 4, staged changes preserved
- [X] T045 [US3] Add acceptance path in main() - if response == ACCEPT, call commit_chunks_sequentially(proposal.chunks, client, config)
- [X] T046 [US3] Add error handling for commit_chunks_sequentially() - catch RuntimeError, display partial state via display_commit_results()
- [X] T047 [US3] Add display_commit_results() call in main() - call after commit_chunks_sequentially() completes (success or partial failure)
- [X] T048 [US3] Add split generation error handling in main() - wrap split_diff_into_chunks() in try/except, fallback to single commit on error
- [X] T049 [US3] Manual test acceptance path - stage 5 files/800 lines, accept proposal, verify 3+ commits created with hashes shown
- [X] T050 [US3] Manual test rejection path - stage 5 files/800 lines, reject proposal, verify exit code 4, git status shows staged files unchanged
- [X] T051 [US3] Manual test Ctrl+C handling - during prompt, press Ctrl+C, verify graceful exit with message

**Checkpoint**: User Story 3 complete - full atomic commit workflow functional (detect → propose → accept/reject → execute → display results)

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T052 [P] Add docstrings to new functions in src/gitsage/main.py (display_split_proposal, get_split_acceptance, display_commit_results)
- [X] T053 [P] Update CLI help text in src/gitsage/main.py - extend Typer app description to mention atomic commit detection
- [X] T054 Run full regression test suite - pytest tests/ - expect 112 existing + new integration tests all pass (>120 total)
- [X] T055 Verify Ruff compliance across all modified code - ruff check src/gitsage/main.py && ruff format src/gitsage/main.py
- [X] T056 Manual smoke test in real repository - test with actual code changes, verify UI readable, workflow smooth
- [X] T057 Test in narrow terminal (80 columns) - verify table renders correctly, no text truncation
- [X] T058 Test in wide terminal (120+ columns) - verify table doesn't over-expand, maintains readable width
- [X] T059 Test with very long file paths (>50 chars) - verify Rich wraps paths correctly at max_width
- [X] T060 Test with many files (10+ files) - verify table remains readable, performance acceptable
- [X] T061 [P] Update README.md with atomic commits section - document feature, thresholds (500 lines, 3 files), acceptance workflow
- [X] T062 [P] Add inline comments for complex branching logic in main() - explain threshold detection flow, error fallbacks
- [X] T063 Validate backward compatibility - run existing workflow tests, verify 100% pass rate, no behavior changes for small changesets
- [X] T064 Final validation against success criteria from spec.md - verify SC-001 through SC-007 all met

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User Story 1: Foundational → US1 (tests first, then implementation)
  - User Story 2: US1 complete → US2 (builds on branching logic from US1)
  - User Story 3: US2 complete → US3 (needs proposal display from US2)
- **Polish (Phase 6)**: Depends on all user stories complete

### User Story Dependencies

**IMPORTANT**: User Stories 1, 2, and 3 must be completed sequentially in this feature:

- **User Story 1 (P1)**: Adds threshold detection and branching - MUST complete first
- **User Story 2 (P1)**: Adds proposal display in atomic path - depends on US1 branching logic
- **User Story 3 (P1)**: Adds acceptance and execution - depends on US2 proposal display

**Rationale**: Unlike typical features where stories are independent, this is a single workflow with three sequential stages: (1) detect threshold, (2) show proposal, (3) get acceptance and execute. Each stage depends on the previous.

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Implementation tasks follow test tasks
- Manual testing validates automated tests
- Story complete before moving to next

### Parallel Opportunities

**Phase 1 (Setup)**: No parallelization (4 sequential dependency tasks)

**Phase 2 (Foundational)**:
- T006 [P] and T007 [P] can run in parallel (different imports)

**Phase 3 (User Story 1)**:
- T008 [P], T009 [P], T010 [P] tests can run in parallel (different test files/functions)

**Phase 4 (User Story 2)**:
- T016 [P], T017 [P], T018 [P] tests can run in parallel
- T019 [P] can start in parallel with tests (function creation)

**Phase 5 (User Story 3)**:
- T028 [P] through T035 [P] tests can run in parallel (8 test tasks)
- T036 [P] and T041 [P] can run in parallel (independent function implementations)

**Phase 6 (Polish)**:
- T052 [P], T053 [P], T061 [P], T062 [P] documentation tasks can run in parallel

---

## Parallel Example: User Story 3 Tests

```bash
# Launch all tests for User Story 3 together:
Task T028: "test_get_split_acceptance_valid_inputs in tests/unit/test_main.py"
Task T029: "test_get_split_acceptance_invalid_input in tests/unit/test_main.py"
Task T030: "test_get_split_acceptance_eof in tests/unit/test_main.py"
Task T031: "test_get_split_acceptance_keyboard_interrupt in tests/unit/test_main.py"
Task T032: "test_accept_split_creates_commits in tests/integration/test_atomic_cli_flow.py"
Task T033: "test_reject_split_exits_gracefully in tests/integration/test_atomic_cli_flow.py"
Task T034: "test_display_commit_results_success in tests/unit/test_main.py"
Task T035: "test_display_commit_results_partial_failure in tests/unit/test_main.py"

# Then launch independent function implementations in parallel:
Task T036: "get_split_acceptance() function in src/gitsage/main.py"
Task T041: "display_commit_results() function in src/gitsage/main.py"
```

---

## Parallel Example: Phase 6 Documentation

```bash
# Launch all documentation tasks together:
Task T052: "Add docstrings to new functions"
Task T053: "Update CLI help text"
Task T061: "Update README.md with atomic commits section"
Task T062: "Add inline comments for complex branching logic"
```

---

## Implementation Strategy

### MVP First (All Three User Stories Required)

**NOTE**: Unlike typical features, all three user stories are P1 and form a single cohesive workflow. The MVP is the complete atomic commit integration.

1. Complete Phase 1: Setup (add Rich library)
2. Complete Phase 2: Foundational (enums, imports)
3. Complete Phase 3: User Story 1 (threshold detection, preserve existing workflow)
4. Complete Phase 4: User Story 2 (proposal display)
5. Complete Phase 5: User Story 3 (acceptance and execution)
6. **VALIDATE**: Test complete atomic workflow end-to-end
7. Complete Phase 6: Polish (documentation, final testing)

### Validation Checkpoints

**After User Story 1**: Verify small changesets work exactly as before (backward compatibility)
**After User Story 2**: Verify large changesets show formatted proposal table
**After User Story 3**: Verify complete workflow: detect → propose → accept → execute → display results

### Incremental Delivery

Each user story checkpoint provides validation opportunity:
- **US1 Complete**: Safe to merge - no new user-visible features, only threshold detection plumbing
- **US2 Complete**: Informational only - proposal displays but no action taken
- **US3 Complete**: Full feature operational - can accept/reject and execute atomic commits

---

## Notes

- [P] tasks = different files/functions, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Tests written FIRST, must FAIL before implementation (TDD approach)
- This feature requires sequential user story completion (US1 → US2 → US3) due to workflow dependencies
- All 112 existing tests MUST pass after every phase to ensure backward compatibility
- Manual testing critical for UI validation (table rendering, terminal compatibility)
- Exit codes: 0=success, 1=no changes, 2=git error, 3=LLM error, 4=user cancelled (new)
- Rich library version pinned: >=13.0.0 for stability
- Commit after each task or logical group with conventional commit messages
