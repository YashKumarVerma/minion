# AGENTS Guide

This file defines repository-specific instructions for coding agents.
It reflects the current state of this repo (Python CLI + pytest tests).

## Project Snapshot

- Language: Python 3.13 (venv-based local workflow)
- Entry point: `script.py`
- Core package: `review_flow/`
- Tests: `tests/` using `pytest` and `pytest-mock`
- Key dependency in use: `python-gitlab`

## Setup Commands

Use these commands from repository root.

```bash
python3 -m venv venv
source venv/bin/activate
venv/bin/pip install python-gitlab pytest pytest-mock
```

If `pytest` is not found globally, always run through venv:

```bash
venv/bin/python -m pytest -v
```

## Build / Lint / Test Commands

There is currently no formal build pipeline or lint config checked in.
Use the commands below as the operational baseline.

### Build / Sanity

```bash
venv/bin/python -m compileall script.py review_flow tests
```

### Lint / Style Check

No dedicated linter config is present in this repo.
Until one is added, use:

```bash
venv/bin/python -m pytest -v
```

and ensure formatting stays Black/PEP 8 compatible by inspection.

### Full Test Suite

```bash
venv/bin/python -m pytest -v
```

### Run One Test File

```bash
venv/bin/python -m pytest tests/test_mr_url.py -v
```

### Run One Test Function

```bash
venv/bin/python -m pytest tests/test_script_flow.py::test_main_dry_run_does_not_post_comments -v
```

### Filter Tests by Name

```bash
venv/bin/python -m pytest -k "dry_run" -v
```

## Run the CLI

Dry-run (safe mode, no auth/network writes):

```bash
venv/bin/python script.py --mr-url "https://gitlab.example.com/group/project/-/merge_requests/1" --dry-run
```

Live mode (real GitLab API + clone behavior):

```bash
venv/bin/python script.py --mr-url "<mr-url>" --token "$GITLAB_TOKEN"
```

## Code Style Guidelines

Follow these conventions for all edits and new files.

### Imports

- Group imports: standard library, third-party, local package
- Separate groups with one blank line
- Prefer absolute local imports (for example `from review_flow...`)
- Avoid wildcard imports
- Keep import surface minimal and explicit

### Formatting

- Follow PEP 8, Black-compatible layout, 4-space indentation
- Use trailing commas in multiline literals/calls when it improves diffs
- Keep functions small and focused
- Avoid unnecessary inline comments
- Prefer readable multiline wrapping over dense one-liners

### Types and Data Modeling

- Add type hints to public functions and return values
- Use dataclasses for structured value objects (`ParsedMrUrl`, `DiffRefs`, etc.)
- Keep value objects immutable when practical (`frozen=True`)
- Use `Enum` for bounded mode/state values
- Prefer concrete, narrow types over `object`/`Any` where feasible

### Naming

- Modules/files: `snake_case`
- Functions/variables: `snake_case`
- Classes/dataclasses/enums: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Test names should describe behavior (`test_<action>_<expected_result>`)

### Error Handling

- Raise typed domain errors from `review_flow/errors.py` for expected failures
- Use `raise ... from exc` to preserve causality
- Keep error messages actionable and specific
- Fail fast on invalid inputs (for example malformed MR URLs)
- Handle fallback logic explicitly; do not silently swallow non-supported paths

### Logging and Output

- Do not print secrets/tokens
- Keep CLI output concise and user-actionable
- Emit deterministic messages for machine-friendly workflows
- Prefer explicit status messages for fallback behavior

### API and Side Effects

- Isolate GitLab API behavior in service/client modules
- Isolate git subprocess behavior in `git_ops.py`
- Keep orchestration in `script.py`
- Protect side effects with clear control flags (`--dry-run`, `--keep-workdir`)

### Testing Expectations

- Use `pytest` with `pytest-mock` (`mocker` fixture)
- Patch by import path used in the module under test
- Cover success and failure paths
- Cover fallback behavior and cleanup (`finally` blocks)
- Add regression tests for bug fixes before/with implementation changes

### Security Expectations

- Never hardcode PATs or credentials
- Read tokens from args/env and treat them as sensitive
- Avoid logging request payloads that may include secrets
- Prefer redacted/safe output in failures

## Repository Rule Files Check

At time of writing, none of the following files were found:

- `.cursorrules`
- `.cursor/rules/`
- `.github/copilot-instructions.md`

If these are added later, update this AGENTS file immediately and treat them as authoritative supplements.

## Agent Workflow Notes

- Make minimal, targeted edits; avoid unrelated refactors
- Preserve existing behavior unless change is requested
- Run relevant tests after edits (single test first, then broader suite)
- Prefer explicit, deterministic behavior over implicit magic
- Keep new modules cohesive and boundary-focused
