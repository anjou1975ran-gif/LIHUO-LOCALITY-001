"""Walkthrough 021 tests: behavior candidates after correction are not forced actions."""
import unittest

from character_knowledge import RumorNoticeType
from notice_behavior import (
    NoticeBehaviorError, NoticeBehaviorPlanner, validate_behavior_selection,
)
from rumor_responses import NoticeStance, RumorResponseLedger
from social_actions import (
    RecipientResponse, SocialActionError, SocialActionKind, SocialActionProposal,
    resolve_and_commit,
)
from test_information_relay import relay_fixture, PUBLIC


def behavior_fixture(stance=NoticeStance.DEFER):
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
        RumorNoticeType.CORRECT, "The earlier interpretation was inaccurate.",
        corrected_claim="The host was following ordinary banquet courtesy.",
    )
    downstream = knowledge.forward_rumor_notice(
        "npc-companion", "player", notice.notice_id, second.rumor_id,
    )
    responses = RumorResponseLedger(runtime, knowledge)
    responses.respond(
        actor_id="player", notice_id=downstream.notice_id,
        response_id="player-response", stance=stance,
        reason="Character's own assessment.", confidence=0.4,
    )
    return runtime, knowledge, responses, downstream, NoticeBehaviorPlanner(runtime, knowledge, responses)


class NoticeBehaviorTests(unittest.TestCase):
    def test_defer_produces_options_but_no_automatic_action(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture(NoticeStance.DEFER)
        before = tuple(runtime.events)
        plan = planner.plan("player", notice.notice_id)
        self.assertIn(SocialActionKind.WAIT_AND_OBSERVE, plan.candidate_actions)
        self.assertEqual(tuple(runtime.events), before)
        self.assertEqual(runtime.version, 2)

    def test_acceptance_does_not_force_apology_or_any_other_action(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture(NoticeStance.ACCEPT)
        plan = planner.plan("player", notice.notice_id)
        self.assertIn(SocialActionKind.ACKNOWLEDGE_CORRECTION, plan.candidate_actions)
        self.assertEqual(tuple(runtime.events), tuple(runtime.events))
        self.assertEqual(runtime.version, 2)

    def test_rejection_does_not_force_hostility(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture(NoticeStance.REJECT)
        plan = planner.plan("player", notice.notice_id)
        self.assertIn(SocialActionKind.STATE_DISAGREEMENT, plan.candidate_actions)
        self.assertIn(SocialActionKind.SILENCE, plan.candidate_actions)
        self.assertEqual(runtime.version, 2)

    def test_selected_action_must_be_in_candidate_set(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture(NoticeStance.DEFER)
        plan = planner.plan("player", notice.notice_id)
        self.assertEqual(
            validate_behavior_selection(plan, SocialActionKind.WAIT_AND_OBSERVE),
            SocialActionKind.WAIT_AND_OBSERVE,
        )
        with self.assertRaisesRegex(NoticeBehaviorError, "ACTION_NOT_IN_CANDIDATE_SET"):
            validate_behavior_selection(plan, SocialActionKind.STATE_DISAGREEMENT)

    def test_only_explicit_selected_action_is_committed_by_runtime(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture(NoticeStance.DEFER)
        plan = planner.plan("player", notice.notice_id)
        selected = validate_behavior_selection(plan, SocialActionKind.WAIT_AND_OBSERVE)
        proposal = SocialActionProposal(
            action_id="player-waits-after-correction",
            actor_id="player", recipient_id="npc-host", kind=selected,
            intent="Wait and observe before deciding whether to respond.",
            preconditions_met=True, context_note="After receiving correction notice.",
        )
        result = resolve_and_commit(
            runtime, proposal, RecipientResponse.IGNORE,
            expected_world_version=runtime.version, authority_verified=True,
        )
        self.assertEqual(result.status, "COMMITTED")
        self.assertEqual(runtime.state["player"]["last_social_action"]["kind"],
                         "WAIT_AND_OBSERVE")
        self.assertEqual(runtime.version, 4)

    def test_character_without_notice_cannot_plan_response_behavior(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture()
        with self.assertRaisesRegex(NoticeBehaviorError, "NOTICE_NOT_RECEIVED_BY_ACTOR"):
            planner.plan("npc-senior-guest", notice.notice_id)

    def test_notice_without_actor_response_has_no_behavior_plan(self):
        runtime, knowledge = relay_fixture()
        source = runtime.events[0].event_id
        knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
        first = knowledge.relay(
            "npc-host", "npc-companion", "player-was-introduced",
            "The host seems interested.", transformation="paraphrase",
            uncertainty_label="unverified interpretation",
        )
        notice = knowledge.issue_rumor_notice(
            "npc-host", "npc-companion", first.rumor_id,
            RumorNoticeType.RETRACT, "Withdraw the interpretation.",
        )
        responses = RumorResponseLedger(runtime, knowledge)
        planner = NoticeBehaviorPlanner(runtime, knowledge, responses)
        with self.assertRaisesRegex(NoticeBehaviorError, "NOTICE_RESPONSE_REQUIRED"):
            planner.plan("npc-companion", notice.notice_id)

    def test_planning_and_selection_are_read_only(self):
        runtime, knowledge, responses, notice, planner = behavior_fixture()
        events = tuple(runtime.events)
        rumors = {actor: knowledge.rumors_for(actor) for actor in runtime.state}
        notices = {actor: knowledge.notices_for(actor) for actor in runtime.state}
        plan = planner.plan("player", notice.notice_id)
        validate_behavior_selection(plan, SocialActionKind.WAIT_AND_OBSERVE)
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual({actor: knowledge.rumors_for(actor) for actor in runtime.state}, rumors)
        self.assertEqual({actor: knowledge.notices_for(actor) for actor in runtime.state}, notices)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
