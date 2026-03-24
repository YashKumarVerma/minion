# GitLab MR Review Flow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python script that accepts a GitLab merge request URL, clones the MR source branch locally, posts dummy general and line-level review comments, and requests changes via GitLab APIs.

**Architecture:** Implement a small CLI orchestrator in `script.py` with focused helper modules for URL parsing, GitLab API operations, git clone/checkout, and review payload generation. Use python-gitlab high-level APIs for notes and diff discussions, and attempt a low-level explicit request-changes API call where supported; on clearly unsupported endpoints, create a fallback unresolved diff discussion thread using valid MR diff refs and changed-file positions.

**Tech Stack:** Python 3.13, python-gitlab, argparse, subprocess, tempfile, pathlib, pytest, unittest.mock

---

## File Structure

- `script.py` (modify): CLI entrypoint and end-to-end orchestration
- `review_flow/config.py` (create): argument parsing and runtime settings
- `review_flow/mr_url.py` (create): parse and validate MR URLs into project path + IID
- `review_flow/gitlab_client.py` (create): authenticated client creation and health checks
- `review_flow/mr_service.py` (create): MR fetch, diff refs extraction, and comment posting helpers
- `review_flow/git_ops.py` (create): clone and checkout in temp workspace
- `review_flow/models.py` (create): dataclasses for parsed URL, diff refs, and review result summary
- `review_flow/errors.py` (create): typed exceptions for parse/API/clone failures
- `tests/test_mr_url.py` (create): URL parser tests
- `tests/test_mr_service.py` (create): API posting behavior tests with mocks
- `tests/test_script_flow.py` (create): orchestrator tests for success/failure path

### Task 1: Create URL parsing and domain models

**Files:**
- Create: `review_flow/models.py`
- Create: `review_flow/errors.py`
- Create: `review_flow/mr_url.py`
- Test: `tests/test_mr_url.py`

- [ ] **Step 1: Write failing parser tests for valid MR URLs**

```python
from review_flow.mr_url import parse_mr_url


def test_parse_nested_group_mr_url():
    parsed = parse_mr_url(
        "https://gitlab.famapp.in/group/subgroup/project/-/merge_requests/123"
    )
    assert parsed.host == "https://gitlab.famapp.in"
    assert parsed.project_path == "group/subgroup/project"
    assert parsed.mr_iid == 123
```

- [ ] **Step 2: Write failing parser tests for invalid URLs**

```python
import pytest

from review_flow.errors import UrlParseError
from review_flow.mr_url import parse_mr_url


def test_parse_url_rejects_non_mr_path():
    with pytest.raises(UrlParseError):
        parse_mr_url("https://gitlab.famapp.in/group/project/-/issues/1")
```

- [ ] **Step 3: Run parser tests to verify failure**

Run: `pytest tests/test_mr_url.py -v`
Expected: FAIL with import or function-not-found errors

- [ ] **Step 4: Implement minimal dataclasses and parser**

```python
@dataclass(frozen=True)
class ParsedMrUrl:
    host: str
    project_path: str
    mr_iid: int


def parse_mr_url(mr_url: str) -> ParsedMrUrl:
    ...
```

- [ ] **Step 5: Re-run parser tests to verify pass**

Run: `pytest tests/test_mr_url.py -v`
Expected: PASS

- [ ] **Step 6: Commit parser module**

```bash
git add review_flow/models.py review_flow/errors.py review_flow/mr_url.py tests/test_mr_url.py
git commit -m "feat: add merge request URL parsing and models"
```

### Task 2: Add GitLab client and MR service with comment posting

**Files:**
- Create: `review_flow/gitlab_client.py`
- Create: `review_flow/mr_service.py`
- Test: `tests/test_mr_service.py`

- [ ] **Step 1: Write failing tests for general and line comment posting**

