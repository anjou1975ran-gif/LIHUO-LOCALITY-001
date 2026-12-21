"""Walkthrough 014 tests: separate action intent, recipient response, and commit."""
import unittest

from social_actions import (
    RecipientResponse, SocialActionError, SocialActionKind,
    SocialActionProposal, resolve_and_commit,
)
from world_runtime import CommitStatus
from test_character_knowledge import make_world


def proposal(action_id="greet-host", preconditions=True):
    return SocialActionProposal(
        action_id=action_id, actor_id="player", recipient_id="npc-host",
        kind=SocialActionKind.GREET, intent="Acknowledge the host politely.",
        preconditions_met=preconditions, context_note="Banquet opening.",
    )


class SocialActionTests(unittest.TestCase):
    def test_acceptance_is_a_separate_recipient_fact_and_commits_atomically(self):
        runtime, knowledge = make_world()
        result = resolve_and_commit(
            runtime, proposal(), RecipientResponse.ACCEPT,
            expected_world_version=runtime.version, authority_verified=True,
        )
        self.assertEqual(result.status, CommitStatus.COMMITTED.value)
        self.assertEqual(len(result.committed_event_ids), 2)
        self.assertEqual(runtime.state["player"]["last_social_action"]["kind"], "GREET")
        self.assertEqual(runtime.state["npc-host"]["last_social_response"]["response"], "ACCEPT")
        self.assertTrue(runtime.verify_ledger()[0])

    def test_decline_does_not_rewrite_actor_intent(self):
        runtime, knowledge = make_world()
        result = resolve_and_commit(
            runtime, proposal(), RecipientResponse.DECLINE,
            expected_world_version=runtime.version, authority_verified=True,
        )
        self.assertEqual(result.consequence_label, "RESPONSE_DECLINED")
        self.assertEqual(runtime.state["player"]["last_social_action"]["intent"],
                         "Acknowledge the host politely.")
        self.assertEqual(runtime.state["npc-host"]["last_social_response"]["response"],
                         "DECLINE")

    def test_ignore_and_counter_remain_distinct_responses(self):
        for response, expected in (
            (RecipientResponse.IGNORE, "NO_ACKNOWLEDGEMENT"),
            (RecipientResponse.COUNTER, "COUNTER_RESPONSE"),
        ):
            runtime, knowledge = make_world()
            result = resolve_and_commit(
                runtime, proposal(), response,
                expected_world_version=runtime.version, authority_verified=True,
            )
            self.assertEqual(result.consequence_label, expected)

    def test_missing_authority_holds_without_world_mutation(self):
        runtime, knowledge = make_world()
        before = tuple(runtime.events)
        result = resolve_and_commit(
            runtime, proposal(), RecipientResponse.ACCEPT,
            expected_world_version=runtime.version, authority_verified=False,
        )
        self.assertEqual(result.status, CommitStatus.HOLD.value)
        self.assertEqual(tuple(runtime.events), before)
        self.assertIn("AUTHORITY_NOT_VERIFIED", result.reasons)

    def test_unmet_action_preconditions_are_rejected_before_commit(self):
        runtime, knowledge = make_world()
        with self.assertRaisesRegex(SocialActionError, "ACTION_PRECONDITIONS_NOT_MET"):
            resolve_and_commit(
                runtime, proposal(preconditions=False), RecipientResponse.ACCEPT,
                expected_world_version=runtime.version, authority_verified=True,
            )
        self.assertEqual(runtime.version, 2)

    def test_stale_world_version_holds_without_partial_events(self):
        runtime, knowledge = make_world()
        before = tuple(runtime.events)
        result = resolve_and_commit(
            runtime, proposal(), RecipientResponse.ACCEPT,
            expected_world_version=runtime.version - 1, authority_verified=True,
        )
        self.assertEqual(result.status, CommitStatus.HOLD.value)
        self.assertEqual(tuple(runtime.events), before)

    def test_idempotent_replay_does_not_duplicate_events(self):
        runtime, knowledge = make_world()
        first = resolve_and_commit(
            runtime, proposal(), RecipientResponse.ACCEPT,
            expected_world_version=runtime.version, authority_verified=True,
        )
        second = resolve_and_commit(
            runtime, proposal(), RecipientResponse.ACCEPT,
            expected_world_version=runtime.version, authority_verified=True,
        )
        self.assertEqual(first.status, CommitStatus.COMMITTED.value)
        self.assertEqual(second.status, CommitStatus.IDEMPOTENT_REPLAY.value)
        self.assertEqual(first.committed_event_ids, second.committed_event_ids)
        self.assertEqual(runtime.version, 4)

    def test_unknown_recipient_is_rejected(self):
        runtime, knowledge = make_world()
        invalid = SocialActionProposal(
            action_id="unknown-target", actor_id="player", recipient_id="not-in-world",
            kind=SocialActionKind.TOAST, intent="Offer a toast.",
            preconditions_met=True,
        )
        with self.assertRaisesRegex(SocialActionError, "RECIPIENT_NOT_IN_WORLD"):
            resolve_and_commit(
                runtime, invalid, RecipientResponse.ACCEPT,
                expected_world_version=runtime.version, authority_verified=True,
            )
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
