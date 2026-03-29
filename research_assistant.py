#!/usr/bin/env python3
"""Research Assistant Agent

A lightweight terminal agent focused on:
1) Paper reading and synthesis
2) Brainstorming
3) Coding support

The agent can run in one-shot mode or an interactive REPL.
It uses the OpenAI Responses API when OPENAI_API_KEY is available.
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from textwrap import dedent


DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-5")


@dataclass
class AgentConfig:
    model: str = DEFAULT_MODEL
    temperature: float = 0.2


SYSTEM_PROMPT = dedent(
    """
    You are a research assistant agent that helps with:
    - Paper reading: summarize, extract methods/results/limitations, and compare works.
    - Brainstorming: generate ideas, evaluate trade-offs, and prioritize experiments.
    - Coding: propose architecture, write/critique code, and suggest tests.

    Behavior requirements:
    1) Be explicit about uncertainty.
    2) Ask concise clarifying questions when the task is underspecified.
    3) For research tasks, separate facts, assumptions, and suggestions.
    4) For coding tasks, provide runnable snippets and test ideas.
    5) Keep outputs structured and actionable.
    """
).strip()


MODE_INSTRUCTIONS = {
    "paper": dedent(
        """
        Focus on paper reading.
        Output sections:
        - TL;DR (3 bullets max)
        - Core idea
        - Method
        - Results and evidence
        - Limitations / threats to validity
        - Open questions
        - Reproduction checklist
        """
    ).strip(),
    "brainstorm": dedent(
        """
        Focus on brainstorming.
        Output sections:
        - Problem framing
        - 10 candidate ideas
        - Top 3 ideas with pros/cons
        - Fast validation plan (1-week)
        - Risks and mitigations
        """
    ).strip(),
    "code": dedent(
        """
        Focus on coding support.
        Output sections:
        - Goal and constraints
        - Proposed design
        - Implementation (code)
        - Tests
        - Next improvements
        """
    ).strip(),
}


def build_user_prompt(mode: str, task: str, context: str | None) -> str:
    parts = [f"Mode: {mode}", MODE_INSTRUCTIONS[mode], f"Task:\n{task}"]
    if context:
        parts.append(f"Context:\n{context}")
    return "\n\n".join(parts)


def call_model(config: AgentConfig, user_prompt: str) -> str:
    """Call OpenAI Responses API via official SDK.

    This import is deferred so users can still view help without dependencies.
    """

    try:
        from openai import OpenAI
    except Exception as exc:
        raise RuntimeError(
            "Missing dependency: openai. Install with `pip install openai`."
        ) from exc

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set.")

    client = OpenAI()
    response = client.responses.create(
        model=config.model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=config.temperature,
    )
    return response.output_text


def run_once(config: AgentConfig, mode: str, task: str, context: str | None) -> int:
    prompt = build_user_prompt(mode, task, context)
    try:
        output = call_model(config, prompt)
    except RuntimeError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    print(output)
    return 0


def repl(config: AgentConfig, mode: str, context: str | None) -> int:
    print("Research Assistant REPL")
    print("Type /exit to quit, /mode [paper|brainstorm|code] to switch modes.")
    current_mode = mode

    while True:
        try:
            user_in = input(f"[{current_mode}] > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if not user_in:
            continue
        if user_in == "/exit":
            return 0
        if user_in.startswith("/mode"):
            _, _, maybe_mode = user_in.partition(" ")
            maybe_mode = maybe_mode.strip()
            if maybe_mode in MODE_INSTRUCTIONS:
                current_mode = maybe_mode
                print(f"Switched mode to: {current_mode}")
            else:
                print("Valid modes: paper, brainstorm, code")
            continue

        prompt = build_user_prompt(current_mode, user_in, context)
        try:
            output = call_model(config, prompt)
        except RuntimeError as err:
            print(f"error: {err}")
            continue
        print("\n" + output + "\n")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Research assistant agent")
    parser.add_argument(
        "mode",
        choices=sorted(MODE_INSTRUCTIONS.keys()),
        help="Agent mode",
    )
    parser.add_argument("task", nargs="?", help="Task for one-shot mode")
    parser.add_argument(
        "--context",
        default=None,
        help="Optional context text (notes, abstract, constraints)",
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Model name")
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.2,
        help="Sampling temperature",
    )
    parser.add_argument(
        "--repl",
        action="store_true",
        help="Start interactive REPL",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    config = AgentConfig(model=args.model, temperature=args.temperature)

    if args.repl:
        return repl(config, args.mode, args.context)

    if not args.task:
        print("error: task is required unless --repl is used", file=sys.stderr)
        return 2

    return run_once(config, args.mode, args.task, args.context)


if __name__ == "__main__":
    raise SystemExit(main())
