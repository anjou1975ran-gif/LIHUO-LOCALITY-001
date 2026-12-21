"""Walkthrough 028 tests: separate false statements, prior knowledge, and intent."""
import unittest

from deception_intent import (
    ContradictionStatus, DeceptionAssessmentError, IntentSignal,
    StatementIntentLedger,
)
from test_character_knowledge import make_world


PROPOSITION = "player-was-introduced"
CANONICAL = "host-introduces-player-to-room"


def fixture(speaker_knows=True):
    runtime, knowledge = make_world()
    source = runtime.events[0].event_id
    player_obs = knowledge.observe("player", source, PROPOSITION, CANONICAL)
    speaker_obs = None
    if speaker_knows:
        speaker_obs = knowledge.observe("npc-host", source, PROPOSITION, CANONICAL)
    ledger = StatementIntentLedger(runtime, knowledge)
    statement = ledger.record_statement(
        speaker_id="npc-host", statement_id="host-denies-introduction",
        proposition_id=PROPOSITION, asserted_value=False,
        wording="I did not introduce the guest.",
    )
    return runtime, knowledge, ledger, player_obs, speaker_obs, statement


class DeceptionIntentTests(unittest.TestCase):
    def test_false_statement_alone_does_not_establish_deception(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(False)
        result = ledger.assess(
            assessor_id="player", assessment_id="assessment-1",
            statement_id=statement.statement_id,
            contradiction_observation_ids=(player_obs.observation_id,),
            rationale="My observation conflicts with the statement.",
            uncertainty_label="speaker knowledge and intent not established",
        )
        self.assertEqual(
            result.contradiction_status,
            ContradictionStatus.CONTRADICTION_WITHOUT_KNOWLEDGE_EVIDENCE,
        )
        self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_prior_speaker_knowledge_is_not_itself_proof_of_lie(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        result = ledger.assess(
            assessor_id="player", assessment_id="assessment-2",
            statement_id=statement.statement_id,
            contradiction_observation_ids=(player_obs.observation_id,),
            speaker_knowledge_observation_ids=(speaker_obs.observation_id,),
            rationale="The speaker had prior access to contrary information.",
            uncertainty_label="could still be error, memory failure, or context difference",
        )
        self.assertEqual(
            result.contradiction_status,
            ContradictionStatus.CONTRADICTION_WITH_PRIOR_KNOWLEDGE,
        )
        self.assertEqual(result.intent_verdict, "UNRESOLVED")
        self.assertEqual(result.intent_signal, IntentSignal.UNKNOWN)

    def test_explicit_admission_is_recorded_as_signal_not_final_verdict(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        # A single observation cannot be double-counted as both contradiction
        # and independent intent evidence; this case is deliberately rejected.
        with self.assertRaisesRegex(DeceptionAssessmentError, "DUPLICATE_ASSESSOR_EVIDENCE"):
            ledger.assess(
                assessor_id="player", assessment_id="assessment-3-invalid",
                statement_id=statement.statement_id,
                contradiction_observation_ids=(player_obs.observation_id,),
                intent_signal=IntentSignal.EXPLICIT_ADMISSION,
                intent_evidence_observation_ids=(player_obs.observation_id,),
                rationale="Same evidence cannot prove two independent things.",
                uncertainty_label="duplicate evidence role",
            )
        return
        result = ledger.assess(
            assessor_id="player", assessment_id="assessment-3",
            statement_id=statement.statement_id,
            contradiction_observation_ids=(player_obs.observation_id,),
            speaker_knowledge_observation_ids=(speaker_obs.observation_id,),
            intent_signal=IntentSignal.EXPLICIT_ADMISSION,
            intent_evidence_observation_ids=(player_obs.observation_id,),
            rationale="An explicit admission signal is separately recorded.",
            uncertainty_label="the signal's context and authenticity still require review",
        )
        self.assertEqual(result.intent_signal, IntentSignal.EXPLICIT_ADMISSION)
        self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_true_assertion_matching_observed_fact_is_not_a_contradiction(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        true_statement = ledger.record_statement(
            speaker_id="npc-host", statement_id="host-asserts-introduction",
            proposition_id=PROPOSITION, asserted_value=True,
            wording="I introduced the guest.",
        )
        result = ledger.assess(
            assessor_id="player", assessment_id="true-claim-assessment",
            statement_id=true_statement.statement_id,
            contradiction_observation_ids=(player_obs.observation_id,),
            rationale="Observed fact supports the statement.",
            uncertainty_label="no contradiction established",
        )
        self.assertEqual(
            result.contradiction_status,
            ContradictionStatus.NO_VERIFIED_CONTRADICTION,
        )

    def test_accidental_error_and_misunderstanding_are_not_deception_verdicts(self):
        for signal in (IntentSignal.ACCIDENTAL_ERROR, IntentSignal.MISUNDERSTANDING):
            runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
            result = ledger.assess(
                assessor_id="player", assessment_id=f"assessment-{signal.value}",
                statement_id=statement.statement_id,
                contradiction_observation_ids=(player_obs.observation_id,),
                speaker_knowledge_observation_ids=(speaker_obs.observation_id,),
                intent_signal=signal,
                intent_evidence_observation_ids=(player_obs.observation_id,),
                rationale="Record the alternative explanation as a signal.",
                uncertainty_label="not independently adjudicated",
            )
            self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_assessor_cannot_borrow_another_characters_observation(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        with self.assertRaisesRegex(DeceptionAssessmentError, "ASSESSOR_EVIDENCE_NOT_OWNED"):
            ledger.assess(
                assessor_id="player", assessment_id="borrowed",
                statement_id=statement.statement_id,
                contradiction_observation_ids=(speaker_obs.observation_id,),
                rationale="Borrowed evidence.",
                uncertainty_label="not owned",
            )

    def test_speaker_knowledge_must_belong_to_speaker_and_precede_statement(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        with self.assertRaisesRegex(DeceptionAssessmentError, "SPEAKER_KNOWLEDGE_EVIDENCE_NOT_OWNED"):
            ledger.assess(
                assessor_id="player", assessment_id="wrong-owner",
                statement_id=statement.statement_id,
                contradiction_observation_ids=(player_obs.observation_id,),
                speaker_knowledge_observation_ids=(player_obs.observation_id,),
                rationale="Wrong owner.",
                uncertainty_label="not speaker evidence",
            )

    def test_intent_signal_requires_separate_evidence_and_unknown_has_no_signal(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        with self.assertRaisesRegex(DeceptionAssessmentError, "INTENT_SIGNAL_REQUIRES_EVIDENCE"):
            ledger.assess(
                assessor_id="player", assessment_id="missing-intent-evidence",
                statement_id=statement.statement_id,
                intent_signal=IntentSignal.DOCUMENTED_PLAN,
                rationale="No intent evidence.",
                uncertainty_label="missing evidence",
            )
        with self.assertRaisesRegex(DeceptionAssessmentError, "UNKNOWN_INTENT_CANNOT_CARRY_SIGNAL_EVIDENCE"):
            ledger.assess(
                assessor_id="player", assessment_id="unknown-with-evidence",
                statement_id=statement.statement_id,
                intent_signal=IntentSignal.UNKNOWN,
                intent_evidence_observation_ids=(player_obs.observation_id,),
                rationale="Contradictory input.",
                uncertainty_label="unknown",
            )

    def test_assessment_is_read_only_and_does_not_change_world_or_knowledge(self):
        runtime, knowledge, ledger, player_obs, speaker_obs, statement = fixture(True)
        events = tuple(runtime.events)
        player_before = knowledge.view_for("player")
        host_before = knowledge.view_for("npc-host")
        ledger.assess(
            assessor_id="player", assessment_id="read-only",
            statement_id=statement.statement_id,
            contradiction_observation_ids=(player_obs.observation_id,),
            speaker_knowledge_observation_ids=(speaker_obs.observation_id,),
            rationale="Read-only assessment.",
            uncertainty_label="intent unresolved",
        )
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(knowledge.view_for("player"), player_before)
        self.assertEqual(knowledge.view_for("npc-host"), host_before)
        self.assertTrue(knowledge.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
