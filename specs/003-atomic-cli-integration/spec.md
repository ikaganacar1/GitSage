# Feature Specification: Atomic Commits CLI Integration

**Feature Branch**: `003-atomic-cli-integration`
**Created**: 2025-12-18
**Status**: Draft
**Input**: User description: "Finish Feature 002: Atomic Commits CLI Integration. Context: The core logic in 'atomic_commit.py' is DONE and tested. Goal: Refactor 'main.py' to use this logic. Requirements: 1. In 'main.py', after getting the diff, call 'analyze_diff()'. 2. If the diff is 'Atomic', proceed as normal. 3. If the diff requires splitting, pause and show a Rich UI table of the proposed split (Files, Lines, Reason). 4. Ask user: 'Accept Split Strategy? (y/n)'. 5. If yes, call 'commit_chunks_sequentially()'. 6. Do NOT rewrite 'atomic_commit.py'; only import and use it."

## User Scenarios & Testing

### User Story 1 - Small Changeset Workflow (Priority: P1)

When a developer stages a small changeset (≤500 lines, ≤3 files), the tool automatically proceeds with a single commit without presenting atomic split options, maintaining the existing user experience.

**Why this priority**: This is the most common use case (80-90% of commits). Maintaining existing workflow ensures no regression in user experience for the majority of commits.

**Independent Test**: Can be fully tested by staging 2 files with 100 lines total, running the tool, and verifying it generates a single commit message without showing split UI. Delivers immediate value by preserving existing functionality.

**Acceptance Scenarios**:

1. **Given** user has staged 2 files with 200 lines total, **When** user runs the commit tool, **Then** tool analyzes the diff, determines no split needed, and proceeds directly to commit message generation
2. **Given** user has staged 1 file with 50 lines, **When** user runs the commit tool, **Then** tool skips atomic split analysis and generates commit message immediately
3. **Given** user has no staged changes, **When** user runs the commit tool, **Then** tool displays "No staged changes" message before any analysis

---

### User Story 2 - Atomic Split Proposal Display (Priority: P1)

When a developer stages a large changeset (>500 lines OR >3 files), the tool detects this, analyzes the changes, and displays a clear proposal showing how the changes would be split into logical atomic commits.

**Why this priority**: Core value proposition of atomic commits. Without this, users cannot see or understand the proposed split strategy. Must work for feature to be usable.

**Independent Test**: Can be fully tested by staging 5 files with 800 lines total, running the tool, and verifying a formatted table displays showing: chunk breakdown, files per chunk, line counts, and split rationale. Delivers value by making large changesets manageable.

**Acceptance Scenarios**:

1. **Given** user has staged 5 files with 800 lines total, **When** user runs the commit tool, **Then** tool detects threshold exceeded, analyzes diff, splits into chunks, and displays a table showing: chunk number, files included, line count per chunk, and overall split reason
2. **Given** user has staged 4 files (under line threshold but over file threshold), **When** user runs the commit tool, **Then** tool displays split proposal with chunks grouped by: config files separate, source+test pairs together, and logical directory cohesion
3. **Given** large changeset with 10 files, **When** tool generates split proposal, **Then** each chunk in the table shows specific files (not just count) so user can review what will be committed together

---

### User Story 3 - Split Strategy Acceptance (Priority: P1)

After viewing the split proposal, the developer can accept the strategy, causing the tool to execute multiple sequential commits automatically, or reject it to cancel the operation and keep changes staged.

**Why this priority**: Without user acceptance workflow, the split proposal is just informational. This closes the loop and enables the actual atomic commit functionality. Critical path feature.

**Independent Test**: Can be fully tested by staging large changeset, viewing split proposal, responding "yes" to acceptance prompt, and verifying multiple commits are created sequentially with appropriate messages. Delivers complete atomic commit experience.

**Acceptance Scenarios**:

