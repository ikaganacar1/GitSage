# Implementation Plan: Atomic Commits CLI Integration

**Branch**: `003-atomic-cli-integration` | **Date**: 2025-12-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-atomic-cli-integration/spec.md`

**Note**: This plan created by `/speckit.plan` command. Research decisions in [research.md](./research.md), data model in [data-model.md](./data-model.md), contracts in [contracts/](./contracts/), integration scenarios in [quickstart.md](./quickstart.md).

## Summary

Integrate atomic commit core logic from `atomic_commit.py` into the main CLI workflow in `main.py`. After retrieving the staged diff, analyze it for size thresholds (>500 lines OR >3 files). For large changesets, display a Rich table showing the proposed commit split, prompt for user acceptance, and execute multiple sequential commits if accepted. For small changesets, preserve the existing single-commit workflow unchanged. This integration is purely additive with zero breaking changes.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**:
- Typer (CLI framework - existing)
- httpx (Ollama client - existing)
- Rich >=13.0.0 (table formatting - NEW, must be added to pyproject.toml)
**Storage**: N/A (stateless CLI tool, no persistence)
**Testing**: pytest (existing test suite with 112 tests)
**Linting**: Ruff (configured in pyproject.toml)
**Target Platform**: Cross-platform CLI (Linux, macOS, Windows)
**Project Type**: CLI Application
**External Services**: Ollama endpoint at http://ollama.ikaganacar.com for commit message generation
**Performance Goals**:
- Diff analysis: <3 seconds for changesets up to 10,000 lines
- Table rendering: <1 second for proposals up to 10 chunks
- User decision time: <10 seconds from proposal display to acceptance/rejection
**Constraints**:
- Zero breaking changes to existing workflow
- Maintain >95% existing commit success rate
- Support terminals with minimum 80-column width
**Scale/Scope**:
- Typical changesets: 1-5 files, 100-1000 lines
- Maximum supported: 100 files, 50,000 lines (performance degradation expected beyond this)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Python 3.11+ Standards**
- [X] All code uses Python 3.11+ syntax and features
- [X] No deprecated Python 3.10- patterns used

**II. PEP 8 & Ruff Compliance**
- [X] Ruff configuration present in pyproject.toml (existing)
- [X] Pre-commit hooks or CI checks configured for Ruff linting (existing)
- [X] Code formatting automated via `ruff format` (existing)

**III. CLI-First Architecture**
- [X] All features expose CLI interface (extends existing gitsage command)
- [X] Commands support --help documentation (existing Typer help text will be extended)
- [X] Output formats: Human-readable (table, text) - JSON not required for this feature
- [X] Exit codes follow POSIX conventions (extends existing: 0=success, 1=no changes, 2=git error, 3=LLM error, 4=user cancelled)
- [X] stdin/stdout/stderr used correctly (stdout for output, stderr for errors, stdin for user input)

**IV. Ollama Integration**
- [X] Ollama endpoint configurable via OLLAMA_ENDPOINT environment variable (existing)
- [X] Default endpoint: http://ollama.ikaganacar.com (existing)
- [X] Connection error handling implemented (existing, preserved)
- [X] Request/response logging for debugging (existing)
- [X] Timeout handling configured (existing, default 30s)

**V. Conventional Commits**
- [X] Commit message format documented (existing - tool generates conventional commits)
- [X] Pre-commit hooks or CI validation for commit message format (existing validation in code)
- [X] Tool generates conventional commit types automatically (feat, fix, chore, etc.)

**Complexity Justification Required?**
- [X] No - implementation straightforward, no architectural complexity
- [ ] Yes - see Complexity Tracking section below

**Justification**: This is a pure integration task - connecting existing atomic_commit.py functions to existing main.py CLI workflow. No new architectural patterns introduced. Single new dependency (Rich) for table display. No database, no new services, no distributed systems. All complexity already resolved in Feature 002.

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

```text
src/gitsage/
├── main.py                    # CLI entry point - MODIFIED (integration point)
├── atomic_commit.py           # Atomic commit logic - EXISTING (import only, no changes)
├── git_ops.py                 # Git operations - EXISTING (no changes)
├── ollama_client.py           # LLM client - EXISTING (no changes)
├── config.py                  # Configuration - EXISTING (no changes)
└── models.py                  # Data models - EXISTING (may add UserResponseAction enum)

