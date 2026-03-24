from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class ParsedMrUrl:
    host: str
    project_path: str
    mr_iid: int


@dataclass(frozen=True)
class DiffRefs:
    base_sha: str
    start_sha: str
    head_sha: str


@dataclass(frozen=True)
class CloneInfo:
    project_id: int
    repo_url: str
    branch: str


class RequestChangesMode(str, Enum):
    EXPLICIT_API = "explicit_request_changes"
    FALLBACK_DIFF_DISCUSSION = "fallback_unresolved_diff_discussion"
