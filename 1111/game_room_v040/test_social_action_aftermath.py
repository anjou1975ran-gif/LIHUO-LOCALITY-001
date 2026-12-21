"""Walkthrough 022 tests: per-observer social action aftermath and relationship revisions."""
import unittest

from social_action_aftermath import (
    ActionObservationPolicy, AftermathError, SocialActionAftermathLedger,
)
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world


def aftermath_fixture():
    runtime, knowledge = make_world()
    proposal = SocialActionProposal(
        action_id="guest-toasts-host-022",
        actor_id="player",
        recipient_id="npc-host",
        kind=SocialActionKind.TOAST,
        intent="Offer a respectful toast to the host and acknowledge the invitation.",
        preconditions_met=True,
        context_note="Formal banquet opening.",
    )
    outcome = resolve_and_commit(
        runtime, proposal, RecipientResponse.IGNORE,
        expected_world_version=runtime.version, authority_verified=True,
    )
    action_event, response_event = outcome.committed_event_ids
    observers = ("player", "npc-host", "npc-senior-guest")
    ledger = SocialActionAftermathLedger(
        runtime,
        (
            ActionObservationPolicy(action_event, observers),
            ActionObservationPolicy(response_event, observers),
        ),
    )
    return runtime, knowledge, proposal, outcome, action_event, response_event, ledger


