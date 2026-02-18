"""
Skills registry — reusable tool functions available to skill_prompt and agent patterns.

Each entry in SKILL_REGISTRY maps a skill name to:
  definition — The Anthropic tool definition dict (name, description, input_schema).
  fn         — The Python callable that implements the skill.

To add a new skill:
  1. Create a module in skills/ with a function and its tool definition.
  2. Import and register it here.
"""

from .web_search import web_search, WEB_SEARCH_DEFINITION
from .code_executor import execute_python, CODE_EXECUTOR_DEFINITION
from .file_reader import read_file, FILE_READER_DEFINITION

SKILL_REGISTRY = {
    "web_search": {
        "definition": WEB_SEARCH_DEFINITION,
        "fn": web_search,
    },
    "execute_python": {
        "definition": CODE_EXECUTOR_DEFINITION,
        "fn": execute_python,
    },
    "read_file": {
        "definition": FILE_READER_DEFINITION,
        "fn": read_file,
    },
}

__all__ = ["SKILL_REGISTRY"]
