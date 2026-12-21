"""Walkthrough 029 tests: silence, refusal, confidentiality, and material omission."""
import unittest

from selective_disclosure import (
    DisclosureClassification, DisclosureError, QuestionScope, ResponseKind,
    SelectiveDisclosureLedger,
)


def contract(
    *, scope=QuestionScope.BROAD, material=("financial-risk",),
    protected=(), completeness_expected=True,
):
    ledger = SelectiveDisclosureLedger()
    ledger.create_contract(
        contract_id="contract-029", question_id="business-risk-question",
        asker_id="player", respondent_id="npc-host", scope=scope,
        requested_proposition_ids=("price", "financial-risk", "ownership"),
        material_proposition_ids=material,
        confidentiality_protected_ids=protected,
        completeness_expected=completeness_expected,
    )
    return ledger


def respond(ledger, kind, disclosed=(), complete=False, wording="Response"):
    return ledger.record_response(
        response_id="response-029", contract_id="contract-029",
        respondent_id="npc-host", kind=kind,
        disclosed_proposition_ids=disclosed,
        claimed_completeness=complete, wording="" if kind is ResponseKind.SILENCE else wording,
    )


class SelectiveDisclosureTests(unittest.TestCase):
    def test_silence_is_not_an_assertion_or_automatic_deception(self):
        ledger = contract()
        respond(ledger, ResponseKind.SILENCE)
        result = ledger.assess(
            assessment_id="silence", response_id="response-029",
            rationale="No statement was made.", uncertainty_label="reason for silence unknown",
        )
        self.assertEqual(result.classification, DisclosureClassification.SILENCE_NO_ASSERTION)
        self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_explicit_refusal_is_distinct_from_silence(self):
        ledger = contract()
        respond(ledger, ResponseKind.REFUSAL, wording="I prefer not to answer.")
        result = ledger.assess(
            assessment_id="refusal", response_id="response-029",
            rationale="The respondent explicitly declined.", uncertainty_label="motive unknown",
        )
        self.assertEqual(result.classification, DisclosureClassification.EXPLICIT_REFUSAL)

    def test_confidential_withholding_is_not_automatically_misleading(self):
        ledger = contract(protected=("financial-risk",))
        respond(
            ledger, ResponseKind.PARTIAL_DISCLOSURE, disclosed=("price",),
            complete=False, wording="I can discuss the price, not the confidential risk.",
        )
        result = ledger.assess(
            assessment_id="confidential", response_id="response-029",
            rationale="The omitted material is explicitly protected.",
            uncertainty_label="confidentiality basis assumed from contract",
        )
        self.assertEqual(result.classification, DisclosureClassification.CONFIDENTIAL_WITHHOLDING)
        self.assertEqual(result.protected_omission_ids, ("financial-risk",))

    def test_partial_answer_without_completeness_claim_is_not_misleading_by_default(self):
        ledger = contract()
        respond(
            ledger, ResponseKind.PARTIAL_DISCLOSURE, disclosed=("price",),
            complete=False, wording="Here is the price.",
        )
        result = ledger.assess(
            assessment_id="partial", response_id="response-029",
            rationale="The respondent gave a limited answer without claiming completeness.",
            uncertainty_label="scope expectation requires context",
        )
        self.assertEqual(result.classification, DisclosureClassification.LIMITED_RESPONSE)

    def test_material_omission_with_false_completeness_signal_is_flagged_for_review(self):
        ledger = contract()
        respond(
            ledger, ResponseKind.PARTIAL_DISCLOSURE, disclosed=("price",),
            complete=True, wording="That is everything you need to know.",
        )
        result = ledger.assess(
            assessment_id="misleading", response_id="response-029",
            rationale="Material risk omitted despite a completeness signal.",
            uncertainty_label="intent remains unestablished",
        )
        self.assertEqual(
            result.classification,
            DisclosureClassification.POTENTIALLY_MISLEADING_OMISSION,
        )
        self.assertEqual(result.material_omission_ids, ("financial-risk",))
        self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_non_material_omission_does_not_trigger_material_misleading_flag(self):
        ledger = contract(material=())
        respond(
            ledger, ResponseKind.PARTIAL_DISCLOSURE, disclosed=("price",),
            complete=True, wording="This is the full answer to the material question.",
        )
        result = ledger.assess(
            assessment_id="nonmaterial", response_id="response-029",
            rationale="Omitted item was not marked material by the contract.",
            uncertainty_label="materiality definition may be incomplete",
        )
        self.assertEqual(result.classification, DisclosureClassification.LIMITED_RESPONSE)

    def test_plain_assertion_requires_fact_check_not_omission_judgment(self):
        ledger = contract()
        respond(
            ledger, ResponseKind.ASSERTION, disclosed=("financial-risk",),
            complete=True, wording="There is no financial risk.",
        )
        result = ledger.assess(
            assessment_id="assertion", response_id="response-029",
            rationale="A factual assertion requires separate contradiction analysis.",
            uncertainty_label="truth not assessed here",
        )
        self.assertEqual(result.classification, DisclosureClassification.ASSERTION_REQUIRES_FACT_CHECK)

    def test_scope_and_contract_integrity_are_enforced(self):
        ledger = contract(scope=QuestionScope.NARROW)
        with self.assertRaisesRegex(DisclosureError, "DISCLOSURE_OUTSIDE_QUESTION_SCOPE"):
            ledger.record_response(
                response_id="outside", contract_id="contract-029",
                respondent_id="npc-host", kind=ResponseKind.DISCLOSURE,
                disclosed_proposition_ids=("unasked-secret",), wording="Here it is.",
            )
        with self.assertRaisesRegex(DisclosureError, "COMPLETENESS_CLAIM_INVALID_FOR_RESPONSE_KIND"):
            ledger.record_response(
                response_id="silence-complete", contract_id="contract-029",
                respondent_id="npc-host", kind=ResponseKind.SILENCE,
                claimed_completeness=True,
            )


if __name__ == "__main__":
    unittest.main()
