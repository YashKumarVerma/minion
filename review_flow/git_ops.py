import os
import subprocess
from pathlib import Path

from review_flow.errors import GitOperationError


def clone_and_checkout(
    repo_url: str,
    branch: str,
    target_dir: Path,
    token: str | None = None,
) -> Path:
    env = os.environ.copy()
    if token:
        env["GITLAB_TOKEN"] = token

    try:
        subprocess.run(
            ["git", "clone", repo_url, str(target_dir)],
            check=True,
            env=env,
        )
        subprocess.run(
            ["git", "-C", str(target_dir), "checkout", branch],
            check=True,
            env=env,
        )
    except subprocess.CalledProcessError as exc:
        raise GitOperationError(
            "Failed to clone repository or checkout source branch"
        ) from exc

    return target_dir
