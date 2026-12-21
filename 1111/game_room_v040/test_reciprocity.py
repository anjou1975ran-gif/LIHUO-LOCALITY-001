"""Walkthrough 031 tests: explicit reciprocity, voluntary gifts, and refusal."""
import unittest

from reciprocity import (
    FavorKind, FavorStatus, ReciprocityError, ReciprocityLedger,
)
from test_character_knowledge import make_world


def fixture():
    runtime, knowledge = make_world()
    return runtime, ReciprocityLedger(runtime)


class ReciprocityTests(unittest.TestCase):
    def test_voluntary_gift_creates_no_return_obligation(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="gift-001", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.VOLUNTARY_GIFT,
            scope="introduce player to senior guests",
        )
        ledger.respond("gift-001", actor_id="player", accept=True)
        self.assertIsNone(ledger.obligation("gift-001"))

    def test_gift_cannot_hide_a_return_term(self):
        runtime, ledger = fixture()
        with self.assertRaisesRegex(ReciprocityError, "VOLUNTARY_GIFT_CANNOT_CARRY_RETURN_TERM"):
            ledger.propose(
                favor_id="gift-002", provider_id="npc-host",
                recipient_id="player", kind=FavorKind.VOLUNTARY_GIFT,
                scope="introduce player", return_term="owe me a favor",
            )

    def test_reciprocal_obligation_only_arises_after_explicit_acceptance(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="exchange-001", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
            scope="arrange an introduction", return_term="provide a market briefing",
        )
        self.assertIsNone(ledger.obligation("exchange-001"))
        ledger.respond("exchange-001", actor_id="player", accept=True)
        obligation = ledger.obligation("exchange-001")
        self.assertEqual(obligation.obligor_id, "player")
        self.assertEqual(obligation.beneficiary_id, "npc-host")
        self.assertTrue(obligation.non_transferable)

    def test_recipient_can_decline_without_creating_a_debt(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="exchange-002", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
            scope="offer a private introduction", return_term="attend a later meeting",
        )
        result = ledger.respond("exchange-002", actor_id="player", accept=False)
        self.assertEqual(result.status, FavorStatus.DECLINED)
        self.assertIsNone(ledger.obligation("exchange-002"))

    def test_only_recipient_can_accept_or_decline(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="exchange-003", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
            scope="arrange a meeting", return_term="share public market data",
        )
        with self.assertRaisesRegex(ReciprocityError, "ONLY_RECIPIENT_MAY_RESPOND"):
            ledger.respond("exchange-003", actor_id="npc-companion", accept=True)

    def test_return_obligation_cannot_be_transferred(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="exchange-004", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
            scope="arrange a meeting", return_term="provide a briefing",
        )
        ledger.respond("exchange-004", actor_id="player", accept=True)
        with self.assertRaisesRegex(ReciprocityError, "NON_TRANSFERABLE"):
            ledger.transfer_return("exchange-004", new_obligor_id="npc-companion")

    def test_only_obligor_fulfills_and_only_beneficiary_releases(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="exchange-005", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
            scope="arrange a meeting", return_term="provide a briefing",
        )
        ledger.respond("exchange-005", actor_id="player", accept=True)
        with self.assertRaisesRegex(ReciprocityError, "ONLY_OBLIGOR_MAY_FULFILL_RETURN"):
            ledger.fulfill_return("exchange-005", actor_id="npc-companion", note="done")
        with self.assertRaisesRegex(ReciprocityError, "RELEASE_AUTHORITY_DENIED"):
            ledger.release_return("exchange-005", authorized_by="npc-companion")
        released = ledger.release_return("exchange-005", authorized_by="npc-host")
        self.assertEqual(released.status, FavorStatus.RELEASED)

    def test_return_term_must_be_explicit(self):
        runtime, ledger = fixture()
        with self.assertRaisesRegex(ReciprocityError, "REQUIRES_EXPLICIT_RETURN_TERM"):
            ledger.propose(
                favor_id="exchange-006", provider_id="npc-host",
                recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
                scope="arrange a meeting",
            )

    def test_accepted_reciprocity_can_be_fulfilled_once(self):
        runtime, ledger = fixture()
        ledger.propose(
            favor_id="exchange-007", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.RECIPROCAL_EXCHANGE,
            scope="arrange a meeting", return_term="provide a briefing",
        )
        ledger.respond("exchange-007", actor_id="player", accept=True)
        result = ledger.fulfill_return("exchange-007", actor_id="player", note="briefing delivered")
        self.assertEqual(result.status, FavorStatus.FULFILLED)

    def test_reciprocity_ledger_does_not_mutate_world(self):
        runtime, ledger = fixture()
        events = tuple(runtime.events)
        ledger.propose(
            favor_id="gift-008", provider_id="npc-host",
            recipient_id="player", kind=FavorKind.VOLUNTARY_GIFT,
            scope="make a courteous introduction",
        )
        self.assertEqual(tuple(runtime.events), events)


if __name__ == "__main__":
    unittest.main()
