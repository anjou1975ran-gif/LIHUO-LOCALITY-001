"""Tests for the isolated Shanghai banquet world factory."""
import unittest

from game_room_v040.world_runtime import CommitStatus, WorldTransaction
from shanghai_banquet_factory import (
    InvalidInitialWorldState,
    create_shanghai_banquet_world,
)


def offered_world():
    return {
        "player": {"seat_id": "none", "seat_offer_status": "pending"},
        "npc-host": {"current_action": "offers-seat"},
        "npc-companion": {"seat_id": "none"},
        "seat-04": {
            "kind": "seat",
            "status": "offered",
            "offered_to": "player",
            "occupied_by": "none",
        },
    }


def transaction(runtime, operations, transaction_id="tx-1"):
    return WorldTransaction(
        transaction_id=transaction_id,
        idempotency_key="idem-" + transaction_id,
        world_id=runtime.world_id,
        actor_id="player",
        expected_version=runtime.version,
        operations=tuple(operations),
        authority_verified=True,
        preconditions_met=True,
    )


class ShanghaiBanquetFactoryTests(unittest.TestCase):
    def test_factory_installs_invariant_and_accept_branch_commits(self):
        runtime = create_shanghai_banquet_world("banquet-accept", offered_world())
        result = runtime.commit(transaction(runtime, (
            {"entity_id": "player", "attribute": "seat_id", "value": "seat-04"},
            {"entity_id": "player", "attribute": "seat_offer_status", "value": "accepted"},
            {"entity_id": "seat-04", "attribute": "status", "value": "occupied"},
            {"entity_id": "seat-04", "attribute": "occupied_by", "value": "player"},
            {"entity_id": "seat-04", "attribute": "offered_to", "value": "none"},
        )))
        self.assertIs(result.status, CommitStatus.COMMITTED)
        self.assertEqual(runtime.state["player"]["seat_id"], "seat-04")
        self.assertEqual(runtime.state["seat-04"]["occupied_by"], "player")

    def test_partial_assignment_is_rejected_by_factory_installed_invariant(self):
        runtime = create_shanghai_banquet_world("banquet-partial", offered_world())
        result = runtime.commit(transaction(runtime, (
            {"entity_id": "player", "attribute": "seat_id", "value": "seat-04"},
        )))
        self.assertIs(result.status, CommitStatus.REJECTED)
        self.assertIn("OFFERED_SEAT_ALREADY_ASSIGNED", result.reasons)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.state["player"]["seat_id"], "none")

    def test_duplicate_claim_is_rejected_without_partial_publication(self):
        runtime = create_shanghai_banquet_world("banquet-double", {
            "player": {"seat_id": "none"},
            "npc-companion": {"seat_id": "none"},
            "seat-04": {
                "kind": "seat", "status": "available",
                "offered_to": "none", "occupied_by": "none",
            },
        })
        result = runtime.commit(transaction(runtime, (
            {"entity_id": "player", "attribute": "seat_id", "value": "seat-04"},
            {"entity_id": "npc-companion", "attribute": "seat_id", "value": "seat-04"},
            {"entity_id": "seat-04", "attribute": "status", "value": "occupied"},
            {"entity_id": "seat-04", "attribute": "occupied_by", "value": "player"},
        )))
        self.assertIs(result.status, CommitStatus.REJECTED)
        self.assertIn("SEAT_DOUBLE_ASSIGNED", result.reasons)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.state["player"]["seat_id"], "none")
        self.assertEqual(runtime.state["npc-companion"]["seat_id"], "none")

    def test_malformed_initial_occupied_seat_fails_before_runtime_creation(self):
        state = {
            "npc-host": {"current_action": "idle"},
            "seat-04": {
                "kind": "seat", "status": "occupied",
                "offered_to": "none", "occupied_by": "none",
            },
        }
        with self.assertRaisesRegex(
            InvalidInitialWorldState, "OCCUPIED_SEAT_WITHOUT_OCCUPANT"
        ):
            create_shanghai_banquet_world("banquet-invalid", state)

    def test_declining_offer_releases_seat(self):
        runtime = create_shanghai_banquet_world("banquet-decline", offered_world())
        result = runtime.commit(transaction(runtime, (
            {"entity_id": "player", "attribute": "seat_offer_status", "value": "declined"},
            {"entity_id": "seat-04", "attribute": "status", "value": "available"},
            {"entity_id": "seat-04", "attribute": "offered_to", "value": "none"},
        )))
        self.assertIs(result.status, CommitStatus.COMMITTED)
        self.assertEqual(runtime.state["seat-04"]["status"], "available")
        self.assertEqual(runtime.state["seat-04"]["offered_to"], "none")
        self.assertEqual(runtime.state["player"]["seat_id"], "none")

    def test_non_seat_banquet_state_remains_valid(self):
        runtime = create_shanghai_banquet_world(
            "banquet-social-only",
            {"npc-host": {"current_action": "greets-arriving-guest"}},
        )
        result = runtime.commit(transaction(runtime, (
            {"entity_id": "npc-host", "attribute": "current_action", "value": "invites-guest-to-table"},
        )))
        self.assertIs(result.status, CommitStatus.COMMITTED)

    def test_factory_has_no_optional_invariant_or_runtime_override(self):
        import inspect
        parameters = inspect.signature(create_shanghai_banquet_world).parameters
        self.assertEqual(tuple(parameters), ("world_id", "initial_state"))


if __name__ == "__main__":
    unittest.main()
