#!/usr/bin/env python3
"""Verify that all 7 few-shot examples from prompts.py pass validation."""

from src.gitsage.message_validator import validate_conventional_commit

# Extract the 7 examples from the enhanced prompt
EXAMPLES = [
    # Example 1 - Feature Addition
    """feat(api): add user authentication endpoint

Implement JWT-based authentication for the /api/auth endpoint.
Adds login, logout, and token refresh capabilities.

Closes #123""",
    # Example 2 - Bug Fix
    """fix(parser): handle empty diff output correctly

Previously, empty diffs would cause a ValueError. Now returns
a default message prompting the user to stage changes.""",
    # Example 3 - Documentation
    """docs(readme): add installation instructions for Windows

Include PowerShell commands and common troubleshooting steps
for Windows users experiencing path issues.""",
    # Example 4 - Refactoring
    """refactor(database): extract query logic into repository pattern

Move all SQL queries from service layer to dedicated repository
classes. Improves testability and separates concerns.""",
    # Example 5 - Breaking Change
    """feat(cli)!: remove deprecated --legacy flag

BREAKING CHANGE: The --legacy flag has been removed. Users should
migrate to the new --mode flag with values 'standard' or 'atomic'.""",
    # Example 6 - Chore/Dependency Update
    """chore(deps): upgrade httpx to 0.25.0

Fixes security vulnerability CVE-2023-XXXXX in dependency chain.""",
    # Example 7 - Performance Improvement
    """perf(database): add index on user_id column

Reduces query time for user lookups from 200ms to 15ms on
tables with >100k records.""",
]


def main():
    """Validate all examples and report results."""
    print("Validating 7 few-shot examples from enhanced prompt...\n")

    all_valid = True
    for i, example in enumerate(EXAMPLES, 1):
        is_valid, error = validate_conventional_commit(example)
        status = "✓ PASS" if is_valid else "✗ FAIL"
        print(f"Example {i}: {status}")

        if not is_valid:
            all_valid = False
            print(f"  Error: {error}")
            print(f"  Message preview: {example[:60]}...")
        print()

    if all_valid:
        print("SUCCESS: All 7 examples passed validation!")
        return 0
    else:
        print("FAILURE: Some examples failed validation.")
        return 1


if __name__ == "__main__":
    exit(main())
