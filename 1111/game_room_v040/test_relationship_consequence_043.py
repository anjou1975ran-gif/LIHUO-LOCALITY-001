import unittest

from world_runtime import WorldRuntime,WorldTransaction
from social_action_aftermath import SocialActionAftermathLedger,ActionObservationPolicy
from actor_belief_revision_042 import ActorBeliefRevisionLedger042,NoticeAssessment042
from banquet_rumor_chain_041 import BanquetRumorChain041,RumorSource041
from relationship_consequence_043 import RelationshipConsequenceLedger043,RelationshipConsequenceError043
from social_actions import RecipientResponse,SocialActionKind,SocialActionProposal,resolve_and_commit
from test_character_knowledge import make_world


def setup_aftermath():
 runtime,_=make_world()
 p=SocialActionProposal("toast-043","player","npc-host",SocialActionKind.TOAST,
  "Offer a respectful toast.",True)
 out=resolve_and_commit(runtime,p,RecipientResponse.DECLINE,
  expected_world_version=runtime.version,authority_verified=True)
 policies=tuple(ActionObservationPolicy(eid,("player","npc-host")) for eid in out.committed_event_ids)
 ledger=SocialActionAftermathLedger(runtime,policies)
 observation=ledger.observe(observer_id="player",event_id=out.committed_event_ids[1],
  observation_id="player-host-response",interpretation="Host declined politely.",
  confidence=.8,uncertainty_label="tone may be ambiguous")
 return runtime,ledger,observation


class RelationshipConsequence043Tests(unittest.TestCase):
 def test_actor_own_observation_supports_relationship_revision(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  row=ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="rel-1",
   basis_observation_id=obs.observation_id,familiarity_delta=.02,trust_delta=-.03,
   respect_delta=.01,confidence=.7,uncertainty_label="polite refusal, intent uncertain",
   interpretation="Respect remains; trust slightly cautious.")
  self.assertEqual(row.version_number,1)
  self.assertAlmostEqual(row.trust,.47)

 def test_another_actors_observation_cannot_be_used(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"BASIS_OBSERVATION_NOT_OWNED"):
   ledger.revise(actor_id="npc-host",counterpart_id="player",revision_id="bad",
    basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=0,
    respect_delta=0,confidence=.5,uncertainty_label="x",interpretation="x")

 def test_observation_must_concern_named_counterpart(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"OBSERVATION_COUNTERPART_MISMATCH"):
   ledger.revise(actor_id="player",counterpart_id="npc-companion",revision_id="bad",
    basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=0,
    respect_delta=0,confidence=.5,uncertainty_label="x",interpretation="x")

 def test_out_of_range_score_rejected(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"RELATIONSHIP_SCORE_OUT_OF_RANGE"):
   ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="bad",
    basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=.8,
    respect_delta=0,confidence=.5,uncertainty_label="x",interpretation="x")

 def test_append_only_supersession(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  first=ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="r1",
   basis_observation_id=obs.observation_id,familiarity_delta=.1,trust_delta=0,
   respect_delta=0,confidence=.5,uncertainty_label="x",interpretation="first")
  second=ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="r2",
   basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=.1,
   respect_delta=0,confidence=.6,uncertainty_label="y",interpretation="second",
   supersedes_revision_id=first.revision_id)
  self.assertEqual([x.revision_id for x in ledger.history("player","npc-host")],["r1","r2"])
  with self.assertRaisesRegex(RelationshipConsequenceError043,"STALE_RELATIONSHIP_REVISION"):
   ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="r3",
    basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=0,
    respect_delta=0,confidence=.5,uncertainty_label="x",interpretation="stale",
    supersedes_revision_id="r1")

 def test_rumor_without_action_observation_is_not_relationship_evidence(self):
  runtime,knowledge=make_world()
  chain=BanquetRumorChain041(runtime,RumorSource041(runtime.events[1].event_id,
   "dispute","Private dispute claim.",("npc-host","npc-senior-guest"),
   (("npc-host","player"),)))
  chain.observe_source("npc-host")
  rumor=chain.start_rumor("npc-host","player","Maybe dispute.","uncertain")
  ledger=RelationshipConsequenceLedger043(runtime,SocialActionAftermathLedger(runtime,()))
  with self.assertRaisesRegex(RelationshipConsequenceError043,"BASIS_OBSERVATION_NOT_OWNED"):
   ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="bad",
    basis_observation_id=rumor.rumor_id,familiarity_delta=0,trust_delta=.2,
    respect_delta=0,confidence=.5,uncertainty_label="uncertain",interpretation="rumor")

 def test_runtime_unchanged_by_relationship_revision(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  before=(runtime.version,tuple(runtime.events),runtime.state_hash)
  ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="r1",
   basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=-.1,
   respect_delta=.1,confidence=.5,uncertainty_label="x",interpretation="x")
  self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))

 def test_confidence_and_uncertainty_required(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"INTERPRETATION_AND_UNCERTAINTY_REQUIRED"):
   ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="bad",
    basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=0,
    respect_delta=0,confidence=.5,uncertainty_label="",interpretation="x")

 def test_ledger_does_not_claim_universal_relationship(self):
  runtime,aftermath,obs=setup_aftermath()
  ledger=RelationshipConsequenceLedger043(runtime,aftermath)
  row=ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="r1",
   basis_observation_id=obs.observation_id,familiarity_delta=0,trust_delta=0,
   respect_delta=0,confidence=.4,uncertainty_label="limited view",interpretation="uncertain")
  self.assertEqual(row.actor_id,"player")
  self.assertEqual(ledger.history("npc-host","player"),())


if __name__=="__main__": unittest.main()