```python
def test_post_general_comment_calls_mr_notes_create(mock_mr_service):
    mock_mr_service.post_general_comment("dummy")
    mock_mr_service.mr.notes.create.assert_called_once()


def test_post_line_comment_calls_discussions_create(mock_mr_service):
    mock_mr_service.post_line_comment(
        body="dummy",
        old_path="README.md",
        new_path="README.md",
        new_line=1,
    )
    mock_mr_service.mr.discussions.create.assert_called_once()
    payload = mock_mr_service.mr.discussions.create.call_args.args[0]
    assert payload["position"]["position_type"] == "text"
    assert payload["position"]["new_line"] == 1
    assert payload["position"]["new_path"] == "README.md"
    assert payload["position"]["old_path"] == "README.md"
    assert payload["position"]["base_sha"]
    assert payload["position"]["start_sha"]
    assert payload["position"]["head_sha"]
```

- [ ] **Step 2: Write failing tests for request-changes fallback behavior**

```python
def test_request_changes_falls_back_to_unresolved_diff_discussion(mock_mr_service):
    mock_mr_service.request_changes("Please address review feedback")
    payload = mock_mr_service.mr.discussions.create.call_args.args[0]
    assert payload["position"]["position_type"] == "text"
    assert "Changes requested" in payload["body"]
```

- [ ] **Step 3: Run service tests to verify failure**

Run: `pytest tests/test_mr_service.py -v`
Expected: FAIL with missing modules/methods

- [ ] **Step 4: Implement authenticated client helper and MR retrieval**

```python
def create_gitlab_client(base_url: str, token: str) -> gitlab.Gitlab:
    gl = gitlab.Gitlab(base_url, private_token=token)
    gl.auth()
    return gl
```

- [ ] **Step 5: Implement note/discussion posting and diff-ref extraction**

```python
class MergeRequestService:
    def post_general_comment(self, body: str) -> dict:
        return self.mr.notes.create({"body": body})

    def post_line_comment(...):
        return self.mr.discussions.create({"body": body, "position": position})
```

- [ ] **Step 5.1: Add failing tests for fallback position selection from MR changes**

```python
def test_pick_fallback_position_uses_changed_file_and_valid_line(mock_mr_service):
    position = mock_mr_service.pick_fallback_position()
    assert position["position_type"] == "text"
    assert position["new_path"]
    assert position["new_line"] >= 1
    assert position["base_sha"] and position["start_sha"] and position["head_sha"]
```

- [ ] **Step 5.2: Implement fallback position selector**

```python
def pick_fallback_position(self) -> dict[str, object]:
    refs = self.get_diff_refs()
    changes = self.mr.changes()["changes"]
    candidate = first_text_change_with_new_path(changes)
    return {
        "position_type": "text",
        "base_sha": refs.base_sha,
        "start_sha": refs.start_sha,
        "head_sha": refs.head_sha,
        "old_path": candidate.old_path,
        "new_path": candidate.new_path,
        "new_line": candidate.new_line,
    }
```

- [ ] **Step 6: Implement request-changes API attempt with strict error handling and fallback**

```python
def request_changes(self, body: str) -> str:
    try:
        self.gl.http_post(
            f"/projects/{self.project.id}/merge_requests/{self.mr.iid}/reviews",
            post_data={"state": "request_changes", "body": body},
        )
        return "explicit_request_changes"
    except gitlab.exceptions.GitlabHttpError as exc:
        if exc.response_code in {404, 405, 501} or "not found" in str(exc).lower():
            self.mr.discussions.create(
                {
                    "body": f"[BOT] Changes requested: {body}",
                    "position": self.pick_fallback_position(),
                }
            )
            return "fallback_unresolved_diff_discussion"
        raise
```

- [ ] **Step 6.1: Define deterministic request mode enum and logging**

```python
class RequestChangesMode(str, Enum):
    EXPLICIT_API = "explicit_request_changes"
    FALLBACK_DIFF_DISCUSSION = "fallback_unresolved_diff_discussion"
```

- [ ] **Step 7: Re-run service tests to verify pass**

Run: `pytest tests/test_mr_service.py -v`
Expected: PASS

- [ ] **Step 8: Commit API service layer**

```bash
git add review_flow/gitlab_client.py review_flow/mr_service.py tests/test_mr_service.py
git commit -m "feat: add gitlab mr service for comments and request-changes"
```

### Task 3: Add local clone/checkout support

**Files:**
- Create: `review_flow/git_ops.py`
- Modify: `tests/test_script_flow.py` (add clone assertions)

