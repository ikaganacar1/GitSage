"""Unit tests for configuration module."""

import os
from unittest.mock import patch

import pytest

from gitcommit.config import Configuration


def test_default_configuration():
    """Test configuration loads with correct defaults."""
    with patch.dict(os.environ, {}, clear=True):
        config = Configuration.from_environment()

        assert config.endpoint == "http://ollama.ikaganacar.com"
        assert config.timeout == 120
        assert config.model == "codellama:7b"
        assert config.editor in ["vi", "notepad"]  # Platform-dependent


def test_environment_variable_overrides():
    """Test environment variables override defaults."""
    env_vars = {
        "GITCOMMIT_ENDPOINT": "http://localhost:11434",
        "GITCOMMIT_TIMEOUT": "180",
        "GITCOMMIT_MODEL": "llama3:8b",
        "EDITOR": "nano",
    }

    with patch.dict(os.environ, env_vars, clear=True):
        config = Configuration.from_environment()

        assert config.endpoint == "http://localhost:11434"
        assert config.timeout == 180
        assert config.model == "llama3:8b"
        assert config.editor == "nano"


def test_visual_takes_priority_over_editor():
    """Test VISUAL environment variable takes priority over EDITOR."""
    env_vars = {
        "VISUAL": "emacs",
        "EDITOR": "nano",
    }

    with patch.dict(os.environ, env_vars, clear=True):
        config = Configuration.from_environment()

        assert config.editor == "emacs"


def test_editor_fallback_unix(monkeypatch):
    """Test editor falls back to 'vi' on Unix-like systems."""
    monkeypatch.setattr("os.name", "posix")

    with patch.dict(os.environ, {}, clear=True):
        config = Configuration.from_environment()

        assert config.editor == "vi"


def test_editor_fallback_windows(monkeypatch):
    """Test editor falls back to 'notepad' on Windows."""
    monkeypatch.setattr("os.name", "nt")

    with patch.dict(os.environ, {}, clear=True):
        config = Configuration.from_environment()

        assert config.editor == "notepad"


def test_timeout_as_integer():
    """Test timeout is properly converted to integer."""
    env_vars = {
        "GITCOMMIT_TIMEOUT": "300",
    }

    with patch.dict(os.environ, env_vars, clear=True):
        config = Configuration.from_environment()

        assert isinstance(config.timeout, int)
        assert config.timeout == 300


def test_partial_environment_override():
    """Test partial environment variable override (some set, some default)."""
    env_vars = {
        "GITCOMMIT_MODEL": "mistral:7b",
    }

    with patch.dict(os.environ, env_vars, clear=True):
        config = Configuration.from_environment()

        # Overridden
        assert config.model == "mistral:7b"

        # Defaults
        assert config.endpoint == "http://ollama.ikaganacar.com"
        assert config.timeout == 120
