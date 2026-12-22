"""Bounded DEMO experiments: native gates with a small synthetic scenario.
Not a production player-input parser, NPC generator, or SAVE implementation.
"""
import unittest
from attention_runtime import PathCandidate, run_attention_pulse
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import AuthorityGrant, ExecutionContract, evaluate_execution_contract
from runtime_bridge import prepare_world_transaction
from world_runtime import WorldRuntime, CommitStatus

def step(runtime, actor, turn, action, permitted=True):
    key = f"{actor}-{turn}"
    path = PathCandidate(key, actor, action, actor_drive=3)
    context = DAILFieldContext(runtime.world_id, "synthetic banquet",
                               state_facts=(str(runtime.state[actor]),))
    pulse = run_attention_pulse(key, [path], ())
    grounding = review_path_grounding(path, context)
    contract = ExecutionContract(key, key, actor, action, actor, actor,
        "social", key, None, False, runtime.world_id, (), True, key)
    grant = AuthorityGrant(key, actor, action, runtime.world_id, permitted, "test-fixture")
    gate = evaluate_execution_contract(pulse, grounding, contract, [grant],
                                       available_capabilities={actor: ("social",)})
    bridge = prepare_world_transaction(gate, contract, expected_world_version=runtime.version,
        operations=({"entity_id": actor, "attribute": "last_action", "value": action},))
    if not bridge.accepted_for_runtime:
        return None
    return runtime.commit(bridge.transaction)

class DemoNativeGateExperiments(unittest.TestCase):
    def test_exp01_native_gate_commit_and_denial(self):
        world = WorldRuntime("demo", {"player": {}, "host": {}})
        self.assertEqual(step(world, "player", 1, "greet").status, CommitStatus.COMMITTED)
        self.assertEqual(step(world, "host", 1, "respond").status, CommitStatus.COMMITTED)
        before = world.state_hash
        self.assertIsNone(step(world, "host", 2, "unauthorized", False))
        self.assertEqual(world.state_hash, before)
        self.assertEqual(world.verify_ledger(), (True, ()))

    def test_exp03_100_native_gate_transactions(self):
        world = WorldRuntime("demo", {"host": {}, "guest": {}})
        for turn in range(100):
            actor = ("host", "guest")[turn % 2]
            action = f"action-{turn}"
            self.assertEqual(step(world, actor, turn, action).status, CommitStatus.COMMITTED)
            self.assertEqual(world.state[actor]["last_action"], action)
            self.assertEqual(world.version, turn + 1)
            self.assertEqual(world.verify_ledger(), (True, ()))
        self.assertEqual(world.replay(), world.state)
        self.assertEqual(world.state["host"]["last_action"], "action-98")
        self.assertEqual(world.state["guest"]["last_action"], "action-99")
