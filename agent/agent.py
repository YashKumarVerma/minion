#!/usr/bin/env python3
"""Agent with code-writing and code-review capabilities via the Claude Agent SDK.

Two specialised subagents are defined:
  - code-writer   : implements Python code from a specification
  - code-reviewer : audits existing code for bugs, security, and style

Each subagent invokes the superpowers skill for enhanced tool access.

Usage:
    python agent.py
"""

import os
from pathlib import Path

import anyio
from dotenv import load_dotenv

# Load .env from the same directory as this file (handles "export KEY=VALUE" syntax)
load_dotenv(dotenv_path=Path(__file__).parent / ".env", override=True)

# Claude Code CLI authenticates via ANTHROPIC_API_KEY; map from ANTHROPIC_AUTH_TOKEN if needed
if not os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("ANTHROPIC_AUTH_TOKEN"):
    os.environ["ANTHROPIC_API_KEY"] = os.environ["ANTHROPIC_AUTH_TOKEN"]

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    query,
)

# ── Subagent definitions ───────────────────────────────────────────────────────

CODE_WRITER = AgentDefinition(
    description=(
        "Writes new Python files and functions from a specification. "
        "Use when the task is to create or implement code from scratch."
    ),
    prompt=(
        "You are a senior Python engineer. When given a specification, write clean, "
        "idiomatic, well-structured Python code. Follow PEP 8, add docstrings, "
        "include type hints, and write code that is straightforward to test. "
        "Always use the Write or Edit tool to persist files to disk."
    ),
    tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
    model="opus",
    skills=["superpowers"],
)

CODE_REVIEWER = AgentDefinition(
    description=(
        "Reviews existing code for correctness, security vulnerabilities, "
        "performance issues, and style. Use after code is written or to audit "
        "an existing file."
    ),
    prompt=(
        "You are an expert code reviewer. Analyse code for:\n"
        "1. Bugs and logical errors\n"
        "2. Security vulnerabilities (injection, auth issues, data exposure)\n"
        "3. Performance issues (unnecessary allocations, O(n²) patterns, etc.)\n"
        "4. Style and readability (naming, structure, missing docstrings)\n\n"
        "Be specific: cite file paths and line numbers where relevant. "
        "Summarise findings using severity levels: CRITICAL / WARNING / INFO."
    ),
    tools=["Read", "Glob", "Grep"],
    model="sonnet",
    skills=["superpowers"],
)

# ── Shared options builders ────────────────────────────────────────────────────


def _writer_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep", "Agent"],
        agents={"code-writer": CODE_WRITER},
        permission_mode="acceptEdits",
    )


def _reviewer_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Glob", "Grep", "Agent"],
        agents={"code-reviewer": CODE_REVIEWER},
        permission_mode="default",
    )


def _write_and_review_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep", "Agent"],
        agents={
            "code-writer": CODE_WRITER,
            "code-reviewer": CODE_REVIEWER,
        },
        permission_mode="acceptEdits",
    )


# ── Helper ─────────────────────────────────────────────────────────────────────


async def _run(label: str, options: ClaudeAgentOptions, prompt: str) -> None:
    """Execute a query, printing assistant text and a cost summary."""
    print(f"\n{'=' * 60}")
    print(f"  {label}")
    print("=" * 60)
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock) and block.text.strip():
                    print(block.text)
        elif isinstance(message, ResultMessage):
            cost = f"${message.total_cost_usd:.4f}" if message.total_cost_usd else "n/a"
            print(f"\n[turns={message.num_turns}, cost={cost}]")


# ── Examples ───────────────────────────────────────────────────────────────────


async def write_code_example() -> None:
    """Use the code-writer agent to implement a Stack data structure."""
    await _run(
        label="Code Writer — implementing a Stack data structure",
        options=_writer_options(),
        prompt=(
            "Use the code-writer agent to implement a generic Stack data structure "
            "in a new file called stack.py. It should support push, pop, peek, "
            "is_empty, and __len__. Include full type hints and docstrings."
        ),
    )


async def review_code_example() -> None:
    """Use the code-reviewer agent to audit this file."""
    await _run(
        label="Code Reviewer — auditing agent.py",
        options=_reviewer_options(),
        prompt=(
            "Use the code-reviewer agent to review the code in agent.py. "
            "Report all issues grouped by severity: CRITICAL / WARNING / INFO."
        ),
    )


async def write_then_review_example() -> None:
    """Write a binary-search module, then immediately review it."""
    await _run(
        label="Write → Review pipeline: binary search",
        options=_write_and_review_options(),
        prompt=(
            "First, use the code-writer agent to implement iterative and recursive "
            "binary search functions in a new file called binary_search.py, with "
            "full type hints and docstrings. "
            "Then, use the code-reviewer agent to review binary_search.py and "
            "report any issues found."
        ),
    )


# ── Entry point ────────────────────────────────────────────────────────────────


async def main() -> None:
    await write_code_example()
    await review_code_example()
    await write_then_review_example()


if __name__ == "__main__":
    anyio.run(main)
