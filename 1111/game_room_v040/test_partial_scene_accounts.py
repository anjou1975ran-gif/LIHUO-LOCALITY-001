"""Walkthrough 023 tests: partial actor views and unresolved interpretation conflicts."""
import unittest

from partial_scene_accounts import (
    PartialSceneAccountBuilder, SceneAccountAuditor, SceneAccountError,
)
from social_action_aftermath import ActionObservationPolicy, SocialActionAftermathLedger
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world


def partial_scene_fixture():
    runtime, knowledge = make_world()
    proposal = SocialActionProposal(
        action_id="guest-toasts-host-023",
        actor_id="player", recipient_id="npc-host",
        kind=SocialActionKind.TOAST,
        intent="Offer a respectful toast to the host.",
        preconditions_met=True, context_note="Formal banquet.",
    )
    outcome = resolve_and_commit(
        runtime, proposal, RecipientResponse.IGNORE,
        expected_world_version=runtime.version, authority_verified=True,
    )
    action_event, response_event = outcome.committed_event_ids
    aftermath = SocialActionAftermathLedger(
        runtime,
        (
            ActionObservationPolicy(action_event, ("player", "npc-host")),
            ActionObservationPolicy(response_event, ("npc-host", "npc-senior-guest")),
        ),
    )
    player_action = aftermath.observe(
        observer_id="player", event_id=action_event,
        observation_id="player-action-view",
        interpretation="I offered a respectful toast.",
        confidence=1.0, uncertainty_label="own action",
    )
    host_action = aftermath.observe(
        observer_id="npc-host", event_id=action_event,
        observation_id="host-action-view",
        interpretation="The guest offered a toast.",
        confidence=0.95, uncertainty_label="directly observed",
    )
    host_response = aftermath.observe(
        observer_id="npc-host", event_id=response_event,
        observation_id="host-response-view",
        interpretation="I did not respond because I was attending another guest.",
        confidence=0.95, uncertainty_label="self-report; motive remains contextual",
    )
    senior_response = aftermath.observe(
        observer_id="npc-senior-guest", event_id=response_event,
        observation_id="senior-response-view",
        interpretation="The host's silence may have been a deliberate slight.",
        confidence=0.35, uncertainty_label="inference; not confirmed",
    )
    builder = PartialSceneAccountBuilder(aftermath)
    auditor = SceneAccountAuditor(builder)
    return runtime, knowledge, aftermath, builder, auditor, outcome, (
        player_action, host_action, host_response, senior_response
    )


class PartialSceneAccountTests(unittest.TestCase):
    def test_actor_who_saw_only_action_keeps_response_unknown(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        account = builder.build("player", "guest-toasts-host-023")
        self.assertEqual(account.action_observation_ids, ("player-action-view",))
        self.assertEqual(account.response_observation_ids, ())
        self.assertEqual(account.unknown_components, ("recipient_response",))

    def test_actor_who_saw_only_response_keeps_action_unknown(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        account = builder.build("npc-senior-guest", "guest-toasts-host-023")
        self.assertEqual(account.action_observation_ids, ())
        self.assertEqual(account.response_observation_ids, ("senior-response-view",))
        self.assertEqual(account.unknown_components, ("actor_action",))

    def test_character_account_never_contains_another_actors_observation(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        account = builder.build("player", "guest-toasts-host-023")
        refs = {obs_id for _, obs_id, _ in account.interpretations}
        self.assertEqual(refs, {"player-action-view"})
        self.assertNotIn("host-response-view", refs)
        self.assertNotIn("senior-response-view", refs)

    def test_auditor_reports_conflicting_interpretations_without_selecting_truth(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        comparison = auditor.compare(
            "guest-toasts-host-023", ("npc-host", "npc-senior-guest")
        )
        response_differences = [
            item for item in comparison.differences
            if item.event_type == "SOCIAL_RESPONSE_RECORDED"
        ]
        self.assertEqual(len(response_differences), 1)
        self.assertEqual(response_differences[0].status, "UNRESOLVED_DIFFERENCE")
        self.assertTrue(comparison.unresolved)
        self.assertIn("No account is selected as truth", comparison.boundary)

    def test_partial_accounts_keep_unobserved_components_unknown_in_comparison(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        comparison = auditor.compare(
            "guest-toasts-host-023", ("player", "npc-senior-guest")
        )
        self.assertEqual(comparison.accounts[0].unknown_components, ("recipient_response",))
        self.assertEqual(comparison.accounts[1].unknown_components, ("actor_action",))

    def test_actor_without_any_observation_cannot_get_scene_account(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        with self.assertRaisesRegex(SceneAccountError, "ACTOR_HAS_NO_OBSERVATION_FOR_ACTION"):
            builder.build("npc-companion", "guest-toasts-host-023")

    def test_duplicate_or_empty_audit_actor_list_is_rejected(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        with self.assertRaisesRegex(SceneAccountError, "ACTOR_LIST_EMPTY_OR_DUPLICATED"):
            auditor.compare("guest-toasts-host-023", ())
        with self.assertRaisesRegex(SceneAccountError, "ACTOR_LIST_EMPTY_OR_DUPLICATED"):
            auditor.compare("guest-toasts-host-023", ("player", "player"))

    def test_comparison_does_not_resolve_beliefs_or_mutate_runtime(self):
        runtime, knowledge, aftermath, builder, auditor, outcome, records = partial_scene_fixture()
        events_before = tuple(runtime.events)
        state_before = runtime.state
        knowledge_before = {
            actor: (knowledge.view_for(actor), knowledge.rumors_for(actor))
            for actor in runtime.state
        }
        comparison = auditor.compare(
            "guest-toasts-host-023", ("player", "npc-host", "npc-senior-guest")
        )
        self.assertTrue(comparison.unresolved)
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual(runtime.state, state_before)
        self.assertEqual({
            actor: (knowledge.view_for(actor), knowledge.rumors_for(actor))
            for actor in runtime.state
        }, knowledge_before)
        self.assertTrue(runtime.verify_ledger()[0])


if __name__ == "__main__":
    unittest.main()
