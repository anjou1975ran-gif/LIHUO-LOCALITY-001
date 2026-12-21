import unittest
from test_dialogue_claim_audit_048 import DialogueClaimAuditor048Tests
from social_disclosure_policy_052 import (
    SocialDisclosurePolicy052,SocialContext052,InformationItem052,
    DisclosureGrant052,DisclosurePolicyError052,
)


class SocialDisclosurePolicy052Tests(unittest.TestCase):
    def setup_policy(self):
        case=DialogueClaimAuditor048Tests()
        runtime,packet,auditor,positions,obs=case.setup_audit()
        policy=SocialDisclosurePolicy052(runtime)
        context=SocialContext052("PUBLIC_TABLE","banquet-hall-01",("player","npc-host"))
        items=(
            InformationItem052("public-menu","src-menu","venue","PUBLIC","今晚有海鮮宴席。",True),
            InformationItem052("personal-family","src-family","npc-host","PERSONAL","主人家中近況。",True),
            InformationItem052("business-lead","src-lead","npc-host","BUSINESS","某客戶的採購計畫。",True),
        )
        return runtime,policy,context,items

    def grant(self,item,recipient="player",settings=("PRIVATE_FOLLOWUP",),venues=("private-room-01",),
              status="GRANTED",explicit=True,owner="npc-host"):
        return DisclosureGrant052("grant-"+item,owner,item,recipient,settings,venues,status,explicit)

    def test_public_information_allowed_at_public_table(self):
        runtime,policy,context,items=self.setup_policy()
        report=policy.evaluate(speaker_id="player",recipient_id="npc-host",
            context=SocialContext052("PUBLIC_TABLE","banquet-hall-01",("player","npc-host")),
            items=(items[0],),grants=())
        self.assertEqual(report.decisions[0].status,"ALLOW")

    def test_personal_memory_without_grant_is_held(self):
        runtime,policy,context,items=self.setup_policy()
        report=policy.evaluate(speaker_id="player",recipient_id="npc-host",
            context=SocialContext052("PUBLIC_TABLE","banquet-hall-01",("player","npc-host")),
            items=(items[1],),grants=())
        self.assertEqual(report.decisions[0].status,"HOLD")
        self.assertEqual(report.decisions[0].reason,"NO_EXPLICIT_DISCLOSURE_GRANT")

    def test_business_intelligence_without_grant_is_held(self):
        runtime,policy,context,items=self.setup_policy()
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",context=context,
            items=(items[2],),grants=())
        self.assertEqual(report.decisions[0].status,"HOLD")

    def test_explicit_grant_only_allows_matching_private_context(self):
        runtime,policy,context,items=self.setup_policy()
        private=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host"))
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",context=private,
            items=(items[1],),grants=(self.grant("personal-family"),))
        self.assertEqual(report.decisions[0].status,"ALLOW")

    def test_grant_does_not_transfer_to_public_table(self):
        runtime,policy,context,items=self.setup_policy()
        grant=self.grant("business-lead")
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",context=context,
            items=(items[2],),grants=(grant,))
        self.assertEqual(report.decisions[0].status,"HOLD")
        self.assertEqual(report.decisions[0].reason,"SETTING_OR_VENUE_OUT_OF_SCOPE")

    def test_owner_denial_is_deny_not_hold(self):
        runtime,policy,context,items=self.setup_policy()
        grant=self.grant("personal-family",status="DENIED")
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",
            context=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host")),
            items=(items[1],),grants=(grant,))
        self.assertEqual(report.decisions[0].status,"DENY")

    def test_unknown_authorization_defaults_to_hold(self):
        runtime,policy,context,items=self.setup_policy()
        grant=self.grant("personal-family",status="UNKNOWN",explicit=False)
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",
            context=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host")),
            items=(items[1],),grants=(grant,))
        self.assertEqual(report.decisions[0].status,"HOLD")

    def test_familiarity_or_trust_cannot_replace_grant(self):
        runtime,policy,context,items=self.setup_policy()
        # Deliberately no relationship input exists in this policy API.
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",
            context=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host")),
            items=(items[1],),grants=())
        self.assertEqual(report.decisions[0].status,"HOLD")

    def test_unverified_provenance_is_held_even_with_grant(self):
        runtime,policy,context,items=self.setup_policy()
        unverified=InformationItem052("personal-family","src-family","npc-host","PERSONAL","家庭近況",False)
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",
            context=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host")),
            items=(unverified,),grants=(self.grant("personal-family"),))
        self.assertEqual(report.decisions[0].reason,"PROVENANCE_UNVERIFIED")

    def test_wrong_recipient_grant_is_held(self):
        runtime,policy,context,items=self.setup_policy()
        grant=self.grant("personal-family",recipient="npc-guest")
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",
            context=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host")),
            items=(items[1],),grants=(grant,))
        self.assertEqual(report.decisions[0].reason,"GRANT_RECIPIENT_MISMATCH")

    def test_unknown_venue_and_audience_scope_are_rejected(self):
        runtime,policy,context,items=self.setup_policy()
        with self.assertRaisesRegex(DisclosurePolicyError052,"RECIPIENT_NOT_IN_AUDIENCE"):
            policy.evaluate(speaker_id="npc-host",recipient_id="player",
                context=SocialContext052("PUBLIC_TABLE","hall",("npc-host",)),items=(),grants=())
        with self.assertRaisesRegex(DisclosurePolicyError052,"SOCIAL_CONTEXT_UNSUPPORTED"):
            policy.evaluate(speaker_id="npc-host",recipient_id="player",
                context=SocialContext052("CORRIDOR","hall",("npc-host","player")),items=(),grants=())

    def test_duplicate_grant_and_item_ids_rejected(self):
        runtime,policy,context,items=self.setup_policy()
        grant=self.grant("personal-family")
        with self.assertRaisesRegex(DisclosurePolicyError052,"DUPLICATE_GRANT_FOR_ITEM"):
            policy.evaluate(speaker_id="npc-host",recipient_id="player",
                context=SocialContext052("PRIVATE_FOLLOWUP","private-room-01",("player","npc-host")),
                items=(items[1],),grants=(grant,grant))
        with self.assertRaisesRegex(DisclosurePolicyError052,"ITEM_ID_INVALID_OR_DUPLICATE"):
            policy.evaluate(speaker_id="npc-host",recipient_id="player",context=context,
                items=(items[0],items[0]),grants=())

    def test_read_only_and_mixed_decisions(self):
        runtime,policy,context,items=self.setup_policy()
        before=(runtime.version,tuple(runtime.events),runtime.state_hash)
        report=policy.evaluate(speaker_id="npc-host",recipient_id="player",
            context=SocialContext052("PUBLIC_TABLE","banquet-hall-01",("player","npc-host")),
            items=items,grants=())
        self.assertEqual([x.status for x in report.decisions],["ALLOW","HOLD","HOLD"])
        self.assertEqual(before,(runtime.version,tuple(runtime.events),runtime.state_hash))
        self.assertFalse(report.write_performed)
        self.assertTrue(runtime.verify_ledger()[0])


if __name__=="__main__": unittest.main()
