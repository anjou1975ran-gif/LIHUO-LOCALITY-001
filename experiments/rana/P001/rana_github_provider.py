"""Read-only GitHub REST provider for RANA P001.

Only GET requests are exposed. The transport is injectable for deterministic tests.
No credentials are read from files or command-line arguments.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener


API_ROOT = "https://api.github.com"
_ACCEPT = "application/vnd.github+json"
_API_VERSION = "2022-11-28"
_NEXT_LINK = re.compile(r'<([^>]+)>\s*;\s*rel="next"')


class ProviderError(Exception):
    """A typed, credential-safe provider failure."""

    def __init__(self, code: str, message: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {message}" if message else code)


@dataclass(frozen=True)
class HttpResponse:
    status: int
    headers: Mapping[str, str]
    body: bytes


class Transport(Protocol):
    def get(self, url: str, headers: Mapping[str, str], timeout: float) -> HttpResponse:
        """Perform exactly one HTTP GET."""


class _NoRedirectHandler(HTTPRedirectHandler):
    """GitHub API reads must not silently follow redirects to another resource."""

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> None:
        return None


class UrllibGetTransport:
    """Small stdlib transport. It deliberately has no generic request method."""

    def __init__(self) -> None:
        self._opener = build_opener(_NoRedirectHandler())

    def get(self, url: str, headers: Mapping[str, str], timeout: float) -> HttpResponse:
        request = Request(url, headers=dict(headers), method="GET")
        try:
            with self._opener.open(request, timeout=timeout) as response:
                return HttpResponse(
                    status=response.status,
                    headers=dict(response.headers.items()),
                    body=response.read(),
                )
        except HTTPError as exc:
            # Never include request headers or token-bearing objects in errors.
            return HttpResponse(
                status=exc.code,
                headers=dict(exc.headers.items()) if exc.headers else {},
                body=exc.read(),
            )
        except TimeoutError as exc:
            raise ProviderError("NETWORK_TIMEOUT") from exc
        except URLError as exc:
            reason = getattr(exc, "reason", None)
            if isinstance(reason, TimeoutError):
                raise ProviderError("NETWORK_TIMEOUT") from exc
            raise ProviderError("PROVIDER_INTERNAL_ERROR", "network request failed") from exc


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _header(headers: Mapping[str, str], name: str) -> str:
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return ""


def _safe_page_url(url: str) -> str:
    """Remove query values from evidence URLs; never record credentials."""
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def _parse_link_next(link_header: str) -> str | None:
    for match in _NEXT_LINK.finditer(link_header or ""):
        return match.group(1)
    return None


class GitHubReadOnlyProvider:
    """Repository-bound, GET-only GitHub Issues/comments reader."""

    def __init__(
        self,
        owner: str,
        repository: str,
        *,
        expected_repository_id: int | str | None = None,
        token: str | None = None,
        transport: Transport | None = None,
        timeout: float = 15.0,
        per_page: int = 100,
    ) -> None:
        if not re.fullmatch(r"[A-Za-z0-9-]+", owner) or not re.fullmatch(
            r"[A-Za-z0-9_.-]+", repository
        ):
            raise ValueError("invalid repository coordinates")
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100")
        self.owner = owner
        self.repository = repository
        self.full_name = f"{owner}/{repository}"
        self.expected_repository_id = str(expected_repository_id) if expected_repository_id else None
        self.timeout = timeout
        self.per_page = per_page
        self.transport = transport or UrllibGetTransport()
        self.token = token if token is not None else os.environ.get("RANA_GITHUB_TOKEN")
        self._repo_metadata: dict[str, Any] | None = None

    @property
    def _repo_api_url(self) -> str:
        return f"{API_ROOT}/repos/{self.owner}/{self.repository}"

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": _ACCEPT,
            "X-GitHub-Api-Version": _API_VERSION,
            "User-Agent": "LIHUO-RANA-P001-ReadOnly-Provider",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _get_json(self, url: str) -> tuple[Any, HttpResponse]:
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.netloc != "api.github.com":
            raise ProviderError("REPOSITORY_NOT_ALLOWED", "URL origin is not allowlisted")
        response = self.transport.get(url, self._headers(), self.timeout)
        if response.status in (401, 403):
            if response.status == 403 and (
                _header(response.headers, "X-RateLimit-Remaining") == "0"
                or "secondary rate limit" in response.body.decode("utf-8", "ignore").lower()
            ):
                raise ProviderError("RATE_LIMITED", "GitHub API rate limit")
            raise ProviderError("AUTHENTICATION_FAILED", "GitHub rejected the read request")
        if response.status == 404:
            raise ProviderError("ISSUE_NOT_FOUND", "GitHub resource not found")
        if response.status == 429:
            raise ProviderError("SECONDARY_RATE_LIMITED", "GitHub API throttled request")
        if response.status >= 500:
            raise ProviderError("PROVIDER_INTERNAL_ERROR", f"GitHub HTTP {response.status}")
        if response.status < 200 or response.status >= 300:
            raise ProviderError("PROVIDER_INTERNAL_ERROR", f"GitHub HTTP {response.status}")
        try:
            return json.loads(response.body.decode("utf-8")), response
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("INVALID_JSON") from exc

    def fetch_repository_metadata(self) -> dict[str, Any]:
        data, response = self._get_json(self._repo_api_url)
        actual_full_name = data.get("full_name")
        actual_id = str(data.get("id", ""))
        if actual_full_name != self.full_name:
            raise ProviderError("REPOSITORY_NOT_ALLOWED", "repository full name mismatch")
        if self.expected_repository_id and actual_id != self.expected_repository_id:
            raise ProviderError("REPOSITORY_NOT_ALLOWED", "immutable repository ID mismatch")
        self._repo_metadata = {
            "repository_id": actual_id,
            "repository_full_name": actual_full_name,
            "visibility": data.get("visibility"),
            "default_branch": data.get("default_branch"),
            "private": data.get("private"),
            "http_status": response.status,
            "retrieved_at_utc": _utc_now(),
        }
        return dict(self._repo_metadata)

    def _ensure_repository(self) -> dict[str, Any]:
        return self._repo_metadata or self.fetch_repository_metadata()

    def fetch_issue(self, issue_number: int) -> dict[str, Any]:
        if not isinstance(issue_number, int) or isinstance(issue_number, bool) or issue_number <= 0:
            raise ValueError("issue_number must be a positive integer")
        repo_meta = self._ensure_repository()
        data, response = self._get_json(f"{self._repo_api_url}/issues/{issue_number}")
        if data.get("number") != issue_number or data.get("repository_url") != self._repo_api_url:
            raise ProviderError("ISSUE_IDENTITY_MISMATCH", "Issue number or repository mismatch")
        return {
            "repository_id": repo_meta["repository_id"],
            "repository_full_name": self.full_name,
            "issue_number": issue_number,
            "issue_node_id": data.get("node_id"),
            "title": data.get("title"),
            "state": data.get("state"),
            "body": data.get("body"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
            "author_login": (data.get("user") or {}).get("login"),
            "http_status": response.status,
            "retrieved_at_utc": _utc_now(),
        }

    def fetch_all_comments(self, issue_number: int) -> dict[str, Any]:
        issue_before = self.fetch_issue(issue_number)
        next_url = (
            f"{self._repo_api_url}/issues/{issue_number}/comments"
            f"?per_page={self.per_page}&page=1"
        )
        seen_pages: set[str] = set()
        seen_comment_ids: set[int] = set()
        comments: list[dict[str, Any]] = []
        page_evidence: list[dict[str, Any]] = []
        error_code: str | None = None

        while next_url:
            parsed = urlparse(next_url)
            if parsed.scheme != "https" or parsed.netloc != "api.github.com":
                error_code = "REPOSITORY_NOT_ALLOWED"
                break
            expected_comments_path = f"/repos/{self.owner}/{self.repository}/issues/{issue_number}/comments"
            query = parse_qs(parsed.query, keep_blank_values=True)
            if parsed.path != expected_comments_path or set(query) - {"per_page", "page"}:
                error_code = "REPOSITORY_NOT_ALLOWED"
                break
            page_key = next_url
            if page_key in seen_pages:
                error_code = "COMMENT_PAGINATION_INCOMPLETE"
                break
            seen_pages.add(page_key)
            retrieved_at = _utc_now()
            try:
                payload, response = self._get_json(next_url)
            except ProviderError as exc:
                error_code = (
                    "COMMENT_PAGE_FETCH_FAILED"
                    if exc.code not in ("REPOSITORY_NOT_ALLOWED",)
                    else exc.code
                )
                page_evidence.append({
                    "page_url": _safe_page_url(next_url),
                    "http_status": None,
                    "comment_count": 0,
                    "has_next": None,
                    "retrieved_at_utc": retrieved_at,
                    "error_code": error_code,
                })
                break
            if not isinstance(payload, list):
                error_code = "INVALID_JSON"
                break
            page_ids: set[int] = set()
            for item in payload:
                if not isinstance(item, dict) or not isinstance(item.get("id"), int):
                    error_code = "INVALID_JSON"
                    break
                if item["id"] in seen_comment_ids or item["id"] in page_ids:
                    error_code = "COMMENT_PAGINATION_INCOMPLETE"
                    break
                page_ids.add(item["id"])
                issue_url = item.get("issue_url")
                expected_issue_url = f"{self._repo_api_url}/issues/{issue_number}"
                if issue_url != expected_issue_url:
                    error_code = "ISSUE_IDENTITY_MISMATCH"
                    break
                comments.append({
                    "id": item["id"],
                    "node_id": item.get("node_id"),
                    "issue_number": issue_number,
                    "author_login": (item.get("user") or {}).get("login"),
                    "author_association": item.get("author_association"),
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                    "body": item.get("body"),
                })
            if error_code:
                break
            seen_comment_ids.update(page_ids)
            next_link = _parse_link_next(_header(response.headers, "Link"))
            page_evidence.append({
                "page_url": _safe_page_url(next_url),
                "http_status": response.status,
                "comment_count": len(payload),
                "has_next": bool(next_link),
                "retrieved_at_utc": retrieved_at,
            })
            if next_link:
                next_url = urljoin(next_url, next_link)
            else:
                next_url = ""

        if error_code is None:
            issue_after = self.fetch_issue(issue_number)
            if issue_after["issue_node_id"] != issue_before["issue_node_id"]:
                error_code = "ISSUE_IDENTITY_MISMATCH"
            elif issue_after["updated_at"] != issue_before["updated_at"]:
                error_code = "SNAPSHOT_CONSISTENCY_UNKNOWN"

        complete = error_code is None and bool(page_evidence) and page_evidence[-1]["has_next"] is False
        status = "COMPLETE" if complete else "INCOMPLETE"
        return {
            "status": status,
            "repository_id": issue_before["repository_id"],
            "repository_full_name": self.full_name,
            "issue_number": issue_number,
            "issue_node_id": issue_before["issue_node_id"],
            "retrieved_at_utc": _utc_now(),
            "pages_fetched": len(page_evidence),
            "comment_count": len(comments),
            "page_evidence": page_evidence,
            "all_pages_fetched": complete,
            "snapshot_consistency": "CONSISTENT" if complete else "UNKNOWN",
            "error_code": error_code,
            "comments": comments if complete else [],
        }

    def fetch_rate_limit_metadata(self) -> dict[str, Any]:
        data, response = self._get_json(f"{API_ROOT}/rate_limit")
        return {
            "http_status": response.status,
            "retrieved_at_utc": _utc_now(),
            "resources": data.get("resources", {}),
            "rate": data.get("rate", {}),
        }


__all__ = [
    "GitHubReadOnlyProvider",
    "HttpResponse",
    "ProviderError",
    "UrllibGetTransport",
]