tests/unit/
├── test_main.py               # Main CLI tests - MODIFIED (add atomic integration tests)
├── test_atomic_commit.py      # Atomic logic tests - EXISTING (112 tests, no changes)
├── test_git_ops.py            # Git operations tests - EXISTING (no changes)
└── test_ollama_client.py      # LLM client tests - EXISTING (no changes)

tests/integration/
└── test_atomic_cli_flow.py    # NEW (end-to-end atomic commit workflow tests)

pyproject.toml                 # Dependencies - MODIFIED (add rich>=13.0.0)
```

**Structure Decision**: Single-project structure (default). This is a CLI application with no frontend/backend separation. All code lives in `src/gitsage/` with corresponding tests in `tests/`. The atomic commit integration is a modification to the existing main.py CLI entry point, importing functions from the already-completed atomic_commit.py module.

**Files Modified**:
1. `src/gitsage/main.py` - Add atomic detection, table display, user prompt, execution flow
2. `pyproject.toml` - Add Rich library dependency
3. `tests/unit/test_main.py` - Add tests for new CLI integration logic

**Files Created**:
1. `tests/integration/test_atomic_cli_flow.py` - End-to-end workflow tests

**Files Referenced (No Changes)**:
1. `src/gitsage/atomic_commit.py` - Import analyze_diff, split_diff_into_chunks, commit_chunks_sequentially
2. `src/gitsage/git_ops.py` - Import existing git operations (get_staged_diff, etc.)
3. `src/gitsage/ollama_client.py` - Used by commit_chunks_sequentially for message generation

## Complexity Tracking

> No violations - this section intentionally left empty.

**Rationale**: All Constitution principles satisfied. No complexity justification required.

## Implementation Phases

### Phase 0: Setup and Dependency Installation

**Duration**: 15 minutes

**Tasks**:
1. Add `rich>=13.0.0` to pyproject.toml dependencies
2. Run `pip install rich` (or poetry/uv equivalent)
3. Verify Rich import works: `python -c "from rich.table import Table; print('OK')"`
4. Run existing test suite to establish baseline: `pytest tests/`

**Success Criteria**:
- Rich library installed and importable
- All 112 existing tests pass (100% pass rate)
- No dependency conflicts

**Risks**: None (Rich is mature library with minimal dependencies)

---

### Phase 1: Data Model Extensions

**Duration**: 30 minutes

**Tasks**:
1. Add `UserResponseAction` enum to models.py (or create new file)
2. Define enum values: ACCEPT, REJECT
3. Add type hints for new functions
4. Update imports in main.py

**Files Modified**:
- `src/gitsage/models.py` or new `src/gitsage/enums.py`

**Success Criteria**:
- Enum importable and usable
- Type checking passes (if using mypy)
- No circular import issues

**Risks**: Minimal (simple enum definition)

---

### Phase 2: Display Functions (No Git Operations)

**Duration**: 1-2 hours

**Tasks**:
1. Implement `display_split_proposal(proposal, analysis)` function
   - Create Rich Table with 4 columns (Chunk #, Files, Lines, Description)
   - Configure table styling (box borders, bold headers, alignment)
   - Populate rows from proposal.chunks (handle multi-file chunks)
   - Add chunk separators
   - Display header with totals and threshold reason
2. Implement `get_split_acceptance()` function
   - Display prompt "Accept split strategy? (y/n): "
   - Loop until valid input (y/yes/n/no, case-insensitive)
   - Return UserResponseAction.ACCEPT or REJECT
   - Handle EOF (treat as REJECT)
   - Allow KeyboardInterrupt to propagate
3. Implement `display_commit_results(result)` function
   - Success case: show commit hashes with checkmarks
   - Partial failure case: show succeeded chunks, failed chunk, remaining files
   - Use Rich console for color formatting

**Files Modified**:
- `src/gitsage/main.py` (add new functions)

**Testing Strategy**:
- Unit tests for display_split_proposal (mock Console.print, verify table structure)
- Unit tests for get_split_acceptance (mock input(), test all valid/invalid cases)
- Unit tests for display_commit_results (mock Console.print, test success/failure paths)
- Visual manual testing in terminal (run with sample data)

**Success Criteria**:
- Functions defined and tested in isolation
- Table renders correctly in 80-column terminal
- Input validation accepts y/yes/n/no (any case)
- Invalid input re-prompts with error message
- All unit tests pass

**Risks**:
- Rich API changes (mitigated: pin version >=13.0.0)
- Terminal compatibility issues (mitigated: use standard box-drawing characters)

---

### Phase 3: Main Workflow Integration

**Duration**: 1-2 hours

**Tasks**:
1. Import atomic_commit functions at top of main.py:
   ```python
   from gitsage.atomic_commit import (
       analyze_diff,
       split_diff_into_chunks,
       commit_chunks_sequentially
   )
   ```
2. Locate integration point in main() function (after get_staged_diff())
3. Add diff analysis call:
   ```python
   analysis = analyze_diff(diff, file_count, config)
   ```
4. Add threshold branching logic:
   ```python
   if analysis.exceeds_threshold:
       # Atomic commit path
   else:
       # Existing single-commit path (unchanged)
   ```
5. Implement atomic commit path:
   - Call split_diff_into_chunks()
   - Call display_split_proposal()
   - Call get_split_acceptance()
   - If REJECT: print message, exit with code 4
   - If ACCEPT: call commit_chunks_sequentially(), display results
6. Add error handling for atomic path:
   - Wrap analysis in try/except, fallback to single commit on error
   - Wrap split generation in try/except, fallback to single commit on error
   - Handle commit_chunks_sequentially errors (display partial state)

**Files Modified**:
- `src/gitsage/main.py` (modify main() function)

**Testing Strategy**:
- Integration tests with mocked git operations
- Test small changeset (2 files, 100 lines) → no proposal shown
- Test large changeset (5 files, 800 lines) → proposal shown
- Test acceptance path → verify commit_chunks_sequentially called
- Test rejection path → verify exit code 4, no commits
- Test analysis error → verify fallback to single commit
- Run existing test suite to ensure no regressions

**Success Criteria**:
- Small changesets bypass atomic path (no UI change)
- Large changesets display proposal and prompt
- Accept/reject paths work correctly
- Error handling preserves existing behavior
- All existing tests still pass

**Risks**:
- Breaking existing workflow (mitigated: careful branching, extensive testing)
- Import errors (mitigated: verify imports early)

---

### Phase 4: Integration Testing

**Duration**: 1-2 hours

**Tasks**:
1. Create `tests/integration/test_atomic_cli_flow.py`
2. Write end-to-end tests:
   - test_small_changeset_no_proposal: Stage 2 files/100 lines, run CLI, verify single commit
   - test_large_changeset_accept_split: Stage 5 files/800 lines, accept proposal, verify multiple commits
   - test_large_changeset_reject_split: Stage 5 files/800 lines, reject proposal, verify no commits
   - test_invalid_input_handling: Mock invalid inputs, verify re-prompt
   - test_keyboard_interrupt: Mock Ctrl+C, verify exit code 4
   - test_analysis_failure_fallback: Mock analyze_diff error, verify single commit fallback
   - test_partial_commit_failure: Mock chunk 2 failure, verify state message
3. Add regression tests to test_main.py:
   - Verify existing single-commit tests still pass
   - Add atomic-specific unit tests

**Files Created**:
- `tests/integration/test_atomic_cli_flow.py`

**Files Modified**:
- `tests/unit/test_main.py`

**Testing Strategy**:
- Use pytest fixtures for git repo setup
- Mock git operations (git diff, git commit) to avoid real git state changes
- Mock Ollama client to avoid network calls
- Mock user input for acceptance tests
- Use subprocess to test actual CLI invocation (if applicable)

**Success Criteria**:
- All integration tests pass
- All existing unit tests still pass (100%)
- Code coverage >80% for new code
- No flaky tests

**Risks**:
- Test setup complexity (mitigated: reuse existing fixtures)
- Mocking challenges (mitigated: design functions for testability)

---

### Phase 5: Documentation and Polishing

**Duration**: 1 hour

**Tasks**:
1. Update README.md with atomic commit feature description
2. Update CLI help text (Typer docstrings)
3. Add inline code comments for complex logic
4. Run ruff check and ruff format
5. Run full test suite one final time
6. Manual smoke testing:
   - Test in real repo with real changes
   - Test in narrow terminal (80 columns)
   - Test in wide terminal (120 columns)
   - Test with long file paths
   - Test with many files (10+)

**Files Modified**:
- README.md (add atomic commits section)
- `src/gitsage/main.py` (add/improve docstrings)

**Success Criteria**:
- Documentation clear and accurate
- Code passes Ruff checks
- All tests pass
- Manual testing reveals no UI issues

**Risks**: None (polish phase)

---

## Phase Dependencies

```
Phase 0 (Setup)
    ↓
