import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone, tzinfo
from social_disclosure_052 import (
    Scene, SceneScope, Sensitivity, Decision, Intelligence, PersonalMemory,
    DisclosureGrant, DisclosureRequest, RelationshipContext, DisclosurePolicy,
    result_to_dialogue, qualify_051_clause,
)

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)


def fixture(scope=SceneScope.PUBLIC_TABLE, audience=frozenset({"npc", "guest"}),
            purpose="social_exchange", sensitivity=Sensitivity.PERSONAL,
            public_record=False, verified=True, owner="guest", co_owners=frozenset(),
            recipients=frozenset({"guest"}), grantor="guest", grantors=None,
            grant_verified=True, grant_evidence_id="grant-evidence-1",
            grant_scope=None, grant_purpose=None, revoked=False,
            expires=None, issued=None, source="source-1", item_id="item-1"):
    scene = Scene("scene-1", scope, audience, purpose, "runtime-1")
    item = Intelligence(item_id, "guest", owner, source, "私下資訊內容",
                        sensitivity, verified, public_record, co_owners)
    grant = DisclosureGrant("grant-1", grant_evidence_id, grant_verified, item_id,
                            source, "runtime-1", "scene-1",
                            frozenset(grantors if grantors is not None else {grantor}),
                            frozenset({"npc"}), recipients, grant_scope or scope,
                            grant_purpose or purpose,
                            issued or NOW - timedelta(hours=1), expires, revoked)
    req = DisclosureRequest("npc", scene, item, frozenset({"guest"}), NOW,
                            RelationshipContext("npc", "guest", "FAMILIAR", "HIGH", "HIGH"))
    return req, grant


