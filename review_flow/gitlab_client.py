import gitlab

from review_flow.errors import GitLabClientError


def create_gitlab_client(base_url: str, token: str) -> gitlab.Gitlab:
    try:
        gl = gitlab.Gitlab(base_url, private_token=token)
        gl.auth()
    except gitlab.exceptions.GitlabError as exc:
        raise GitLabClientError(
            f"Failed to authenticate with GitLab at {base_url}"
        ) from exc
    return gl
