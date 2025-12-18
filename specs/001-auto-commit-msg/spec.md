# Feature Specification: Automated Git Commit Message Generator

**Feature Branch**: `001-auto-commit-msg`
**Created**: 2025-12-17
**Status**: Draft
**Input**: User description: "Create a CLI tool that automates git commit messages. Core features: 1. Detect staged changes using 'git diff --staged'. 2. If no changes are staged, abort with a helpful message. 3. Send the diff to the configured Ollama server (ollama.ikaganacar.com) with a system prompt instructing it to generate a Conventional Commit message. 4. Display the generated message to the user. 5. Allow the user to either confirm (automatically running 'git commit -m'), edit the message, or cancel."

## Clarifications

### Session 2025-12-17

- Q: How should authentication or API keys be handled when connecting to the Ollama server at ollama.ikaganacar.com? → A: No authentication required - connect directly to the endpoint
- Q: How long should the tool wait for the Ollama server to respond before timing out? → A: Default timeout 2 minutes (120 seconds), must be configurable
- Q: How should configuration (timeout, LLM endpoint, etc.) be managed? → A: Environment variables (e.g., GITCOMMIT_TIMEOUT, GITCOMMIT_ENDPOINT)
- Q: What happens when the LLM service is unreachable or times out? → A: Display error message and exit immediately without retry
- Q: What happens when the LLM generates an invalid or malformed commit message? → A: Display message with warning, allow user to edit or cancel

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate Commit Message from Staged Changes (Priority: P1)

A developer has made code changes and staged them for commit. Instead of manually writing a commit message, they run the commit assistant tool which analyzes their changes and generates a properly formatted Conventional Commit message. The developer reviews the generated message and confirms it, completing the commit automatically.

**Why this priority**: This is the core value proposition - automating the most common commit workflow. Without this, the tool has no purpose.

**Independent Test**: Can be fully tested by staging any file changes, running the tool, and verifying a commit message is generated and the commit completes successfully.

**Acceptance Scenarios**:

1. **Given** code changes are staged in git, **When** the user runs the commit assistant, **Then** a Conventional Commit message is generated and displayed
2. **Given** a generated commit message is displayed, **When** the user confirms the message, **Then** the commit is created automatically with that message
3. **Given** a generated commit message is displayed, **When** the user cancels, **Then** no commit is created and staged changes remain

---

### User Story 2 - Edit Generated Message Before Commit (Priority: P2)

A developer receives a generated commit message but wants to make minor adjustments (add detail, change wording, or modify the scope). They choose to edit the message, make their changes in their preferred editor, and then complete the commit with the edited message.

**Why this priority**: Generated messages won't always be perfect. Allowing edits provides user control and confidence while still saving time over writing from scratch.

**Independent Test**: Can be tested by generating a message, choosing the edit option, modifying the text, and verifying the commit uses the edited message.

**Acceptance Scenarios**:

1. **Given** a generated commit message is displayed, **When** the user chooses to edit, **Then** the message opens in an editor for modification
2. **Given** the user has edited the message, **When** they save and close the editor, **Then** the commit is created with the edited message
3. **Given** the user has opened the editor, **When** they exit without saving, **Then** the operation is cancelled and no commit is created

---

### User Story 3 - Handle No Staged Changes (Priority: P3)

A developer accidentally runs the commit assistant without having staged any changes. The tool immediately detects this and provides a clear, helpful message explaining that changes must be staged first, along with guidance on how to stage changes.

**Why this priority**: This is error handling for a common mistake. While important for user experience, it's not core functionality and the tool can work without it.

**Independent Test**: Can be tested by running the tool in a git repository with no staged changes and verifying the helpful error message appears.

**Acceptance Scenarios**:

1. **Given** no changes are staged in git, **When** the user runs the commit assistant, **Then** a clear error message is displayed explaining no changes are staged
2. **Given** the error message is displayed, **When** the user reads it, **Then** it includes guidance on how to stage changes
3. **Given** the error condition occurs, **When** the tool exits, **Then** it returns a non-zero exit code

---

### Edge Cases

