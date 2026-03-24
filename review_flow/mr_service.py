from dataclasses import dataclass

import gitlab

from review_flow.errors import MergeRequestServiceError
from review_flow.models import CloneInfo, DiffRefs, ParsedMrUrl, RequestChangesMode


@dataclass
class MergeRequestService:
    gl: gitlab.Gitlab
    project: object
    mr: object

    @classmethod
    def from_parsed_url(
        cls, gl: gitlab.Gitlab, parsed: ParsedMrUrl
    ) -> "MergeRequestService":
        project = gl.projects.get(parsed.project_path)
        mr = project.mergerequests.get(parsed.mr_iid)
        return cls(gl=gl, project=project, mr=mr)

    def get_diff_refs(self) -> DiffRefs:
        refs = getattr(self.mr, "diff_refs", None) or {}
        return DiffRefs(
            base_sha=refs.get("base_sha", ""),
            start_sha=refs.get("start_sha", ""),
            head_sha=refs.get("head_sha", ""),
        )

    def post_general_comment(self, body: str) -> dict:
        return self.mr.notes.create({"body": body})

    def post_line_comment(
        self,
        body: str,
        old_path: str,
        new_path: str,
        new_line: int,
    ) -> dict:
        refs = self.get_diff_refs()
        payload = {
            "body": body,
            "position": {
                "position_type": "text",
                "base_sha": refs.base_sha,
                "start_sha": refs.start_sha,
                "head_sha": refs.head_sha,
                "old_path": old_path,
                "new_path": new_path,
                "new_line": new_line,
            },
        }
        return self.mr.discussions.create(payload)

    def pick_fallback_position(self) -> dict[str, object]:
        refs = self.get_diff_refs()
        changes = self.mr.changes().get("changes", [])
        for change in changes:
            new_path = change.get("new_path")
            old_path = change.get("old_path") or new_path
            if new_path:
                return {
                    "position_type": "text",
                    "base_sha": refs.base_sha,
                    "start_sha": refs.start_sha,
                    "head_sha": refs.head_sha,
                    "old_path": old_path,
                    "new_path": new_path,
                    "new_line": 1,
                }
        raise MergeRequestServiceError("Unable to determine fallback line position")

    def request_changes(self, body: str) -> RequestChangesMode:
        try:
            self.gl.http_post(
                f"/projects/{self.project.id}/merge_requests/{self.mr.iid}/reviews",
                post_data={"state": "request_changes", "body": body},
            )
            return RequestChangesMode.EXPLICIT_API
        except Exception as exc:
            message = str(exc).lower()
            if (
                "404" in message
                or "405" in message
                or "501" in message
                or "not found" in message
            ):
                self.mr.discussions.create(
                    {
                        "body": f"[BOT] Changes requested: {body}",
                        "position": self.pick_fallback_position(),
                    }
                )
                return RequestChangesMode.FALLBACK_DIFF_DISCUSSION
            if isinstance(exc, gitlab.exceptions.GitlabError):
                raise
            raise MergeRequestServiceError("Unexpected request-changes error") from exc

    def list_recent_bot_notes(self) -> list[dict]:
        notes = self.mr.notes.list()
        result = []
        for note in notes:
            body = getattr(note, "body", "")
            if "[BOT]" in body:
                result.append({"body": body})
        return result

    def get_source_repo_clone_info(self) -> CloneInfo:
        source_project_id = getattr(self.mr, "source_project_id", None)
        source_branch = getattr(self.mr, "source_branch", None)
        source_project = self.gl.projects.get(source_project_id)
        return CloneInfo(
            project_id=source_project_id,
            repo_url=source_project.http_url_to_repo,
            branch=source_branch,
        )
