from argparse import Namespace
from pathlib import Path

import pytest

import script
from review_flow.git_ops import clone_and_checkout


def test_clone_and_checkout_runs_git_commands(mocker):
    run = mocker.patch("subprocess.run")
    clone_and_checkout(
        "https://host/group/project.git", "feature-branch", Path("/tmp/work")
    )
    assert run.call_count >= 2


def test_clone_does_not_log_raw_token(mocker, capsys):
    run = mocker.patch("subprocess.run")
    clone_and_checkout(
        "https://host/group/project.git",
        "feature-branch",
        Path("/tmp/work"),
        token="super-secret-token",
    )
    captured = capsys.readouterr()
    assert "super-secret-token" not in captured.out
    assert run.called


def test_main_posts_general_and_line_comments_and_requests_changes(mocker):
    parse_args = mocker.patch("script.parse_args")
    parse_args.return_value = Namespace(
        mr_url="https://gitlab.example.com/g/p/-/merge_requests/1",
        token="t",
        dry_run=False,
        keep_workdir=False,
    )

    parsed = mocker.patch("script.parse_mr_url")
    parsed.return_value = Namespace(
        host="https://gitlab.example.com", project_path="g/p", mr_iid=1
    )
    mocker.patch("script.create_gitlab_client")
    service = mocker.patch("script.MergeRequestService.from_parsed_url").return_value
    service.list_recent_bot_notes.return_value = []
    service.pick_fallback_position.return_value = {
        "old_path": "README.md",
        "new_path": "README.md",
        "new_line": 1,
    }
    clone_info = mocker.patch("script.CloneInfo")
    clone_info.return_value.repo_url = "https://host/group/project.git"
    clone_info.return_value.branch = "feature-branch"
    mocker.patch("script.clone_and_checkout")

    exit_code = script.main()

    assert exit_code == 0
    service.post_general_comment.assert_called_once()
    service.post_line_comment.assert_called_once()
    service.request_changes.assert_called_once()


def test_main_dry_run_does_not_post_comments(mocker):
    parse_args = mocker.patch("script.parse_args")
    parse_args.return_value = Namespace(
        mr_url="https://gitlab.example.com/g/p/-/merge_requests/1",
        token="t",
        dry_run=True,
        keep_workdir=False,
    )

    mocker.patch("script.parse_mr_url")
    service_factory = mocker.patch("script.MergeRequestService.from_parsed_url")

    exit_code = script.main()

    assert exit_code == 0
    service_factory.assert_not_called()


def test_main_dry_run_skips_gitlab_authentication(mocker):
    parse_args = mocker.patch("script.parse_args")
    parse_args.return_value = Namespace(
        mr_url="https://gitlab.example.com/g/p/-/merge_requests/1",
        token="t",
        dry_run=True,
        keep_workdir=False,
    )

    mocker.patch("script.parse_mr_url")
    auth = mocker.patch("script.create_gitlab_client")

    exit_code = script.main()

    assert exit_code == 0
    auth.assert_not_called()


def test_main_dry_run_prints_static_plan_without_api_calls(mocker, capsys):
    parse_args = mocker.patch("script.parse_args")
    parse_args.return_value = Namespace(
        mr_url="https://gitlab.example.com/g/p/-/merge_requests/1",
        token="t",
        dry_run=True,
        keep_workdir=False,
    )

    mocker.patch("script.parse_mr_url")
    create_client = mocker.patch("script.create_gitlab_client")
    clone = mocker.patch("script.clone_and_checkout")

    exit_code = script.main()
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "dry-run: static preview only" in captured.out
    create_client.assert_not_called()
    clone.assert_not_called()


def test_api_calls_retry_on_429_502_503(mocker):
    func = mocker.Mock(side_effect=[RuntimeError("429"), RuntimeError("502"), "ok"])
    sleep = mocker.patch("script.time.sleep")

    result = script.with_retries(func)

    assert result == "ok"
    assert func.call_count == 3
    assert sleep.call_count == 2


def test_temp_workdir_cleaned_up_without_keep_flag(mocker):
    parse_args = mocker.patch("script.parse_args")
    parse_args.return_value = Namespace(
        mr_url="https://gitlab.example.com/g/p/-/merge_requests/1",
        token="t",
        dry_run=False,
        keep_workdir=False,
    )

    parsed = mocker.patch("script.parse_mr_url")
    parsed.return_value = Namespace(
        host="https://gitlab.example.com", project_path="g/p", mr_iid=1
    )
    mocker.patch("script.create_gitlab_client")
    service = mocker.patch("script.MergeRequestService.from_parsed_url").return_value
    service.list_recent_bot_notes.return_value = []
    service.pick_fallback_position.return_value = {
        "old_path": "README.md",
        "new_path": "README.md",
        "new_line": 1,
    }
    source = mocker.patch("script.CloneInfo")
    source.return_value.repo_url = "https://host/group/project.git"
    source.return_value.branch = "feature-branch"
    clone = mocker.patch("script.clone_and_checkout")
    clone.return_value = Path("/tmp/work")
    rm = mocker.patch("script.shutil.rmtree")

    script.main()

    rm.assert_called_once_with(Path("/tmp/work"), ignore_errors=True)
