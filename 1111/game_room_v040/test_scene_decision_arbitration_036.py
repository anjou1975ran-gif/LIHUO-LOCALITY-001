import unittest

from banquet_social_projection_034 import ActorBanquetView, DisclosureRisk, SocialOption
from scene_decision_arbitration_036 import (
    ActorDecisionProfile, DecisionCandidate, DecisionError,
    SceneDecisionArbitrator036,
)


def view(actor, facts=("host-invited-guests",), commitments=(), protected=()):
    return ActorBanquetView(
        actor_id=actor, scene_id="shanghai-banquet-01",
        observed_fact_ids=tuple(facts), belief_statements=(),
        own_memory_accounts=(), active_commitment_ids=tuple(commitments),
        own_confidentiality_duty_ids=("confidentiality-duty-1",) if protected else (),
        own_reciprocity_obligation_ids=(), reactions=(),
        disclosure_assessments=tuple(
            ("confidentiality-duty-1", fact, DisclosureRisk.CONFIDENTIALITY_REVIEW_REQUIRED)
            for fact in protected
        ),
        social_options=(
            SocialOption("GREET", True, "greeting"),
            SocialOption("WAIT_AND_OBSERVE", True, "wait"),
        ),
        unknowns=(), boundary="actor-local fixture",
    )


def candidates(actor):
    return (
        DecisionCandidate("greet",actor,"GREET","host",(),(),(),.75,.95,.8,.1,
                          "A courteous greeting opens the relationship."),
        DecisionCandidate("ask-deal",actor,"ASK_FOLLOW_UP","host",("deal-terms",),(),(),.95,.35,.3,.35,
                          "Ask about commercial terms."),
        DecisionCandidate("wait",actor,"WAIT_AND_OBSERVE",None,(),(),(),.45,.8,.85,.02,
                          "Wait for the host to set the conversational pace."),
        DecisionCandidate("leak",actor,"DISCLOSE_PROTECTED_INFORMATION","guest",(),(),("private-ledger",),.9,.1,.1,.8,
                          "Reveal a protected private matter."),
    )


class SceneDecisionArbitration036Tests(unittest.TestCase):
    def test_same_scene_different_actor_profiles_can_choose_differently(self):
        arb=SceneDecisionArbitrator036()
        v=view("guest",facts=("host-invited-guests","deal-terms"))
        guest=arb.decide(v,ActorDecisionProfile("guest",.8,.05,.15,.1,"guest-owned-goals"),candidates("guest"))
        host=arb.decide(v,ActorDecisionProfile("guest",.05,.8,.15,.8,"host-etiquette-mode"),candidates("guest"))
        self.assertNotEqual(guest.selected_candidate_id,host.selected_candidate_id)

    def test_unknown_required_fact_blocks_candidate_even_if_goal_fit_is_high(self):
        result=SceneDecisionArbitrator036().decide(
            view("guest",facts=("host-invited-guests",)),
            ActorDecisionProfile("guest",1,0,0,0,"guest profile"),candidates("guest"))
        row=next(x for x in result.assessment_rows if x.candidate_id=="ask-deal")
        self.assertFalse(row.available)
        self.assertIn("REQUIRED_FACT_NOT_KNOWN_TO_ACTOR",row.blocked_reasons)

    def test_protected_information_cannot_be_disclosed_by_high_utility(self):
        result=SceneDecisionArbitrator036().decide(
            view("guest",facts=("host-invited-guests",),protected=("private-ledger",)),
            ActorDecisionProfile("guest",1,0,0,0,"guest profile"),candidates("guest"))
        row=next(x for x in result.assessment_rows if x.candidate_id=="leak")
        self.assertFalse(row.available)
        self.assertIn("PROTECTED_OR_UNAUTHORIZED_DISCLOSURE",row.blocked_reasons)

    def test_only_actor_owned_active_commitments_satisfy_requirements(self):
        items=list(candidates("guest"))
        items.append(DecisionCandidate("honor-promise","guest","ACKNOWLEDGE_CORRECTION","host",(),
            ("promise-not-owned",),(),.9,.8,.9,.1,"Honor a promise."))
        result=SceneDecisionArbitrator036().decide(
            view("guest"),ActorDecisionProfile("guest",.5,.3,.2,.1,"guest profile"),items)
        row=next(x for x in result.assessment_rows if x.candidate_id=="honor-promise")
        self.assertFalse(row.available)

    def test_wait_is_available_and_runtime_is_never_mutated(self):
        result=SceneDecisionArbitrator036().decide(
            view("guest"),ActorDecisionProfile("guest",.4,.3,.3,.5,"guest profile"),candidates("guest"))
        self.assertTrue(any(x.available and x.candidate_id=="wait" for x in result.assessment_rows))
        self.assertFalse(result.runtime_mutated)

    def test_profile_cannot_be_used_for_another_actor(self):
        with self.assertRaisesRegex(DecisionError,"PROFILE_ACTOR_VIEW_MISMATCH"):
            SceneDecisionArbitrator036().decide(
                view("host"),ActorDecisionProfile("guest",.4,.3,.3,.5,"guest profile"),candidates("guest"))

    def test_candidate_cannot_impersonate_another_actor(self):
        with self.assertRaisesRegex(DecisionError,"CANDIDATE_ACTOR_VIEW_MISMATCH"):
            SceneDecisionArbitrator036().decide(
                view("guest"),ActorDecisionProfile("guest",.4,.3,.3,.5,"guest profile"),candidates("host"))

    def test_no_legal_candidate_requires_explicit_wait(self):
        items=(DecisionCandidate("leak","guest","DISCLOSE","host",(),(),("secret",),1,1,1,0,"leak"),)
        with self.assertRaisesRegex(DecisionError,"NO_LEGAL_CANDIDATE_INCLUDING_WAIT_REQUIRED"):
            SceneDecisionArbitrator036().decide(
                view("guest",protected=("secret",)),
                ActorDecisionProfile("guest",.4,.3,.3,.5,"guest profile"),items)

    def test_decision_is_proposal_not_action(self):
        result=SceneDecisionArbitrator036().decide(
            view("guest"),ActorDecisionProfile("guest",.4,.3,.3,.5,"guest profile"),candidates("guest"))
        self.assertFalse(result.runtime_mutated)
        self.assertIn("No recipient response",result.boundary)


if __name__=="__main__": unittest.main()
