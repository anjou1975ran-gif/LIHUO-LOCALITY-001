import unittest
import os
import tempfile
from threading import Event, Thread
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone

from actor_perspective_turn_assembly_051 import ActorVoice051, DirectedRelationshipContext051
from social_disclosure_052 import Scene, SceneScope, Sensitivity, Intelligence, DisclosureGrant, DisclosureRequest
from grant_registry_052 import GrantRegistry
from disclosure_guarded_turn_052 import DisclosureGuardedTurnAssembler052
from sqlite_grant_registry_052 import SQLiteGrantRegistry052
from world_runtime import WorldRuntime, WorldTransaction, CommitStatus

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)

@dataclass(frozen=True)
class ClauseFixture:
    candidate_id: str
    source_text: str
    status: str
    accepted_source_ids: tuple
    hold_reason: str | None = None
    clarification_prompt: str | None = None

@dataclass(frozen=True)
class DispositionFixture:
    actor_id: str
    counterpart_id: str
    original_utterance: str
    clauses: tuple

class RuntimeStub:
    def __init__(self):
        self.world_id = "banquet-runtime-1"
        self.state = {"npc-host": {}, "guest": {}}
        self.version = 0
        self.events = ()
        self.state_hash = "immutable-test-state-hash"

def setup_turn():
    runtime = RuntimeStub()
    accepted = ClauseFixture("accepted-1", "客人甲的私人資訊", "SUPPORTED_ACCEPTED", ("evidence-1",))
    held = ClauseFixture("held-1", "可能答應介紹朋友", "HOLD_FOR_CLARIFICATION", (), "MODALITY_AMBIGUOUS", "請再確認")
    disposition = DispositionFixture("npc-host", "guest", "你剛才提到的事", (accepted, held))
    relationship = DirectedRelationshipContext051("npc-host", "guest", .8, .75, .7, "relation-revision-1")
    return runtime, disposition, relationship, accepted

def make_request_and_grant(disposition, clause, expires=None):
    audience = frozenset({disposition.actor_id, disposition.counterpart_id})
    recipients = frozenset({disposition.counterpart_id})
    scene = Scene("banquet-scene-1", SceneScope.PUBLIC_TABLE, audience, "social_exchange", "banquet-runtime-1")
    item = Intelligence("memory-accepted-1", disposition.counterpart_id, disposition.actor_id,
        "source-accepted-1", clause.source_text, Sensitivity.PERSONAL, True)
    request = DisclosureRequest(disposition.actor_id, scene, item, recipients, NOW)
    grant = DisclosureGrant("grant-accepted-1", "consent-evidence-1", True, item.item_id, item.source_id,
        scene.runtime_id, scene.scene_id, frozenset({disposition.actor_id}),
        frozenset({disposition.actor_id}), recipients, scene.scope, scene.purpose,
        NOW - timedelta(minutes=1), expires, False, 1)
    return request, grant

