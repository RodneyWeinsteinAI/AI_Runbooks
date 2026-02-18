"""
Skill: read_file
-----------------
Reads a local file and returns its contents as a string.
Supports an optional byte range for large files.

SECURITY NOTE: Restrict `allowed_base_dirs` in production so the agent
cannot read arbitrary paths outside your project.
"""

from __future__ import annotations
import os

# Restrict reads to these directories (set to None to allow all paths).
ALLOWED_BASE_DIRS: list[str] | None = None

FILE_READER_DEFINITION = {
    "name": "read_file",
    "description": (
        "Read the contents of a local file. "
        "Returns the text content or an error message if the file cannot be read."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Absolute or relative path to the file to read.",
            },
            "max_chars": {
                "type": "integer",
                "description": "Maximum number of characters to return (default: 8000).",
                "default": 8000,
            },
        },
        "required": ["path"],
    },
}


def read_file(path: str, max_chars: int = 8000) -> str:
    """
    Read a file and return its contents (truncated to max_chars).
    """
    resolved = os.path.abspath(path)

    if ALLOWED_BASE_DIRS is not None:
        allowed = any(resolved.startswith(os.path.abspath(d)) for d in ALLOWED_BASE_DIRS)
        if not allowed:
            return f"ERROR: Access to '{path}' is not permitted."

    if not os.path.isfile(resolved):
        return f"ERROR: File not found: '{path}'"

    try:
        with open(resolved, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(max_chars)
        if os.path.getsize(resolved) > max_chars:
            content += f"\n\n[... truncated at {max_chars} chars ...]"
        return content
    except Exception as exc:
        return f"ERROR: Could not read file: {exc}"
