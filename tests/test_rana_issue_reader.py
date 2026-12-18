import unittest

from experiments.rana.P001.issue_reader import GitHubIssueReader
from experiments.rana.P001.invocation_orchestrator import InvocationOrchestrator
from experiments.rana.P001.rana_github_provider import ProviderError


class FakeProvider:
    def __init__(self, issue_number=7, comments_status="COMPLETE",
                 all_pages=True, consistency="CONSISTENT", error=None):
        self.issue_number = issue_number
        self.comments_status = comments_status
        self.all_pages = all_pages
        self.consistency = consistency
        self.error = error
        self.issue_calls = []
        self.comment_calls = []

    def fetch_issue(self, number):
        self.issue_calls.append(number)
        if self.error:
            raise ProviderError(self.error)
        return {
            "repository_id": "repo-1",
            "repository_full_name": "owner/public-test",
            "issue_number": number,
            "issue_node_id": f"issue-node-{number}",
            "title": "Misleading title must not determine route",
            "state": "open",
        }

    def fetch_all_comments(self, number):
        self.comment_calls.append(number)
        if self.error:
            raise ProviderError(self.error)
        return {
            "status": self.comments_status,
            "all_pages_fetched": self.all_pages,
            "snapshot_consistency": self.consistency,
            "issue_number": number,
            "repository_id": "repo-1",
            "repository_full_name": "owner/public-test",
            "issue_node_id": f"issue-node-{number}",
            "pages_fetched": 1,
            "comment_count": 1,
            "retrieved_at_utc": "2026-12-18T00:00:00Z",
            "error_code": None if self.comments_status == "COMPLETE" else "PAGE_FAILED",
            "comments": [{"id": 101, "issue_number": number, "body": "fixture only"}],
        }


class IssueReaderTests(unittest.TestCase):
    def test_reads_only_exact_configured_issue_number(self):
        provider = FakeProvider()
        reader = GitHubIssueReader(provider, {"INPUT": 7, "OUTPUT": 9})

        result = reader.read_route("INPUT")

        self.assertEqual(result["status"], "EVIDENCE_COMPLETE")
        self.assertEqual(result["issue_number"], 7)
        self.assertEqual(provider.issue_calls, [7])
        self.assertEqual(provider.comment_calls, [7])

    def test_unknown_route_does_not_call_provider(self):
        provider = FakeProvider()
        reader = GitHubIssueReader(provider, {"INPUT": 7})

        result = reader.read_route("OUTPUT")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "ROUTE_NOT_CONFIGURED")
        self.assertEqual(provider.issue_calls, [])
        self.assertEqual(provider.comment_calls, [])

    def test_route_registry_rejects_duplicate_issue_numbers(self):
        with self.assertRaises(ValueError):
            GitHubIssueReader(FakeProvider(), {"INPUT": 7, "OUTPUT": 7})

    def test_incomplete_pagination_becomes_hold_not_empty_success(self):
        provider = FakeProvider(comments_status="INCOMPLETE", all_pages=False)
        reader = GitHubIssueReader(provider, {"TASK": 7})

        result = reader.read_route("TASK")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "PAGE_FAILED")
        self.assertIsNone(result["comments"])

    def test_unknown_snapshot_consistency_becomes_hold(self):
        provider = FakeProvider(consistency="UNKNOWN")
        reader = GitHubIssueReader(provider, {"TASK": 7})

        result = reader.read_route("TASK")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "SOURCE_EVIDENCE_INCOMPLETE")
        self.assertIsNone(result["comments"])

    def test_issue_identity_mismatch_becomes_hold(self):
        provider = FakeProvider()
        original = provider.fetch_all_comments

        def mismatched(number):
            result = original(number)
            result["issue_node_id"] = "wrong-node"
            return result

        provider.fetch_all_comments = mismatched
        reader = GitHubIssueReader(provider, {"TASK": 7})

        result = reader.read_route("TASK")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "SOURCE_EVIDENCE_INVALID")

    def test_comment_count_mismatch_is_rejected(self):
        provider = FakeProvider()
        original = provider.fetch_all_comments

        def mismatched(number):
            result = original(number)
            result["comment_count"] = 2
            return result

        provider.fetch_all_comments = mismatched
        result = GitHubIssueReader(provider, {"TASK": 7}).read_route("TASK")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "SOURCE_EVIDENCE_INVALID")
        self.assertIsNone(result["comments"])

    def test_duplicate_comment_ids_are_rejected(self):
        provider = FakeProvider()
        original = provider.fetch_all_comments

        def duplicated(number):
            result = original(number)
            result["comments"] = [
                {"id": 101, "issue_number": number},
                {"id": 101, "issue_number": number},
            ]
            result["comment_count"] = 2
            return result

        provider.fetch_all_comments = duplicated
        result = GitHubIssueReader(provider, {"TASK": 7}).read_route("TASK")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "SOURCE_EVIDENCE_INVALID")

    def test_provider_error_becomes_hold(self):
        provider = FakeProvider(error="AUTHENTICATION_FAILED")
        reader = GitHubIssueReader(provider, {"TASK": 7})

        result = reader.read_route("TASK")

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["error_code"], "AUTHENTICATION_FAILED")


