"""Walkthrough 020 tests: independent character responses to rumor notices."""
import unittest

from character_knowledge import RumorNoticeType
from rumor_responses import (
    NoticeStance, RumorNoticeResponse, RumorResponseError, RumorResponseLedger,
)
from test_information_relay import relay_fixture, PUBLIC


def response_fixture():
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
    notice = knowledge.issue_rumor_notice(
        "npc-host", "npc-companion", first.rumor_id,
        RumorNoticeType.CORRECT,
        "The earlier interpretation was inaccurate.",
        corrected_claim="The host was following ordinary banquet courtesy.",
    )
    downstream = knowledge.forward_rumor_notice(
        "npc-companion", "player", notice.notice_id, second.rumor_id,
    )
    return runtime, knowledge, first, second, notice, downstream, RumorResponseLedger(runtime, knowledge)


class RumorResponseTests(unittest.TestCase):
    def test_recipient_can_accept_notice_without_deleting_rumor(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        rumors_before = knowledge.rumors_for("npc-companion")
        response = ledger.respond(
            actor_id="npc-companion", notice_id=notice.notice_id,
            response_id="companion-accepts-correction", stance=NoticeStance.ACCEPT,
            reason="The host is the original source and clarified the intent.",
            confidence=0.8,
        )
        self.assertEqual(response.stance, NoticeStance.ACCEPT)
        self.assertEqual(knowledge.rumors_for("npc-companion"), rumors_before)

    def test_different_recipients_can_react_differently_to_same_correction(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        companion = ledger.respond(
            actor_id="npc-companion", notice_id=notice.notice_id,
            response_id="companion-accept", stance=NoticeStance.ACCEPT,
            reason="Source clarification seems credible.", confidence=0.8,
        )
        player = ledger.respond(
            actor_id="player", notice_id=downstream.notice_id,
            response_id="player-defers", stance=NoticeStance.DEFER,
            reason="I have not met the host enough to judge.", confidence=0.3,
        )
        self.assertEqual(companion.stance, NoticeStance.ACCEPT)
        self.assertEqual(player.stance, NoticeStance.DEFER)

    def test_notice_receipt_does_not_auto_create_response(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        self.assertIsNone(ledger.current_for("npc-companion", notice.notice_id))
        self.assertEqual(ledger.history_for("npc-companion", notice.notice_id), ())

    def test_actor_cannot_respond_to_notice_not_received(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        with self.assertRaisesRegex(RumorResponseError, "NOTICE_NOT_RECEIVED_BY_ACTOR"):
            ledger.respond(
                actor_id="npc-senior-guest", notice_id=notice.notice_id,
                response_id="unauthorized", stance=NoticeStance.ACCEPT,
                reason="I did not receive this.", confidence=0.5,
            )

    def test_response_revision_is_append_only_and_requires_latest_version(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        v1 = ledger.respond(
            actor_id="npc-companion", notice_id=notice.notice_id,
            response_id="companion-defers", stance=NoticeStance.DEFER,
            reason="Need more context.", confidence=0.2,
        )
        v2 = ledger.respond(
            actor_id="npc-companion", notice_id=notice.notice_id,
            response_id="companion-doubts", stance=NoticeStance.DOUBT,
            reason="The clarification may be self-serving.", confidence=0.5,
            supersedes_response_id=v1.response_id,
        )
        self.assertEqual(ledger.history_for("npc-companion", notice.notice_id), (v1, v2))
        with self.assertRaisesRegex(RumorResponseError, "STALE_RESPONSE_REVISION"):
            ledger.respond(
                actor_id="npc-companion", notice_id=notice.notice_id,
                response_id="stale-accept", stance=NoticeStance.ACCEPT,
                reason="Stale revision.", confidence=0.9,
                supersedes_response_id=v1.response_id,
            )

    def test_rejecting_notice_does_not_rewrite_original_rumor(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        before = knowledge.rumors_for("player")
        response = ledger.respond(
            actor_id="player", notice_id=downstream.notice_id,
            response_id="player-rejects", stance=NoticeStance.REJECT,
            reason="I do not trust the correction source.", confidence=0.6,
        )
        self.assertEqual(response.stance, NoticeStance.REJECT)
        self.assertEqual(knowledge.rumors_for("player"), before)

    def test_invalid_confidence_and_missing_reason_are_rejected(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        with self.assertRaisesRegex(RumorResponseError, "RESPONSE_CONFIDENCE_OUT_OF_RANGE"):
            ledger.respond(
                actor_id="npc-companion", notice_id=notice.notice_id,
                response_id="bad-confidence", stance=NoticeStance.DOUBT,
                reason="Invalid.", confidence=1.2,
            )
        with self.assertRaisesRegex(RumorResponseError, "RESPONSE_REASON_REQUIRED"):
            ledger.respond(
                actor_id="npc-companion", notice_id=notice.notice_id,
                response_id="no-reason", stance=NoticeStance.DOUBT,
                reason=" ", confidence=0.5,
            )

    def test_response_ledger_does_not_mutate_world_or_knowledge(self):
        runtime, knowledge, first, second, notice, downstream, ledger = response_fixture()
        events = tuple(runtime.events)
        rumors = {actor: knowledge.rumors_for(actor) for actor in runtime.state}
        notices = {actor: knowledge.notices_for(actor) for actor in runtime.state}
        ledger.respond(
            actor_id="npc-companion", notice_id=notice.notice_id,
            response_id="read-only-response", stance=NoticeStance.DOUBT,
            reason="Insufficient evidence.", confidence=0.4,
        )
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual({actor: knowledge.rumors_for(actor) for actor in runtime.state}, rumors)
        self.assertEqual({actor: knowledge.notices_for(actor) for actor in runtime.state}, notices)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
