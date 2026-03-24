from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from review_flow.mr_service import MergeRequestService, RequestChangesMode


@pytest.fixture
def mock_mr_service():
    gl = MagicMock()
    project = SimpleNamespace(id=42)
    mr = MagicMock()
    mr.iid = 123
    mr.diff_refs = {
        "base_sha": "base",
        "start_sha": "start",
        "head_sha": "head",
    }
    mr.changes.return_value = {
        "changes": [
            {
                "old_path": "README.md",
                "new_path": "README.md",
                "diff": "@@ -1,1 +1,3 @@\n line\n+new",
            }
        ]
    }
    return MergeRequestService(gl=gl, project=project, mr=mr)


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


def test_request_changes_falls_back_to_unresolved_diff_discussion(mock_mr_service):
    mock_mr_service.gl.http_post.side_effect = Exception("not found")
    mode = mock_mr_service.request_changes("Please address review feedback")
    payload = mock_mr_service.mr.discussions.create.call_args.args[0]
    assert payload["position"]["position_type"] == "text"
    assert "Changes requested" in payload["body"]
    assert mode == RequestChangesMode.FALLBACK_DIFF_DISCUSSION


def test_pick_fallback_position_uses_changed_file_and_valid_line(mock_mr_service):
    position = mock_mr_service.pick_fallback_position()
    assert position["position_type"] == "text"
    assert position["new_path"]
    assert position["new_line"] >= 1
    assert position["base_sha"] and position["start_sha"] and position["head_sha"]


def test_clone_uses_source_project_and_source_branch_for_fork_mr(mock_mr_service):
    mock_mr_service.mr.source_project_id = 777
    mock_mr_service.mr.source_branch = "feature-branch"

    source_project = SimpleNamespace(http_url_to_repo="https://host/group/project.git")
    mock_mr_service.gl.projects.get.return_value = source_project

    source = mock_mr_service.get_source_repo_clone_info()

    assert source.project_id == mock_mr_service.mr.source_project_id
    assert source.branch == mock_mr_service.mr.source_branch
