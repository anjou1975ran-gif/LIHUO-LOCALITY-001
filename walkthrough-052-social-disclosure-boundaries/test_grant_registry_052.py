import unittest
from threading import Event, Thread
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from social_disclosure_052 import (
    Scene, SceneScope, Sensitivity, Decision, Intelligence, DisclosureGrant,
    DisclosureRequest, DisclosurePolicy,
)
from grant_registry_052 import GrantRegistry

NOW = datetime(2026,12,22,12,0,tzinfo=timezone.utc)

def fixture(audience=frozenset({"npc","guest"}), recipients=frozenset({"guest"}),
            item_id="item-1", owner="guest", grantor_ids=frozenset({"guest"}),
            scene_id="scene-1", scope=SceneScope.PUBLIC_TABLE):
    scene=Scene(scene_id,scope,audience,"social_exchange","runtime-1")
    item=Intelligence(item_id,"guest",owner,"source-"+item_id,"private fact",
                      Sensitivity.PERSONAL,True,False)
    grant=DisclosureGrant("grant-"+item_id,"evidence-"+item_id,True,item_id,
                          item.source_id,"runtime-1",scene_id,grantor_ids,
                          frozenset({"npc"}),recipients,scope,"social_exchange",
                          NOW-timedelta(minutes=1),None,False,1)
    request=DisclosureRequest("npc",scene,item,recipients,NOW)
    return request,grant

class GrantRegistry052Tests(unittest.TestCase):
    def test_01_live_grant_allows_before_revocation(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        self.assertEqual(reg.evaluate(r).decision,Decision.ALLOW)
    def test_02_revocation_invalidates_cached_grant(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        cached=DisclosurePolicy((g,))
        self.assertEqual(cached.evaluate(r).decision,Decision.ALLOW)
        reg.revoke(g.grant_id,2)
        self.assertEqual(reg.evaluate(r).decision,Decision.HOLD)
    def test_03_stale_policy_cache_is_not_live_authority(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        reg.revoke(g.grant_id,2)
        self.assertEqual(reg.evaluate(r).decision,Decision.HOLD)
    def test_04_registry_rejects_non_monotonic_versions(self):
        _,g=fixture(); reg=GrantRegistry(); reg.register(g)
        with self.assertRaises(ValueError): reg.register(replace(g,version=1,revoked=True))
    def test_05_unknown_grant_cannot_be_revoked(self):
        reg=GrantRegistry()
        with self.assertRaises(KeyError): reg.revoke("unknown",2)
    def test_06_group_table_grant_must_cover_actual_audience(self):
        audience=frozenset({"npc","guest","companion"})
        r,g=fixture(audience=audience,recipients=frozenset({"guest","companion"}))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision,Decision.ALLOW)
    def test_07_group_grant_cannot_be_reused_for_private_aside(self):
        r,g=fixture(audience=frozenset({"npc","guest","companion"}),
                    recipients=frozenset({"guest","companion"}))
        aside=replace(r,scene=replace(r.scene,scene_id="aside",scope=SceneScope.ONE_TO_ONE,
                                      audience_ids=frozenset({"npc","guest"})),
                      intended_recipients=frozenset({"guest"}))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(aside).decision,Decision.HOLD)
    def test_08_grant_for_item_one_does_not_authorize_item_two(self):
        r,g=fixture()
        r=replace(r,item=replace(r.item,item_id="item-2",source_id="source-item-2"))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision,Decision.HOLD)
    def test_09_another_owner_cannot_authorize_this_item(self):
        r,g=fixture()
        wrong=replace(g,grant_id="foreign",item_id=r.item.item_id,
                      source_id=r.item.source_id,grantor_ids=frozenset({"other-owner"}))
        self.assertEqual(DisclosurePolicy((wrong,)).evaluate(r).decision,Decision.HOLD)


    def test_12_registry_rejects_zero_or_boolean_grant_version(self):
        _, grant = fixture()
        registry = GrantRegistry()
        with self.assertRaises(ValueError):
            registry.register(replace(grant, version=0))
        with self.assertRaises(ValueError):
            registry.register(replace(grant, version=True))



    def test_15_revoked_grant_id_cannot_be_reactivated(self):
        _, grant = fixture()
        registry = GrantRegistry(); registry.register(grant)
        registry.revoke(grant.grant_id, 2)
        resurrected = replace(grant, version=3, revoked=False,
                              grant_evidence_id="new-consent-evidence")
        with self.assertRaises(ValueError):
            registry.register(resurrected)

    def test_16_grant_scope_mutation_requires_new_evidence(self):
        _, grant = fixture()
        registry = GrantRegistry(); registry.register(grant)
        widened = replace(grant, version=2,
                          recipient_ids=frozenset({"guest", "other"}))
        with self.assertRaises(ValueError):
            registry.register(widened)

    def test_14_registry_rejects_non_grant_objects(self):
        registry = GrantRegistry()
        with self.assertRaises(ValueError):
            registry.register(None)

    def test_13_registry_rejects_non_positive_revocation_version(self):
        _, grant = fixture()
        registry = GrantRegistry(); registry.register(grant)
        with self.assertRaises(ValueError):
            registry.revoke(grant.grant_id, 0)
        with self.assertRaises(ValueError):
            registry.revoke(grant.grant_id, True)

    def test_11_revocation_is_serialized_after_in_progress_emission(self):
        request, grant = fixture()
        registry = GrantRegistry(); registry.register(grant)
        entered = Event(); release = Event(); revoked = Event()
        outcomes = []
        def sink(dialogue):
            entered.set()
            if not release.wait(3):
                raise TimeoutError("test sink release timed out")
        def emit():
            outcomes.append(registry.emit_if_authorized(
                (request,), ("private fact",), "authorized dialogue", sink))
        def revoke():
            registry.revoke(grant.grant_id, 2)
            revoked.set()
        emitter = Thread(target=emit)
        emitter.start()
        self.assertTrue(entered.wait(3))
        lock_was_free = registry._lock.acquire(blocking=False)
        if lock_was_free:
            registry._lock.release()
        self.assertFalse(lock_was_free)
        revoker = Thread(target=revoke)
        revoker.start()
        self.assertFalse(revoked.is_set())
        release.set()
        emitter.join(3); revoker.join(3)
        self.assertFalse(emitter.is_alive()); self.assertFalse(revoker.is_alive())
        self.assertTrue(outcomes[0][0])
        self.assertTrue(revoked.is_set())
        self.assertTrue(registry.current(grant.grant_id).revoked)

    def test_10_scene_identity_blocks_cross_scene_replay(self):
        r,g=fixture()
        r=replace(r,scene=replace(r.scene,scene_id="different-scene"))
        self.assertEqual(DisclosurePolicy((g,)).evaluate(r).decision,Decision.HOLD)

if __name__=="__main__": unittest.main(verbosity=2)
