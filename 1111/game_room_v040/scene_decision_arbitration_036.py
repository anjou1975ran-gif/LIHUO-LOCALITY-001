"""Actor-local scene decision arbitration for banquet walkthrough 036.

This is a deterministic policy evaluator, not an LLM and not a Runtime writer.
It can rank only supplied candidate actions against one actor's 034 projection
and an explicitly actor-owned preference profile. Unknown/protected inputs
cannot be made available by a high utility score.
"""
from dataclasses import dataclass
from typing import Iterable

from banquet_social_projection_034 import ActorBanquetView, DisclosureRisk


class DecisionError(ValueError):
    pass


@dataclass(frozen=True)
class ActorDecisionProfile:
    actor_id: str
    goal_weight: float
    etiquette_weight: float
    relationship_weight: float
    risk_aversion: float
    profile_source: str


@dataclass(frozen=True)
class DecisionCandidate:
    candidate_id: str
    actor_id: str
    action: str
    recipient_id: str | None
    required_fact_ids: tuple[str, ...]
    required_commitment_ids: tuple[str, ...]
    disclosure_fact_ids: tuple[str, ...]
    goal_fit: float
    etiquette_fit: float
    relationship_care: float
    risk: float
    rationale: str


@dataclass(frozen=True)
class CandidateAssessment:
    candidate_id: str
    available: bool
    blocked_reasons: tuple[str, ...]
    utility: float | None


@dataclass(frozen=True)
class ActorDecision:
    actor_id: str
    scene_id: str
    selected_candidate_id: str
    selected_action: str
    selected_recipient_id: str | None
    assessment_rows: tuple[CandidateAssessment, ...]
    rationale: str
    profile_source: str
    decision_basis_fact_ids: tuple[str, ...]
    runtime_mutated: bool
    boundary: str


class SceneDecisionArbitrator036:
    """Rank a character's legal candidate actions using only its own view."""

    @staticmethod
    def _score(profile: ActorDecisionProfile, candidate: DecisionCandidate) -> float:
        total = (
            profile.goal_weight + profile.etiquette_weight
            + profile.relationship_weight
        )
        weighted = (
            profile.goal_weight * candidate.goal_fit
            + profile.etiquette_weight * candidate.etiquette_fit
            + profile.relationship_weight * candidate.relationship_care
        ) / total
        return round(weighted - profile.risk_aversion * candidate.risk, 6)

    def decide(
        self,
        view: ActorBanquetView,
        profile: ActorDecisionProfile,
        candidates: Iterable[DecisionCandidate],
    ) -> ActorDecision:
        if profile.actor_id != view.actor_id:
            raise DecisionError("PROFILE_ACTOR_VIEW_MISMATCH")
        weights = (
            profile.goal_weight, profile.etiquette_weight,
            profile.relationship_weight,
        )
        if any(not isinstance(x, (int, float)) or x < 0 for x in weights) or sum(weights) <= 0:
            raise DecisionError("PROFILE_WEIGHTS_INVALID")
        if not 0 <= profile.risk_aversion <= 1:
            raise DecisionError("RISK_AVERSION_OUT_OF_RANGE")
        if not profile.profile_source.strip():
            raise DecisionError("PROFILE_SOURCE_REQUIRED")

        rows = tuple(candidates)
        if not rows:
            raise DecisionError("CANDIDATES_REQUIRED")
        ids = [x.candidate_id for x in rows]
        if any(not x.strip() for x in ids) or len(set(ids)) != len(ids):
            raise DecisionError("CANDIDATE_IDS_INVALID_OR_DUPLICATE")

        known = set(view.observed_fact_ids)
        commitments = set(view.active_commitment_ids)
        protected = {
            fact_id for _, fact_id, risk in view.disclosure_assessments
            if risk in (
                DisclosureRisk.CONFIDENTIALITY_REVIEW_REQUIRED,
                DisclosureRisk.ACTOR_LACKS_KNOWLEDGE,
            )
        }
        assessments = []
        eligible = []
        for item in rows:
            if item.actor_id != view.actor_id:
                raise DecisionError("CANDIDATE_ACTOR_VIEW_MISMATCH")
            if not item.action.strip() or not item.rationale.strip():
                raise DecisionError("CANDIDATE_ACTION_AND_RATIONALE_REQUIRED")
            metrics = (item.goal_fit, item.etiquette_fit,
                       item.relationship_care, item.risk)
            if any(not isinstance(x, (int, float)) or not 0 <= x <= 1 for x in metrics):
                raise DecisionError("CANDIDATE_METRIC_OUT_OF_RANGE")
            if len(set(item.required_fact_ids)) != len(item.required_fact_ids):
                raise DecisionError("DUPLICATE_REQUIRED_FACT")
            if len(set(item.required_commitment_ids)) != len(item.required_commitment_ids):
                raise DecisionError("DUPLICATE_REQUIRED_COMMITMENT")
            if len(set(item.disclosure_fact_ids)) != len(item.disclosure_fact_ids):
                raise DecisionError("DUPLICATE_DISCLOSURE_FACT")

            blocked = []
            if not set(item.required_fact_ids).issubset(known):
                blocked.append("REQUIRED_FACT_NOT_KNOWN_TO_ACTOR")
            if not set(item.required_commitment_ids).issubset(commitments):
                blocked.append("REQUIRED_COMMITMENT_NOT_OWNED_AND_ACTIVE")
            if set(item.disclosure_fact_ids) & protected:
                blocked.append("PROTECTED_OR_UNAUTHORIZED_DISCLOSURE")
            score = None if blocked else self._score(profile, item)
            assessment = CandidateAssessment(
                item.candidate_id, not blocked, tuple(blocked), score
            )
            assessments.append(assessment)
            if not blocked:
                eligible.append((score, item))

        if not eligible:
            raise DecisionError("NO_LEGAL_CANDIDATE_INCLUDING_WAIT_REQUIRED")
        # A WAIT_AND_OBSERVE candidate is an explicit safe fallback. If all
        # non-wait actions are blocked, it wins; otherwise utility decides.
        winner_score, winner = sorted(
            eligible, key=lambda pair: (-pair[0], pair[1].candidate_id)
        )[0]
        return ActorDecision(
            actor_id=view.actor_id,
            scene_id=view.scene_id,
            selected_candidate_id=winner.candidate_id,
            selected_action=winner.action,
            selected_recipient_id=winner.recipient_id,
            assessment_rows=tuple(assessments),
            rationale=(
                f"Selected by actor-owned profile ({profile.profile_source}) "
                f"from legal candidates only; utility={winner_score:.6f}. "
                f"{winner.rationale}"
            ),
            profile_source=profile.profile_source,
            decision_basis_fact_ids=tuple(
                fact for fact in winner.required_fact_ids if fact in known
            ),
            runtime_mutated=False,
            boundary=(
                "Decision is a proposal only. No recipient response, Runtime "
                "transaction, SAVE write, or universal scene interpretation occurs."
            ),
        )
