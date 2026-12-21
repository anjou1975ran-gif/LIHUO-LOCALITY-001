"""Clean-process no-SAVE Walkthrough 023: partial scene visibility and conflicting accounts."""
import json

from partial_scene_accounts import PartialSceneAccountBuilder, SceneAccountAuditor
from social_action_aftermath import ActionObservationPolicy, SocialActionAftermathLedger
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world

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
aftermath.observe(
    observer_id="player", event_id=action_event,
    observation_id="player-action-view",
    interpretation="I offered a respectful toast.",
    confidence=1.0, uncertainty_label="own action",
)
aftermath.observe(
    observer_id="npc-host", event_id=action_event,
    observation_id="host-action-view",
    interpretation="The guest offered a toast.",
    confidence=0.95, uncertainty_label="directly observed",
)
aftermath.observe(
    observer_id="npc-host", event_id=response_event,
    observation_id="host-response-view",
    interpretation="I did not respond because I was attending another guest.",
    confidence=0.95, uncertainty_label="self-report; motive remains contextual",
)
aftermath.observe(
    observer_id="npc-senior-guest", event_id=response_event,
    observation_id="senior-response-view",
    interpretation="The host's silence may have been a deliberate slight.",
    confidence=0.35, uncertainty_label="inference; not confirmed",
)
builder = PartialSceneAccountBuilder(aftermath)
auditor = SceneAccountAuditor(builder)
player = builder.build("player", proposal.action_id)
senior = builder.build("npc-senior-guest", proposal.action_id)
comparison = auditor.compare(
    proposal.action_id, ("npc-host", "npc-senior-guest")
)
assert player.unknown_components == ("recipient_response",)
assert senior.unknown_components == ("actor_action",)
assert comparison.unresolved
assert comparison.differences[0].status == "UNRESOLVED_DIFFERENCE"
assert runtime.verify_ledger()[0]

print(json.dumps({
    "walkthrough": "023",
    "player_unknown": list(player.unknown_components),
    "senior_guest_unknown": list(senior.unknown_components),
    "conflict_status": comparison.differences[0].status,
    "conflicting_interpretations": list(comparison.differences[0].actor_interpretations),
    "automatic_winner": None,
    "runtime_ledger_valid": runtime.verify_ledger()[0],
    "runtime_version": runtime.version,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
