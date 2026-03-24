class ReviewFlowError(Exception):
    """Base error for review flow operations."""


class UrlParseError(ReviewFlowError):
    """Raised when a merge request URL cannot be parsed."""


class GitLabClientError(ReviewFlowError):
    """Raised for authentication or GitLab API client issues."""


class MergeRequestServiceError(ReviewFlowError):
    """Raised for merge request service failures."""


class GitOperationError(ReviewFlowError):
    """Raised when clone/checkout operations fail."""
