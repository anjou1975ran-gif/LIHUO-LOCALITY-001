"""Source-grounded opening fixture, not a complete scenario loader.
Source LIHUOAISYS main blob b6f2f40beabdf65fb4e7b2a6b0143a04ee5c5743.
"""
import unittest
from world_runtime import WorldRuntime, CommitStatus
from test_demo_final_experiments import step

def opening():
    return WorldRuntime("SCENE_DINNER_1930", {
        "R_XIAXIN": {"location": "客廳"},
        "R_XIAYUCHENG": {"location": "客廳"},
        "R_XIABINGBING": {"location": "客廳"},
        "R_LINSISI": {"location": "廚房"},
        "夏天成": {"location": "客廳輪椅", "condition": "脆弱但清醒"},
        "scene": {"time": "19:30", "announcement": "未宣布", "milk": "尚未分發", "milk_preparation": "尚未完成"},
    })

class BanquetOpening(unittest.TestCase):
    def test_opening_player_and_npc_native_commits(self):
        world = opening()
        for actor, action in (
            ("R_XIABINGBING", "觀察客廳"),
            ("R_XIAXIN", "提醒林思思父親需要休息"),
            ("R_LINSISI", "觀察客廳局勢"),
        ):
            self.assertEqual(step(world, actor, 0, action).status, CommitStatus.COMMITTED)
        self.assertEqual(world.version, 3)
        self.assertEqual(world.state["scene"]["milk"], "尚未分發")
        self.assertEqual(world.state["scene"]["announcement"], "未宣布")
        self.assertEqual(world.state["夏天成"]["condition"], "脆弱但清醒")
        self.assertEqual(world.verify_ledger(), (True, ()))

    def test_open_future_not_precommitted(self):
        a, b = opening(), opening()
        self.assertEqual(a.state_hash, b.state_hash)
        self.assertEqual(step(a, "R_XIABINGBING", 0, "觀察客廳").status, CommitStatus.COMMITTED)
        self.assertEqual(step(b, "R_XIABINGBING", 0, "公開詢問祖父").status, CommitStatus.COMMITTED)
        self.assertNotEqual(a.state_hash, b.state_hash)
        self.assertEqual(a.state["scene"], b.state["scene"])
