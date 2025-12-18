"""Configuration management for gitsage tool.

Loads configuration from environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass


@dataclass
class Configuration:
    """Configuration for gitsage tool.

    All values can be overridden via environment variables or command-line options.
    """

    endpoint: str
    timeout: int
    model: str
    editor: str
    atomic_threshold_lines: int
    atomic_threshold_files: int

    @classmethod
    def from_environment(cls) -> "Configuration":
        """Load configuration from environment variables with defaults.

        Environment variables:
            GITSAGE_ENDPOINT or GITCOMMIT_ENDPOINT: Ollama API endpoint URL (default: http://ollama.ikaganacar.com)
            GITSAGE_TIMEOUT or GITCOMMIT_TIMEOUT: Request timeout in seconds (default: 120)
            GITSAGE_MODEL or GITCOMMIT_MODEL: LLM model name (default: codellama:7b)
            GITSAGE_ATOMIC_LINES: Line threshold for atomic commits (default: 500)
            GITSAGE_ATOMIC_FILES: File count threshold for atomic commits (default: 3)
            VISUAL or EDITOR: Text editor command (default: platform-specific)

        Returns:
            Configuration instance with loaded values
        """
        return cls(
            endpoint=os.getenv("GITSAGE_ENDPOINT")
            or os.getenv("GITCOMMIT_ENDPOINT", "http://ollama.ikaganacar.com"),
            timeout=int(os.getenv("GITSAGE_TIMEOUT") or os.getenv("GITCOMMIT_TIMEOUT", "120")),
            model=os.getenv("GITSAGE_MODEL") or os.getenv("GITCOMMIT_MODEL", "codellama:7b"),
            editor=cls._get_editor(),
            atomic_threshold_lines=int(os.getenv("GITSAGE_ATOMIC_LINES", "500")),
            atomic_threshold_files=int(os.getenv("GITSAGE_ATOMIC_FILES", "3")),
        )

    @staticmethod
    def _get_editor() -> str:
        """Get editor command with platform-specific fallback.

        Priority:
            1. VISUAL environment variable
            2. EDITOR environment variable
            3. Platform default (vi on Unix, notepad on Windows)

        Returns:
            Editor command string
        """
        editor = os.getenv("VISUAL") or os.getenv("EDITOR")
        if editor:
            return editor

        # Platform-specific fallback
        if os.name == "nt":  # Windows
            return "notepad"
        return "vi"  # Unix-like (Linux, macOS)
