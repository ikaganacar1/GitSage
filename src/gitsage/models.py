"""Data models and enums for GitSage CLI."""

from enum import Enum


class UserResponseAction(Enum):
    """User response to atomic commit split proposal."""

    ACCEPT = "accept"
    REJECT = "reject"
