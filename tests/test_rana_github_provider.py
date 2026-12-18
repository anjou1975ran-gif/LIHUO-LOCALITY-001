import json
import unittest
from urllib.parse import urlparse

from experiments.rana.P001.rana_github_provider import (
    GitHubReadOnlyProvider,
    HttpResponse,
    ProviderError,
)


OWNER = "anjou1975ran-gif"
REPO = "LIHUO-LOCALITY-001"
ROOT = f"https://api.github.com/repos/{OWNER}/{REPO}"
ISSUE_URL = f"{ROOT}/issues/7"
COMMENTS_URL = f"{ISSUE_URL}/comments"


def response(payload, status=200, headers=None):
    return HttpResponse(
        status=status,
        headers=headers or {},
        body=json.dumps(payload).encode("utf-8"),
    )


def issue_payload(updated_at="2026-12-18T09:00:00Z", number=7):
    return {
        "id": 700,
        "node_id": "I_kwDO-test",
        "number": number,
        "repository_url": ROOT,
        "title": "Misleading surface title",
        "state": "open",
        "body": "Fixture only",
        "created_at": "2026-12-18T08:00:00Z",
        "updated_at": updated_at,
        "user": {"login": "test-actor"},
    }


def comment(comment_id, issue_url=ISSUE_URL):
    return {
        "id": comment_id,
        "node_id": f"IC_kwDO-{comment_id}",
        "issue_url": issue_url,
        "body": f"fixture comment {comment_id}",
        "created_at": "2026-12-18T08:30:00Z",
        "updated_at": "2026-12-18T08:30:00Z",
        "author_association": "OWNER",
        "user": {"login": "test-actor"},
    }


class FakeTransport:
    def __init__(self, routes):
        self.routes = list(routes)
        self.calls = []

    def get(self, url, headers, timeout):
        self.calls.append((url, dict(headers), timeout))
        if not self.routes:
            raise AssertionError(f"Unexpected request: {url}")
        expected_url, result = self.routes.pop(0)
        if expected_url != url:
            raise AssertionError(f"Expected {expected_url}, got {url}")
        if isinstance(result, Exception):
            raise result
        return result


def base_routes(comment_pages):
    return [
        (ROOT, response({
            "id": 1472649171,
            "full_name": f"{OWNER}/{REPO}",
            "visibility": "public",
            "default_branch": "main",
            "private": False,
        })),
        (ISSUE_URL, response(issue_payload())),
        *comment_pages,
        (ISSUE_URL, response(issue_payload())),
    ]