- [ ] **Step 1: Write failing test for clone + checkout command sequence**

```python
def test_clone_and_checkout_runs_git_commands(mocker):
    run = mocker.patch("subprocess.run")
    clone_and_checkout("https://host/group/project.git", "feature-branch", "/tmp/work")
    assert run.call_count >= 2
```

- [ ] **Step 2: Run targeted test to verify failure**

Run: `pytest tests/test_script_flow.py::test_clone_and_checkout_runs_git_commands -v`
Expected: FAIL with missing symbol

- [ ] **Step 3: Implement minimal git operation helper**

```python
def clone_and_checkout(repo_url: str, branch: str, target_dir: Path) -> Path:
    env = build_git_env_with_token_auth()
    subprocess.run(["git", "clone", repo_url, str(target_dir)], check=True, env=env)
    subprocess.run(["git", "-C", str(target_dir), "checkout", branch], check=True)
    return target_dir
```

- [ ] **Step 3.2: Add fork-MR clone source resolution test**

```python
def test_clone_uses_source_project_and_source_branch_for_fork_mr(mock_mr_service):
    source = mock_mr_service.get_source_repo_clone_info()
    assert source.project_id == mock_mr_service.mr.source_project_id
    assert source.branch == mock_mr_service.mr.source_branch
```

- [ ] **Step 3.3: Implement source clone info resolver for fork and non-fork MRs**

```python
def get_source_repo_clone_info(self) -> CloneInfo:
    source_project = self.gl.projects.get(self.mr.source_project_id)
    return CloneInfo(repo_url=source_project.http_url_to_repo, branch=self.mr.source_branch)
```

- [ ] **Step 3.1: Add failing test for token-safe clone auth and redacted logs**

```python
def test_clone_does_not_log_raw_token(mocker, capsys):
    ...
```

- [ ] **Step 4: Re-run targeted clone test**

Run: `pytest tests/test_script_flow.py::test_clone_and_checkout_runs_git_commands -v`
Expected: PASS

- [ ] **Step 5: Commit clone helper**

```bash
git add review_flow/git_ops.py tests/test_script_flow.py
git commit -m "feat: add local clone and branch checkout support"
```

### Task 4: Build CLI orchestration and dry-run mode

**Files:**
- Modify: `script.py`
- Create: `review_flow/config.py`
- Modify: `tests/test_script_flow.py`

- [ ] **Step 1: Write failing end-to-end orchestration test**

```python
def test_main_posts_general_and_line_comments_and_requests_changes(mocker):
    parse_args = mocker.patch("script.parse_args")
    parse_args.return_value = Namespace(...)
    # mock service and assert each method called once
```

- [ ] **Step 2: Write failing dry-run behavior test**

```python
def test_main_dry_run_does_not_post_comments(mocker):
    ...
```

- [ ] **Step 2.1: Write failing dry-run auth behavior test**

```python
def test_main_dry_run_skips_gitlab_authentication(mocker):
    ...
```

- [ ] **Step 2.2: Write failing test for dry-run contract (no network, static preview only)**

```python
def test_main_dry_run_prints_static_plan_without_api_calls(mocker, capsys):
    ...
```

- [ ] **Step 3: Run orchestration tests to verify failure**

Run: `pytest tests/test_script_flow.py -v`
Expected: FAIL on missing CLI wiring

- [ ] **Step 4: Implement argparse config and main orchestration**

```python
def main() -> int:
    args = parse_args()
    parsed = parse_mr_url(args.mr_url)
    if args.dry_run:
        print("dry-run: static preview only (no auth, no network calls, no clone)")
        print("planned steps: parse URL -> clone source branch -> post notes -> request changes")
        return 0
    gl = create_gitlab_client(parsed.host, args.token)
    service = MergeRequestService.from_parsed_url(gl, parsed)
    ...
```

- [ ] **Step 5: Implement dummy comment payload builder and stable dedupe marker**

```python
dedupe_key = f"{parsed.project_path}#{parsed.mr_iid}:v1-dummy-review"
general_body = f"[BOT][dedupe={dedupe_key}] Dummy review summary"
line_body = f"[BOT][dedupe={dedupe_key}] Dummy line-level feedback"
```