class InvocationOrchestratorTests(unittest.TestCase):
    def test_complete_routes_produce_evidence_ready_not_resume_allowed(self):
        reader = GitHubIssueReader(FakeProvider(), {"INPUT": 7, "TASK": 8, "OUTPUT": 9})
        result = InvocationOrchestrator(reader).run(["INPUT", "TASK", "OUTPUT"])

        self.assertEqual(result["status"], "EVIDENCE_COMPLETE")
        self.assertEqual(result["decision"], "EVIDENCE_READY_FOR_CORE_REVIEW")
        self.assertEqual(result["tasks_executed"], 0)
        self.assertFalse(result["authorization_performed"])
        self.assertEqual([x["route_key"] for x in result["routes"]], ["INPUT", "TASK", "OUTPUT"])

    def test_empty_route_list_fails_closed(self):
        result = InvocationOrchestrator(
            GitHubIssueReader(FakeProvider(), {"INPUT": 7})
        ).run([])

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["decision"], "COMMAND_STREAM_UNRESOLVED")
        self.assertEqual(result["tasks_executed"], 0)

    def test_malformed_route_request_fails_closed(self):
        result = InvocationOrchestrator(
            GitHubIssueReader(FakeProvider(), {"INPUT": 7})
        ).run([None])

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["decision"], "INVALID_ROUTE_REQUEST")

    def test_duplicate_route_request_fails_closed(self):
        result = InvocationOrchestrator(
            GitHubIssueReader(FakeProvider(), {"INPUT": 7})
        ).run(["INPUT", "INPUT"])

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["decision"], "DUPLICATE_ROUTE_REQUEST")

    def test_one_incomplete_route_holds_invocation_without_erasing_other_evidence(self):
        provider = FakeProvider()
        reader = GitHubIssueReader(provider, {"INPUT": 7, "TASK": 8})
        original = provider.fetch_all_comments

        def partial(number):
            result = original(number)
            if number == 8:
                result["status"] = "INCOMPLETE"
                result["all_pages_fetched"] = False
                result["error_code"] = "COMMENT_PAGE_FETCH_FAILED"
            return result

        provider.fetch_all_comments = partial
        result = InvocationOrchestrator(reader).run(["INPUT", "TASK"])

        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["routes"][0]["status"], "EVIDENCE_COMPLETE")
        self.assertEqual(result["routes"][1]["status"], "HOLD")
        self.assertEqual(result["tasks_executed"], 0)
        self.assertFalse(result["authorization_performed"])


if __name__ == "__main__":
    unittest.main()
