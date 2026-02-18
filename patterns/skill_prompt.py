"""
Pattern 2: Skill-Powered Prompt
--------------------------------
A prompt that can invoke registered tools (skills) via Claude's native
function-calling (tool_use). The model decides *which* tools to call and
*when* — the framework executes them and feeds results back in a single
round-trip loop until the model produces a final text response.

When to use:
  - The task requires external data (web search, file reads, APIs).
  - The model needs to perform computation (code execution, math).
  - You want tool use but do NOT need multi-step autonomous planning.
  - You want bounded, auditable tool calls (not open-ended iteration).

Runbook fields used:
  system   — Sets the assistant's role/persona.
  prompt   — User message template with {{variable}} placeholders.
  skills   — List of skill names to enable (must be registered in skills/).
  model    — Claude model ID.
  inputs   — Variables injected at runtime.
"""

import re
import anthropic
import config
from skills import SKILL_REGISTRY


def _interpolate(template: str, inputs: dict) -> str:
    def replacer(match):
        key = match.group(1).strip()
        if key not in inputs:
            raise KeyError(f"Runbook prompt references undefined input: '{key}'")
        return str(inputs[key])
    return re.sub(r"\{\{(\w+)\}\}", replacer, template)


def run_skill_prompt(runbook: dict, inputs: dict) -> str:
    """
    Execute a skill-powered prompt runbook.

    Runs a tool-use loop:
      1. Send the user message with available tools.
      2. If the model calls tools, execute them and append results.
      3. Continue until the model returns a final text response.

    Args:
        runbook: Parsed runbook dict from YAML.
        inputs:  Runtime input values.

    Returns:
        The model's final text response.
    """
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    model = runbook.get("model", config.DEFAULT_MODEL)
    system = runbook.get("system", "You are a helpful assistant.")
    skill_names = runbook.get("skills", [])

    # Build tool definitions for the requested skills
    tools = []
    for name in skill_names:
        if name not in SKILL_REGISTRY:
            raise ValueError(f"Unknown skill '{name}'. Available: {list(SKILL_REGISTRY)}")
        skill = SKILL_REGISTRY[name]
        tools.append(skill["definition"])

    prompt_template = runbook["prompt"]
    user_message = _interpolate(prompt_template, inputs)
    messages = [{"role": "user", "content": user_message}]

    # Tool-use loop
    while True:
        response = client.messages.create(
            model=model,
            max_tokens=config.MAX_TOKENS,
            system=system,
            tools=tools,
            messages=messages,
        )

        # Collect any tool-use blocks
        tool_calls = [b for b in response.content if b.type == "tool_use"]

        if not tool_calls:
            # No tools called — extract the final text response
            text_blocks = [b for b in response.content if b.type == "text"]
            return text_blocks[0].text if text_blocks else ""

        # Append the assistant's full response (may mix text + tool_use blocks)
        messages.append({"role": "assistant", "content": response.content})

        # Execute each tool call and collect results
        tool_results = []
        for call in tool_calls:
            skill = SKILL_REGISTRY[call.name]
            try:
                result = skill["fn"](**call.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": str(result),
                })
            except Exception as exc:
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": f"ERROR: {exc}",
                    "is_error": True,
                })

        messages.append({"role": "user", "content": tool_results})
