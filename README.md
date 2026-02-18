# AI Runbooks

A framework for defining and running AI workflows as YAML **runbooks**, each executed by one of three patterns of increasing autonomy and capability.

---

## Execution Patterns

```
┌─────────────────────────────────────────────────────────────────────┐
│  PATTERN         AUTONOMY    TOOLS?   ITERATIONS   BEST FOR         │
├─────────────────────────────────────────────────────────────────────┤
│  prompt          Low         No       1            Summarize, rewrite│
│  skill_prompt    Medium      Yes      Bounded      Research, Q&A     │
│  agent           High        Yes      Open-ended   Review, planning  │
└─────────────────────────────────────────────────────────────────────┘
```

### Pattern 1 — `prompt`

A single LLM call. System prompt + rendered user message → response.

```
User Input → [Render Template] → [Claude API] → Output
```

- No tools, no loops, no state.
- Fastest and cheapest.
- Use when the task is fully self-contained.

### Pattern 2 — `skill_prompt`

A prompt that can invoke tools (skills). The model decides which tools to call; the framework executes them and feeds results back until the model produces a final text response.

```
User Input → [Render Template] → [Claude API]
                                      │
                              tool_use blocks?
                                 yes ↓    no → Output
                          [Execute Skills]
                                 ↓
                          [Append Results] → [Claude API] → ...
```

- Bounded tool-use loop (stops when the model returns text).
- Good for: web search + synthesis, code generation + verification.

### Pattern 3 — `agent`

An autonomous agentic loop. The agent plans, uses tools, observes results, and re-plans until it calls the special `finish` tool or reaches `max_turns`.

```
User Goal → [Claude API]
                │
        tool_use blocks?
           yes ↓      no → Output (fallback)
     [Execute Tools]
           ↓
   [finish called?]
       yes → Output
        no → [Claude API] → ... (up to max_turns)
```

- Open-ended iteration with adaptive planning.
- Good for: multi-step research, code review, autonomous task completion.

---

## Repository Structure

```
AI_Runbooks/
├── runner.py             # CLI entry point
├── config.py             # API key, model, limits
├── requirements.txt
│
├── patterns/             # Execution pattern implementations
│   ├── __init__.py
│   ├── prompt.py         # Pattern 1
│   ├── skill_prompt.py   # Pattern 2
│   └── agent.py          # Pattern 3
│
├── skills/               # Reusable tool functions
│   ├── __init__.py       # SKILL_REGISTRY
│   ├── web_search.py     # Web search (stub → wire to Brave/Tavily/Serp)
│   ├── code_executor.py  # Python subprocess executor
│   └── file_reader.py    # Local file reader
│
└── runbooks/             # YAML workflow definitions
    ├── 01_summarize.yaml     # Pattern: prompt
    ├── 02_research.yaml      # Pattern: skill_prompt
    └── 03_code_review.yaml   # Pattern: agent
```

---

## Quick Start

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

**2. Set your API key**

```bash
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=sk-ant-...
```

Or export it directly:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

**3. Run a runbook**

```bash
# Pattern 1: Single prompt — summarize text
python runner.py runbooks/01_summarize.yaml \
  --input text="Paste your article text here..."

# Pattern 2: Skill-powered prompt — research a topic
python runner.py runbooks/02_research.yaml \
  --input topic="fusion energy breakthroughs 2025"

# Pattern 3: Agent — code review
python runner.py runbooks/03_code_review.yaml \
  --input file_path="skills/web_search.py" \
  --input language="Python"
```

---

## Runbook Schema

```yaml
# Required
name: string           # Human-readable runbook name
pattern: string        # prompt | skill_prompt | agent

# Optional — override defaults from config.py
model: string          # Claude model ID (default: claude-opus-4-6)
max_turns: integer     # Agent turn limit (agent pattern only, default: 10)

# Content — at least one of prompt or goal is required
system: string         # System prompt (role/persona)
prompt: string         # User message template (prompt + skill_prompt patterns)
goal: string           # Agent goal template (agent pattern — falls back to prompt)

# Skills — required for skill_prompt and agent patterns
skills:
  - web_search         # Available: web_search, execute_python, read_file
  - execute_python

# Input variable declarations
inputs:
  - name: string       # Variable name (referenced as {{name}} in templates)
    type: string       # string | integer | boolean
    description: string
    required: boolean
```

### Template Interpolation

Use `{{variable_name}}` anywhere in `system`, `prompt`, or `goal` fields:

```yaml
prompt: |
  Summarize this article about {{topic}}:
  {{article_text}}
```

Pass values at runtime with `--input topic="AI" --input article_text="..."`.

---

## Adding a New Skill

**1. Create the module** in `skills/`:

```python
# skills/my_skill.py

MY_SKILL_DEFINITION = {
    "name": "my_skill",
    "description": "What this skill does.",
    "input_schema": {
        "type": "object",
        "properties": {
            "param": {"type": "string", "description": "..."},
        },
        "required": ["param"],
    },
}

def my_skill(param: str) -> str:
    # Implement the skill
    return f"Result for: {param}"
```

**2. Register it** in `skills/__init__.py`:

```python
from .my_skill import my_skill, MY_SKILL_DEFINITION

SKILL_REGISTRY["my_skill"] = {
    "definition": MY_SKILL_DEFINITION,
    "fn": my_skill,
}
```

**3. Use it in a runbook**:

```yaml
skills:
  - my_skill
```

---

## Adding a New Runbook

Create a YAML file in `runbooks/` using the schema above. Pick the right pattern:

| If your task needs... | Use pattern |
|---|---|
| Pure text transformation (summarize, classify, rewrite) | `prompt` |
| External data or computation (search, code exec, APIs) | `skill_prompt` |
| Multi-step reasoning, dependent steps, adaptive planning | `agent` |

---

## Decision Guide: Which Pattern?

```
Does the task require external data or computation?
  No  → prompt
  Yes ↓

Are the tool calls independent (order doesn't matter)?
  Yes → skill_prompt
  No  ↓

Is the number of steps known in advance?
  Yes → skill_prompt (with multiple tools)
  No  → agent
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | *(required)* | Your Anthropic API key |
| `ANTHROPIC_MODEL` | `claude-opus-4-6` | Default Claude model |
| `MAX_TOKENS` | `4096` | Max output tokens per call |
| `MAX_AGENT_TURNS` | `10` | Max agentic loop iterations |
