import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from actor_perspective_turn_assembly_051 import ActorVoice051
from social_disclosure_052 import (
    Scene, SceneScope, Sensitivity, Intelligence, DisclosureGrant, DisclosureRequest
)
from grant_registry_052 import GrantRegistry
from disclosure_guarded_turn_052 import DisclosureGuardedTurnAssembler052

NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)


class Native051DisclosureIntegrationTests(unittest.TestCase):
    def setup_native(self):
        from test_actor_perspective_turn_assembly_051 import ActorPerspectiveTurnAssembly051Tests
        case = ActorPerspectiveTurnAssembly051Tests()
        runtime, disposition, assembler, relationship, obs = case.setup_turn()
        return runtime, disposition, relationship

    def make_request_and_grant(self, disposition, clause, *, audience=None,
                               scope=SceneScope.PUBLIC_TABLE, expires=None):
        audience = audience or frozenset({disposition.actor_id, disposition.counterpart_id})
        recipients = audience - {disposition.actor_id}
        scene = Scene("banquet-scene-1", scope, audience, "social_exchange", "banquet-runtime-1")
        item = Intelligence(
            "memory-accepted-1", disposition.counterpart_id, disposition.actor_id,
            "source-accepted-1", clause.source_text, Sensitivity.PERSONAL, True
        )
        request = DisclosureRequest(disposition.actor_id, scene, item, recipients, NOW)
        grant = DisclosureGrant(
            "grant-accepted-1", "consent-evidence-1", True, item.item_id, item.source_id,
            scene.runtime_id, scene.scene_id, frozenset({disposition.actor_id}),
            frozenset({disposition.actor_id}), recipients, scope, scene.purpose,
            NOW - timedelta(minutes=1), expires, False, 1
        )
        return request, grant

    def test_01_native_051_turn_allows_only_explicitly_authorized_clause(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        self.assertIn(clause.source_text, prepared.turn.text)
        self.assertEqual(prepared.held_for_disclosure, ())
        self.assertEqual(prepared.turn.write_performed, False)

    def test_02_missing_grant_suppresses_accepted_clause_without_echo(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        guarded = DisclosureGuardedTurnAssembler052(runtime, GrantRegistry())
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={}
        )
        self.assertNotIn(clause.source_text, prepared.turn.text)
        self.assertIn(clause.candidate_id, prepared.held_for_disclosure)
        self.assertEqual(prepared.turn.accepted_clause_ids, ())

    def test_03_wrong_speaker_scope_suppresses_clause(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        request = replace(request, speaker_id="other-actor")
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        self.assertNotIn(clause.source_text, prepared.turn.text)

    def test_04_wrong_addressee_scope_suppresses_clause(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        request = replace(request, intended_recipients=frozenset({"unrelated"}))
        registry = GrantRegistry(); registry.register(grant)
        prepared = DisclosureGuardedTurnAssembler052(runtime, registry).prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        self.assertNotIn(clause.source_text, prepared.turn.text)

    def test_05_revocation_after_prepare_blocks_emission(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        registry.revoke(grant.grant_id, 2)
        emitted = []
        ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok); self.assertEqual(emitted, [])

    def test_06_expiry_between_prepare_and_emit_blocks_emission(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        expiry = NOW + timedelta(seconds=1)
        request, grant = self.make_request_and_grant(disposition, clause, expires=expiry)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        emitted = []
        ok, reasons = guarded.emit(
            prepared, emission_time=expiry, sink=emitted.append
        )
        self.assertFalse(ok); self.assertEqual(emitted, [])

    def test_07_final_emit_revalidates_exact_clause_text(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        altered = replace(prepared, approved_texts=("tampered",))
        emitted = []
        ok, reasons = guarded.emit(altered, emission_time=NOW, sink=emitted.append)
        self.assertFalse(ok); self.assertEqual(emitted, [])

    def test_08_successful_emission_occurs_inside_registry_gate(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        emitted = []
        ok, reasons = guarded.emit(prepared, emission_time=NOW, sink=emitted.append)
        self.assertTrue(ok); self.assertEqual(emitted, [prepared.turn.text])

    def test_09_naive_emission_time_holds(self):
        runtime, disposition, relationship = self.setup_native()
        clause = next(c for c in disposition.clauses if c.status == "SUPPORTED_ACCEPTED")
        request, grant = self.make_request_and_grant(disposition, clause)
        registry = GrantRegistry(); registry.register(grant)
        guarded = DisclosureGuardedTurnAssembler052(runtime, registry)
        prepared = guarded.prepare(
            disposition=disposition, voice=ActorVoice051(), relationship=relationship,
            disclosure_requests={clause.candidate_id: request}
        )
        emitted = []
        ok, reasons = guarded.emit(
            prepared, emission_time=datetime(2026, 12, 22, 12, 0), sink=emitted.append
        )
        self.assertFalse(ok); self.assertEqual(emitted, [])

if __name__ == "__main__":
    unittest.main(verbosity=2)
