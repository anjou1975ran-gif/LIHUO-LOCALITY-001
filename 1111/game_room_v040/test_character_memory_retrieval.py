"""Walkthrough 010 tests: context-sensitive, actor-scoped memory retrieval."""
import unittest

from character_memory import (
    CharacterMemoryLedger,
    MemoryError,
    MemoryKind,
    MemoryRetrievalQuery,
)
from perception_ledger import PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC, PRIVATE


def retrieval_fixture():
    runtime, knowledge = relay_fixture()
    knowledge.observe("player", runtime.events[0].event_id,
                      "player-was-introduced", PUBLIC)
    perceptions = PerceptionLedger(knowledge)
    perceptions.record_perception(
        "player", "player-saw-host-pause", PerceptionMode.PARTIAL,
        "The host paused briefly before speaking.",
        source_event_id=runtime.events[0].event_id,
        reliability_label="medium", uncertainty_label="limited viewpoint",
    )
    return runtime, knowledge, perceptions, CharacterMemoryLedger(knowledge, perceptions)


class ContextualMemoryRetrievalTests(unittest.TestCase):
    def test_context_and_goal_rank_relevant_memories(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        memory.encode(
            "player", "m-business", MemoryKind.FACT, "player-was-introduced",
            "The host introduced the new guest.",
            tags=("banquet", "business", "introduction"),
            importance=0.8, uncertainty_label="verified source event",
        )
        memory.encode(
            "player", "m-social", MemoryKind.PERCEPTION, "player-saw-host-pause",
            "The host paused before speaking.",
            tags=("banquet", "social-reading"),
            importance=0.6, uncertainty_label="partial observation",
        )
        memory.encode(
            "player", "m-unrelated", MemoryKind.FACT, "player-was-introduced",
            "The host introduced the new guest.",
            tags=("travel", "weather"),
            importance=1.0,
        )
        results = memory.retrieve(MemoryRetrievalQuery(
            actor_id="player", scene_id="banquet-table-01",
            context_tags=("banquet", "business"),
            goal_tags=("business", "negotiation"),
        ))
        self.assertEqual([item.memory.memory_id for item in results],
                         ["m-business", "m-social"])
        self.assertEqual(results[0].evidence_status, "KNOWN_FACT")
        self.assertEqual(results[1].evidence_status, "SUBJECTIVE_PERCEPTION")
        self.assertEqual(results[1].uncertainty_label, "partial observation")

    def test_no_context_or_goal_overlap_never_returns_memory(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        memory.encode("player", "m-only-weather", MemoryKind.FACT,
                      "player-was-introduced", "The host introduced the guest.",
                      tags=("weather", "travel"), importance=1.0)
        results = memory.retrieve(MemoryRetrievalQuery(
            actor_id="player", scene_id="banquet",
            context_tags=("banquet",), goal_tags=("negotiation",),
            minimum_score=0.0,
        ))
        self.assertEqual(results, ())

    def test_private_memories_of_other_characters_are_not_retrieved(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        knowledge.observe("npc-host", runtime.events[1].event_id,
                          "senior-guest-private-dispute", PRIVATE)
        memory.encode("npc-host", "host-private", MemoryKind.FACT,
                      "senior-guest-private-dispute", "A private business dispute.",
                      tags=("banquet", "business", "private"))
        results = memory.retrieve(MemoryRetrievalQuery(
            actor_id="player", scene_id="banquet",
            context_tags=("banquet", "business"), goal_tags=("business",),
            minimum_score=0.0,
        ))
        self.assertEqual(results, ())

    def test_decayed_forgotten_and_superseded_memories_are_excluded(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        memory.encode("player", "m-decayed", MemoryKind.FACT,
                      "player-was-introduced", "Old banquet fact.",
                      tags=("banquet",), decay_per_tick=0.5, recall_threshold=0.2)
        memory.encode("player", "m-forgotten", MemoryKind.FACT,
                      "player-was-introduced", "Forgotten banquet fact.",
                      tags=("banquet",))
        memory.encode("player", "m-old-version", MemoryKind.FACT,
                      "player-was-introduced", "Superseded banquet memory.",
                      tags=("banquet",))
        memory.encode("player", "m-new-version", MemoryKind.FACT,
                      "player-was-introduced", "Corrected banquet memory.",
                      tags=("banquet",), supersedes_memory_id="m-old-version",
                      correction_reason="correction")
        memory.explicitly_forget("player", "m-forgotten", "explicit choice")
        memory.advance_time("player", 3)
        results = memory.retrieve(MemoryRetrievalQuery(
            actor_id="player", scene_id="banquet",
            context_tags=("banquet",), goal_tags=(), minimum_score=0.0,
        ))
        ids = {item.memory.memory_id for item in results}
        self.assertEqual(ids, {"m-new-version"})

    def test_rumor_uncertainty_and_evidence_type_are_not_erased(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        knowledge.observe("npc-host", runtime.events[0].event_id,
                          "player-was-introduced", PUBLIC)
        rumor = knowledge.relay(
            "npc-host", "npc-companion", "player-was-introduced",
            "The host seems to know the guest well.",
            transformation="paraphrase", uncertainty_label="second-hand interpretation",
        )
        memory.encode("npc-companion", "m-rumor", MemoryKind.RUMOR, rumor.rumor_id,
                      rumor.transmitted_claim, tags=("banquet", "social"),
                      uncertainty_label="second-hand interpretation")
        results = memory.retrieve(MemoryRetrievalQuery(
            actor_id="npc-companion", scene_id="banquet",
            context_tags=("banquet",), goal_tags=("social",),
        ))
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].evidence_status, "UNVERIFIED_RUMOR")
        self.assertEqual(results[0].uncertainty_label, "second-hand interpretation")

    def test_result_limit_is_respected(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        for index in range(4):
            memory.encode("player", f"m-{index}", MemoryKind.FACT,
                          "player-was-introduced", f"Banquet memory {index}",
                          tags=("banquet",), importance=index / 4)
        results = memory.retrieve(MemoryRetrievalQuery(
            actor_id="player", scene_id="banquet",
            context_tags=("banquet",), goal_tags=(), max_results=2,
        ))
        self.assertEqual(len(results), 2)
        self.assertGreaterEqual(results[0].relevance_score, results[1].relevance_score)

    def test_empty_context_and_goal_are_rejected(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        with self.assertRaisesRegex(MemoryError, "RETRIEVAL_REQUIRES_CONTEXT_OR_GOAL"):
            memory.retrieve(MemoryRetrievalQuery(
                actor_id="player", scene_id="banquet",
                context_tags=(), goal_tags=(),
            ))

    def test_retrieval_is_read_only_for_memory_and_world_runtime(self):
        runtime, knowledge, perceptions, memory = retrieval_fixture()
        entry = memory.encode("player", "m-read-only", MemoryKind.FACT,
                              "player-was-introduced", "Banquet introduction.",
                              tags=("banquet",))
        events_before = tuple(runtime.events)
        history_before = memory.history_for("player", "m-read-only")
        memory.retrieve(MemoryRetrievalQuery(
            actor_id="player", scene_id="banquet",
            context_tags=("banquet",), goal_tags=(),
        ))
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual(memory.history_for("player", "m-read-only"), history_before)
        self.assertEqual(memory.recall("player", entry.memory_id).status, "AVAILABLE")


if __name__ == "__main__":
    unittest.main()
