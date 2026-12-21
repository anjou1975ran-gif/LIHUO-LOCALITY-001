import unittest
from banquet_social_projection_034 import ActorBanquetView, DisclosureRisk, SocialOption
from actor_candidate_generation_037 import (
    ActorActionPolicy037, ActorCandidateGenerator037, CandidateGenerationError,
)
from scene_decision_arbitration_036 import ActorDecisionProfile, SceneDecisionArbitrator036


def make_view(actor="guest",facts=("invitation","deal-terms"),commitments=("promise-1",),protected=("secret",)):
    return ActorBanquetView(actor,"banquet-01",facts,(),(),commitments,(),(),(),tuple(
        ("duty-1",f,DisclosureRisk.CONFIDENTIALITY_REVIEW_REQUIRED) for f in protected
    ),(SocialOption("WAIT_AND_OBSERVE",True,"wait"),),(),"actor local")


class CandidateGeneration037Tests(unittest.TestCase):
    def test_questions_only_generated_for_observed_facts(self):
        v=make_view(facts=("invitation",))
        p=ActorActionPolicy037("guest",("ASK_FOLLOW_UP",),("host",),.8,.5,.5,.1,"guest policy")
        rows=ActorCandidateGenerator037().generate(v,p)
        self.assertEqual([x.required_fact_ids for x in rows],[("invitation",)])

    def test_unknown_fact_never_appears_as_question_candidate(self):
        v=make_view(facts=("invitation",))
        p=ActorActionPolicy037("guest",("ASK_FOLLOW_UP",),("host",),.8,.5,.5,.1,"guest policy")
        rows=ActorCandidateGenerator037().generate(v,p)
        self.assertFalse(any("secret" in x.required_fact_ids or "not-known" in x.required_fact_ids for x in rows))

    def test_commitment_candidate_requires_actor_active_commitment(self):
        v=make_view(commitments=("own-promise",))
        p=ActorActionPolicy037("guest",("ACKNOWLEDGE_COMMITMENT",),("host",),.8,.5,.5,.1,"guest policy")
        rows=ActorCandidateGenerator037().generate(v,p)
        self.assertEqual(rows[0].required_commitment_ids,("own-promise",))

    def test_no_protected_disclosure_action_can_be_generated(self):
        v=make_view()
        p=ActorActionPolicy037("guest",("GREET","WAIT_AND_OBSERVE"),("host",),.8,.5,.5,.1,"guest policy")
        rows=ActorCandidateGenerator037().generate(v,p)
        self.assertFalse(any("DISCLOSE" in x.action for x in rows))
        self.assertFalse(any(x.disclosure_fact_ids for x in rows))

    def test_wait_is_generated_without_recipient(self):
        rows=ActorCandidateGenerator037().generate(
            make_view(),
            ActorActionPolicy037("guest",("GREET","WAIT_AND_OBSERVE"),("host",),.8,.5,.5,.1,"guest policy"))
        wait=next(x for x in rows if x.action=="WAIT_AND_OBSERVE")
        self.assertIsNone(wait.recipient_id)

    def test_generated_candidates_flow_through_036_arbitrator(self):
        v=make_view(facts=("invitation","deal-terms"))
        policy=ActorActionPolicy037("guest",("GREET","ASK_FOLLOW_UP","WAIT_AND_OBSERVE"),("host",),.8,.7,.6,.1,"guest policy")
        rows=ActorCandidateGenerator037().generate(v,policy)
        result=SceneDecisionArbitrator036().decide(
            v,ActorDecisionProfile("guest",.6,.2,.2,.2,"guest profile"),rows)
        self.assertIn(result.selected_candidate_id,{x.candidate_id for x in rows})

    def test_actor_mismatch_rejected(self):
        with self.assertRaisesRegex(CandidateGenerationError,"POLICY_ACTOR_VIEW_MISMATCH"):
            ActorCandidateGenerator037().generate(make_view("host"),
                ActorActionPolicy037("guest",("GREET",),("host",),.8,.5,.5,.1,"guest policy"))

    def test_unsupported_disclosure_policy_rejected(self):
        with self.assertRaisesRegex(CandidateGenerationError,"UNSUPPORTED_ACTION_POLICY"):
            ActorCandidateGenerator037().generate(make_view(),
                ActorActionPolicy037("guest",("DISCLOSE_PROTECTED_INFORMATION",),("host",),.8,.5,.5,.1,"guest policy"))

    def test_duplicate_or_empty_policy_rejected(self):
        with self.assertRaisesRegex(CandidateGenerationError,"DUPLICATE_PERMITTED_ACTION"):
            ActorCandidateGenerator037().generate(make_view(),
                ActorActionPolicy037("guest",("GREET","GREET"),("host",),.8,.5,.5,.1,"guest policy"))


if __name__=="__main__": unittest.main()