class GitHubReadOnlyProviderTests(unittest.TestCase):
    def test_follows_all_link_header_pages_and_returns_complete_snapshot(self):
        page1 = f"{COMMENTS_URL}?per_page=1&page=1"
        page2 = f"{COMMENTS_URL}?per_page=1&page=2"
        transport = FakeTransport(base_routes([
            (page1, response([comment(101)], headers={
                "Link": f'<{page2}>; rel="next", <{page2}>; rel="last"'
            })),
            (page2, response([comment(102)])),
        ]))
        provider = GitHubReadOnlyProvider(
            OWNER, REPO, expected_repository_id=1472649171,
            transport=transport, per_page=1,
        )

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "COMPLETE")
        self.assertTrue(result["all_pages_fetched"])
        self.assertEqual(result["pages_fetched"], 2)
        self.assertEqual(result["comment_count"], 2)
        self.assertEqual([c["id"] for c in result["comments"]], [101, 102])
        self.assertEqual(result["snapshot_consistency"], "CONSISTENT")
        self.assertTrue(all(call[1].get("Accept") for call in transport.calls))

    def test_page_two_failure_is_incomplete_not_empty_success(self):
        page1 = f"{COMMENTS_URL}?per_page=1&page=1"
        page2 = f"{COMMENTS_URL}?per_page=1&page=2"
        transport = FakeTransport(base_routes([
            (page1, response([comment(101)], headers={
                "Link": f'<{page2}>; rel="next"'
            })),
            (page2, response({"message": "server error"}, status=503)),
        ])[:-1])
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport, per_page=1)

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertFalse(result["all_pages_fetched"])
        self.assertEqual(result["comments"], [])
        self.assertEqual(result["error_code"], "COMMENT_PAGE_FETCH_FAILED")

    def test_empty_terminal_page_is_a_complete_empty_comment_set(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        transport = FakeTransport(base_routes([(page1, response([]))]))
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(result["comment_count"], 0)
        self.assertEqual(result["comments"], [])

    def test_duplicate_comment_id_across_pages_is_incomplete(self):
        page1 = f"{COMMENTS_URL}?per_page=1&page=1"
        page2 = f"{COMMENTS_URL}?per_page=1&page=2"
        transport = FakeTransport(base_routes([
            (page1, response([comment(101)], headers={"Link": f'<{page2}>; rel="next"'})),
            (page2, response([comment(101)])),
        ])[:-1])
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport, per_page=1)

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["error_code"], "COMMENT_PAGINATION_INCOMPLETE")

    def test_wrong_issue_url_in_comment_is_rejected(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        transport = FakeTransport(base_routes([(page1, response([
            comment(101, issue_url=f"{ROOT}/issues/8")
        ]))])[:-1])
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["error_code"], "ISSUE_IDENTITY_MISMATCH")

    def test_issue_number_mismatch_raises(self):
        transport = FakeTransport([
            (ROOT, response({
                "id": 1472649171, "full_name": f"{OWNER}/{REPO}",
                "visibility": "public", "default_branch": "main", "private": False,
            })),
            (ISSUE_URL, response(issue_payload(number=8))),
        ])
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)
        with self.assertRaises(ProviderError) as ctx:
            provider.fetch_issue(7)
        self.assertEqual(ctx.exception.code, "ISSUE_IDENTITY_MISMATCH")

    def test_repository_immutable_id_mismatch_is_rejected(self):
        transport = FakeTransport([(ROOT, response({
            "id": 999, "full_name": f"{OWNER}/{REPO}",
            "visibility": "public", "default_branch": "main", "private": False,
        }))])
        provider = GitHubReadOnlyProvider(
            OWNER, REPO, expected_repository_id=1472649171, transport=transport
        )
        with self.assertRaises(ProviderError) as ctx:
            provider.fetch_repository_metadata()
        self.assertEqual(ctx.exception.code, "REPOSITORY_NOT_ALLOWED")

    def test_pagination_link_cannot_escape_exact_issue_endpoint(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        evil = f"https://api.github.com/repos/other/repo/issues/1/comments?page=2"
        transport = FakeTransport(base_routes([
            (page1, response([comment(101)], headers={"Link": f'<{evil}>; rel="next"'})),
        ])[:-1])
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["error_code"], "REPOSITORY_NOT_ALLOWED")

    def test_only_get_transport_method_is_exposed_and_used(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        transport = FakeTransport(base_routes([(page1, response([]))]))
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)
        provider.fetch_all_comments(7)

        self.assertTrue(all(urlparse(call[0]).scheme == "https" for call in transport.calls))
        self.assertTrue(all(call[1]["User-Agent"].startswith("LIHUO-RANA") for call in transport.calls))
        self.assertFalse(hasattr(provider, "post"))
        self.assertFalse(hasattr(provider, "create_issue"))
        self.assertFalse(hasattr(provider, "add_comment"))

    def test_redirect_response_is_rejected(self):
        transport = FakeTransport([(ROOT, response(
            {"message": "redirect"}, status=302,
            headers={"Location": "https://example.invalid/collect"},
        ))])
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)

        with self.assertRaises(ProviderError) as ctx:
            provider.fetch_repository_metadata()

        self.assertEqual(ctx.exception.code, "PROVIDER_INTERNAL_ERROR")
        self.assertEqual(len(transport.calls), 1)

    def test_token_is_never_in_evidence_urls_or_provider_errors(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        transport = FakeTransport(base_routes([(page1, response([]))]))
        provider = GitHubReadOnlyProvider(
            OWNER, REPO, token="secret-token-fixture", transport=transport
        )
        result = provider.fetch_all_comments(7)

        self.assertNotIn("secret-token-fixture", repr(result))
        self.assertTrue(all("secret-token-fixture" not in call[0] for call in transport.calls))
        self.assertTrue(all(call[1].get("Authorization") == "Bearer secret-token-fixture" for call in transport.calls))

    def test_issue_change_during_pagination_marks_snapshot_unknown(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        routes = [
            (ROOT, response({
                "id": 1472649171, "full_name": f"{OWNER}/{REPO}",
                "visibility": "public", "default_branch": "main", "private": False,
            })),
            (ISSUE_URL, response(issue_payload(updated_at="2026-12-18T09:00:00Z"))),
            (page1, response([comment(101)])),
            (ISSUE_URL, response(issue_payload(updated_at="2026-12-18T09:01:00Z"))),
        ]
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=FakeTransport(routes))

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["snapshot_consistency"], "UNKNOWN")
        self.assertEqual(result["error_code"], "SNAPSHOT_CONSISTENCY_UNKNOWN")

    def test_page_evidence_redacts_query_values(self):
        page1 = f"{COMMENTS_URL}?per_page=100&page=1"
        transport = FakeTransport(base_routes([(page1, response([]))]))
        provider = GitHubReadOnlyProvider(OWNER, REPO, transport=transport)

        result = provider.fetch_all_comments(7)

        self.assertEqual(result["page_evidence"][0]["page_url"], COMMENTS_URL)


if __name__ == "__main__":
    unittest.main()
