"""
Pattern 1: Single Prompt
------------------------
The simplest execution pattern. A system prompt + user message is sent to
the model in a single API call. No tools, no iteration — pure text in, text out.

When to use:
  - The task is well-defined and self-contained.
  - No external data retrieval or computation is needed.
  - Latency and cost are priorities.
  - The output format is predictable (summary, classification, rewrite, etc.).

Runbook fields used:
  system   — Sets the assistant's role/persona (optional).
  prompt   — The user message template. Supports {{variable}} interpolation.
  model    — Claude model ID (falls back to config.DEFAULT_MODEL).
  inputs   — Variables injected into the prompt template at runtime.
"""

import re
import anthropic
import config


def _interpolate(template: str, inputs: dict) -> str:
    """Replace {{key}} placeholders in a template with values from inputs."""
    def replacer(match):
        key = match.group(1).strip()
        if key not in inputs:
            raise KeyError(f"Runbook prompt references undefined input: '{key}'")
        return str(inputs[key])
    return re.sub(r"\{\{(\w+)\}\}", replacer, template)


def run_prompt(runbook: dict, inputs: dict) -> str:
    """
    Execute a single-prompt runbook.

    Args:
        runbook: Parsed runbook dict from YAML.
        inputs:  Runtime input values keyed by input name.

    Returns:
        The model's text response.
    """
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    model = runbook.get("model", config.DEFAULT_MODEL)
    system = runbook.get("system", "You are a helpful assistant.")
    prompt_template = runbook["prompt"]

    user_message = _interpolate(prompt_template, inputs)

    response = client.messages.create(
        model=model,
        max_tokens=config.MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )

    return response.content[0].text