class Disclosure052Tests(unittest.TestCase):
    def test_01_exact_grant_allows(self):
        r,g=fixture(); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.ALLOW)
    def test_02_no_grant_holds(self):
        r,_=fixture(); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_03_trust_does_not_authorize(self):
        r,_=fixture(); self.assertEqual(DisclosurePolicy().evaluate(r).reason_code, "NO_EXPLICIT_DISCLOSURE_GRANT")
    def test_04_familiarity_does_not_authorize(self):
        r,_=fixture(); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_05_respect_does_not_authorize(self):
        r,_=fixture(); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_06_verified_public_record_allows(self):
        r,_=fixture(sensitivity=Sensitivity.PUBLIC, public_record=True); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.ALLOW)
    def test_07_unverified_public_record_holds(self):
        r,_=fixture(sensitivity=Sensitivity.PUBLIC, public_record=True, verified=False); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_08_public_label_without_public_record_holds(self):
        r,_=fixture(sensitivity=Sensitivity.PUBLIC); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_09_wrong_owner_grantor_holds(self):
        r,g=fixture(grantor="npc"); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_10_wrong_item_holds(self):
        r,g=fixture(); r=replace(r, item=replace(r.item, item_id="different")); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_11_wrong_source_holds(self):
        r,g=fixture(); r=replace(r, item=replace(r.item, source_id="source-other")); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_12_wrong_scene_scope_holds(self):
        r,g=fixture(grant_scope=SceneScope.PRIVATE_CONVERSATION); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_13_wrong_purpose_holds(self):
        r,g=fixture(grant_purpose="deal_negotiation"); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_14_expired_grant_holds(self):
        r,g=fixture(expires=NOW); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_15_future_grant_holds(self):
        r,g=fixture(issued=NOW+timedelta(minutes=1)); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_16_revoked_grant_holds(self):
        r,g=fixture(revoked=True); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_17_recipient_outside_scene_holds(self):
        r,g=fixture(); r=replace(r, intended_recipients=frozenset({"outsider"})); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_18_audience_expansion_holds(self):
        r,g=fixture(audience=frozenset({"npc","guest","third"})); r=replace(r, intended_recipients=frozenset({"guest","third"})); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_19_speaker_outside_scene_holds(self):
        r,g=fixture(audience=frozenset({"guest"})); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_20_missing_recipient_holds(self):
        r,g=fixture(); r=replace(r, intended_recipients=frozenset()); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_21_missing_identity_holds(self):
        r,g=fixture(); r=replace(r, scene=replace(r.scene, scene_id="")); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_22_private_conversation_requires_matching_grant(self):
        r,g=fixture(scope=SceneScope.PRIVATE_CONVERSATION); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.ALLOW)
    def test_23_business_closed_requires_matching_grant(self):
        r,g=fixture(scope=SceneScope.BUSINESS_CLOSED); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.ALLOW)
    def test_24_one_to_one_requires_matching_grant(self):
        r,g=fixture(scope=SceneScope.ONE_TO_ONE); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.ALLOW)
    def test_25_confidential_not_auto_disclosable(self):
        r,_=fixture(sensitivity=Sensitivity.CONFIDENTIAL); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_26_secret_not_auto_disclosable(self):
        r,_=fixture(sensitivity=Sensitivity.SECRET); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_27_internal_source_not_in_dialogue(self):
        r,g=fixture(); out=result_to_dialogue(DisclosurePolicy((g,)).evaluate(r)); self.assertNotIn("source-1", out); self.assertNotIn("grant-1", out)
    def test_28_hold_does_not_confirm_possession(self):
        r,_=fixture(); out=result_to_dialogue(DisclosurePolicy().evaluate(r)); self.assertNotIn("我知道", out); self.assertNotIn("source-1", out)
    def test_29_result_retains_internal_provenance(self):
        r,g=fixture(); out=DisclosurePolicy((g,)).evaluate(r); self.assertEqual(out.source_id_internal, "source-1"); self.assertEqual(out.grant_id_internal, "grant-1")
    def test_30_same_grant_does_not_cover_different_audience(self):
        r,g=fixture(); scene=replace(r.scene, audience_ids=frozenset({"npc","guest","other"})); r=replace(r, scene=scene, intended_recipients=frozenset({"guest","other"})); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_31_grant_bound_to_exact_scene_id(self):
        r,g=fixture(); r=replace(r, scene=replace(r.scene, scene_id="scene-other")); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_32_only_named_speaker_may_disclose(self):
        r,g=fixture(); r=replace(r, speaker_id="npc-other", scene=replace(r.scene, audience_ids=frozenset({"npc-other","guest"}))); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_33_personal_memory_is_not_disclosure_object(self):
        r,g=fixture(); r=replace(r, item=PersonalMemory("memory-1","npc","我記得的私事")); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).reason_code, "PERSONAL_MEMORY_IS_NOT_SHAREABLE_INTELLIGENCE")
    def test_34_naive_request_time_holds(self):
        r,g=fixture(); r=replace(r, now=datetime(2026,12,22,12,0)); self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)
    def test_35_051_exact_authorized_clause_passes(self):
        r,g=fixture(); result=DisclosurePolicy((g,)).evaluate(r); self.assertEqual(qualify_051_clause(result.speakable_text,result).decision, Decision.ALLOW)
    def test_36_051_clause_cannot_append_unauthorized_text(self):
        r,g=fixture(); result=DisclosurePolicy((g,)).evaluate(r); out=qualify_051_clause(result.speakable_text+"另外還有秘密",result); self.assertEqual(out.reason_code, "CANDIDATE_TEXT_NOT_EXACTLY_AUTHORIZED")
    def test_37_051_paraphrase_held_without_semantic_contract(self):
        r,g=fixture(); result=DisclosurePolicy((g,)).evaluate(r); out=qualify_051_clause("換句話說："+result.speakable_text,result); self.assertEqual(out.decision, Decision.HOLD)
    def test_38_051_cannot_override_upstream_hold(self):
        r,_=fixture(); result=DisclosurePolicy().evaluate(r); out=qualify_051_clause("私下資訊內容",result); self.assertEqual(out.reason_code, "UPSTREAM_DISCLOSURE_NOT_ALLOWED")
    def test_39_qualified_clause_keeps_internal_provenance(self):
        r,g=fixture(); result=DisclosurePolicy((g,)).evaluate(r); out=qualify_051_clause(result.speakable_text,result); self.assertEqual(out.source_id_internal, "source-1"); self.assertEqual(out.grant_id_internal, "grant-1")
    def test_40_unverified_grant_holds(self):
        r,g=fixture(grant_verified=False); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_41_missing_grant_evidence_holds(self):
        r,g=fixture(grant_evidence_id=""); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_42_grant_cannot_cross_runtime(self):
        r,g=fixture(); r=replace(r, scene=replace(r.scene, runtime_id="runtime-other")); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)
    def test_43_one_co_owner_cannot_authorize_shared_information(self):
        r,g=fixture(co_owners=frozenset({"third-party"})); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_45_tzinfo_without_utc_offset_holds(self):
        class BrokenTZ(tzinfo):
            def utcoffset(self, dt): return None
        r, _ = fixture()
        r = replace(r, now=datetime(2026, 12, 22, 12, 0, tzinfo=BrokenTZ()))
        self.assertEqual(DisclosurePolicy().evaluate(r).reason_code, "REQUEST_TIME_NOT_TIMEZONE_AWARE")

    def test_46_grant_issue_time_without_utc_offset_holds(self):
        class BrokenTZ(tzinfo):
            def utcoffset(self, dt): return None
        r, g = fixture()
        g = replace(g, issued_at=datetime(2026, 12, 22, 11, 0, tzinfo=BrokenTZ()))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)


    def test_48_blank_subject_id_holds(self):
        r, _ = fixture()
        r = replace(r, item=replace(r.item, subject_id=" "))
        self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)

    def test_49_blank_intelligence_content_holds(self):
        r, g = fixture()
        r = replace(r, item=replace(r.item, content=""))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_50_blank_scene_audience_member_holds(self):
        r, g = fixture()
        scene = replace(r.scene, audience_ids=frozenset({"npc", "guest", ""}))
        r = replace(r, scene=scene, intended_recipients=frozenset({"guest", ""}))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_51_invalid_scene_scope_type_holds(self):
        r, g = fixture()
        r = replace(r, scene=replace(r.scene, scope="PUBLIC_TABLE"))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_52_invalid_sensitivity_type_holds(self):
        r, g = fixture()
        r = replace(r, item=replace(r.item, sensitivity="PERSONAL"))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_53_truthy_non_boolean_source_verification_holds(self):
        r, g = fixture()
        r = replace(r, item=replace(r.item, verified="yes"))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_54_truthy_non_boolean_public_record_flag_does_not_allow(self):
        r, _ = fixture(sensitivity=Sensitivity.PUBLIC)
        r = replace(r, item=replace(r.item, public_record="yes"))
        self.assertEqual(DisclosurePolicy().evaluate(r).decision, Decision.HOLD)

    def test_55_blank_grant_id_holds(self):
        r, g = fixture()
        g = replace(g, grant_id="")
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_56_blank_speaker_id_in_grant_holds(self):
        r, g = fixture()
        g = replace(g, speaker_ids=frozenset({"npc", ""}))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_47_grant_expiry_without_utc_offset_holds(self):
        class BrokenTZ(tzinfo):
            def utcoffset(self, dt): return None
        r, g = fixture()
        g = replace(g, expires_at=datetime(2026, 12, 22, 13, 0, tzinfo=BrokenTZ()))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.HOLD)

    def test_44_all_co_owners_must_be_recorded_as_grantors(self):
        r,g=fixture(co_owners=frozenset({"third-party"}), grantors={"guest","third-party"}); self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision, Decision.ALLOW)


if __name__ == "__main__":
    unittest.main(verbosity=2)
