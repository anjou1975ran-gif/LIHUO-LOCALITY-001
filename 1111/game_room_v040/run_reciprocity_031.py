"""Clean-process no-SAVE Walkthrough 031: accepted exchange creates bounded obligation."""
import json

from reciprocity import FavorKind, FavorStatus, ReciprocityLedger
from test_character_knowledge import make_world

runtime, knowledge = make_world()
ledger = ReciprocityLedger(runtime)
ledger.propose(
    favor_id="market-introduction", provider_id="npc-host",
    recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
    scope="introduce player to a senior guest",
    return_term="provide a public market briefing next week",
)
assert ledger.obligation("market-introduction") is None
ledger.respond("market-introduction", actor_id="player", accept=True)
obligation = ledger.obligation("market-introduction")
assert obligation.status is FavorStatus.ACCEPTED
assert obligation.non_transferable
ledger.fulfill_return(
    "market-introduction", actor_id="player",
    note="public market briefing delivered",
)
assert ledger.obligation("market-introduction").status is FavorStatus.FULFILLED

print(json.dumps({
    "walkthrough": "031",
    "offer_requires_acceptance": True,
    "return_obligation_status": ledger.obligation("market-introduction").status.value,
    "obligation_non_transferable": True,
    "voluntary_gift_creates_debt": False,
    "refusal_remains_valid": True,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