- [ ] **Step 5.1: Add duplicate-guard check before creating comments**

```python
existing_notes = service.list_recent_bot_notes()
if any(dedupe_key in note["body"] for note in existing_notes):
    print("existing bot comment found; skipping duplicate post")
```

- [ ] **Step 6: Re-run orchestration tests to verify pass**

Run: `pytest tests/test_script_flow.py -v`
Expected: PASS

- [ ] **Step 7: Commit CLI orchestration**

```bash
git add script.py review_flow/config.py tests/test_script_flow.py
git commit -m "feat: orchestrate mr clone review comments and request-changes flow"
```

### Task 5: Validation, docs, and operational checks

**Files:**
- Modify: `README.md` (create if absent)
- Modify: `script.py` (final polish for logging and exit codes)

- [ ] **Step 1: Add usage docs and examples**

```markdown
## Usage

python script.py --mr-url "https://gitlab.famapp.in/group/project/-/merge_requests/123" --token "$GITLAB_TOKEN"
```

- [ ] **Step 2: Add troubleshooting notes for request-changes fallback**

```markdown
If explicit request-changes API is unsupported by your GitLab version, the script posts a fallback unresolved diff discussion thread.
```

- [ ] **Step 2.1: Add retry/backoff and cleanup notes**

```markdown
Comment and request-changes API calls use bounded retries for 429/502/503, and temp clone directories are cleaned up on both success and failure unless `--keep-workdir` is set.
```

- [ ] **Step 2.2: Write failing tests for retry/backoff and temp-dir cleanup**

```python
def test_api_calls_retry_on_429_502_503(mocker):
    ...


def test_temp_workdir_cleaned_up_without_keep_flag(mocker):
    ...
```

- [ ] **Step 2.3: Implement retry wrapper and cleanup behavior**

```python
def with_retries(callable_fn):
    ...


try:
    run_flow()
finally:
    cleanup_workdir_if_needed()
```

- [ ] **Step 3: Run full test suite**

Run: `pytest -v`
Expected: PASS

- [ ] **Step 4: Run script in dry-run mode against a sample MR URL**

Run: `python script.py --mr-url "https://gitlab.example.com/group/project/-/merge_requests/1" --dry-run`
Expected: Prints planned clone/comment/request-changes actions without API writes or authentication calls

- [ ] **Step 5: Final commit for docs and polish**

```bash
git add README.md script.py
git commit -m "docs: add usage and operational behavior for mr review automation"
```

## Acceptance Criteria

- Script accepts a GitLab MR URL and resolves project + MR IID correctly.
- Script clones repository and checks out MR source branch in a local temp path.
- Script posts at least one general note and one line-level discussion comment.
- Script attempts explicit request-changes API and falls back safely when unavailable.
- Fallback request-changes behavior creates an unresolved diff discussion thread (not just a general note).
- Fallback unresolved diff discussion uses valid `position` from MR changes and current diff refs.
- Script returns clear exit codes and prints created artifact identifiers/URLs.
- Script avoids duplicate comment posting for repeated runs with same dedupe key.
- Source clone uses `source_project_id` and `source_branch` (works for fork MRs).
- `pytest -v` passes.

## Risks and Mitigations

- GitLab API differences for request-changes endpoint:
  - Mitigation: explicit API attempt + strict unsupported-endpoint gating (`404/405/501`) + fallback unresolved diff discussion.
- Line comment position failures due to stale refs/path mismatch:
  - Mitigation: fetch latest diff refs directly from MR and choose path from current changes list.
- Token scope issues (`api` scope required):
  - Mitigation: validate with `gl.auth()` early and fail with actionable message.
- Token leakage risk in clone/logs:
  - Mitigation: pass token through environment/header strategy and redact logs.
- API throttling/transient server errors:
  - Mitigation: retry with bounded exponential backoff on 429/502/503.

## Execution Notes

- Keep functions small and side effects isolated for easier mocking.
- Prefer raising typed exceptions from helper modules and handling/reporting in `script.py` only.
- Avoid adding analyzers in v1; keep dummy comments deterministic and simple.
- Ensure temporary workspace cleanup in `finally` blocks unless explicitly retained for debugging.
