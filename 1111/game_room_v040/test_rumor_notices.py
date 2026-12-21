"""Walkthrough 019 tests: append-only rumor corrections, retractions, and notice reach."""
import unittest

from character_knowledge import (
    KnowledgeError, RumorNoticeType,
)
from test_information_relay import relay_fixture, PUBLIC


def notice_fixture():
    runtime, knowledge = relay_fixture()
    source = runtime.events[0].event_id
    knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
    first = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced",
        "The host seems especially interested in the new guest.",
        transformation="paraphrase",
        uncertainty_label="first-hand interpretation; not verified",
    )
    second = knowledge.relay_rumor(
        "npc-companion", "player", first.rumor_id, first.transmitted_claim,
    )
    return runtime, knowledge, source, first, second


class RumorNoticeTests(unittest.TestCase):
    def test_correction_notice_reaches_first_recipient_and_preserves_original_rumor(self):
        runtime, knowledge, source, first, second = notice_fixture()
        before = knowledge.rumors_for("npc-companion")
        notice = knowledge.issue_rumor_notice(
            "npc-host", "npc-companion", first.rumor_id,
            RumorNoticeType.CORRECT,
            "I was only being polite; do not infer special interest.",
            corrected_claim="The host's interest was ordinary formal courtesy.",
        )
        self.assertEqual(notice.target_rumor_id, first.rumor_id)
        self.assertEqual(notice.corrected_claim,
                         "The host's interest was ordinary formal courtesy.")
        self.assertEqual(knowledge.rumors_for("npc-companion"), before)
        self.assertEqual(knowledge.notices_for("npc-companion"), (notice,))

    def test_correction_notice_can_follow_direct_child_rumor_downstream(self):
        runtime, knowledge, source, first, second = notice_fixture()
        parent_notice = knowledge.issue_rumor_notice(
            "npc-host", "npc-companion", first.rumor_id,
            RumorNoticeType.CORRECT,
            "The earlier interpretation was inaccurate.",
            corrected_claim="The host was following ordinary banquet courtesy.",
        )
        forwarded = knowledge.forward_rumor_notice(
            "npc-companion", "player", parent_notice.notice_id, second.rumor_id,
        )
        self.assertEqual(forwarded.parent_notice_id, parent_notice.notice_id)
        self.assertEqual(forwarded.target_rumor_id, second.rumor_id)
        self.assertEqual(forwarded.notice_chain, ("npc-host", "npc-companion", "player"))
        self.assertEqual(forwarded.issuer_id, "npc-host")
        self.assertEqual(knowledge.notices_for("player"), (forwarded,))

    def test_retraction_is_a_notice_not_deletion_of_prior_heard_content(self):
        runtime, knowledge, source, first, second = notice_fixture()
        original = knowledge.rumors_for("npc-companion")
        notice = knowledge.issue_rumor_notice(
            "npc-host", "npc-companion", first.rumor_id,
            RumorNoticeType.RETRACT,
            "I withdraw the earlier interpretation; it was unsupported.",
        )
        self.assertIsNone(notice.corrected_claim)
        self.assertEqual(knowledge.rumors_for("npc-companion"), original)
        self.assertEqual(notice.notice_type, RumorNoticeType.RETRACT)

    def test_issuer_must_have_verified_source_evidence(self):
        runtime, knowledge, source, first, second = notice_fixture()
        with self.assertRaisesRegex(KnowledgeError, "NOTICE_ISSUER_LACKS_VERIFIED_SOURCE"):
            knowledge.issue_rumor_notice(
                "npc-senior-guest", "npc-companion", first.rumor_id,
                RumorNoticeType.CORRECT, "I correct this.",
                corrected_claim="Different claim.",
            )

    def test_notice_is_only_delivered_to_recipient_who_holds_target_rumor(self):
        runtime, knowledge, source, first, second = notice_fixture()
        with self.assertRaisesRegex(KnowledgeError, "RECIPIENT_DOES_NOT_HOLD_TARGET_RUMOR"):
            knowledge.issue_rumor_notice(
                "npc-host", "npc-senior-guest", first.rumor_id,
                RumorNoticeType.RETRACT, "Withdraw the rumor.",
            )

    def test_downstream_notice_requires_direct_child_and_authorized_route(self):
        runtime, knowledge, source, first, second = notice_fixture()
        notice = knowledge.issue_rumor_notice(
            "npc-host", "npc-companion", first.rumor_id,
            RumorNoticeType.RETRACT, "Withdraw the rumor.",
        )
        with self.assertRaisesRegex(KnowledgeError, "RECIPIENT_DOES_NOT_HOLD_TARGET_RUMOR"):
            knowledge.forward_rumor_notice(
                "npc-companion", "player", notice.notice_id, first.rumor_id,
            )
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_NOTICE_NOT_AUTHORIZED"):
            knowledge.forward_rumor_notice(
                "npc-companion", "npc-senior-guest", notice.notice_id, second.rumor_id,
            )

    def test_correction_requires_corrected_claim_and_retraction_forbids_one(self):
        runtime, knowledge, source, first, second = notice_fixture()
        with self.assertRaisesRegex(KnowledgeError, "CORRECTION_CLAIM_REQUIRED"):
            knowledge.issue_rumor_notice(
                "npc-host", "npc-companion", first.rumor_id,
                RumorNoticeType.CORRECT, "Correction without corrected claim.",
            )
        with self.assertRaisesRegex(KnowledgeError, "RETRACTION_CANNOT_SET_CORRECTED_CLAIM"):
            knowledge.issue_rumor_notice(
                "npc-host", "npc-companion", first.rumor_id,
                RumorNoticeType.RETRACT, "Withdraw.", corrected_claim="Replacement.",
            )

    def test_notice_tracking_is_append_only_and_world_runtime_is_unchanged(self):
        runtime, knowledge, source, first, second = notice_fixture()
        events = tuple(runtime.events)
        parent = knowledge.issue_rumor_notice(
            "npc-host", "npc-companion", first.rumor_id,
            RumorNoticeType.CORRECT, "Correction.", corrected_claim="Corrected claim.",
        )
        child = knowledge.forward_rumor_notice(
            "npc-companion", "player", parent.notice_id, second.rumor_id,
        )
        self.assertEqual(knowledge.notices_for("npc-companion"), (parent,))
        self.assertEqual(knowledge.notices_for("player"), (child,))
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
