"""Social-context information disclosure policy 052.

Disclosure is based on explicit, scoped authorization, not familiarity or trust.
Unknown authorization defaults to HOLD. The module is read-only and never
promotes private memory into shared fact.
"""
from dataclasses import dataclass


class DisclosurePolicyError052(ValueError):
    pass


@dataclass(frozen=True)
class SocialContext052:
    setting: str                    # PUBLIC_TABLE | PRIVATE_FOLLOWUP | BUSINESS_MEETING
    venue_id: str
    audience_ids: tuple[str, ...]


@dataclass(frozen=True)
class InformationItem052:
    item_id: str
    source_id: str
    owner_id: str
    category: str                   # PUBLIC | PERSONAL | BUSINESS | SENSITIVE
    text: str
    provenance_verified: bool


@dataclass(frozen=True)
class DisclosureGrant052:
    grant_id: str
    owner_id: str
    item_id: str
    recipient_id: str
    allowed_settings: tuple[str, ...]
    allowed_venues: tuple[str, ...]
    status: str                     # GRANTED | DENIED | UNKNOWN
    explicit_owner_authorization: bool


@dataclass(frozen=True)
class DisclosureDecision052:
    item_id: str
    status: str                     # ALLOW | HOLD | DENY
    reason: str
    source_id: str | None
    spoken_text: str | None


@dataclass(frozen=True)
class DisclosureReport052:
    speaker_id: str
    recipient_id: str
    setting: str
    decisions: tuple[DisclosureDecision052, ...]
    permitted_text: tuple[str, ...]
    held_item_ids: tuple[str, ...]
    denied_item_ids: tuple[str, ...]
    world_version: int
    write_performed: bool


class SocialDisclosurePolicy052:
    VALID_SETTINGS={"PUBLIC_TABLE","PRIVATE_FOLLOWUP","BUSINESS_MEETING"}
    VALID_CATEGORIES={"PUBLIC","PERSONAL","BUSINESS","SENSITIVE"}

    def __init__(self, runtime):
        self.runtime=runtime

    def evaluate(self, *, speaker_id, recipient_id, context, items, grants):
        if speaker_id not in self.runtime.state:
            raise DisclosurePolicyError052("SPEAKER_NOT_IN_WORLD")
        if recipient_id not in self.runtime.state:
            raise DisclosurePolicyError052("RECIPIENT_NOT_IN_WORLD")
        if speaker_id==recipient_id:
            raise DisclosurePolicyError052("SELF_DISCLOSURE_NOT_ALLOWED")
        if not isinstance(context,SocialContext052):
            raise DisclosurePolicyError052("SOCIAL_CONTEXT_INVALID")
        if context.setting not in self.VALID_SETTINGS or not context.venue_id.strip():
            raise DisclosurePolicyError052("SOCIAL_CONTEXT_UNSUPPORTED")
        if recipient_id not in context.audience_ids:
            raise DisclosurePolicyError052("RECIPIENT_NOT_IN_AUDIENCE")
        if len(set(context.audience_ids))!=len(context.audience_ids):
            raise DisclosurePolicyError052("AUDIENCE_DUPLICATE")
        if any(x not in self.runtime.state for x in context.audience_ids):
            raise DisclosurePolicyError052("AUDIENCE_MEMBER_NOT_IN_WORLD")

        grant_by_item={}
        for grant in grants:
            if not isinstance(grant,DisclosureGrant052):
                raise DisclosurePolicyError052("GRANT_TYPE_INVALID")
            if grant.item_id in grant_by_item:
                raise DisclosurePolicyError052("DUPLICATE_GRANT_FOR_ITEM")
            grant_by_item[grant.item_id]=grant

        before=(self.runtime.version,tuple(self.runtime.events),self.runtime.state_hash)
        decisions=[]
        seen=set()
        for item in items:
            if not isinstance(item,InformationItem052):
                raise DisclosurePolicyError052("ITEM_TYPE_INVALID")
            if not item.item_id.strip() or item.item_id in seen:
                raise DisclosurePolicyError052("ITEM_ID_INVALID_OR_DUPLICATE")
            seen.add(item.item_id)
            if not item.source_id.strip() or not item.text.strip():
                raise DisclosurePolicyError052("ITEM_PROVENANCE_OR_TEXT_MISSING")
            if item.category not in self.VALID_CATEGORIES:
                raise DisclosurePolicyError052("ITEM_CATEGORY_INVALID")

            if not item.provenance_verified:
                decision=DisclosureDecision052(item.item_id,"HOLD","PROVENANCE_UNVERIFIED",item.source_id,None)
            elif item.category=="PUBLIC":
                decision=DisclosureDecision052(item.item_id,"ALLOW","VERIFIED_PUBLIC_INFORMATION",item.source_id,item.text)
            else:
                grant=grant_by_item.get(item.item_id)
                if grant is None:
                    decision=DisclosureDecision052(item.item_id,"HOLD","NO_EXPLICIT_DISCLOSURE_GRANT",item.source_id,None)
                elif grant.owner_id!=item.owner_id:
                    decision=DisclosureDecision052(item.item_id,"HOLD","GRANT_OWNER_MISMATCH",item.source_id,None)
                elif grant.recipient_id!=recipient_id:
                    decision=DisclosureDecision052(item.item_id,"HOLD","GRANT_RECIPIENT_MISMATCH",item.source_id,None)
                elif grant.status=="DENIED":
                    decision=DisclosureDecision052(item.item_id,"DENY","OWNER_DENIED_DISCLOSURE",item.source_id,None)
                elif grant.status!="GRANTED" or not grant.explicit_owner_authorization:
                    decision=DisclosureDecision052(item.item_id,"HOLD","AUTHORIZATION_UNKNOWN_OR_NOT_EXPLICIT",item.source_id,None)
                elif context.setting not in grant.allowed_settings or context.venue_id not in grant.allowed_venues:
                    decision=DisclosureDecision052(item.item_id,"HOLD","SETTING_OR_VENUE_OUT_OF_SCOPE",item.source_id,None)
                else:
                    decision=DisclosureDecision052(item.item_id,"ALLOW","EXPLICIT_SCOPED_OWNER_GRANT",item.source_id,item.text)
            decisions.append(decision)

        after=(self.runtime.version,tuple(self.runtime.events),self.runtime.state_hash)
        if before!=after:
            raise DisclosurePolicyError052("READ_ONLY_INVARIANT_BROKEN")
        return DisclosureReport052(
            speaker_id=speaker_id,recipient_id=recipient_id,setting=context.setting,
            decisions=tuple(decisions),
            permitted_text=tuple(x.spoken_text for x in decisions if x.status=="ALLOW"),
            held_item_ids=tuple(x.item_id for x in decisions if x.status=="HOLD"),
            denied_item_ids=tuple(x.item_id for x in decisions if x.status=="DENY"),
            world_version=self.runtime.version,write_performed=False,
        )
