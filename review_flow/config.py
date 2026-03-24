import argparse


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Clone GitLab MR source and post dummy review comments."
    )
    parser.add_argument("--mr-url", required=True, help="GitLab merge request URL")
    parser.add_argument("--token", default="", help="GitLab API token")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions only, skip auth/network/clone",
    )
    parser.add_argument(
        "--keep-workdir",
        action="store_true",
        help="Retain local clone directory for debugging",
    )
    return parser.parse_args()