Phase 1 (Data Model)
    ↓
Phase 2 (Display Functions) ←─┐
    ↓                           │
Phase 3 (Main Integration) ────┘
    ↓
Phase 4 (Integration Testing)
    ↓
Phase 5 (Documentation)
```

**Critical Path**: Phase 0 → 1 → 2 → 3 → 4 → 5 (sequential)
**Parallelization Opportunities**: None (each phase depends on previous)

---

## Risk Assessment

### High-Priority Risks

**Risk 1: Breaking Existing Workflow**
- **Probability**: Medium
- **Impact**: High (would fail SC-006: maintain >95% success rate)
- **Mitigation**:
  - Extensive regression testing (run all 112 existing tests)
  - Small changeset bypass (no code change for <500 lines)
  - Careful branching logic (if/else with no shared state mutations)
  - Manual testing with real repos before merge
- **Contingency**: Revert integration, debug in isolation, re-merge

**Risk 2: Rich Library Compatibility Issues**
- **Probability**: Low
- **Impact**: Medium (table display broken)
- **Mitigation**:
  - Pin version: `rich>=13.0.0,<14.0.0`
  - Test on multiple platforms (Linux, macOS, Windows)
  - Fallback to plain text if Rich unavailable (future enhancement)
- **Contingency**: Use alternative table library (tabulate) or manual formatting

---

### Medium-Priority Risks

**Risk 3: User Confusion from New UI**
- **Probability**: Medium
- **Impact**: Low (user can reject and proceed manually)
- **Mitigation**:
  - Clear proposal header explaining threshold
  - Explicit acceptance prompt
  - Documentation with examples
  - Escape hatch (reject option)
- **Contingency**: Add --no-atomic flag to disable feature

**Risk 4: Terminal Width Issues**
- **Probability**: Low
- **Impact**: Low (table display garbled)
- **Mitigation**:
  - Test in 80-column terminal (minimum)
  - Rich handles wrapping automatically
  - Set max widths on columns
- **Contingency**: Document minimum terminal width requirement

---

### Low-Priority Risks

**Risk 5: Import Errors from Circular Dependencies**
- **Probability**: Very Low
- **Impact**: High (code won't run)
- **Mitigation**:
  - Verify import structure early (Phase 1)
  - atomic_commit.py already isolated (no imports from main.py)
  - Use absolute imports
- **Contingency**: Refactor imports, extract shared code to utils

**Risk 6: Performance Degradation for Large Changesets**
- **Probability**: Low
- **Impact**: Low (slower but functional)
- **Mitigation**:
  - analyze_diff() already tested with large diffs (Feature 002)
  - Table rendering is O(n) in chunks (typically <10 chunks)
  - LLM calls dominate latency (not new overhead)
- **Contingency**: Add progress indicator for large changesets

---

## Success Metrics

**Definition of Done**:
1. All 7 success criteria from spec.md validated
2. All 12 functional requirements implemented
3. Zero breaking changes (backward compatibility 100%)
4. All existing tests pass (100% pass rate)
5. New integration tests pass (100% pass rate)
6. Code passes Ruff linting (zero warnings)
7. Manual testing successful on Linux (primary platform)
8. Documentation updated (README.md, docstrings)

**Validation Checklist**:
- [ ] SC-001: Users can view proposal and decide in <10 seconds ✓ (manual timing)
- [ ] SC-002: 100% of small changesets use existing workflow ✓ (automated test)
- [ ] SC-003: 100% of large changesets show proposal ✓ (automated test)
- [ ] SC-004: Atomic workflow completes in <30 seconds for 3-chunk split ✓ (manual timing)
- [ ] SC-005: No text truncation in table ✓ (visual inspection)
- [ ] SC-006: Maintain >95% existing commit success rate ✓ (regression test suite)
- [ ] SC-007: Error messages show current state ✓ (error scenario tests)

**Acceptance Criteria**:
- All 3 user stories have passing acceptance scenario tests
- Edge cases handled (Ctrl+C, EOF, errors, binary files)
- Code reviewed by second engineer (if team workflow requires)
- Feature merged to main branch
- Release notes drafted

---

## Rollback Plan

**If Feature Must Be Reverted**:

1. **Identify Revert Point**: Last commit before Phase 3 (main integration)
2. **Revert Steps**:
   ```bash
   git revert <integration-commit-hash>
   git revert <dependency-commit-hash>  # Remove Rich from pyproject.toml
   ```
3. **Verify Rollback**:
   - Run full test suite → expect 112 tests pass
   - Test single-commit workflow → expect original behavior
   - Check pyproject.toml → Rich dependency removed
4. **Communication**:
   - Notify team of revert
   - File issue with failure details
   - Plan fix and re-integration

**Partial Rollback** (if only display broken):
- Keep Phase 3 integration logic
- Replace `display_split_proposal()` with plain text fallback
- Remove Rich dependency
- User experience degraded but functional

---

## Future Enhancements (Out of Scope)

**Not included in this feature, consider for future iterations**:

1. **Interactive Chunk Editing**: Allow user to modify chunk groupings before committing
2. **Chunk Reordering**: Let user change commit order
3. **Custom Chunk Descriptions**: Override LLM-generated descriptions
4. **Dry Run Mode**: `gitsage --dry-run` to preview split without committing
5. **JSON Output Mode**: `gitsage --json` for scripting/automation
6. **Configuration Overrides**: CLI flags `--atomic-lines N` and `--atomic-files N`
7. **Progress Indicators**: Show LLM progress for each chunk message generation
8. **Commit Message Preview**: Show all messages before starting commits
9. **Undo Last Atomic Sequence**: `gitsage undo-atomic` to revert last N commits
10. **Smart Chunk Naming**: Automatically detect feature type per chunk (feat vs fix vs chore)

---

## Reference Documentation

**Planning Artifacts**:
- [Specification](./spec.md) - User stories, requirements, success criteria
- [Research Decisions](./research.md) - Technical decisions and rationale
- [Data Model](./data-model.md) - Entity definitions and relationships
- [Contracts](./contracts/) - API contracts and behavior specifications
- [Quickstart Guide](./quickstart.md) - Integration scenarios and examples

**External References**:
- [Rich Library Documentation](https://rich.readthedocs.io/)
- [Typer Documentation](https://typer.tiangolo.com/)
- [Feature 002: Atomic Commits Core Logic](../002-gitsage-refactor-atomics/spec.md)
- [Project Constitution](../../.specify/memory/constitution.md)

**Code References**:
- `src/gitsage/atomic_commit.py` - Core atomic commit logic (completed in Feature 002)
- `src/gitsage/main.py` - CLI entry point (integration target)
- `tests/unit/test_atomic_commit.py` - 112 tests validating core logic

---

## Notes

**Implementation Strategy**: This is a low-risk integration task. The heavy lifting (diff analysis, chunk splitting, sequential commits) was completed and tested in Feature 002. This feature is purely about connecting that logic to the user-facing CLI workflow.

**Key Insight**: By using threshold-based routing (if exceeds_threshold → atomic path, else → existing path), we achieve zero breaking changes. Small changesets never execute new code, preserving existing behavior perfectly.

**Testing Philosophy**: Extensive regression testing is critical. We must verify that 100% of existing functionality works unchanged. New functionality is additive and opt-in (only activates for large changesets).

**User Experience Priority**: The proposal display and acceptance prompt must be crystal clear. Users need to understand what will happen if they accept. The table format, with chunk breakdowns and descriptions, provides transparency and builds trust.
