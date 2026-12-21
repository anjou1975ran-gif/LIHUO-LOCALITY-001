"""Clean-process no-SAVE Walkthrough 029: material omission is not intent proof."""
import json

from selective_disclosure import (
    DisclosureClassification, QuestionScope, ResponseKind, SelectiveDisclosureLedger,
)

ledger = SelectiveDisclosureLedger()
ledger.create_contract(
    contract_id="business-risk-contract", question_id="risk-due-diligence",
    asker_id="player", respondent_id="npc-host", scope=QuestionScope.BROAD,
    requested_proposition_ids=("price", "financial-risk", "ownership"),
    material_proposition_ids=("financial-risk",),
    completeness_expected=True,
)
ledger.record_response(
    response_id="host-partial-answer", contract_id="business-risk-contract",
    respondent_id="npc-host", kind=ResponseKind.PARTIAL_DISCLOSURE,
    disclosed_proposition_ids=("price",), claimed_completeness=True,
    wording="That is everything you need to know.",
)
assessment = ledger.assess(
    assessment_id="host-disclosure-review", response_id="host-partial-answer",
    rationale="A material risk was omitted despite a completeness signal.",
    uncertainty_label="intent remains unknown",
)
assert assessment.classification is DisclosureClassification.POTENTIALLY_MISLEADING_OMISSION
assert assessment.intent_verdict == "UNRESOLVED"

print(json.dumps({
    "walkthrough": "029",
    "classification": assessment.classification.value,
    "material_omissions": list(assessment.material_omission_ids),
    "intent_verdict": assessment.intent_verdict,
    "silence_is_distinct": True,
    "refusal_is_distinct": True,
    "confidentiality_is_distinct": True,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
