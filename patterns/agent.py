"""
Pattern 3: Single Agent (Agentic Loop)
---------------------------------------
An autonomous agent that plans, acts, observes results, and iterates until
it decides the task is complete. The agent has access to all registered skills
and a special `finish` tool it uses to return its final answer.

Unlike the skill_prompt pattern (which is bounded to one round of tool calls),
the agent runs an open-ended loop, allowing it to chain multiple tool calls,
re-plan based on intermediate results, and handle errors adaptively.

When to use:
  - The task requires sequential, dependent steps (step B depends on step A's result).
  - The agent must explore or discover information before acting on it.
  - Error recovery and adaptive re-planning are needed.
  - The number of steps is not known in advance.

Runbook fields used:
  system        — Agent persona and task-specific instructions.
  goal          — High-level task description injected as the initial message.
  skills        — List of skill names the agent may use.
  model         — Claude model ID.
  max_turns     — Override the global MAX_AGENT_TURNS limit.
  inputs        — Variables interpolated into goal and system at runtime.
"""

import re
import anthropic
import config
from skills import SKILL_REGISTRY


def _interpolate(template: str, inputs: dict) -> str:
    def replacer(match):
        key = match.group(1).strip()
        if key not in inputs:
            raise KeyError(f"Runbook references undefined input: '{key}'")
        return str(inputs[key])
    return re.sub(r"\{\{(\w+)\}\}", replacer, template)


# The finish tool lets the agent signal task completion and return its answer.
FINISH_TOOL = {
    "name": "finish",
    "description": (
        "Call this tool when you have fully completed the task and are ready to "
        "return your final answer to the user. Do NOT call this tool before you "
        "have gathered all necessary information and verified your result."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "answer": {
                "type": "string",
                "description": "The complete final answer or output for the user.",
            }
        },
        "required": ["answer"],
    },
}


def run_agent(runbook: dict, inputs: dict) -> str:
    """
    Execute a single-agent runbook.

    The agent iterates in a plan→act→observe loop until it calls `finish`
    or the turn limit is reached.

    Args:
        runbook: Parsed runbook dict from YAML.
        inputs:  Runtime input values.

    Returns:
        The agent's final answer string.
    """
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    model = runbook.get("model", config.DEFAULT_MODEL)
    max_turns = runbook.get("max_turns", config.MAX_AGENT_TURNS)
    skill_names = runbook.get("skills", [])

    # Build tool list: requested skills + finish sentinel
    tools = [FINISH_TOOL]
    for name in skill_names:
        if name not in SKILL_REGISTRY:
            raise ValueError(f"Unknown skill '{name}'. Available: {list(SKILL_REGISTRY)}")
        tools.append(SKILL_REGISTRY[name]["definition"])

    system_template = runbook.get(
        "system",
        "You are an autonomous agent. Complete the given task step by step using the tools available to you. "
        "When you are done, call the `finish` tool with your complete answer.",
    )
    goal_template = runbook.get("goal", runbook.get("prompt", "Complete the task."))

    system = _interpolate(system_template, inputs)
    goal = _interpolate(goal_template, inputs)

    messages = [{"role": "user", "content": goal}]

    for turn in range(max_turns):
        response = client.messages.create(
            model=model,
            max_tokens=config.MAX_TOKENS,
            system=system,
            tools=tools,
            messages=messages,
        )

        tool_calls = [b for b in response.content if b.type == "tool_use"]

        if not tool_calls:
            # Model returned text without calling a tool — treat as final answer
            text_blocks = [b for b in response.content if b.type == "text"]
            return text_blocks[0].text if text_blocks else "(no response)"

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        finished = False
        final_answer = ""

        for call in tool_calls:
            if call.name == "finish":
                finished = True
                final_answer = call.input.get("answer", "")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": "Task marked as complete.",
                })
            elif call.name in SKILL_REGISTRY:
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
            else:
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": f"Unknown tool: {call.name}",
                    "is_error": True,
                })

        messages.append({"role": "user", "content": tool_results})

        if finished:
            return final_answer

    return f"Agent reached the turn limit ({max_turns}) without completing the task."
