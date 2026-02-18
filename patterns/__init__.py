"""
AI Runbook execution patterns.

Three patterns of increasing capability and complexity:
  1. prompt        — Single-turn LLM call with a template
  2. skill_prompt  — Prompt augmented with callable tools (function calling)
  3. agent         — Autonomous agentic loop: plan → act → observe → repeat
"""

from .prompt import run_prompt
from .skill_prompt import run_skill_prompt
from .agent import run_agent

PATTERN_REGISTRY = {
    "prompt": run_prompt,
    "skill_prompt": run_skill_prompt,
    "agent": run_agent,
}

__all__ = ["run_prompt", "run_skill_prompt", "run_agent", "PATTERN_REGISTRY"]
