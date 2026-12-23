"""Seed-grounded initial actor-only perspectives. No omniscient NPC context.
Selected facts are deliberately a bounded subset of the frozen seed, not new lore.
"""
from dataclasses import dataclass
from types import MappingProxyType

SOURCE_BLOB="b6f2f40beabdf65fb4e7b2a6b0143a04ee5c5743"
@dataclass(frozen=True)
class RolePerspective:
    name: str
    ambition: str
    known: tuple[str,...]
    beliefs: tuple[str,...]
    source: str

ROLES=MappingProxyType({
    "R_XIAXIN": RolePerspective("夏鑫","奪回家族秩序的主導權",
        ("林思思收下了自己的錢。","夏語誠近期關注印章與父親健康。"),
        ("相信林思思將依約協助。",),
        "PLAYER_ROLE_CARDS:ROLE_01;KNOWLEDGE_MATRIX:ROLE_01"),
    "R_XIAYUCHENG": RolePerspective("夏語誠","保有家族談判與反擊能力",
        ("自己並非夏天成親生。","夏鑫帶回可疑文件袋。"),
        ("相信兄長會搶先控制遺囑。",),
        "PLAYER_ROLE_CARDS:ROLE_02;KNOWLEDGE_MATRIX:ROLE_02"),
    "R_XIABINGBING": RolePerspective("夏冰冰","保護祖父並取得自主決定能力",
        ("曾聽見父親威脅林思思。","祖父即將宣布重要安排。"),
        ("懷疑林思思受到威脅，不知她是否服從。",),
        "PLAYER_ROLE_CARDS:ROLE_03;KNOWLEDGE_MATRIX:ROLE_03"),
    "R_LINSISI": RolePerspective("林思思","保護孤兒院並取得自主力量",
        ("兩兄弟各自提出要求。","夏天成拒絕過孤兒院求助。"),
        ("擔憂被推成替罪者。",),
        "PLAYER_ROLE_CARDS:ROLE_04;KNOWLEDGE_MATRIX:ROLE_04"),
})

def player_card(actor):
    # Trusted session actor only; no target actor may be supplied through game input.
    role=ROLES[actor]
    return {"name":role.name,"ambition":role.ambition,
            "known":role.known,"beliefs":role.beliefs}

def npc_drive(actor, action, state):
    """Bounded policy maps only the acting character's ambition and observable scene.
    Never reads another actor's role card or player private OS.
    """
    here=state[actor]["location"]
    host_here=here=="客廳" and state["夏天成"]["location"]=="客廳輪椅"
    if action in ("提醒父親休息","關心祖父"):
        return (3,host_here)
    if action=="觀察兄長":
        return (3,state["R_XIAXIN"]["location"]==here)
    if action=="準備牛奶":
        return (3,here=="廚房" and state["scene"].get("milk_preparation")!="已準備")
    # Co-location creates a visible context, not inference of a person's motives.
    observed_presence=actor=="R_LINSISI" and here=="廚房" and any(
        other!=actor and state[other]["location"]==here for other in ROLES)
    return (6 if observed_presence and action=="觀察周圍" else 3,True)
