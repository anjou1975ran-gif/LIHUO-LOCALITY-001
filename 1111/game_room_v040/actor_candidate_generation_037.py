"""Generate legal social-action candidates from one actor's banquet view.

Generation is deliberately conservative: only explicit policy-enabled action
families are considered; fact questions require actor-observed facts; promises
require actor-owned active commitments; disclosure is never generated.
"""
from dataclasses import dataclass

from banquet_social_projection_034 import ActorBanquetView
from scene_decision_arbitration_036 import DecisionCandidate


class CandidateGenerationError(ValueError):
    pass


@dataclass(frozen=True)
class ActorActionPolicy037:
    actor_id: str
    permitted_actions: tuple[str, ...]
    permitted_recipient_ids: tuple[str, ...]
    default_goal_fit: float
    default_etiquette_fit: float
    default_relationship_care: float
    default_risk: float
    source: str


class ActorCandidateGenerator037:
    SUPPORTED = {"GREET", "INTRODUCE", "ASK_FOLLOW_UP",
                 "ACKNOWLEDGE_COMMITMENT", "DECLINE_TO_ANSWER",
                 "WAIT_AND_OBSERVE"}

    def generate(self, view: ActorBanquetView,
                 policy: ActorActionPolicy037) -> tuple[DecisionCandidate, ...]:
        if policy.actor_id != view.actor_id:
            raise CandidateGenerationError("POLICY_ACTOR_VIEW_MISMATCH")
        if not policy.source.strip():
            raise CandidateGenerationError("POLICY_SOURCE_REQUIRED")
        if len(set(policy.permitted_actions)) != len(policy.permitted_actions):
            raise CandidateGenerationError("DUPLICATE_PERMITTED_ACTION")
        if len(set(policy.permitted_recipient_ids)) != len(policy.permitted_recipient_ids):
            raise CandidateGenerationError("DUPLICATE_RECIPIENT")
        if any(x not in self.SUPPORTED for x in policy.permitted_actions):
            raise CandidateGenerationError("UNSUPPORTED_ACTION_POLICY")
        metrics=(policy.default_goal_fit,policy.default_etiquette_fit,
                 policy.default_relationship_care,policy.default_risk)
        if any(not isinstance(x,(int,float)) or not 0 <= x <= 1 for x in metrics):
            raise CandidateGenerationError("POLICY_METRIC_OUT_OF_RANGE")

        out=[]
        for recipient in policy.permitted_recipient_ids:
            for action in policy.permitted_actions:
                if action == "WAIT_AND_OBSERVE":
                    continue
                if action == "ASK_FOLLOW_UP":
                    # Questions are grounded only in facts this actor observed.
                    for fact in view.observed_fact_ids:
                        out.append(DecisionCandidate(
                            f"ask:{recipient}:{fact}",view.actor_id,action,recipient,
                            (fact,),(),(),policy.default_goal_fit,
                            policy.default_etiquette_fit,policy.default_relationship_care,
                            policy.default_risk,
                            f"Ask a follow-up only about actor-observed fact {fact}.",
                        ))
                elif action == "ACKNOWLEDGE_COMMITMENT":
                    for commitment in view.active_commitment_ids:
                        out.append(DecisionCandidate(
                            f"commitment:{recipient}:{commitment}",view.actor_id,action,
                            recipient,(),(commitment,),(),policy.default_goal_fit,
                            policy.default_etiquette_fit,policy.default_relationship_care,
                            policy.default_risk,
                            f"Acknowledge actor-owned active commitment {commitment}.",
                        ))
                else:
                    out.append(DecisionCandidate(
                        f"{action.lower()}:{recipient}",view.actor_id,action,recipient,
                        (),(),(),policy.default_goal_fit,policy.default_etiquette_fit,
                        policy.default_relationship_care,policy.default_risk,
                        f"Policy-authorized {action} option for this recipient.",
                    ))
        if "WAIT_AND_OBSERVE" in policy.permitted_actions:
            out.append(DecisionCandidate(
                "wait-and-observe",view.actor_id,"WAIT_AND_OBSERVE",None,
                (),(),(),policy.default_goal_fit,policy.default_etiquette_fit,
                policy.default_relationship_care,policy.default_risk,
                "Wait without forcing a disclosure or commitment.",
            ))
        if not out:
            raise CandidateGenerationError("NO_CANDIDATES_GENERATED")
        return tuple(out)
