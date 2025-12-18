# Feature Specification: GitSage Refactor and Atomic Commits

**Feature Branch**: `002-gitsage-refactor-atomics`
**Created**: 2025-12-18
**Status**: Draft
**Input**: User description: "Major Refactor and Feature Update: 1. RENAME: Rename the entire application and module from 'gitcommit' to 'gitsage'. Update pyproject.toml and all imports. 2. BUG FIX (Thinking Tags): The LLM output often contains '<think>...</think>' tags. You must implement a parsing layer to strip these tags entirely before validating the message. 3. BUG FIX (Strict Formats): The models are failing to use 'feat:', 'fix:' prefixes. Update the System Prompt to be much stricter about Conventional Commits. Consider providing few-shot examples in the prompt. 4. NEW FEATURE (Atomic Commits): If a diff is very large (e.g., > 500 lines or > 3 files), the system should NOT make one commit. Instead, it should attempt to split the diff into logical chunks and propose multiple 'Atomic Commits' sequentially."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Application Renaming (Priority: P1)

As a user of the tool, I want the application to be renamed from "gitcommit" to "gitsage" so that the branding is consistent and the tool has a more meaningful name. All commands, imports, and documentation should reflect this new name.

**Why this priority**: This is a breaking change that affects all users and must be completed before any other changes can be released. It establishes the new identity for the tool.

**Independent Test**: Can be fully tested by installing the renamed package and verifying all commands work with the new name "gitsage" instead of "gitcommit".

**Acceptance Scenarios**:

1. **Given** the application is installed, **When** a user runs `gitsage` command, **Then** the tool executes successfully
2. **Given** the package is imported in Python, **When** using `import gitsage`, **Then** all modules are accessible under the new name
3. **Given** the package metadata, **When** checking package name in pyproject.toml, **Then** it shows "gitsage" not "gitcommit"

---

### User Story 2 - Clean LLM Output Parsing (Priority: P2)

As a user generating commit messages, I want thinking tags to be automatically stripped from LLM output so that my commit messages are clean and professional without XML-like artifacts.

**Why this priority**: This is a critical bug fix that affects message quality. Some LLM models output reasoning tags that pollute the final commit message. This must be fixed before users encounter corrupted commits.

**Independent Test**: Can be tested by mocking LLM responses with `<think>` tags and verifying they are completely removed before validation.

**Acceptance Scenarios**:

1. **Given** LLM generates message with `<think>reasoning here</think>actual message`, **When** parsing the response, **Then** only "actual message" is retained
2. **Given** LLM generates message with multiple thinking blocks, **When** parsing the response, **Then** all thinking tags and content are completely removed
3. **Given** LLM generates clean message without thinking tags, **When** parsing the response, **Then** message is unchanged

---

### User Story 3 - Strict Conventional Commit Enforcement (Priority: P3)

As a user, I want the LLM to consistently generate properly formatted Conventional Commit messages so that my commit history follows the standard format without manual corrections.

**Why this priority**: This improves the quality of generated messages but doesn't block core functionality. Users can still edit improperly formatted messages.

**Independent Test**: Can be tested by generating multiple commit messages and measuring the percentage that correctly use standard prefixes (feat:, fix:, docs:, etc.).

**Acceptance Scenarios**:

1. **Given** a feature addition in the diff, **When** LLM generates message, **Then** it starts with "feat:" prefix
2. **Given** a bug fix in the diff, **When** LLM generates message, **Then** it starts with "fix:" prefix
3. **Given** documentation changes in the diff, **When** LLM generates message, **Then** it starts with "docs:" prefix
4. **Given** the system prompt, **When** requesting message generation, **Then** few-shot examples are included showing correct format

---

### User Story 4 - Atomic Commits for Large Changes (Priority: P4)

As a user with large changesets, I want the tool to automatically propose splitting my changes into multiple logical commits so that my git history remains atomic and reviewable rather than having monolithic commits.