1. **Given** user sees split proposal with 3 chunks, **When** user responds "yes" to "Accept Split Strategy?", **Then** tool commits chunk 1, then chunk 2, then chunk 3 sequentially, generating appropriate commit message for each
2. **Given** user sees split proposal with 3 chunks, **When** user responds "no" to "Accept Split Strategy?", **Then** tool exits without committing, all changes remain staged, user can modify or commit manually
3. **Given** user accepts split strategy, **When** committing chunk 2 of 3, **Then** chunks 1's files are already committed, chunk 2's files are isolated in staging area, chunk 3's files remain staged for next iteration
4. **Given** user accepts split and error occurs during chunk 2 commit, **When** error is detected, **Then** chunk 1 remains committed, chunk 2 changes stay staged, user receives clear error message explaining state

---

### Edge Cases

- What happens when user has merge conflicts in staged files?
- How does system handle when git staging operations fail (permissions, corrupted repo)?
- What if user interrupts (Ctrl+C) during multi-chunk commit sequence?
- How does tool behave with binary files or very large files (>10MB) in diff?
- What happens if LLM service is unavailable during chunk commit sequence (after user accepted split)?
- How does tool handle commits with no message body (LLM returns only summary line)?

## Requirements

### Functional Requirements

- **FR-001**: System MUST call analyze_diff() immediately after retrieving staged diff and before generating commit message
- **FR-002**: System MUST check DiffAnalysis.exceeds_threshold flag to determine if atomic split workflow should activate
- **FR-003**: System MUST display split proposal in a formatted table showing: chunk number, files per chunk, line count per chunk, and split rationale
- **FR-004**: System MUST prompt user with clear question "Accept Split Strategy? (y/n)" after displaying proposal
- **FR-005**: System MUST call commit_chunks_sequentially() only when user responds affirmatively to acceptance prompt
- **FR-006**: System MUST proceed with existing single-commit workflow when DiffAnalysis.exceeds_threshold is False
- **FR-007**: System MUST import atomic_commit module functions (analyze_diff, split_diff_into_chunks, commit_chunks_sequentially) without modifying atomic_commit.py
- **FR-008**: System MUST pass Configuration object with atomic thresholds (atomic_threshold_lines, atomic_threshold_files) to analysis functions
- **FR-009**: System MUST display total files, total lines, and threshold reason in split proposal header
- **FR-010**: System MUST handle negative responses ("no", "n") to acceptance prompt by exiting gracefully without committing
- **FR-011**: System MUST display commit hashes returned by commit_chunks_sequentially() so user can verify commits were created
- **FR-012**: System MUST preserve existing error handling for git operations (no staged changes, git not found, etc.)

### Key Entities

- **Split Proposal Display**: Visual representation showing chunk breakdown (chunk ID, file list, line count, description) formatted in a table with clear headers and alignment
- **User Response**: Captured input from acceptance prompt, validated as yes/no/y/n (case-insensitive), determines whether to proceed with split execution
- **Commit Sequence Result**: List of commit hashes and status messages returned after executing atomic commits, displayed to user for verification

## Success Criteria

### Measurable Outcomes

- **SC-001**: Users can view split proposal and make acceptance decision in under 10 seconds
- **SC-002**: System correctly routes 100% of small changesets (<500 lines, ≤3 files) through existing single-commit workflow without displaying split UI
- **SC-003**: System correctly detects and proposes splits for 100% of large changesets meeting threshold criteria (>500 lines OR >3 files)
- **SC-004**: Users can complete atomic commit workflow (view proposal → accept → verify commits) in under 30 seconds for typical 3-chunk split
- **SC-005**: Split proposal table displays all required information (files, lines, reason) in readable format without text truncation
- **SC-006**: System maintains existing commit success rate (>95%) for small changesets after integration
- **SC-007**: Error messages clearly indicate current state (which chunks committed, what remains staged) when failures occur during split execution

## Assumptions

- Rich library (or equivalent table formatting capability) is available for displaying formatted tables in terminal
- User terminal supports ANSI colors and formatting for improved table readability
- commit_chunks_sequentially() function handles all git staging operations internally (caller doesn't need to manage staging)
- Existing Configuration object is accessible in main.py scope and includes atomic threshold values
- Error handling in commit_chunks_sequentially() provides sufficient detail for user-facing error messages
- User acceptance prompt can use standard input (input() or similar) and doesn't require complex readline handling