class SocialActionAftermathTests(unittest.TestCase):
    def test_action_intent_and_recipient_response_remain_separate_events(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        action = next(item for item in runtime.events if item.event_id == action_event)
        response = next(item for item in runtime.events if item.event_id == response_event)
        self.assertEqual(action.event_type, "SOCIAL_ACTION_PERFORMED")
        self.assertEqual(action.value["intent"], proposal.intent)
        self.assertEqual(response.event_type, "SOCIAL_RESPONSE_RECORDED")
        self.assertEqual(response.value["response"], "IGNORE")
        self.assertEqual(action.value["action_id"], response.value["action_id"])

    def test_different_observers_can_interpret_the_same_event_differently(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        player = ledger.observe(
            observer_id="player", event_id=response_event,
            observation_id="player-sees-host-ignore-toast",
            interpretation="The host may not have heard the toast over the room noise.",
            confidence=0.45, uncertainty_label="distance and noise limit certainty",
        )
        host = ledger.observe(
            observer_id="npc-host", event_id=response_event,
            observation_id="host-knows-why-no-response",
            interpretation="I chose not to acknowledge the toast while attending another guest.",
            confidence=0.95, uncertainty_label="self-report; motive remains contextual",
        )
        senior = ledger.observe(
            observer_id="npc-senior-guest", event_id=response_event,
            observation_id="senior-reads-public-slight",
            interpretation="The lack of acknowledgement may be a deliberate social slight.",
            confidence=0.35, uncertainty_label="observer inference, not confirmed intent",
        )
        self.assertEqual(len({player.interpretation, host.interpretation, senior.interpretation}), 3)
        self.assertEqual(player.observed_value["response"], "IGNORE")
        self.assertEqual(host.observed_value["response"], "IGNORE")
        self.assertEqual(senior.observed_value["response"], "IGNORE")

    def test_observation_is_actor_owned_and_not_shared_automatically(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        ledger.observe(
            observer_id="player", event_id=action_event,
            observation_id="player-observes-own-toast",
            interpretation="I offered a respectful toast.",
            confidence=1.0, uncertainty_label="own action",
        )
        self.assertEqual(len(ledger.observations_for("player")), 1)
        self.assertEqual(ledger.observations_for("npc-host"), ())
        self.assertEqual(ledger.observations_for("npc-senior-guest"), ())

    def test_observer_without_explicit_policy_is_denied(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        with self.assertRaisesRegex(AftermathError, "OBSERVER_NOT_AUTHORIZED_FOR_EVENT"):
            ledger.observe(
                observer_id="npc-companion", event_id=response_event,
                observation_id="unauthorized-observation",
                interpretation="I saw it.", confidence=0.5,
                uncertainty_label="uncertain",
            )

    def test_relationship_revision_must_use_actor_owned_observation(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        host_observation = ledger.observe(
            observer_id="npc-host", event_id=response_event,
            observation_id="host-response-observation",
            interpretation="I did not acknowledge the toast.",
            confidence=1.0, uncertainty_label="own response",
        )
        with self.assertRaisesRegex(AftermathError, "RELATIONSHIP_BASIS_NOT_OWNED_BY_ACTOR"):
            ledger.add_relationship_revision(
                actor_id="player", counterpart_id="npc-host",
                revision_id="forged-player-view",
                basis_observation_id=host_observation.observation_id,
                familiarity=0.4, trust=0.5, respect=0.6,
                relationship_stakes=0.7, confidence=0.4,
                interpretation="The host disrespected me.",
                uncertainty_label="unverified interpretation",
            )

    def test_each_actor_can_form_a_different_relationship_assessment(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        p = ledger.observe(
            observer_id="player", event_id=response_event,
            observation_id="player-response-view",
            interpretation="The host may not have heard.",
            confidence=0.4, uncertainty_label="uncertain",
        )
        h = ledger.observe(
            observer_id="npc-host", event_id=action_event,
            observation_id="host-action-view",
            interpretation="The guest made a courteous gesture.",
            confidence=0.95, uncertainty_label="own direct observation",
        )
        player_revision = ledger.add_relationship_revision(
            actor_id="player", counterpart_id="npc-host",
            revision_id="player-trust-reading",
            basis_observation_id=p.observation_id,
            familiarity=0.4, trust=0.55, respect=0.65,
            relationship_stakes=0.8, confidence=0.4,
            interpretation="I am unsure whether the host noticed.",
            uncertainty_label="low-confidence interpretation",
        )
        host_revision = ledger.add_relationship_revision(
            actor_id="npc-host", counterpart_id="player",
            revision_id="host-respect-reading",
            basis_observation_id=h.observation_id,
            familiarity=0.3, trust=0.7, respect=0.85,
            relationship_stakes=0.6, confidence=0.9,
            interpretation="The guest showed appropriate respect.",
            uncertainty_label="assessment based on observed action",
        )
        self.assertEqual(player_revision.actor_id, "player")
        self.assertEqual(host_revision.actor_id, "npc-host")
        self.assertNotEqual(player_revision.interpretation, host_revision.interpretation)

    def test_relationship_revisions_are_append_only_and_reject_stale_parent(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        obs = ledger.observe(
            observer_id="player", event_id=response_event,
            observation_id="player-response",
            interpretation="The host did not acknowledge the toast.",
            confidence=0.9, uncertainty_label="directly observed response",
        )
        first = ledger.add_relationship_revision(
            actor_id="player", counterpart_id="npc-host",
            revision_id="player-host-v1", basis_observation_id=obs.observation_id,
            familiarity=0.3, trust=0.4, respect=0.5, relationship_stakes=0.7,
            confidence=0.5, interpretation="I am uncertain about the host.",
            uncertainty_label="initial reading",
        )
        second = ledger.add_relationship_revision(
            actor_id="player", counterpart_id="npc-host",
            revision_id="player-host-v2", basis_observation_id=obs.observation_id,
            familiarity=0.3, trust=0.6, respect=0.6, relationship_stakes=0.7,
            confidence=0.6, interpretation="The room noise may explain the response.",
            uncertainty_label="revised after reflection",
            supersedes_revision_id=first.revision_id,
        )
        self.assertEqual(ledger.relationship_history("player", "npc-host"), (first, second))
        self.assertEqual(ledger.current_relationship("player", "npc-host"), second)
        with self.assertRaisesRegex(AftermathError, "STALE_RELATIONSHIP_REVISION"):
            ledger.add_relationship_revision(
                actor_id="player", counterpart_id="npc-host",
                revision_id="player-host-stale", basis_observation_id=obs.observation_id,
                familiarity=0.3, trust=0.1, respect=0.2, relationship_stakes=0.7,
                confidence=0.2, interpretation="Stale rewrite.",
                uncertainty_label="stale", supersedes_revision_id=first.revision_id,
            )

    def test_aftermath_ledgers_do_not_rewrite_runtime_or_each_other(self):
        runtime, knowledge, proposal, outcome, action_event, response_event, ledger = aftermath_fixture()
        events_before = tuple(runtime.events)
        state_before = runtime.state
        ledger.observe(
            observer_id="player", event_id=response_event,
            observation_id="player-view",
            interpretation="I think the host did not hear.",
            confidence=0.4, uncertainty_label="uncertain",
        )
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual(runtime.state, state_before)
        self.assertEqual(runtime.verify_ledger()[0], True)
        self.assertEqual(ledger.observations_for("npc-host"), ())


if __name__ == "__main__":
    unittest.main()
