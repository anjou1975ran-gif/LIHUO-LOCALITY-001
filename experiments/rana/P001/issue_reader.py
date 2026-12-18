"""Invocation-scoped Issue reader for RANA P001.

This layer converts Provider evidence into route-labelled bundles. It does not
interpret Issue prose, authorize commands, or decide whether work may resume.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .rana_github_provider import GitHubReadOnlyProvider, ProviderError


@dataclass(frozen=True)
class IssueRoute:
    route_key: str
    issue_number: int


class GitHubIssueReader:
    """Read only exact, preconfigured Issue numbers from one bound Provider."""

    def __init__(
        self,
        provider: GitHubReadOnlyProvider,
        routes: Mapping[str, int],
    ) -> None:
        if not routes:
            raise ValueError("at least one exact route is required")
        normalized: dict[str, int] = {}
        for key, number in routes.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("route keys must be non-empty strings")
            if not isinstance(number, int) or isinstance(number, bool) or number <= 0:
                raise ValueError(f"route {key!r} must map to a positive Issue number")
            if number in normalized.values():
                raise ValueError(f"duplicate Issue number in route registry: {number}")
            normalized[key] = number
        self.provider = provider
        self.routes = normalized

    def read_route(self, route_key: str) -> dict[str, Any]:
        """Read one exact configured route; never search or infer by title/label."""
        if route_key not in self.routes:
            return {
                "route_key": route_key,
                "status": "HOLD",
                "error_code": "ROUTE_NOT_CONFIGURED",
                "issue": None,
                "comments": None,
                "evidence_summary": None,
            }

        issue_number = self.routes[route_key]
        try:
            issue = self.provider.fetch_issue(issue_number)
            comments = self.provider.fetch_all_comments(issue_number)
        except ProviderError as exc:
            return {
                "route_key": route_key,
                "issue_number": issue_number,
                "status": "HOLD",
                "error_code": exc.code,
                "issue": None,
                "comments": None,
                "evidence_summary": None,
            }

        issue_identity_valid = (
            issue.get("issue_number") == issue_number
            and bool(issue.get("repository_id"))
            and bool(issue.get("repository_full_name"))
            and bool(issue.get("issue_node_id"))
        )
        comment_items = comments.get("comments")
        comment_ids = [
            item.get("id") for item in comment_items
            if isinstance(item, dict)
        ] if isinstance(comment_items, list) else []
        comments_valid = (
            isinstance(comment_items, list)
            and len(comment_items) == comments.get("comment_count")
            and all(isinstance(item, dict) for item in comment_items)
            and all(isinstance(item.get("id"), int) and not isinstance(item.get("id"), bool)
                    for item in comment_items)
            and len(comment_ids) == len(set(comment_ids))
            and all(item.get("issue_number") == issue_number for item in comment_items)
        )
        cross_identity_valid = (
            comments.get("issue_number") == issue_number
            and comments.get("repository_id") == issue.get("repository_id")
            and comments.get("repository_full_name") == issue.get("repository_full_name")
            and comments.get("issue_node_id") == issue.get("issue_node_id")
        )
        complete = (
            issue_identity_valid
            and cross_identity_valid
            and comments.get("status") == "COMPLETE"
            and comments.get("all_pages_fetched") is True
            and comments.get("snapshot_consistency") == "CONSISTENT"
            and comments.get("issue_number") == issue_number
            and comments.get("repository_id") == issue.get("repository_id")
            and comments.get("repository_full_name") == issue.get("repository_full_name")
            and comments.get("issue_node_id") == issue.get("issue_node_id")
            and isinstance(comments.get("pages_fetched"), int)
            and comments.get("pages_fetched", 0) > 0
            and comments_valid
        )
        if not complete:
            return {
                "route_key": route_key,
                "issue_number": issue_number,
                "status": "HOLD",
                "error_code": comments.get("error_code") or (
                    "SOURCE_EVIDENCE_INVALID" if not issue_identity_valid or not comments_valid or not cross_identity_valid
                    else "SOURCE_EVIDENCE_INCOMPLETE"
                ),
                "issue": issue,
                "comments": None,
                "evidence_summary": {
                    "pages_fetched": comments.get("pages_fetched"),
                    "comment_count": comments.get("comment_count"),
                    "all_pages_fetched": comments.get("all_pages_fetched"),
                    "snapshot_consistency": comments.get("snapshot_consistency"),
                },
            }

        return {
            "route_key": route_key,
            "issue_number": issue_number,
            "status": "EVIDENCE_COMPLETE",
            "error_code": None,
            "issue": issue,
            "comments": comments["comments"],
            "evidence_summary": {
                "repository_id": issue["repository_id"],
                "repository_full_name": issue["repository_full_name"],
                "issue_number": issue_number,
                "issue_node_id": issue["issue_node_id"],
                "pages_fetched": comments["pages_fetched"],
                "comment_count": comments["comment_count"],
                "all_pages_fetched": True,
                "snapshot_consistency": "CONSISTENT",
                "retrieved_at_utc": comments["retrieved_at_utc"],
            },
        }


__all__ = ["GitHubIssueReader", "IssueRoute"]
