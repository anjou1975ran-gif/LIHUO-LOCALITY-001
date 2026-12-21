import unittest

from banquet_social_projection_034 import (
    BanquetSocialProjection, BanquetViewError, DisclosureRisk,
)
from memory_revision_033 import MemoryRevisionLedger
from relationship_time_032 import RelationshipTimeLedger
from relationship_obligations import RelationshipObligationLedger
from reciprocity import ReciprocityLedger, FavorKind
from test_character_knowledge import make_world


def fixture():
    runtime, knowledge = make_world()
    event = runtime.events[0]
    relationships = RelationshipTimeLedger(runtime)
    relationships.record_history(
        history_id="banquet-intro", event_id=event.event_id,
        actor_ids=("player", "npc-host"), label="Host introduced player.",
    )
    memory = MemoryRevisionLedger(runtime, knowledge, relationships)
    obs = knowledge.observe(
        "player", event.event_id, "player-was-introduced",
        "host-introduces-player-to-room",
    )
    memory.create(
        revision_id="player-memory", actor_id="player",
        history_id="banquet-intro", account="The host welcomed me warmly.",
        confidence=.9,
    )
    obligations = RelationshipObligationLedger(runtime, knowledge)
    obligations.add_confidentiality_obligation(
        obligation_id="host-secret-duty", obligor_id="npc-host",
        beneficiary_id="npc-senior-guest",
        covered_information_ids=("senior-guest-private-dispute",),
        basis="Explicit private disclosure.",
    )
    obligations.add_confidentiality_obligation(
        obligation_id="player-duty", obligor_id="player",
        beneficiary_id="npc-host",
        covered_information_ids=("player-was-introduced",),
        basis="Test confidentiality scope.",
    )
    reciprocity = ReciprocityLedger(runtime)
    reciprocity.propose(
        favor_id="tea-favor", provider_id="npc-host", recipient_id="player",
        kind=FavorKind.RECIPROCAL_EXCHANGE, scope="tea introduction",
        return_term="introduce one supplier",
    )
    reciprocity.respond("tea-favor", actor_id="player", accept=True)
    projection = BanquetSocialProjection(
        runtime, knowledge, memory, relationships, obligations, reciprocity,
    )
    return runtime, knowledge, relationships, memory, obligations, reciprocity, projection, obs


class BanquetSocialProjectionTests(unittest.TestCase):
    def test_actor_view_contains_only_own_memory_and_observations(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        view=p.build(actor_id="player",scene_id="banquet-01",
                     fact_ids=("player-was-introduced","senior-guest-private-dispute"),
                     history_ids=("banquet-intro",))
        self.assertEqual(view.own_memory_accounts,("The host welcomed me warmly.",))
        self.assertIn("player-was-introduced",view.observed_fact_ids)
        self.assertIn("fact:senior-guest-private-dispute:not-observed-by-actor",view.unknowns)

    def test_private_host_obligation_is_not_exposed_to_player(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        view=p.build(actor_id="player",scene_id="banquet-01",fact_ids=(),
                     confidentiality_obligation_ids=("host-secret-duty",))
        self.assertEqual(view.own_confidentiality_duty_ids,())
        self.assertIn("confidentiality:host-secret-duty:not-owned-by-actor",view.unknowns)

    def test_actor_sees_own_confidentiality_boundary(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        view=p.build(actor_id="player",scene_id="banquet-01",fact_ids=("player-was-introduced",),
                     confidentiality_obligation_ids=("player-duty",),
                     proposed_recipients=("npc-companion",))
        self.assertEqual(view.own_confidentiality_duty_ids,("player-duty",))
        self.assertEqual(view.disclosure_assessments[0][2],DisclosureRisk.CONFIDENTIALITY_REVIEW_REQUIRED)

    def test_reciprocity_obligation_only_visible_to_own_obligor(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        view=p.build(actor_id="player",scene_id="banquet-01",fact_ids=(),
                     reciprocity_favor_ids=("tea-favor",))
        self.assertEqual(view.own_reciprocity_obligation_ids,("tea-favor",))
        other=p.build(actor_id="npc-companion",scene_id="banquet-01",fact_ids=(),
                      reciprocity_favor_ids=("tea-favor",))
        self.assertEqual(other.own_reciprocity_obligation_ids,())

    def test_only_active_commitment_between_actor_parties_is_shown(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        rel.propose(commitment_id="promise",proposer_id="npc-host",counterparty_id="player",
                    scope="introduction",terms="introduce to supplier")
        rel.accept("promise",actor_id="player")
        view=p.build(actor_id="player",scene_id="banquet-01",fact_ids=(),
                     commitment_ids=("promise",))
        self.assertEqual(view.active_commitment_ids,("promise",))

    def test_unknown_facts_do_not_generate_reactions(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        view=p.build(actor_id="player",scene_id="banquet-01",
                     fact_ids=("senior-guest-private-dispute",))
        row=view.reactions[0]
        self.assertEqual(row[1],"NO_ACCESS")
        self.assertEqual(row[2],())

    def test_scene_options_do_not_execute_world_actions(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        events=tuple(r.events); version=r.version
        view=p.build(actor_id="player",scene_id="banquet-01",fact_ids=("player-was-introduced",))
        self.assertTrue(any(x.action=="DECLINE_TO_ANSWER" and x.available for x in view.social_options))
        self.assertFalse(next(x for x in view.social_options if x.action=="DISCLOSE_PROTECTED_INFORMATION").available)
        self.assertEqual(tuple(r.events),events); self.assertEqual(r.version,version)

    def test_invalid_actor_and_scene_are_rejected(self):
        r,k,rel,mem,obl,rec,p,o=fixture()
        with self.assertRaisesRegex(BanquetViewError,"ACTOR_NOT_IN_WORLD"):
            p.build(actor_id="ghost",scene_id="banquet-01",fact_ids=())
        with self.assertRaisesRegex(BanquetViewError,"SCENE_ID_REQUIRED"):
            p.build(actor_id="player",scene_id="",fact_ids=())


if __name__=="__main__": unittest.main()
