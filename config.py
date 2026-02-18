"""
Global configuration for the AI Runbooks framework.
Set ANTHROPIC_API_KEY in a .env file or as an environment variable.
"""

import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
DEFAULT_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-opus-4-6")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))
MAX_AGENT_TURNS = int(os.getenv("MAX_AGENT_TURNS", "10"))

if not ANTHROPIC_API_KEY:
    raise EnvironmentError(
        "ANTHROPIC_API_KEY is not set. "
        "Add it to a .env file or export it as an environment variable."
    )