**Why this priority**: This is a new advanced feature that significantly enhances the tool's value proposition but is not essential for basic functionality. It requires complex logic to analyze and split diffs intelligently.

**Independent Test**: Can be tested by staging large changes (>500 lines or >3 files) and verifying the tool proposes multiple commit opportunities organized by logical grouping.

**Acceptance Scenarios**:

1. **Given** staged changes exceed 500 lines, **When** running the tool, **Then** system analyzes diff and proposes multiple atomic commits
2. **Given** staged changes span more than 3 files, **When** running the tool, **Then** system groups related files into logical commit chunks
3. **Given** multiple atomic commits are proposed, **When** user confirms first commit, **Then** remaining changes stay staged for subsequent commits
4. **Given** proposed atomic commits, **When** user reviews breakdown, **Then** each commit represents a single logical change (feature, fix, or refactor)
5. **Given** atomic commit mode is active, **When** user rejects a proposed split, **Then** option to commit all changes as one is available

---

### Edge Cases

- What happens when LLM output contains nested thinking tags (`<think><think>...</think></think>`)?
- What happens when thinking tags are malformed (e.g., `<think>content` without closing tag)?
- What happens when diff is too large to analyze for atomic splits (>10,000 lines)?
- What happens when atomic split logic cannot identify clear logical groupings?
- What happens when user manually wants to bypass atomic splitting for large diffs?
- What happens when rename/refactor breaks existing user scripts or aliases using "gitcommit" command?

## Requirements *(mandatory)*

### Functional Requirements

**Application Renaming (User Story 1)**:
- **FR-001**: System MUST rename package from "gitcommit" to "gitsage" in all package metadata
- **FR-002**: System MUST update CLI entry point from "gitcommit" command to "gitsage" command
- **FR-003**: System MUST rename all Python modules from gitcommit.* to gitsage.*
- **FR-004**: System MUST update all import statements to use new "gitsage" module name
- **FR-005**: System MUST update all documentation to reference "gitsage" instead of "gitcommit"
- **FR-006**: System MUST maintain backward compatibility notice in documentation explaining the rename

**Clean LLM Output Parsing (User Story 2)**:
- **FR-007**: System MUST detect and remove all `<think>...</think>` tags from LLM responses before validation
- **FR-008**: System MUST handle nested thinking tags by removing all levels recursively
- **FR-009**: System MUST handle malformed thinking tags gracefully (missing closing tag)
- **FR-010**: System MUST preserve all non-thinking-tag content exactly as generated
- **FR-011**: Parsing layer MUST execute before message validation to ensure clean input

**Strict Conventional Commit Enforcement (User Story 3)**:
- **FR-012**: System prompt MUST include explicit instructions for Conventional Commit format
- **FR-013**: System prompt MUST include 3-5 few-shot examples demonstrating correct format
- **FR-014**: Few-shot examples MUST cover common types: feat, fix, docs, style, refactor, test, chore
- **FR-015**: System prompt MUST emphasize using lowercase types and proper scope format
- **FR-016**: System MUST validate generated messages against Conventional Commit spec before presenting to user

**Atomic Commits for Large Changes (User Story 4)**:
- **FR-017**: System MUST detect when staged changes exceed threshold (500 lines OR 3+ files)
- **FR-018**: System MUST analyze diff to identify logical groupings of changes
- **FR-019**: System MUST propose multiple atomic commits with clear descriptions of each chunk
- **FR-020**: System MUST allow user to review proposed commit breakdown before proceeding
- **FR-021**: System MUST execute commits sequentially, updating staging area after each commit
- **FR-022**: System MUST preserve remaining staged changes after each atomic commit
- **FR-023**: System MUST provide option to bypass atomic splitting and commit all changes as one
- **FR-024**: System MUST group related file changes together in same atomic commit (e.g., source file + test file)
- **FR-025**: System MUST generate appropriate commit message for each atomic commit based on its specific changes

### Key Entities

