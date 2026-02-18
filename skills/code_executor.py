"""
Skill: execute_python
----------------------
Executes a Python code snippet in a sandboxed subprocess and returns
stdout + stderr. Enforces a configurable timeout.

SECURITY NOTE: Only enable this skill in trusted environments. The code
runs with the same privileges as the process running the runbook. In
production, use a proper sandbox (Docker, Firecracker, E2B, Modal, etc.).
"""

from __future__ import annotations
import subprocess
import sys

CODE_EXECUTOR_DEFINITION = {
    "name": "execute_python",
    "description": (
        "Execute a Python code snippet and return its output (stdout + stderr). "
        "Use this for calculations, data transformations, or generating structured output. "
        "Print the result you want returned."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "description": "Valid Python 3 code to execute. Use print() to emit output.",
            },
            "timeout": {
                "type": "integer",
                "description": "Maximum execution time in seconds (default: 10).",
                "default": 10,
            },
        },
        "required": ["code"],
    },
}


def execute_python(code: str, timeout: int = 10) -> str:
    """
    Run `code` in a child Python process and return its combined output.

    Returns stdout on success, or an error message on failure/timeout.
    """
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = result.stdout
        if result.stderr:
            output += f"\n[stderr]\n{result.stderr}"
        return output.strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return f"ERROR: Code execution timed out after {timeout} seconds."
    except Exception as exc:
        return f"ERROR: {exc}"
