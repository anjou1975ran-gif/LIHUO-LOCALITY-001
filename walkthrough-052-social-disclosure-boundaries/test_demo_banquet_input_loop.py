"""Opening input/decision/output contract experiment; no live LLM.
Structured fixture interpreter deliberately rejects unsupported free text.
"""
import unittest
from attention_runtime import PathCandidate, run_attention_pulse
from world_runtime import CommitStatus
from test_demo_final_experiments import step
from test_demo_banquet_opening import opening

class OpeningLoop:
    def __init__(self):
        self.world = opening()
        self.turn = 0
        self.private_os = []
    def submit(self, text):
        if text.startswith("（OS：") and text.endswith("）"):
            self.private_os.append(text[4:-1])
            return ()
        if text not in (".", "觀察客廳", "公開詢問祖父"):
            return ("需要語義解析",)
        self.turn += 1
        visible = []
        if text != ".":
            result = step(self.world, "R_XIABINGBING", self.turn, text)
            if result.status is not CommitStatus.COMMITTED:
                raise RuntimeError(result)
            visible.append(("R_XIABINGBING", text))
        for actor, options in (
            ("R_XIAXIN", ("提醒父親休息", "保持沉默")),
            ("R_LINSISI", ("觀察客廳局勢", "繼續等待")),
        ):
            choices = [PathCandidate(f"{actor}-{i}", actor, action,
                       actor_drive=3, relevance=(2 if i == 0 else 1))
                       for i, action in enumerate(options)]
            pulse = run_attention_pulse(f"{actor}-{self.turn}", choices, ())
            action = next(p.intent for p in choices if p.path_id == pulse.selected_path_id)
            result = step(self.world, actor, self.turn, action)
            if result.status is not CommitStatus.COMMITTED:
                raise RuntimeError(result)
            # Do not expose kitchen actor activity to living-room player.
            if self.world.state[actor]["location"] == self.world.state["R_XIABINGBING"]["location"]:
                visible.append((actor, action))
        return tuple(visible)

class OpeningInputLoopTests(unittest.TestCase):
    def test_player_action_and_npc_output(self):
        loop = OpeningLoop()
        output = loop.submit("觀察客廳")
        self.assertEqual(loop.world.version, 3)
        self.assertEqual(output[0], ("R_XIABINGBING", "觀察客廳"))
        self.assertEqual(output[1][0], "R_XIAXIN")
        self.assertNotIn("R_LINSISI", str(output))
    def test_idle_and_private_os(self):
        loop = OpeningLoop()
        self.assertEqual(loop.submit("（OS：私下策略）"), ())
        self.assertEqual(loop.world.version, 0)
        output = loop.submit(".")
        self.assertEqual(loop.world.version, 2)
        self.assertNotIn("私下策略", str(output))
        self.assertNotIn("私下策略", str(loop.world.events))
    def test_unsupported_input_no_commit(self):
        loop = OpeningLoop()
        self.assertEqual(loop.submit("任意新動作"), ("需要語義解析",))
        self.assertEqual(loop.world.version, 0)
