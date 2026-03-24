import pytest

from review_flow.errors import UrlParseError
from review_flow.mr_url import parse_mr_url


def test_parse_nested_group_mr_url():
    parsed = parse_mr_url(
        "https://gitlab.famapp.in/group/subgroup/project/-/merge_requests/123"
    )
    assert parsed.host == "https://gitlab.famapp.in"
    assert parsed.project_path == "group/subgroup/project"
    assert parsed.mr_iid == 123


def test_parse_url_rejects_non_mr_path():
    with pytest.raises(UrlParseError):
        parse_mr_url("https://gitlab.famapp.in/group/project/-/issues/1")


def test_parse_url_rejects_non_numeric_iid():
    with pytest.raises(UrlParseError):
        parse_mr_url(
            "https://gitlab.famapp.in/group/project/-/merge_requests/not-a-number"
        )