class Native051DisclosureIntegrationTests(unittest.TestCase):
    def test_01_native_051_turn_allows_only_explicitly_authorized_clause(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request})
        self.assertIn(clause.source_text, prepared.turn.text)
        self.assertEqual(prepared.held_for_disclosure, ())
        self.assertFalse(prepared.turn.write_performed)

    def test_02_missing_grant_suppresses_accepted_clause_without_echo(self):
        runtime, disposition, relationship, clause = setup_turn()
        prepared = DisclosureGuardedTurnAssembler052(runtime, GrantRegistry()).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={})
        self.assertNotIn(clause.source_text, prepared.turn.text)
        self.assertIn(clause.candidate_id, prepared.held_for_disclosure)
        self.assertEqual(prepared.turn.accepted_clause_ids, ())

    def test_03_wrong_speaker_scope_suppresses_clause(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        request = replace(request, speaker_id="other-actor")
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request})
        self.assertNotIn(clause.source_text, prepared.turn.text)

    def test_04_wrong_addressee_scope_suppresses_clause(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        request = replace(request, intended_recipients=frozenset({"unrelated"}))
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request})
        self.assertNotIn(clause.source_text, prepared.turn.text)

    def test_05_revocation_after_prepare_blocks_emission(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        registry.revoke(grant.grant_id, 2)
        emitted = []
        ok, _ = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok); self.assertEqual(emitted, [])

    def test_06_expiry_between_prepare_and_emit_blocks_emission(self):
        runtime, disposition, relationship, clause = setup_turn()
        expiry = NOW + timedelta(seconds=1)
        request, grant = make_request_and_grant(disposition, clause, expires=expiry)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        emitted = []
        ok, _ = guarded.emit(prepared, emission_time=expiry, sink=emitted.append)
        self.assertFalse(ok); self.assertEqual(emitted, [])

    def test_07_final_emit_revalidates_exact_clause_text(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        prepared = replace(prepared, approved_texts=("tampered",))
        emitted = []
        ok, _ = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok); self.assertEqual(emitted, [])

    def test_08_successful_emission_occurs_inside_registry_gate(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        emitted = []
        ok, _ = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertTrue(ok); self.assertEqual(emitted, [prepared.turn.text])



    def test_11_runtime_mutation_after_prepare_blocks_emission(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        runtime.version += 1
        runtime.state_hash = "changed-runtime-state-hash"
        emitted = []
        ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok); self.assertIn("RUNTIME_CHANGED_AFTER_PREPARE", reasons)
        self.assertEqual(emitted, [])

    def test_12_scene_from_another_runtime_suppresses_clause(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        request = replace(request, scene=replace(request.scene, runtime_id="other-runtime"))
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request})
        self.assertNotIn(clause.source_text, prepared.turn.text)
        self.assertIn(clause.candidate_id, prepared.held_for_disclosure)


    def test_14_two_npcs_disclose_only_their_own_group_authorized_information(self):
        runtime = RuntimeStub()
        runtime.state["npc-second"] = {}
        audience = frozenset({"npc-host", "npc-second", "guest"})
        recipients_a = frozenset({"npc-second", "guest"})
        recipients_b = frozenset({"npc-host", "guest"})
        scene = Scene("shared-banquet", SceneScope.PUBLIC_TABLE, audience,
                      "social_exchange", runtime.world_id)
        def build(actor, item_id, source_id, secret, recipients):
            item = Intelligence(item_id, "guest", actor, source_id, secret,
                                Sensitivity.PERSONAL, True)
            request = DisclosureRequest(actor, scene, item, recipients, NOW)
            grant = DisclosureGrant(
                "grant-" + actor, "consent-" + actor, True, item_id, source_id,
                runtime.world_id, scene.scene_id, frozenset({actor}),
                frozenset({actor}), recipients, scene.scope, scene.purpose,
                NOW - timedelta(minutes=1), None, False, 1
            )
            clause = ClauseFixture("claim-" + actor, secret, "SUPPORTED_ACCEPTED",
                                   ("evidence-" + actor,))
            disposition = DispositionFixture(actor, "guest", "你剛才提到的事", (clause,))
            relation = DirectedRelationshipContext051(actor, "guest", .8, .7, .7)
            return request, grant, clause, disposition, relation
        a = build("npc-host", "item-a", "source-a", "甲的私密情報", recipients_a)
        b = build("npc-second", "item-b", "source-b", "乙的私密情報", recipients_b)
        registry = GrantRegistry(); registry.register(a[1]); registry.register(b[1])
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        turn_a = guarded.prepare(disposition=a[3], voice=ActorVoice051(),
            relationship=a[4], disclosure_requests={a[2].candidate_id: a[0]})
        turn_b = guarded.prepare(disposition=b[3], voice=ActorVoice051(),
            relationship=b[4], disclosure_requests={b[2].candidate_id: b[0]})
        self.assertIn("甲的私密情報", turn_a.turn.text)
        self.assertNotIn("乙的私密情報", turn_a.turn.text)
        self.assertIn("乙的私密情報", turn_b.turn.text)
        self.assertNotIn("甲的私密情報", turn_b.turn.text)


    def test_16_sqlite_registry_revoke_from_second_instance_blocks_guarded_emit(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        with tempfile.TemporaryDirectory() as folder:
            db = os.path.join(folder, "shared-grants.sqlite3")
            registry_a = SQLiteGrantRegistry052(db)
            registry_b = SQLiteGrantRegistry052(db)
            registry_a.register(grant)
            guarded = DisclosureGuardedTurnAssembler052(runtime, registry_a)
            prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
                relationship=relationship, disclosure_requests={clause.candidate_id: request})
            registry_b.revoke(grant.grant_id, 2)
            emitted = []
            ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
            self.assertFalse(ok); self.assertEqual(emitted, [])
            registry_a.close(); registry_b.close()

    def test_15_one_npcs_grant_cannot_be_replayed_by_another_npc(self):
        runtime = RuntimeStub()
        runtime.state["npc-second"] = {}
        audience = frozenset({"npc-host", "npc-second", "guest"})
        scene = Scene("shared-banquet", SceneScope.PUBLIC_TABLE, audience,
                      "social_exchange", runtime.world_id)
        recipients = frozenset({"npc-second", "guest"})
        item = Intelligence("item-a", "guest", "npc-host", "source-a",
                            "甲的私密情報", Sensitivity.PERSONAL, True)
        request_a = DisclosureRequest("npc-host", scene, item, recipients, NOW)
        grant_a = DisclosureGrant("grant-a", "consent-a", True, "item-a", "source-a",
            runtime.world_id, scene.scene_id, frozenset({"npc-host"}),
            frozenset({"npc-host"}), recipients, scene.scope, scene.purpose,
            NOW - timedelta(minutes=1), None, False, 1)
        clause_b = ClauseFixture("claim-b", "乙的私密情報", "SUPPORTED_ACCEPTED", ("evidence-b",))
        disposition_b = DispositionFixture("npc-second", "guest", "你剛才提到的事", (clause_b,))
        relation_b = DirectedRelationshipContext051("npc-second", "guest", .8, .7, .7)
        registry = GrantRegistry(); registry.register(grant_a)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition_b, voice=ActorVoice051(), relationship=relation_b,
            disclosure_requests={clause_b.candidate_id: request_a})
        self.assertNotIn("乙的私密情報", prepared.turn.text)
        self.assertIn(clause_b.candidate_id, prepared.held_for_disclosure)


    def test_13_scene_audience_must_exist_in_runtime(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        audience = frozenset({"npc-host", "guest", "unknown-attendee"})
        recipients = frozenset({"guest", "unknown-attendee"})
        scene = replace(request.scene, audience_ids=audience)
        request = replace(request, scene=scene, intended_recipients=recipients)
        grant = replace(grant, recipient_ids=recipients)
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request})
        self.assertNotIn(clause.source_text, prepared.turn.text)
        self.assertIn(clause.candidate_id, prepared.held_for_disclosure)

    def test_10_dialogue_tampering_after_prepare_blocks_emission(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        altered_turn = replace(prepared.turn, text=prepared.turn.text + " 未授權的秘密")
        prepared = replace(prepared, turn=altered_turn)
        emitted = []
        ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok); self.assertIn("PREPARED_DIALOGUE_TAMPERED", reasons)
        self.assertEqual(emitted, [])

    def test_09_naive_emission_time_holds(self):
        runtime, disposition, relationship, clause = setup_turn()
        request, grant = make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        emitted = []
        ok, _ = guarded.emit(prepared, emission_time=datetime(2026,12,22,12,0), sink=emitted.append)
        self.assertFalse(ok); self.assertEqual(emitted, [])


    def test_17_native_world_runtime_and_051_assembly_complete_without_world_write(self):
        runtime = WorldRuntime("banquet-runtime-1", {
            "npc-host": {"kind": "npc", "name": "host"},
            "guest": {"kind": "npc", "name": "guest"},
        })
        disposition = DispositionFixture("npc-host", "guest", "你剛才提到的事", (
            ClauseFixture("native-accepted", "經明確授權的私人資訊",
                          "SUPPORTED_ACCEPTED", ("native-evidence-1",)),
        ))
        relationship = DirectedRelationshipContext051("npc-host", "guest", .8, .75, .7)
        clause = disposition.clauses[0]
        audience = frozenset({"npc-host", "guest"})
        scene = Scene("native-runtime-scene", SceneScope.PUBLIC_TABLE, audience,
                      "social_exchange", runtime.world_id)
        item = Intelligence("native-item", "guest", "npc-host", "native-source",
                            clause.source_text, Sensitivity.PERSONAL, True)
        request = DisclosureRequest("npc-host", scene, item, frozenset({"guest"}), NOW)
        grant = DisclosureGrant("native-grant", "native-consent", True,
            item.item_id, item.source_id, runtime.world_id, scene.scene_id,
            frozenset({"npc-host"}), frozenset({"npc-host"}), frozenset({"guest"}),
            scene.scope, scene.purpose, NOW - timedelta(minutes=1), None, False, 1)
        registry = GrantRegistry(); registry.register(grant)
        before = (runtime.version, runtime.events, runtime.state_hash)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        self.assertIn(clause.source_text, prepared.turn.text)
        self.assertEqual((runtime.version, runtime.events, runtime.state_hash), before)
        self.assertEqual(runtime.verify_ledger(), (True, ()))
        emitted = []
        ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertTrue(ok, reasons)
        self.assertEqual(emitted, [prepared.turn.text])
        self.assertEqual((runtime.version, runtime.events, runtime.state_hash), before)

    def test_18_native_world_runtime_commit_invalidates_prepared_dialogue(self):
        runtime = WorldRuntime("banquet-runtime-1", {
            "npc-host": {"kind": "npc", "name": "host"},
            "guest": {"kind": "npc", "name": "guest"},
        })
        disposition = DispositionFixture("npc-host", "guest", "你剛才提到的事", (
            ClauseFixture("native-accepted", "經明確授權的私人資訊",
                          "SUPPORTED_ACCEPTED", ("native-evidence-1",)),
        ))
        relationship = DirectedRelationshipContext051("npc-host", "guest", .8, .75, .7)
        clause = disposition.clauses[0]
        scene = Scene("native-runtime-scene", SceneScope.PUBLIC_TABLE,
                      frozenset({"npc-host", "guest"}), "social_exchange", runtime.world_id)
        item = Intelligence("native-item", "guest", "npc-host", "native-source",
                            clause.source_text, Sensitivity.PERSONAL, True)
        request = DisclosureRequest("npc-host", scene, item, frozenset({"guest"}), NOW)
        grant = DisclosureGrant("native-grant", "native-consent", True,
            item.item_id, item.source_id, runtime.world_id, scene.scene_id,
            frozenset({"npc-host"}), frozenset({"npc-host"}), frozenset({"guest"}),
            scene.scope, scene.purpose, NOW - timedelta(minutes=1), None, False, 1)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        commit = runtime.commit(WorldTransaction(
            transaction_id="native-world-change-1", idempotency_key="native-world-change-1",
            world_id=runtime.world_id, actor_id="npc-host", expected_version=runtime.version,
            operations=({"entity_id": "guest", "attribute": "mood", "value": "changed"},),
            authority_verified=True, preconditions_met=True,
        ))
        self.assertEqual(commit.status, CommitStatus.COMMITTED)
        emitted = []
        ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok)
        self.assertIn("RUNTIME_CHANGED_AFTER_PREPARE", reasons)
        self.assertEqual(emitted, [])
        self.assertEqual(runtime.verify_ledger(), (True, ()))


    def test_19_world_commit_waits_until_final_dialogue_emission_finishes(self):
        runtime = WorldRuntime("banquet-runtime-1", {
            "npc-host": {"kind": "npc", "name": "host"},
            "guest": {"kind": "npc", "name": "guest"},
        })
        disposition = DispositionFixture("npc-host", "guest", "你剛才提到的事", (
            ClauseFixture("native-accepted", "經明確授權的私人資訊",
                          "SUPPORTED_ACCEPTED", ("native-evidence-1",)),
        ))
        relationship = DirectedRelationshipContext051("npc-host", "guest", .8, .75, .7)
        clause = disposition.clauses[0]
        scene = Scene("native-runtime-scene", SceneScope.PUBLIC_TABLE,
                      frozenset({"npc-host", "guest"}), "social_exchange", runtime.world_id)
        item = Intelligence("native-item", "guest", "npc-host", "native-source",
                            clause.source_text, Sensitivity.PERSONAL, True)
        request = DisclosureRequest("npc-host", scene, item, frozenset({"guest"}), NOW)
        grant = DisclosureGrant("native-grant", "native-consent", True,
            item.item_id, item.source_id, runtime.world_id, scene.scene_id,
            frozenset({"npc-host"}), frozenset({"npc-host"}), frozenset({"guest"}),
            scene.scope, scene.purpose, NOW - timedelta(minutes=1), None, False, 1)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(disposition=disposition, voice=ActorVoice051(),
            relationship=relationship, disclosure_requests={clause.candidate_id: request})
        sink_entered = Event(); release_sink = Event()
        commit_started = Event(); commit_done = Event()
        emitted = []; commit_results = []
        def sink(text):
            sink_entered.set()
            if not release_sink.wait(5):
                raise TimeoutError("release sink timeout")
            emitted.append(text)
        def do_emit():
            result = guarded.emit(prepared, emission_time=NOW, sink=sink)
            self.assertTrue(result[0], result[1])
        def do_commit():
            commit_started.set()
            result = runtime.commit(WorldTransaction(
                transaction_id="concurrent-world-change",
                idempotency_key="concurrent-world-change",
                world_id=runtime.world_id, actor_id="npc-host",
                expected_version=runtime.version,
                operations=({"entity_id": "guest", "attribute": "mood", "value": "new"},),
                authority_verified=True, preconditions_met=True,
            ))
            commit_results.append(result)
            commit_done.set()
        emitter = Thread(target=do_emit); emitter.start()
        self.assertTrue(sink_entered.wait(5))
        committer = Thread(target=do_commit); committer.start()
        self.assertTrue(commit_started.wait(5))
        self.assertFalse(commit_done.wait(.2))
        release_sink.set()
        emitter.join(5); committer.join(5)
        self.assertFalse(emitter.is_alive()); self.assertFalse(committer.is_alive())
        self.assertEqual(emitted, [prepared.turn.text])
        self.assertEqual(commit_results[0].status, CommitStatus.COMMITTED)
        self.assertEqual(runtime.version, 1)
        self.assertEqual(runtime.verify_ledger(), (True, ()))


    def test_20_missing_050_accepted_clause_provenance_fails_closed(self):
        runtime, disposition, relationship, clause = setup_turn()
        malformed = replace(disposition, clauses=(
            replace(clause, accepted_source_ids=()),
        ))
        with self.assertRaisesRegex(ValueError, "ACCEPTED_PROVENANCE_MISSING"):
            DisclosureGuardedTurnAssembler052(runtime, GrantRegistry()).prepare(
                disposition=malformed, voice=ActorVoice051(),
                relationship=relationship, disclosure_requests={})

    def test_21_duplicate_050_candidate_ids_fail_closed(self):
        runtime, disposition, relationship, clause = setup_turn()
        duplicate = replace(clause, source_text="另一條候選")
        malformed = replace(disposition, clauses=(clause, duplicate))
        with self.assertRaisesRegex(ValueError, "CANDIDATE_ID_DUPLICATE"):
            DisclosureGuardedTurnAssembler052(runtime, GrantRegistry()).prepare(
                disposition=malformed, voice=ActorVoice051(),
                relationship=relationship, disclosure_requests={})

    def test_22_blank_050_actor_identity_fails_closed(self):
        runtime, disposition, relationship, _ = setup_turn()
        malformed = replace(disposition, actor_id=" ")
        with self.assertRaisesRegex(ValueError, "ACTOR_ID_INVALID"):
            DisclosureGuardedTurnAssembler052(runtime, GrantRegistry()).prepare(
                disposition=malformed, voice=ActorVoice051(),
                relationship=relationship, disclosure_requests={})

    def test_23_blank_050_clause_text_fails_closed(self):
        runtime, disposition, relationship, clause = setup_turn()
        malformed = replace(disposition, clauses=(replace(clause, source_text=" "),))
        with self.assertRaisesRegex(ValueError, "SOURCE_TEXT_INVALID"):
            DisclosureGuardedTurnAssembler052(runtime, GrantRegistry()).prepare(
                disposition=malformed, voice=ActorVoice051(),
                relationship=relationship, disclosure_requests={})

    def test_24_blank_050_provenance_id_fails_closed(self):
        runtime, disposition, relationship, clause = setup_turn()
        malformed = replace(disposition, clauses=(
            replace(clause, accepted_source_ids=("evidence-1", " ")),
        ))
        with self.assertRaisesRegex(ValueError, "ACCEPTED_PROVENANCE_INVALID"):
            DisclosureGuardedTurnAssembler052(runtime, GrantRegistry()).prepare(
                disposition=malformed, voice=ActorVoice051(),
                relationship=relationship, disclosure_requests={})

if __name__ == "__main__": unittest.main(verbosity=2)
