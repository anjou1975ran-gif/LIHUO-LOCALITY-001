import unittest

from banquet_information_flow_040 import BanquetFact040, BanquetInformationFlow040
from character_knowledge import KnowledgeError, Visibility
from test_character_knowledge import make_world


def setup_flow():
    runtime,_=make_world()
    facts=(
      BanquetFact040("public-introduction",runtime.events[0].event_id,
        "The host introduced the new guest to the room.",Visibility.PUBLIC,()),
      BanquetFact040("private-business-dispute",runtime.events[1].event_id,
        "The senior guest disclosed a business dispute to the host.",Visibility.PRIVATE,
        ("npc-host","npc-senior-guest"),(("npc-host","player"),("npc-host","npc-companion"))),
    )
    return runtime,BanquetInformationFlow040(runtime,facts)


class BanquetInformationFlow040Tests(unittest.TestCase):
    def test_public_scene_fact_reaches_only_explicit_observers(self):
        runtime,flow=setup_flow()
        flow.observe_public_scene_fact("public-introduction",
            ("player","npc-host","npc-companion","npc-senior-guest"))
        for actor in ("player","npc-host","npc-companion","npc-senior-guest"):
            self.assertIn("public-introduction",flow.actor_fact_ids(actor))

    def test_private_scene_fact_visible_only_to_authorized_observers(self):
        runtime,flow=setup_flow()
        flow.observe_private_scene_fact("private-business-dispute","npc-host")
        flow.observe_private_scene_fact("private-business-dispute","npc-senior-guest")
        self.assertIn("private-business-dispute",flow.actor_fact_ids("npc-host"))
        self.assertIn("private-business-dispute",flow.actor_fact_ids("npc-senior-guest"))
        self.assertNotIn("private-business-dispute",flow.actor_fact_ids("player"))
        self.assertNotIn("private-business-dispute",flow.actor_fact_ids("npc-companion"))

    def test_unauthorized_actor_cannot_observe_private_fact(self):
        runtime,flow=setup_flow()
        with self.assertRaisesRegex(KnowledgeError,"KNOWLEDGE_ACCESS_DENIED"):
            flow.observe_private_scene_fact("private-business-dispute","player")

    def test_exact_relay_requires_explicit_edge_and_adds_provenance(self):
        runtime,flow=setup_flow()
        flow.observe_private_scene_fact("private-business-dispute","npc-host")
        record=flow.relay_exact("npc-host","player","private-business-dispute")
        self.assertEqual(record.relayed_by,"npc-host")
        self.assertEqual(record.actor_id,"player")
        self.assertIn("private-business-dispute",flow.actor_fact_ids("player"))

    def test_unlisted_relay_edge_is_rejected(self):
        runtime,flow=setup_flow()
        flow.observe_private_scene_fact("private-business-dispute","npc-host")
        with self.assertRaisesRegex(KnowledgeError,"RELAY_NOT_AUTHORIZED"):
            flow.relay_exact("npc-host","not-a-character","private-business-dispute")

    def test_rumor_does_not_become_verified_fact(self):
        runtime,flow=setup_flow()
        flow.observe_private_scene_fact("private-business-dispute","npc-host")
        rumor=flow.relay_as_rumor("npc-host","player","private-business-dispute",
            "There may be a commercial disagreement.","unverified second-hand account")
        self.assertNotIn("private-business-dispute",flow.actor_fact_ids("player"))
        rumors=flow.ledger.rumors_for("player")
        self.assertEqual(rumors[0].rumor_id,rumor.rumor_id)
        self.assertEqual(rumors[0].uncertainty_label,"unverified second-hand account")

    def test_runtime_is_unchanged_by_observation_and_relay(self):
        runtime,flow=setup_flow()
        before=runtime.version
        flow.observe_public_scene_fact("public-introduction",("player","npc-host"))
        flow.observe_private_scene_fact("private-business-dispute","npc-host")
        flow.relay_exact("npc-host","player","private-business-dispute")
        self.assertEqual(runtime.version,before)
        self.assertTrue(flow.ledger.world_ledger_unchanged())

    def test_cannot_use_private_fact_as_public_scene_fact(self):
        runtime,flow=setup_flow()
        with self.assertRaisesRegex(KnowledgeError,"FACT_IS_NOT_PUBLIC"):
            flow.observe_public_scene_fact("private-business-dispute",("player",))

    def test_unknown_fixture_fact_rejected(self):
        runtime,flow=setup_flow()
        with self.assertRaisesRegex(KnowledgeError,"FACT_NOT_IN_BANQUET_FIXTURE"):
            flow.actor_fact_ids("player") if False else flow._fact("invented-secret")

    def test_duplicate_observation_remains_rejected(self):
        runtime,flow=setup_flow()
        flow.observe_public_scene_fact("public-introduction",("player",))
        with self.assertRaisesRegex(KnowledgeError,"OBSERVATION_ALREADY_RECORDED"):
            flow.observe_public_scene_fact("public-introduction",("player",))


if __name__=="__main__": unittest.main()
