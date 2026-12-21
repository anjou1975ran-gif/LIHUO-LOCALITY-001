"""Clean-process no-SAVE Walkthrough 022: separate action, response, observation, and relationship."""
import json

from social_action_aftermath import ActionObservationPolicy, SocialActionAftermathLedger
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world

runtime, knowledge = make_world()
proposal = SocialActionProposal(
    action_id="guest-toasts-host-022",
    actor_id="player", recipient_id="npc-host",
    kind=SocialActionKind.TOAST,
    intent="Offer a respectful toast to the host and acknowledge the invitation.",
    preconditions_met=True, context_note="Formal banquet opening.",
)
outcome = resolve_and_commit(
    runtime, proposal, RecipientResponse.IGNORE,
    expected_world_version=runtime.version, authority_verified=True,
)
action_event, response_event = outcome.committed_event_ids
observers = ("player", "npc-host", "npc-senior-guest")
aftermath = SocialActionAftermathLedger(
    runtime,
    (
        ActionObservationPolicy(action_event, observers),
        ActionObservationPolicy(response_event, observers),
    ),
)
player_obs = aftermath.observe(
    observer_id="player", event_id=response_event,
    observation_id="player-sees-host-ignore",
    interpretation="The host may not have heard over the room noise.",
    confidence=0.45, uncertainty_label="distance and noise limit certainty",
)
host_obs = aftermath.observe(
    observer_id="npc-host", event_id=response_event,
    observation_id="host-knows-no-ack",
    interpretation="I chose not to acknowledge while attending another guest.",
    confidence=0.95, uncertainty_label="self-report; motive remains contextual",
)
senior_obs = aftermath.observe(
    observer_id="npc-senior-guest", event_id=response_event,
    observation_id="senior-reads-slight",
    interpretation="The lack of acknowledgement may be a deliberate slight.",
    confidence=0.35, uncertainty_label="observer inference, not confirmed intent",
)
player_relation = aftermath.add_relationship_revision(
    actor_id="player", counterpart_id="npc-host",
    revision_id="player-host-assessment",
    basis_observation_id=player_obs.observation_id,
    familiarity=0.4, trust=0.55, respect=0.65, relationship_stakes=0.8,
    confidence=0.4, interpretation="I am unsure whether the host noticed.",
    uncertainty_label="low-confidence interpretation",
)
assert len({player_obs.interpretation, host_obs.interpretation, senior_obs.interpretation}) == 3
assert aftermath.observations_for("npc-host") == (host_obs,)
assert runtime.verify_ledger()[0]

print(json.dumps({
    "walkthrough": "022",
    "runtime_action_event": action_event,
    "runtime_response_event": response_event,
    "recipient_response": "IGNORE",
    "observer_interpretations": {
        "player": player_obs.interpretation,
        "npc-host": host_obs.interpretation,
        "npc-senior-guest": senior_obs.interpretation,
    },
    "relationship_revision_owner": player_relation.actor_id,
    "relationship_counterpart": player_relation.counterpart_id,
    "runtime_version": runtime.version,
    "runtime_ledger_valid": runtime.verify_ledger()[0],
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
