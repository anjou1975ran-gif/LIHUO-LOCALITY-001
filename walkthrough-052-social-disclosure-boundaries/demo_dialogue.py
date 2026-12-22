"""DEMO source-bound 051 integration fixture; not a replacement for 050."""
from types import SimpleNamespace
from actor_perspective_turn_assembly_051 import (
    ActorPerspectiveTurnAssembler051, ActorVoice051, DirectedRelationshipContext051)
from disposition_contract_050_bridge import validate_disposition_for_051

# Public opening fact from original seed blob b6f2f40beabdf65fb4e7b2a6b0143a04ee5c5743.
PUBLIC = {"announcement": "夏天成即將宣布重要安排"}
def public_disposition(actor, counterpart, utterance, requested_fact):
    # Only exact public facts are accepted. Unknown/private keys never become text.
    supported = requested_fact in PUBLIC
    clauses = (SimpleNamespace(candidate_id="c1", source_text=PUBLIC[requested_fact],
        status="SUPPORTED_ACCEPTED", accepted_source_ids=("seed:INITIAL_WORLD_STATE:PUBLICLY_KNOWN_FACTS:1",)),) if supported else ()
    return SimpleNamespace(actor_id=actor, counterpart_id=counterpart,
        original_utterance=utterance, clauses=clauses)

def public_reply(world, player, npc, utterance, topic):
    from demo_movement import ACTORS
    if player == npc or player not in ACTORS or npc not in ACTORS:
        return None
    if world.state[player]["location"] != world.state[npc]["location"]:
        return None
    if topic not in PUBLIC:
        return None
    disposition = public_disposition(npc,player,utterance,topic)
    if validate_disposition_for_051(disposition):
        return None
    result = ActorPerspectiveTurnAssembler051(world).assemble(
        disposition=disposition,voice=ActorVoice051(),
        relationship=DirectedRelationshipContext051(npc,player,.5,.3,.5))
    if result.write_performed or not result.accepted_clause_ids:
        return None
    return result.text
