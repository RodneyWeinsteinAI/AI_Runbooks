#!/usr/bin/env python3
"""
AI Runbooks — CLI Runner
========================
Execute any runbook YAML file with the appropriate execution pattern.

Usage:
  python runner.py <runbook.yaml> [--input key=value ...]

Examples:
  python runner.py runbooks/01_summarize.yaml \\
      --input text="Artificial intelligence is transforming..."

  python runner.py runbooks/02_research.yaml \\
      --input topic="fusion energy breakthroughs 2025"

  python runner.py runbooks/03_code_review.yaml \\
      --input file_path="skills/web_search.py" language="Python"
"""

import argparse
import sys
import yaml
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from patterns import PATTERN_REGISTRY

console = Console()


def parse_inputs(raw: list[str]) -> dict:
    """Parse --input key=value arguments into a dict."""
    inputs = {}
    for item in raw:
        if "=" not in item:
            console.print(f"[red]ERROR[/red]: --input must be in key=value format, got: {item!r}")
            sys.exit(1)
        key, _, value = item.partition("=")
        inputs[key.strip()] = value
    return inputs


def load_runbook(path: str) -> dict:
    """Load and validate a runbook YAML file."""
    try:
        with open(path, "r") as f:
            runbook = yaml.safe_load(f)
    except FileNotFoundError:
        console.print(f"[red]ERROR[/red]: Runbook not found: {path!r}")
        sys.exit(1)
    except yaml.YAMLError as exc:
        console.print(f"[red]ERROR[/red]: Invalid YAML in {path!r}: {exc}")
        sys.exit(1)

    required_fields = ["name", "pattern"]
    for field in required_fields:
        if field not in runbook:
            console.print(f"[red]ERROR[/red]: Runbook is missing required field: '{field}'")
            sys.exit(1)

    pattern = runbook["pattern"]
    if pattern not in PATTERN_REGISTRY:
        console.print(
            f"[red]ERROR[/red]: Unknown pattern '{pattern}'. "
            f"Available: {list(PATTERN_REGISTRY)}"
        )
        sys.exit(1)

    return runbook


def validate_inputs(runbook: dict, inputs: dict) -> None:
    """Check that all required inputs have been provided."""
    for spec in runbook.get("inputs", []):
        name = spec["name"]
        if spec.get("required", False) and name not in inputs:
            console.print(
                f"[red]ERROR[/red]: Required input '{name}' not provided. "
                f"Use: --input {name}=<value>"
            )
            sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run an AI runbook.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("runbook", help="Path to the runbook YAML file.")
    parser.add_argument(
        "--input",
        metavar="key=value",
        action="append",
        default=[],
        help="Runtime input variable (repeat for multiple).",
    )
    args = parser.parse_args()

    runbook = load_runbook(args.runbook)
    inputs = parse_inputs(args.input)
    validate_inputs(runbook, inputs)

    pattern = runbook["pattern"]
    execute = PATTERN_REGISTRY[pattern]

    # Display header
    console.print()
    console.print(Panel(
        Text.from_markup(
            f"[bold]{runbook['name']}[/bold]\n"
            f"[dim]{runbook.get('description', '')}[/dim]\n\n"
            f"Pattern: [cyan]{pattern}[/cyan]   "
            f"Model: [green]{runbook.get('model', 'default')}[/green]"
        ),
        title="[bold blue]AI Runbooks[/bold blue]",
        border_style="blue",
    ))
    console.print()

    # Run
    with console.status(f"[bold green]Running [{pattern}] pattern...[/bold green]"):
        try:
            result = execute(runbook, inputs)
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted.[/yellow]")
            sys.exit(0)
        except Exception as exc:
            console.print(f"\n[red]ERROR during execution:[/red] {exc}")
            raise

    # Display result
    console.print(Panel(
        Markdown(result),
        title="[bold green]Result[/bold green]",
        border_style="green",
    ))


if __name__ == "__main__":
    main()
