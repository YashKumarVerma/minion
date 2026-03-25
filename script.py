import os
import shutil
import tempfile
import time
from pathlib import Path

from dotenv import load_dotenv

from review_flow.config import parse_args

load_dotenv()
from review_flow.git_ops import clone_and_checkout
from review_flow.gitlab_client import create_gitlab_client
from review_flow.models import CloneInfo, RequestChangesMode
from review_flow.mr_service import MergeRequestService
from review_flow.mr_url import parse_mr_url

RETRYABLE_CODES = ("429", "502", "503")


def with_retries(callable_fn, retries: int = 3, initial_delay: float = 0.1):
    delay = initial_delay
    last_exc = None
    for _ in range(retries):
        try:
            return callable_fn()
        except Exception as exc:
            last_exc = exc
            message = str(exc)
            if not any(code in message for code in RETRYABLE_CODES):
                raise
            time.sleep(delay)
            delay *= 2
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Retry wrapper reached an invalid state")


def _print_dry_run_plan() -> None:
    print("dry-run: static preview only (no auth, no network calls, no clone)")
    print(
        "planned steps: parse URL -> clone source branch -> post notes -> request changes"
    )


def main() -> int:
    args = parse_args()
    parsed = parse_mr_url(args.mr_url)

    if args.dry_run:
        _print_dry_run_plan()
        return 0

    token = os.environ.get("GITLAB_TOKEN", "")

    workdir: Path | None = None
    try:
        gl = create_gitlab_client(parsed.host, token)
        service = MergeRequestService.from_parsed_url(gl, parsed)

        dedupe_key = f"{parsed.project_path}#{parsed.mr_iid}:v1-dummy-review"
        existing_notes = service.list_recent_bot_notes()
        if any(dedupe_key in note.get("body", "") for note in existing_notes):
            print("existing bot comment found; skipping duplicate post")
            return 0

        source = service.get_source_repo_clone_info()
        clone_info = CloneInfo(
            project_id=source.project_id,
            repo_url=source.repo_url,
            branch=source.branch,
        )
        workdir = Path(tempfile.mkdtemp(prefix="mr-review-flow-"))
        workdir = clone_and_checkout(
            clone_info.repo_url,
            clone_info.branch,
            workdir,
            token=token,
        )

        general_body = f"[BOT][dedupe={dedupe_key}] Dummy review summary"
        line_body = f"[BOT][dedupe={dedupe_key}] Dummy line-level feedback"

        with_retries(lambda: service.post_general_comment(general_body))

        fallback_position = service.pick_fallback_position()
        with_retries(
            lambda: service.post_line_comment(
                body=line_body,
                old_path=str(fallback_position["old_path"]),
                new_path=str(fallback_position["new_path"]),
                new_line=int(fallback_position["new_line"]),
            )
        )

        mode = with_retries(
            lambda: service.request_changes("Please address review feedback")
        )
        if mode == RequestChangesMode.EXPLICIT_API:
            print("request-changes mode: explicit API")
        else:
            print("request-changes mode: fallback unresolved diff discussion")

        return 0
    finally:
        if workdir is not None and not args.keep_workdir:
            shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
