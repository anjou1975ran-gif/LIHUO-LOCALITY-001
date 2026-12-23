"""Source-grounded public dialogue with native 051 and 052 emission."""
from dataclasses import dataclass
from datetime import datetime, timezone
from actor_perspective_turn_assembly_051 import ActorVoice051, DirectedRelationshipContext051
from disclosure_guarded_turn_052 import DisclosureGuardedTurnAssembler052
from grant_registry_052 import GrantRegistry
from social_disclosure_052 import Scene, SceneScope, Sensitivity, Intelligence, DisclosureRequest

PUBLIC = {"announcement": "夏天成即將宣布重要安排"}
SOURCE = "seed:INITIAL_WORLD_STATE:PUBLICLY_KNOWN_FACTS:1"
# Voice choices approximate the source's CORE_TEMPERAMENT, not new facts.
VOICES = {
    "R_XIAXIN": ActorVoice051("formal","reserved","indirect"),
    "R_XIAYUCHENG": ActorVoice051("neutral","reserved","direct"),
    "R_XIABINGBING": ActorVoice051("casual","warm","direct"),
    "R_LINSISI": ActorVoice051("formal","reserved","indirect"),
}
# Ordinal mapping of directed source relationships; unspecified pairs conservative.
RELATIONS = {
    ("R_XIAXIN","R_XIAYUCHENG"): (.8,.2,.4),
    ("R_XIAYUCHENG","R_XIAXIN"): (.8,.1,.4),
    ("R_XIAYUCHENG","R_XIABINGBING"): (.8,.2,.4),
    ("R_XIABINGBING","R_XIAYUCHENG"): (.8,.4,.5),
    ("R_LINSISI","R_XIAXIN"): (.7,.1,.7),
    ("R_LINSISI","R_XIAYUCHENG"): (.7,0,.7),
    ("R_XIABINGBING","R_LINSISI"): (.6,.2,.5),
}
@dataclass(frozen=True)
class Clause:
    candidate_id: str
    source_text: str
    status: str
    accepted_source_ids: tuple
    hold_reason: str | None = None
    clarification_prompt: str | None = None

@dataclass(frozen=True)
class Disposition:
    actor_id: str
    counterpart_id: str
    original_utterance: str
    clauses: tuple

def public_disposition(actor, counterpart, utterance, requested_fact):
    clauses = (Clause("c1", PUBLIC[requested_fact], "SUPPORTED_ACCEPTED", (SOURCE,)),) if requested_fact in PUBLIC else ()
    return Disposition(actor,counterpart,utterance,clauses)

def public_reply(world, player, npc, utterance, topic):
    from demo_movement import ACTORS
    if player == npc or player not in ACTORS or npc not in ACTORS:
        return None
    state = world.state
    if player not in state or npc not in state:
        return None
    room = state[player]["location"]
    if room != state[npc]["location"] or topic not in PUBLIC:
        return None
    # Include every co-located listener, including the seated host.
    audience = frozenset(a for a, s in state.items()
                         if s.get("location") == room or
                         (room == "客廳" and a == "夏天成" and s.get("location") == "客廳輪椅"))
    now = datetime.now(timezone.utc)
    disposition = public_disposition(npc,player,utterance,topic)
    scene = Scene(world.world_id+":"+room, SceneScope.PUBLIC_TABLE,
                  audience, "banquet_dialogue", world.world_id)
    item = Intelligence("public-announcement","夏天成","夏天成",SOURCE,
                        PUBLIC[topic],Sensitivity.PUBLIC,True,True)
    request = DisclosureRequest(npc,scene,item,audience-{npc},now)
    guarded = DisclosureGuardedTurnAssembler052(world,GrantRegistry())
    prepared = guarded.prepare(disposition=disposition,voice=VOICES[npc],
        relationship=DirectedRelationshipContext051(npc,player,*RELATIONS.get((npc,player),(.5,.3,.5))),
        disclosure_requests={"c1":request})
    if prepared.turn.write_performed or not prepared.turn.accepted_clause_ids:
        return None
    emitted = []
    ok,_ = guarded.emit(prepared,emission_time=now,sink=emitted.append)
    return emitted[0] if ok and len(emitted)==1 else None
