import unittest

from world_runtime import WorldRuntime
from social_action_aftermath import SocialActionAftermathLedger,ActionObservationPolicy
from social_actions import RecipientResponse,SocialActionKind,SocialActionProposal,resolve_and_commit
from reciprocal_relationship_asymmetry_044 import ReciprocalRelationshipFixture044
from relationship_consequence_043 import RelationshipConsequenceError043
from test_character_knowledge import make_world


def setup_reciprocal():
 runtime,_=make_world()
 proposal=SocialActionProposal("reciprocal-044","player","npc-host",SocialActionKind.TOAST,
  "Offer a respectful toast.",True)
 outcome=resolve_and_commit(runtime,proposal,RecipientResponse.DECLINE,
  expected_world_version=runtime.version,authority_verified=True)
 ids=outcome.committed_event_ids
 aftermath=SocialActionAftermathLedger(runtime,tuple(
  ActionObservationPolicy(event_id,("player","npc-host")) for event_id in ids
 ))
 guest_obs=aftermath.observe(observer_id="player",event_id=ids[1],
  observation_id="guest-sees-decline",interpretation="Host declines politely.",
  confidence=.85,uncertainty_label="tone may be ambiguous")
 host_obs=aftermath.observe(observer_id="npc-host",event_id=ids[0],
  observation_id="host-sees-toast",interpretation="Guest made a formal respectful toast.",
  confidence=.9,uncertainty_label="intent inferred from formality")
 return runtime,aftermath,guest_obs,host_obs


class ReciprocalRelationshipAsymmetry044Tests(unittest.TestCase):
 def test_same_event_pair_allows_different_actor_assessments(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  guest=fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="guest-rel",
   observation_id=guest_obs.observation_id,trust_delta=-.08,respect_delta=.04,
   confidence=.7,uncertainty="polite refusal; intent unclear",
   interpretation="Guest becomes cautious but respects host.")
  host=fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="host-rel",
   observation_id=host_obs.observation_id,trust_delta=.12,respect_delta=.1,
   confidence=.9,uncertainty="formal etiquette is positive but limited",
   interpretation="Host appreciates guest's manners.")
  self.assertNotEqual(guest.trust,host.trust)
  self.assertNotEqual(guest.interpretation,host.interpretation)

 def test_guest_cannot_read_hosts_private_relationship_history(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="host-rel",
   observation_id=host_obs.observation_id,trust_delta=.1,respect_delta=.1,
   interpretation="Host assessment.")
  self.assertEqual(fixture.own_history("player","npc-host"),())
  self.assertEqual(len(fixture.own_history("npc-host","player")),1)

 def test_host_cannot_write_guest_relationship_state(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"BASIS_OBSERVATION_NOT_OWNED"):
   fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="bad",
    observation_id=guest_obs.observation_id,trust_delta=.2,respect_delta=0,
    interpretation="Forged guest view.")

 def test_guest_cannot_write_host_relationship_state(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"BASIS_OBSERVATION_NOT_OWNED"):
   fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="bad",
    observation_id=host_obs.observation_id,trust_delta=.2,respect_delta=0,
    interpretation="Forged host view.")

 def test_relationship_changes_do_not_modify_runtime(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  before=(runtime.version,tuple(runtime.events),runtime.state_hash)
  fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="guest-rel",
   observation_id=guest_obs.observation_id,trust_delta=-.05,respect_delta=.02,
   interpretation="Guest view.")
  fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="host-rel",
   observation_id=host_obs.observation_id,trust_delta=.1,respect_delta=.1,
   interpretation="Host view.")
  self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))

 def test_relationship_history_is_actor_keyed(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="guest-rel",
   observation_id=guest_obs.observation_id,trust_delta=-.05,respect_delta=.02,
   interpretation="Guest view.")
  fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="host-rel",
   observation_id=host_obs.observation_id,trust_delta=.1,respect_delta=.1,
   interpretation="Host view.")
  self.assertEqual(len(fixture.own_history("player","npc-host")),1)
  self.assertEqual(len(fixture.own_history("npc-host","player")),1)
  self.assertEqual(fixture.own_history("player","npc-host")[0].actor_id,"player")
  self.assertEqual(fixture.own_history("npc-host","player")[0].actor_id,"npc-host")

 def test_missing_uncertainty_prevents_assessment(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  with self.assertRaisesRegex(RelationshipConsequenceError043,"INTERPRETATION_AND_UNCERTAINTY_REQUIRED"):
   fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="bad",
    observation_id=guest_obs.observation_id,trust_delta=0,respect_delta=0,
    uncertainty="",interpretation="")

 def test_both_views_reference_same_canonical_action_pair(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  self.assertEqual(guest_obs.action_id,host_obs.action_id)
  self.assertEqual(guest_obs.action_id,"reciprocal-044")

 def test_independent_assessments_need_not_agree(self):
  runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
  fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
  guest=fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="guest-rel",
   observation_id=guest_obs.observation_id,trust_delta=-.1,respect_delta=.1,
   interpretation="Cautious respect.")
  host=fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="host-rel",
   observation_id=host_obs.observation_id,trust_delta=.2,respect_delta=.2,
   interpretation="Positive first impression.")
  self.assertGreater(guest.respect,guest.trust)
  self.assertEqual(host.trust,host.respect)


if __name__=="__main__": unittest.main()