- **LLM service unreachable or timeout**: Tool displays a clear error message indicating connection failure or timeout, then exits with non-zero exit code. No automatic retries are performed.
- **Invalid or malformed commit message**: Tool displays the generated message with a warning that it doesn't conform to Conventional Commit format, then allows the user to edit the message to fix it or cancel the operation.
- What happens when git is not available or the current directory is not a git repository?
- What happens when the diff is extremely large (thousands of lines)?
- What happens when the user's editor preference cannot be determined or the editor fails to launch?
- What happens when network connectivity is lost mid-request?
- What happens when the user has configured git commit hooks that might reject the commit?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST detect whether there are staged changes in the current git repository
- **FR-002**: System MUST abort with a helpful error message when no changes are staged
- **FR-003**: System MUST retrieve the diff of staged changes from git
- **FR-004**: System MUST send the staged diff to the LLM service with instructions to generate a Conventional Commit message
- **FR-005**: System MUST display the generated commit message to the user before creating any commit
- **FR-006**: Users MUST be able to confirm the generated message to automatically create a commit
- **FR-007**: Users MUST be able to edit the generated message before committing
- **FR-008**: Users MUST be able to cancel the operation without creating a commit
- **FR-009**: System MUST connect to the LLM service endpoint for message generation
- **FR-010**: System MUST handle connection failures to the LLM service by displaying a clear error message and exiting with non-zero exit code
- **FR-010a**: System MUST support configurable timeout for LLM requests with a default of 120 seconds
- **FR-010b**: System MUST abort the LLM request and display a timeout error if the configured timeout is exceeded
- **FR-010c**: System MUST NOT perform automatic retries on network failures or timeouts
- **FR-011**: System MUST provide clear feedback at each step of the workflow (detecting changes, generating message, waiting for user input)
- **FR-012**: System MUST validate that the generated message follows Conventional Commit format
- **FR-012a**: When validation fails, system MUST display the message with a clear warning indicating it doesn't conform to Conventional Commit format
- **FR-012b**: When validation fails, user MUST still be able to edit the message or cancel (not auto-rejected)
- **FR-013**: System MUST respect the user's configured text editor when editing messages
- **FR-014**: System MUST return appropriate exit codes (0 for success, non-zero for errors or cancellation)
- **FR-015**: System MUST preserve the exact content of edited messages when creating commits
- **FR-016**: System MUST support configuration via environment variables (GITCOMMIT_TIMEOUT for timeout in seconds, GITCOMMIT_ENDPOINT for LLM server URL)
- **FR-017**: System MUST use sensible defaults when environment variables are not set (120 seconds timeout, ollama.ikaganacar.com endpoint)

### Key Entities

- **Staged Changes**: The set of file modifications that have been added to git's staging area, represented as a diff showing additions, deletions, and modifications
- **Commit Message**: A text string following Conventional Commit format (type, optional scope, description, optional body and footer) that describes the changes being committed
- **LLM Service**: The external AI service that receives diff content and generates appropriate commit messages based on the code changes
- **User Action**: The choice made by the user after seeing the generated message (confirm, edit, or cancel)
- **Configuration**: Environment variables controlling tool behavior (GITCOMMIT_TIMEOUT for request timeout in seconds, GITCOMMIT_ENDPOINT for LLM server URL)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can generate and commit with an AI-generated message in under 10 seconds for typical change sets
- **SC-002**: Generated messages follow Conventional Commit format in 95% of cases without user editing
- **SC-003**: Users can successfully edit generated messages and complete commits in 100% of attempts when the editor is properly configured
- **SC-004**: The tool correctly detects and reports "no staged changes" condition in 100% of cases
- **SC-005**: Clear, actionable error messages are provided for all failure scenarios (network errors, git errors, editor errors) within 2 seconds of detection
- **SC-006**: The tool completes the entire workflow (detect, generate, display, commit) in under 15 seconds for diffs up to 500 lines
- **SC-007**: User cancellation at any step leaves the repository in the exact same state as before running the tool (no partial commits or corrupted state)

## Assumptions

- Users have git installed and accessible in their PATH
- Users are running the tool from within a git repository
- Users have basic familiarity with git workflows (staging, committing)
- The LLM service endpoint (ollama.ikaganacar.com) is accessible from the user's network and requires no authentication
- Users have a text editor configured in their environment (via EDITOR or VISUAL environment variables, or system defaults)
- Generated commit messages will be in English
- Users want Conventional Commit format messages (type, scope, description structure)
- Average diff size is under 1000 lines
- LLM request timeout defaults to 120 seconds and can be adjusted based on server capabilities
- The tool will be invoked as a standalone command, not as a git alias or hook (though users may configure that themselves)
