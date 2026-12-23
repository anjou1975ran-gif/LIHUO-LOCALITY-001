"""Limited source-grounded banquet opening; not full seed loader."""
from world_runtime import WorldRuntime

def opening():
    return WorldRuntime("SCENE_DINNER_1930", {
        "R_XIAXIN": {"location": "客廳"},
        "R_XIAYUCHENG": {"location": "客廳"},
        "R_XIABINGBING": {"location": "客廳"},
        "R_LINSISI": {"location": "廚房"},
        "夏天成": {"location": "客廳輪椅", "condition": "脆弱但清醒"},
        "scene": {"time": "19:30", "announcement": "未宣布", "milk": "尚未分發", "milk_preparation": "尚未完成"},
    })
