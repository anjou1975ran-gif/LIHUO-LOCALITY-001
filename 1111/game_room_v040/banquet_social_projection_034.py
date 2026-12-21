"""Actor-scoped banquet scene projection; never an omniscient scene narrator.

This module assembles only facts, memories, commitments, and obligations
available to one actor. It proposes social options but executes no action.
"""
from dataclasses import dataclass
from enum import Enum

from social_reactions import CharacterReactionPlanner, InformationStatus


class BanquetViewError(ValueError):
    pass


class DisclosureRisk(str, Enum):
    NO_KNOWN_RESTRICTION = "NO_KNOWN_RESTRICTION"
    CONFIDENTIALITY_REVIEW_REQUIRED = "CONFIDENTIALITY_REVIEW_REQUIRED"
    ACTOR_LACKS_KNOWLEDGE = "ACTOR_LACKS_KNOWLEDGE"


@dataclass(frozen=True)
class SocialOption:
    action: str
    available: bool
    reason: str


@dataclass(frozen=True)
class ActorBanquetView:
    actor_id: str
    scene_id: str
    observed_fact_ids: tuple[str, ...]
    belief_statements: tuple[str, ...]
    own_memory_accounts: tuple[str, ...]
    active_commitment_ids: tuple[str, ...]
    own_confidentiality_duty_ids: tuple[str, ...]
    own_reciprocity_obligation_ids: tuple[str, ...]
    reactions: tuple[tuple[str, str, tuple[str, ...]], ...]
    disclosure_assessments: tuple[tuple[str, str, DisclosureRisk], ...]
    social_options: tuple[SocialOption, ...]
    unknowns: tuple[str, ...]
    boundary: str


class BanquetSocialProjection:
    """Build a character-specific view from actor-owned ledgers."""

    def __init__(self, runtime, knowledge, memory_revision_ledger,
                 relationship_time_ledger, obligation_ledger, reciprocity_ledger):
        self.runtime = runtime
        self.knowledge = knowledge
        self.memory = memory_revision_ledger
        self.relationships = relationship_time_ledger
        self.obligations = obligation_ledger
        self.reciprocity = reciprocity_ledger
        self.reactions = CharacterReactionPlanner(knowledge)

    def build(self, *, actor_id: str, scene_id: str, fact_ids: tuple[str, ...],
              history_ids: tuple[str, ...] = (), commitment_ids: tuple[str, ...] = (),
              confidentiality_obligation_ids: tuple[str, ...] = (),
              reciprocity_favor_ids: tuple[str, ...] = (),
              proposed_recipients: tuple[str, ...] = ()) -> ActorBanquetView:
        if actor_id not in self.runtime.state:
            raise BanquetViewError("ACTOR_NOT_IN_WORLD")
        if not scene_id.strip():
            raise BanquetViewError("SCENE_ID_REQUIRED")
        for collection, code in (
            (fact_ids, "DUPLICATE_FACT_ID"),
            (history_ids, "DUPLICATE_HISTORY_ID"),
            (commitment_ids, "DUPLICATE_COMMITMENT_ID"),
            (confidentiality_obligation_ids, "DUPLICATE_CONFIDENTIALITY_ID"),
            (reciprocity_favor_ids, "DUPLICATE_FAVOR_ID"),
            (proposed_recipients, "DUPLICATE_RECIPIENT_ID"),
        ):
            if len(set(collection)) != len(collection):
                raise BanquetViewError(code)
        for recipient in proposed_recipients:
            if recipient not in self.runtime.state:
                raise BanquetViewError("PROPOSED_RECIPIENT_NOT_IN_WORLD")

        observations, beliefs = self.knowledge.view_for(actor_id)
        observed = tuple(dict.fromkeys(x.fact_id for x in observations))
        observed_set = set(observed)
        requested_known = tuple(x for x in fact_ids if x in observed_set)
        unknown = []
        for fact in fact_ids:
            if fact not in observed_set:
                unknown.append(f"fact:{fact}:not-observed-by-actor")

        belief_text = tuple(x.statement for x in beliefs)
        memory_accounts = []
        for history_id in history_ids:
            current = self.memory.current(actor_id, history_id)
            if current is None:
                unknown.append(f"memory:{history_id}:not-recorded")
            elif current.state.value == "FORGOTTEN":
                unknown.append(f"memory:{history_id}:forgotten-by-actor")
            else:
                memory_accounts.append(current.account)

        active_commitments = []
        for commitment_id in commitment_ids:
            item = self.relationships.commitment(commitment_id)
            if item is None:
                unknown.append(f"commitment:{commitment_id}:not-found")
            elif actor_id not in (item.proposer_id, item.counterparty_id):
                unknown.append(f"commitment:{commitment_id}:not-owned-by-actor")
            elif item.status.value == "ACTIVE":
                active_commitments.append(commitment_id)

        own_confidentiality = []
        disclosure_assessments = []
        for obligation_id in confidentiality_obligation_ids:
            item = self.obligations.confidentiality_obligation(obligation_id)
            if item is None:
                unknown.append(f"confidentiality:{obligation_id}:not-found")
                continue
            if item.obligor_id != actor_id:
                unknown.append(f"confidentiality:{obligation_id}:not-owned-by-actor")
                continue
            if item.status.value != "ACTIVE":
                continue
            own_confidentiality.append(obligation_id)
            for fact in item.covered_information_ids:
                if fact not in observed_set:
                    risk = DisclosureRisk.ACTOR_LACKS_KNOWLEDGE
                else:
                    risk = DisclosureRisk.CONFIDENTIALITY_REVIEW_REQUIRED
                disclosure_assessments.append((obligation_id, fact, risk))

        own_reciprocity = []
        for favor_id in reciprocity_favor_ids:
            favor = self.reciprocity.favor(favor_id)
            obligation = self.reciprocity.obligation(favor_id)
            if obligation is None:
                if favor is None:
                    unknown.append(f"favor:{favor_id}:not-found")
                continue
            if actor_id not in (obligation.obligor_id, obligation.beneficiary_id):
                unknown.append(f"reciprocity:{favor_id}:not-owned-by-actor")
            elif obligation.status.value == "ACCEPTED" and actor_id == obligation.obligor_id:
                own_reciprocity.append(favor_id)

        reaction_rows = []
        for fact in fact_ids:
            plan = self.reactions.plan(actor_id, fact)
            reaction_rows.append((
                fact, plan.information_status.value, plan.candidate_reactions
            ))

        options = [
            SocialOption("GREET", True, "A greeting does not require disclosure of private information."),
            SocialOption("INTRODUCE", True, "Introduce only people and facts the actor is authorized to identify."),
            SocialOption("ASK_FOLLOW_UP", bool(requested_known), "Ask only about facts the actor has observed."),
            SocialOption("DISCLOSE_PROTECTED_INFORMATION", False, "Protected information requires an explicit permission or applicable exception review."),
            SocialOption("DECLINE_TO_ANSWER", True, "Refusal is a valid social response and creates no automatic debt."),
            SocialOption("WAIT_AND_OBSERVE", True, "No action is required; uncertainty remains explicit."),
        ]
        return ActorBanquetView(
            actor_id, scene_id, observed, belief_text, tuple(memory_accounts),
            tuple(active_commitments), tuple(own_confidentiality),
            tuple(own_reciprocity), tuple(reaction_rows),
            tuple(disclosure_assessments), tuple(options), tuple(unknown),
            "Actor-scoped projection only. It exposes no other character's private memory, obligations, beliefs, or unobserved events. Options are proposals, not executed actions. Runtime is read-only.",
        )
