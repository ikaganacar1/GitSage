"""Conventional Commit message format validation."""

import re
from typing import Optional


# Conventional Commit pattern per data-model.md
CONVENTIONAL_COMMIT_PATTERN = re.compile(
    r"^(?P<type>feat|fix|docs|style|refactor|perf|test|chore|ci|build)"
    r"(?:\((?P<scope>[a-z0-9-]+)\))?"
    r"(?P<breaking>!)?"
    r": "
    r"(?P<description>.{1,100})"
    r"(?:\n\n(?P<body>.+))?"
    r"(?:\n\n(?P<footer>.+))?$",
    re.DOTALL | re.MULTILINE,
)


def validate_conventional_commit(message: str) -> tuple[bool, Optional[str]]:
    """Validate a commit message against Conventional Commit format.

    Args:
        message: The commit message to validate

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if message follows Conventional Commit format
        - error_message: Description of validation error, or None if valid

    Examples:
        >>> validate_conventional_commit("feat: add user login")
        (True, None)

        >>> validate_conventional_commit("invalid message")
        (False, "Message must start with a valid type (feat, fix, docs, etc.)")
    """
    message = message.strip()

    if not message:
        return False, "Message is empty"

    # Check if message starts with valid type
    valid_types = [
        "feat",
        "fix",
        "docs",
        "style",
        "refactor",
        "perf",
        "test",
        "chore",
        "ci",
        "build",
    ]
    if not any(message.startswith(t) for t in valid_types):
        return (
            False,
            "Message must start with a valid type (feat, fix, docs, style, refactor, perf, test, chore, ci, build)",
        )

    # Check for colon and space
    first_line = message.split("\n")[0]
    if ": " not in first_line:
        return False, "Missing colon and space after type/scope"

    # Match against full pattern
    match = CONVENTIONAL_COMMIT_PATTERN.match(message)
    if not match:
        # Provide specific feedback for common issues
        description_part = first_line.split(": ", 1)[1] if ": " in first_line else ""
        if len(description_part) > 100:
            return (
                False,
                f"Description too long ({len(description_part)} chars, max 100)",
            )

        # Check scope format
        if "(" in first_line and ")" in first_line:
            scope = first_line.split("(")[1].split(")")[0]
            if not re.match(r"^[a-z0-9-]+$", scope):
                return (
                    False,
                    "Scope must be lowercase alphanumeric with hyphens",
                )

        return False, "Message does not match Conventional Commit format"

    return True, None
