"""Actor-scoped knowledge projection over verified World Runtime events.

Knowledge is not world truth. This module records what a character is
authorized to observe and what that character has actually observed.
Beliefs are separate, actor-owned interpretations of known fact IDs.
This is an isolated reference prototype; it does not persist SAVE data.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class KnowledgeError(ValueError):
    """A knowledge operation violates evidence or information boundaries."""


class Visibility(str, Enum):
    PUBLIC = "public"
    PARTICIPANTS = "participants"
    PRIVATE = "private"


@dataclass(frozen=True)
class FactSourcePolicy:
    source_event_id: str
    fact_id: str
    canonical_claim: str
    visibility: Visibility
    authorized_observers: tuple[str, ...] = ()
    authorized_relays: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class KnowledgeObservation:
    observation_id: str
    actor_id: str
    fact_id: str
    claim: str
    source_event_id: str
    observed_at_world_version: int
    relayed_by: str | None = None
    parent_observation_id: str | None = None


@dataclass(frozen=True)
class InformationRumor:
    rumor_id: str
    recipient_id: str
    relay_actor_id: str
    fact_id: str
    original_source_event_id: str
    parent_observation_id: str
    transmitted_claim: str
    transformation: str
    uncertainty_label: str
    parent_rumor_id: str | None = None
    relay_chain: tuple[str, ...] = ()
    hop_count: int = 1
    transformation_chain: tuple[str, ...] = ()


class RumorNoticeType(str, Enum):
    CORRECT = "CORRECT"
    RETRACT = "RETRACT"


@dataclass(frozen=True)
class RumorNotice:
    notice_id: str
    recipient_id: str
    issuer_id: str
    target_rumor_id: str
    notice_type: RumorNoticeType
    corrected_claim: str | None
    explanation: str
    original_source_event_id: str
    parent_notice_id: str | None
    notice_chain: tuple[str, ...]
    recorded_at_world_version: int


@dataclass(frozen=True)
class CharacterBelief:
    belief_id: str
    actor_id: str
    statement: str
    basis_fact_ids: tuple[str, ...]
    formed_at_world_version: int


class CharacterKnowledgeLedger:
    """Append-only, actor-scoped knowledge and belief records.

    The ledger reads event evidence from a WorldRuntime-like object exposing
    `world_id`, `version`, `events`, and `state`. It never writes to that
    runtime and never infers visibility from LLM context.
    """

    def __init__(self, runtime, source_policies: Iterable[FactSourcePolicy]):
        self._runtime = runtime
        self._policies = {}
        self._observations: dict[str, list[KnowledgeObservation]] = {}
        self._beliefs: dict[str, list[CharacterBelief]] = {}
        self._rumors: dict[str, list[InformationRumor]] = {}
        self._rumor_ids: set[str] = set()
        self._rumor_notices: dict[str, list[RumorNotice]] = {}
        self._notice_ids: set[str] = set()
        self._observation_ids: set[str] = set()
        self._belief_ids: set[tuple[str, str]] = set()
        self._event_by_id = {event.event_id: event for event in runtime.events}
        for policy in source_policies:
            if policy.source_event_id not in self._event_by_id:
                raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
            if policy.source_event_id in self._policies:
                raise KnowledgeError("DUPLICATE_SOURCE_POLICY")
            if not policy.fact_id.strip() or not policy.canonical_claim.strip():
                raise KnowledgeError("FACT_ID_AND_CLAIM_REQUIRED")
            if not isinstance(policy.visibility, Visibility):
                raise KnowledgeError("VISIBILITY_ENUM_REQUIRED")
            if len(set(policy.authorized_observers)) != len(policy.authorized_observers):
                raise KnowledgeError("DUPLICATE_AUTHORIZED_OBSERVER")
            if len(set(policy.authorized_relays)) != len(policy.authorized_relays):
                raise KnowledgeError("DUPLICATE_AUTHORIZED_RELAY")
            self._policies[policy.source_event_id] = policy



    def relay_is_authorized(
        self, source_event_id: str, relay_actor_id: str, recipient_id: str
    ) -> bool:
        """Check one relay edge against the original source's explicit policy."""
        if source_event_id not in self._event_by_id:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        policy = self._policies.get(source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        if relay_actor_id not in self._runtime.state or recipient_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        return (relay_actor_id, recipient_id) in policy.authorized_relays

    def canonical_claim_for(self, source_event_id: str) -> str:
        """Return the canonical claim bound to a known source event policy."""
        if source_event_id not in self._event_by_id:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        policy = self._policies.get(source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        return policy.canonical_claim

    def can_access_source(self, actor_id: str, source_event_id: str) -> bool:
        """Return whether this actor may directly observe this event source."""
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if source_event_id not in self._event_by_id:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        policy = self._policies.get(source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        return (
            policy.visibility is Visibility.PUBLIC
            or actor_id in policy.authorized_observers
        )

    def source_event(self, source_event_id: str):
        """Return the immutable World Runtime event used as source evidence."""
        event = self._event_by_id.get(source_event_id)
        if event is None:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        return event

    def observe(
        self, actor_id: str, source_event_id: str, fact_id: str, claim: str
    ) -> KnowledgeObservation:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        event = self._event_by_id.get(source_event_id)
        if event is None:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        policy = self._policies.get(source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        if policy.fact_id != fact_id or policy.canonical_claim != claim:
            raise KnowledgeError("CLAIM_NOT_GROUNDED_IN_SOURCE")
        if policy.visibility is not Visibility.PUBLIC:
            if actor_id not in policy.authorized_observers:
                raise KnowledgeError("KNOWLEDGE_ACCESS_DENIED")
        if event.sequence > self._runtime.version:
            raise KnowledgeError("SOURCE_EVENT_FROM_FUTURE")

        observation_id = f"{actor_id}:{fact_id}:{source_event_id}"
        if observation_id in self._observation_ids:
            raise KnowledgeError("OBSERVATION_ALREADY_RECORDED")
        record = KnowledgeObservation(
            observation_id=observation_id,
            actor_id=actor_id,
            fact_id=fact_id,
            claim=claim,
            source_event_id=source_event_id,
            observed_at_world_version=self._runtime.version,
        )
        self._observations.setdefault(actor_id, []).append(record)
        self._observation_ids.add(observation_id)
        return record

    def relay(
        self,
        relay_actor_id: str,
        recipient_id: str,
        fact_id: str,
        transmitted_claim: str,
        *,
        transformation: str = "exact",
        uncertainty_label: str = "",
    ):
        """Forward a known fact exactly, or record a traceable rumor.

        Exact forwarding adds a recipient observation only when the source
        policy explicitly authorizes this actor-recipient pair. A paraphrase
        or distortion is stored as a rumor, never silently promoted to fact.
        """
        if relay_actor_id not in self._runtime.state or recipient_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        parent = next(
            (item for item in reversed(self._observations.get(relay_actor_id, ()))
             if item.fact_id == fact_id),
            None,
        )
        if parent is None:
            raise KnowledgeError("RELAY_SOURCE_NOT_KNOWN")
        policy = self._policies[parent.source_event_id]
        if (relay_actor_id, recipient_id) not in policy.authorized_relays:
            raise KnowledgeError("RELAY_NOT_AUTHORIZED")
        if transformation == "exact":
            if transmitted_claim != parent.claim:
                raise KnowledgeError("RELAY_CLAIM_MISMATCH")
            observation_id = (
                f"{recipient_id}:{fact_id}:{parent.source_event_id}:"
                f"via:{relay_actor_id}:{parent.observation_id}"
            )
            if observation_id in self._observation_ids:
                raise KnowledgeError("OBSERVATION_ALREADY_RECORDED")
            record = KnowledgeObservation(
                observation_id=observation_id,
                actor_id=recipient_id,
                fact_id=fact_id,
                claim=parent.claim,
                source_event_id=parent.source_event_id,
                observed_at_world_version=self._runtime.version,
                relayed_by=relay_actor_id,
                parent_observation_id=parent.observation_id,
            )
            self._observations.setdefault(recipient_id, []).append(record)
            self._observation_ids.add(observation_id)
            return record
        if transformation not in ("paraphrase", "distorted"):
            raise KnowledgeError("RELAY_TRANSFORMATION_INVALID")
        if not transmitted_claim.strip() or not uncertainty_label.strip():
            raise KnowledgeError("RUMOR_REQUIRES_CLAIM_AND_UNCERTAINTY")
        rumor_id = (
            f"{recipient_id}:{fact_id}:rumor:{relay_actor_id}:"
            f"{parent.observation_id}"
        )
        if rumor_id in self._rumor_ids:
            raise KnowledgeError("RUMOR_ALREADY_RECORDED")
        rumor = InformationRumor(
            rumor_id=rumor_id,
            recipient_id=recipient_id,
            relay_actor_id=relay_actor_id,
            fact_id=fact_id,
            original_source_event_id=parent.source_event_id,
            parent_observation_id=parent.observation_id,
            transmitted_claim=transmitted_claim,
            transformation=transformation,
            uncertainty_label=uncertainty_label,
            parent_rumor_id=None,
            relay_chain=(relay_actor_id, recipient_id),
            hop_count=1,
            transformation_chain=(transformation,),
        )
        self._rumors.setdefault(recipient_id, []).append(rumor)
        self._rumor_ids.add(rumor_id)
        return rumor


    def relay_rumor(
        self,
        relay_actor_id: str,
        recipient_id: str,
        rumor_id: str,
        transmitted_claim: str,
        *,
        transformation: str = "exact",
        uncertainty_label: str = "",
    ) -> InformationRumor:
        """Forward a received rumor while preserving its entire provenance chain.

        This operation never creates a KnowledgeObservation. Even an exact
        rumor-forward remains a rumor and retains the original source event.
        Every hop must be explicitly authorized by the original source policy.
        """
        if relay_actor_id not in self._runtime.state or recipient_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if relay_actor_id == recipient_id:
            raise KnowledgeError("SELF_RELAY_NOT_ALLOWED")
        parent = next(
            (item for item in reversed(self._rumors.get(relay_actor_id, ()))
             if item.rumor_id == rumor_id),
            None,
        )
        if parent is None:
            raise KnowledgeError("RUMOR_NOT_RECEIVED_BY_RELAY_ACTOR")
        if not parent.relay_chain or parent.relay_chain[-1] != relay_actor_id:
            raise KnowledgeError("RUMOR_CHAIN_RECIPIENT_MISMATCH")
        if recipient_id in parent.relay_chain:
            raise KnowledgeError("RUMOR_RELAY_CYCLE_DETECTED")
        policy = self._policies.get(parent.original_source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        if (relay_actor_id, recipient_id) not in policy.authorized_relays:
            raise KnowledgeError("RUMOR_RELAY_NOT_AUTHORIZED")
        if transformation == "exact":
            if transmitted_claim != parent.transmitted_claim:
                raise KnowledgeError("RUMOR_FORWARD_CLAIM_MISMATCH")
            if uncertainty_label and uncertainty_label != parent.uncertainty_label:
                raise KnowledgeError("RUMOR_FORWARD_UNCERTAINTY_MISMATCH")
            next_uncertainty = parent.uncertainty_label
            transformation_record = "exact-forward"
        elif transformation in ("paraphrase", "distorted"):
            if not transmitted_claim.strip() or not uncertainty_label.strip():
                raise KnowledgeError("RUMOR_REQUIRES_CLAIM_AND_UNCERTAINTY")
            next_uncertainty = uncertainty_label
            transformation_record = transformation
        else:
            raise KnowledgeError("RUMOR_TRANSFORMATION_INVALID")

        next_id = (
            f"{recipient_id}:{parent.fact_id}:rumor-forward:"
            f"{relay_actor_id}:{parent.rumor_id}"
        )
        if next_id in self._rumor_ids:
            raise KnowledgeError("RUMOR_ALREADY_RECORDED")
        rumor = InformationRumor(
            rumor_id=next_id,
            recipient_id=recipient_id,
            relay_actor_id=relay_actor_id,
            fact_id=parent.fact_id,
            original_source_event_id=parent.original_source_event_id,
            parent_observation_id=parent.parent_observation_id,
            transmitted_claim=transmitted_claim,
            transformation=transformation_record,
            uncertainty_label=next_uncertainty,
            parent_rumor_id=parent.rumor_id,
            relay_chain=parent.relay_chain + (recipient_id,),
            hop_count=parent.hop_count + 1,
            transformation_chain=parent.transformation_chain + (transformation_record,),
        )
        self._rumors.setdefault(recipient_id, []).append(rumor)
        self._rumor_ids.add(next_id)
        return rumor

    def rumors_for(self, actor_id: str) -> tuple[InformationRumor, ...]:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        return tuple(self._rumors.get(actor_id, ()))


    def issue_rumor_notice(
        self,
        issuer_id: str,
        recipient_id: str,
        target_rumor_id: str,
        notice_type: RumorNoticeType,
        explanation: str,
        *,
        corrected_claim: str | None = None,
    ) -> RumorNotice:
        """Issue a correction/retraction to a recipient who holds that rumor.

        Initial notices require the issuer to hold a verified observation of
        the same source fact. The target rumor is never deleted or rewritten.
        """
        if issuer_id not in self._runtime.state or recipient_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if issuer_id == recipient_id:
            raise KnowledgeError("SELF_NOTICE_NOT_ALLOWED")
        if not isinstance(notice_type, RumorNoticeType):
            raise KnowledgeError("RUMOR_NOTICE_TYPE_INVALID")
        if not explanation.strip():
            raise KnowledgeError("RUMOR_NOTICE_EXPLANATION_REQUIRED")
        target = next(
            (item for item in self._rumors.get(recipient_id, ())
             if item.rumor_id == target_rumor_id),
            None,
        )
        if target is None:
            raise KnowledgeError("RECIPIENT_DOES_NOT_HOLD_TARGET_RUMOR")
        source_known = any(
            item.fact_id == target.fact_id
            and item.source_event_id == target.original_source_event_id
            for item in self._observations.get(issuer_id, ())
        )
        if not source_known:
            raise KnowledgeError("NOTICE_ISSUER_LACKS_VERIFIED_SOURCE")
        policy = self._policies.get(target.original_source_event_id)
        if policy is None or (issuer_id, recipient_id) not in policy.authorized_relays:
            raise KnowledgeError("RUMOR_NOTICE_NOT_AUTHORIZED")
        if notice_type is RumorNoticeType.CORRECT:
            if corrected_claim is None or not corrected_claim.strip():
                raise KnowledgeError("CORRECTION_CLAIM_REQUIRED")
        elif corrected_claim is not None:
            raise KnowledgeError("RETRACTION_CANNOT_SET_CORRECTED_CLAIM")

        notice_id = f"{recipient_id}:notice:{issuer_id}:{target_rumor_id}:{notice_type.value}"
        if notice_id in self._notice_ids:
            raise KnowledgeError("RUMOR_NOTICE_ALREADY_RECORDED")
        notice = RumorNotice(
            notice_id=notice_id,
            recipient_id=recipient_id,
            issuer_id=issuer_id,
            target_rumor_id=target_rumor_id,
            notice_type=notice_type,
            corrected_claim=corrected_claim,
            explanation=explanation,
            original_source_event_id=target.original_source_event_id,
            parent_notice_id=None,
            notice_chain=(issuer_id, recipient_id),
            recorded_at_world_version=self._runtime.version,
        )
        self._rumor_notices.setdefault(recipient_id, []).append(notice)
        self._notice_ids.add(notice_id)
        return notice

    def forward_rumor_notice(
        self,
        relay_actor_id: str,
        recipient_id: str,
        parent_notice_id: str,
        target_rumor_id: str,
    ) -> RumorNotice:
        """Forward a notice only to a holder of the direct child rumor."""
        if relay_actor_id not in self._runtime.state or recipient_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if relay_actor_id == recipient_id:
            raise KnowledgeError("SELF_NOTICE_NOT_ALLOWED")
        parent = next(
            (item for item in reversed(self._rumor_notices.get(relay_actor_id, ()))
             if item.notice_id == parent_notice_id),
            None,
        )
        if parent is None:
            raise KnowledgeError("NOTICE_NOT_RECEIVED_BY_RELAY_ACTOR")
        if recipient_id in parent.notice_chain:
            raise KnowledgeError("NOTICE_FORWARD_CYCLE_DETECTED")
        policy = self._policies.get(parent.original_source_event_id)
        if policy is None or (relay_actor_id, recipient_id) not in policy.authorized_relays:
            raise KnowledgeError("RUMOR_NOTICE_NOT_AUTHORIZED")
        child_rumor = next(
            (item for item in self._rumors.get(recipient_id, ())
             if item.rumor_id == target_rumor_id),
            None,
        )
        if child_rumor is None:
            raise KnowledgeError("RECIPIENT_DOES_NOT_HOLD_TARGET_RUMOR")
        if child_rumor.parent_rumor_id != parent.target_rumor_id:
            raise KnowledgeError("TARGET_RUMOR_NOT_DIRECT_DESCENDANT")
        if child_rumor.original_source_event_id != parent.original_source_event_id:
            raise KnowledgeError("NOTICE_SOURCE_MISMATCH")

        notice_id = (
            f"{recipient_id}:notice-forward:{relay_actor_id}:"
            f"{parent.notice_id}:{target_rumor_id}"
        )
        if notice_id in self._notice_ids:
            raise KnowledgeError("RUMOR_NOTICE_ALREADY_RECORDED")
        notice = RumorNotice(
            notice_id=notice_id,
            recipient_id=recipient_id,
            issuer_id=parent.issuer_id,
            target_rumor_id=target_rumor_id,
            notice_type=parent.notice_type,
            corrected_claim=parent.corrected_claim,
            explanation=parent.explanation,
            original_source_event_id=parent.original_source_event_id,
            parent_notice_id=parent.notice_id,
            notice_chain=parent.notice_chain + (recipient_id,),
            recorded_at_world_version=self._runtime.version,
        )
        self._rumor_notices.setdefault(recipient_id, []).append(notice)
        self._notice_ids.add(notice_id)
        return notice

    def notices_for(self, actor_id: str) -> tuple[RumorNotice, ...]:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        return tuple(self._rumor_notices.get(actor_id, ()))

    def record_belief(
        self,
        actor_id: str,
        belief_id: str,
        statement: str,
        basis_fact_ids: Iterable[str],
    ) -> CharacterBelief:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if not belief_id.strip() or not statement.strip():
            raise KnowledgeError("BELIEF_ID_AND_STATEMENT_REQUIRED")
        key = (actor_id, belief_id)
        if key in self._belief_ids:
            raise KnowledgeError("BELIEF_ID_ALREADY_RECORDED")
        basis = tuple(basis_fact_ids)
        if not basis:
            raise KnowledgeError("BELIEF_REQUIRES_KNOWN_BASIS")
        known = {item.fact_id for item in self._observations.get(actor_id, ())}
        if not set(basis).issubset(known):
            raise KnowledgeError("BELIEF_BASIS_NOT_KNOWN_BY_ACTOR")
        belief = CharacterBelief(
            belief_id=belief_id,
            actor_id=actor_id,
            statement=statement,
            basis_fact_ids=basis,
            formed_at_world_version=self._runtime.version,
        )
        self._beliefs.setdefault(actor_id, []).append(belief)
        self._belief_ids.add(key)
        return belief

    def view_for(self, actor_id: str) -> tuple[tuple[KnowledgeObservation, ...], tuple[CharacterBelief, ...]]:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        return (
            tuple(self._observations.get(actor_id, ())),
            tuple(self._beliefs.get(actor_id, ())),
        )

    def world_ledger_unchanged(self) -> bool:
        """The knowledge layer must not mutate the source Runtime."""
        return (
            len(self._runtime.events) == len(self._event_by_id)
            and all(
                self._runtime.events[index].event_id == event_id
                for index, event_id in enumerate(self._event_by_id)
            )
        )
