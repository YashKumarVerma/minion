from urllib.parse import urlparse

from review_flow.errors import UrlParseError
from review_flow.models import ParsedMrUrl


def parse_mr_url(mr_url: str) -> ParsedMrUrl:
    parsed = urlparse(mr_url)

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise UrlParseError("URL must include a valid scheme and host")

    parts = [part for part in parsed.path.split("/") if part]
    marker = ["-", "merge_requests"]
    for idx in range(len(parts) - 2):
        if parts[idx : idx + 2] == marker:
            project_parts = parts[:idx]
            iid_str = parts[idx + 2]
            break
    else:
        raise UrlParseError("URL must contain /-/merge_requests/<iid>")

    if not project_parts:
        raise UrlParseError("Project path is missing")

    try:
        mr_iid = int(iid_str)
    except ValueError as exc:
        raise UrlParseError("Merge request IID must be numeric") from exc

    host = f"{parsed.scheme}://{parsed.netloc}"
    return ParsedMrUrl(host=host, project_path="/".join(project_parts), mr_iid=mr_iid)
