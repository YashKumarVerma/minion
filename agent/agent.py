#!/usr/bin/env python3
"""Agent with code-writing and code-review capabilities via the Claude Agent SDK.

Two specialised subagents are defined:
  - code-writer   : implements Python code from a specification
  - code-reviewer : audits existing code for bugs, security, and style

Each subagent invokes the superpowers skill for enhanced tool access.

Stdout  → machine-readable JSON status lines only (start / done / error)
logs.txt → full debug trace: all message content, tool calls, CLI stderr

Usage:
    python agent.py
"""

import json
import logging
import os
from pathlib import Path

import anyio
from dotenv import load_dotenv

# ── Environment ────────────────────────────────────────────────────────────────

load_dotenv(dotenv_path=Path(__file__).parent / ".env", override=True)

if not os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("ANTHROPIC_AUTH_TOKEN"):
    os.environ["ANTHROPIC_API_KEY"] = os.environ["ANTHROPIC_AUTH_TOKEN"]

# Timeout for each agent query. Override via AGENT_TIMEOUT_SECONDS env var.
AGENT_TIMEOUT_SECONDS: float = float(os.environ.get("AGENT_TIMEOUT_SECONDS", "300"))

# ── Logging ────────────────────────────────────────────────────────────────────

LOG_FILE = Path(__file__).parent / "logs.txt"

_log = logging.getLogger("agent")
_log.setLevel(logging.DEBUG)
_fh = logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
_fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)-5s] %(message)s", datefmt="%H:%M:%S"))
_log.addHandler(_fh)


def _stderr_sink(line: str) -> None:
    """Route CLI subprocess stderr to the log file."""
    _log.debug("[CLI] %s", line.rstrip())


# ── SDK imports ────────────────────────────────────────────────────────────────

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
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

# ── Options builders ───────────────────────────────────────────────────────────


def _writer_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep", "Agent"],
        agents={"code-writer": CODE_WRITER},
        permission_mode="acceptEdits",
        stderr=_stderr_sink,
    )


def _reviewer_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Glob", "Grep", "Agent"],
        agents={"code-reviewer": CODE_REVIEWER},
        permission_mode="default",
        stderr=_stderr_sink,
    )


def _write_and_review_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep", "Agent"],
        agents={
            "code-writer": CODE_WRITER,
            "code-reviewer": CODE_REVIEWER,
        },
        permission_mode="acceptEdits",
        stderr=_stderr_sink,
    )


# ── Status helpers ─────────────────────────────────────────────────────────────


def _emit(event: dict) -> None:
    """Print a single JSON status line to stdout."""
    print(json.dumps(event), flush=True)


# ── Core runner ────────────────────────────────────────────────────────────────


async def _run(
    label: str,
    options: ClaudeAgentOptions,
    prompt: str,
    timeout: float = AGENT_TIMEOUT_SECONDS,
) -> None:
    """Run a query. All message content goes to logs.txt; only status JSON to stdout."""
    _log.info("=" * 60)
    _log.info("EXAMPLE : %s", label)
    _log.info("PROMPT  : %s", prompt)
    _log.info("TIMEOUT : %.0fs", timeout)
    _log.info("=" * 60)

    _emit({"event": "start", "example": label, "timeout_s": timeout})

    try:
        with anyio.fail_after(timeout):
            async for message in query(prompt=prompt, options=options):

                if isinstance(message, SystemMessage):
                    session_id = (message.data or {}).get("session_id", "")
                    _log.info("[SystemMessage] subtype=%s session_id=%s", message.subtype, session_id)

                elif isinstance(message, AssistantMessage):
                    _log.info("[AssistantMessage] model=%s", message.model)
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            _log.info("  [Text]\n%s", block.text)
                        elif isinstance(block, ThinkingBlock):
                            _log.debug("  [Thinking]\n%s", block.thinking)
                        elif isinstance(block, ToolUseBlock):
                            _log.info(
                                "  [ToolUse] %s  input=%s",
                                block.name,
                                json.dumps(block.input, ensure_ascii=False),
                            )
                        elif isinstance(block, ToolResultBlock):
                            _log.info(
                                "  [ToolResult] tool_use_id=%s  is_error=%s  content=%s",
                                block.tool_use_id,
                                block.is_error,
                                str(block.content)[:500],  # truncate long output
                            )

                elif isinstance(message, ResultMessage):
                    cost = message.total_cost_usd
                    status = {
                        "event": "done",
                        "example": label,
                        "status": "error" if message.is_error else "success",
                        "turns": message.num_turns,
                        "cost_usd": round(cost, 4) if cost is not None else None,
                        "stop_reason": message.stop_reason,
                        "session_id": message.session_id,
                    }
                    _log.info("[ResultMessage] %s", json.dumps(status))
                    _emit(status)

    except TimeoutError:
        _log.error("Timed out after %.0fs: '%s'", timeout, label)
        _emit({"event": "timeout", "example": label, "timeout_s": timeout})
    except Exception as exc:
        _log.exception("Exception while running '%s'", label)
        _emit({"event": "error", "example": label, "error": str(exc)})


# ── Examples ───────────────────────────────────────────────────────────────────


async def write_code_example() -> None:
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
    await _run(
        label="Code Reviewer — auditing agent.py",
        options=_reviewer_options(),
        prompt=(
            "Use the code-reviewer agent to review the code in agent.py. "
            "Report all issues grouped by severity: CRITICAL / WARNING / INFO."
        ),
    )


async def write_then_review_example() -> None:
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