- **Package Name**: The identifier for the application, changed from "gitcommit" to "gitsage" across all contexts
- **Thinking Tags**: XML-like markers (`<think>...</think>`) that LLMs use to show reasoning, must be stripped from output
- **System Prompt**: The instruction text sent to LLM that guides message generation format
- **Few-Shot Examples**: Sample commit messages included in prompt to demonstrate correct format
- **Atomic Commit**: A single commit containing logically related changes that could be independently reverted
- **Diff Chunk**: A logical subset of total staged changes grouped for a single atomic commit
- **Commit Threshold**: The criteria (500 lines OR 3 files) that triggers atomic commit mode
- **Logical Grouping**: Related file changes that belong together (e.g., implementation + tests, related components)

## Success Criteria *(mandatory)*

### Measurable Outcomes

**Application Renaming**:
- **SC-001**: All instances of "gitcommit" name are replaced with "gitsage" in package, commands, and documentation
- **SC-002**: Users can install and use package under new "gitsage" name without errors
- **SC-003**: Migration documentation is provided explaining rename and how to transition

**Clean LLM Output Parsing**:
- **SC-004**: 100% of thinking tags are successfully removed from LLM output before validation
- **SC-005**: No commit messages contain `<think>` or `</think>` artifacts in final commits
- **SC-006**: Parsing layer adds negligible overhead (<50ms) to message processing

**Strict Conventional Commit Enforcement**:
- **SC-007**: 95%+ of generated messages use correct Conventional Commit type prefixes (up from current lower rate)
- **SC-008**: 90%+ of generated messages pass format validation without warnings (improved from current)
- **SC-009**: Users report fewer instances of needing to manually fix message format

**Atomic Commits for Large Changes**:
- **SC-010**: System correctly identifies when changes exceed threshold (500 lines OR 3+ files) in 100% of cases
- **SC-011**: For large changesets, system proposes 2-5 logical atomic commits rather than one monolithic commit
- **SC-012**: Each proposed atomic commit contains related changes that could be independently reviewed/reverted
- **SC-013**: Users can complete atomic commit workflow (review, confirm, execute) in under 2 minutes per commit
- **SC-014**: Atomic commit feature improves commit history reviewability as measured by user feedback

## Assumptions

- Users are willing to migrate from "gitcommit" to "gitsage" command name
- Thinking tags follow XML-like syntax with opening `<think>` and closing `</think>` markers
- Most LLM thinking tag content appears at beginning or end of response, not interspersed
- Current system prompt is not sufficiently explicit about Conventional Commit format requirements
- Few-shot examples will significantly improve LLM adherence to format (based on prompt engineering best practices)
- Large diffs (>500 lines or >3 files) generally contain multiple logical changes that should be atomic
- File-based grouping (source + test) is a reasonable heuristic for atomic commit boundaries
- Users prefer atomic commits over monolithic commits for large changesets (best practice in git workflows)
- LLM can analyze diff context to identify logical groupings (e.g., related functions, feature additions)
- Sequential commit workflow (commit 1, then 2, then 3) is acceptable UX for atomic commits
- Users want option to override atomic splitting and commit everything at once if desired
- Rename from "gitcommit" to "gitsage" will not cause significant ecosystem issues (no major integrations to update)

## Notes

**Breaking Changes**:
- Command name change from `gitcommit` to `gitsage` requires users to update scripts/workflows
- Package name change requires uninstall of old package and install of new one
- Environment variables may need renaming from `GITCOMMIT_*` to `GITSAGE_*` (or maintain backward compatibility)

**Implementation Considerations** (for planning phase):
- Atomic commit logic will need diff parsing to identify file boundaries and change contexts
- LLM analysis may be needed to group related changes intelligently (beyond simple file grouping)
- User interface for reviewing/approving atomic commit breakdown needs careful design
- Parsing layer must handle various LLM output formats robustly
- Few-shot examples should be diverse enough to cover common scenarios
