#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 参考实现 · `resolveFormView`（法相组装脊柱）—— 补齐 e1 全量对账与 e4 运行时 verifyName 的前提。

覆盖：S1 势/念费（GDD-S1 §3.6/§3.7）→ S3 相邻修正（GDD-S3 §3.1/§3.2）→ S2 九档/席位/主态/法相/命名/逆法/熵/冷却/nextTierGap/verdictTrace（GDD-S2 §3–§5）。

纪律（与 kernel.py 同规格）：
  - 全整数、无浮点、无 rand、无墙钟（架构 C-2 / C-3）；`div` 一律 Python `//`（非负被除数）。
  - 只读上游 GDD 数值；常量逐条标注来源行号，不另立第二份表。
  - 名字表**读 S5**（`s5_registry.NAME_TABLE`，S5 §4.6 为唯一落值处），并断言与 S2 §3.4 字表一致。
  - 不做 S4（segments）、S6（文案渲染）、S7（执行）、S8（虚性种子执行）。

输入最小化：`resolve(segments, modifierCost=0, availableLaws=...)`，
`segments` = `[(attrIdx, w), ...]`，线序即施放顺序（S1 §3.4）。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s5_registry as S5  # noqa: E402

WOOD, FIRE, EARTH, METAL, WATER, VOID = 0, 1, 2, 3, 4, 5
ELEM_ZH = {0: "木", 1: "火", 2: "土", 3: "金", 4: "水", 5: "虚"}
ELEM_EN = {0: "Wood", 1: "Fire", 2: "Earth", 3: "Metal", 4: "Water", 5: "Void"}

# ---------------------------------------------------------------- S1 常量（GDD-S1 §3.6 / §3.7）
SCALE = 100                     # §3.6 SCALE
W_MIN, W_MAX = 1, 3             # §3.6
COST_CAP = 12                   # §3.6
MAX_ELEMENT_RUNES = 6           # §3.6（S1 唯一定义处，S3/S14 读这里）
COOL_MS_PER_COST = 250          # §4.2
OVERLOAD_COST = 10              # §4.2
OVERLOAD_STUN_MS = 1200         # §4.2
SCALE_RULES = [(3, "SHU", 1000), (6, "FA", 1250), (9, "ZONG", 1500), (12, "JIN", 1800)]  # §3.7

# ---------------------------------------------------------------- S3 常量（GDD-S3 §3.2）
CONTRIB = {                     # relation -> (cPrev, cNext)
    "STACK": (0, +25), "GENERATE": (0, +25), "RECEIVE": (0, +10),
    "CLASH": (-25, -25), "OPPRESS": (-25, +25), "CHAOS": (0, 0),
}
CLAMP_MIN, CLAMP_MAX = -40, +25

# ---------------------------------------------------------------- S2 常量（GDD-S2 §3.1/§3.4/§3.5）
THRESHOLDS = (5, 10, 15, 20, 25, 30, 35, 40)
TIER_ORDER = ("T_NONE", "T_STAIN", "T_TRACE2", "T_TRACE1", "T_NEXT4", "T_NEXT3",
              "T_NEXT2", "T_NEXT1", "T_MAIN")
TIER_ZH = {"T_MAIN": "主", "T_NEXT1": "次一", "T_NEXT2": "次二", "T_NEXT3": "次三",
           "T_NEXT4": "次四", "T_TRACE1": "痕一", "T_TRACE2": "痕二",
           "T_STAIN": "染", "T_NONE": "未成"}
TIER_RANK = {t: i for i, t in enumerate(TIER_ORDER)}
TIER_LB = {"T_MAIN": 40, "T_NEXT1": 35, "T_NEXT2": 30, "T_NEXT3": 25, "T_NEXT4": 20,
           "T_TRACE1": 15, "T_TRACE2": 10, "T_STAIN": 5, "T_NONE": 0}
SEAT_KIND = {"T_MAIN": "MAIN", "T_NEXT1": "NEXT", "T_NEXT2": "NEXT", "T_NEXT3": "NEXT",
             "T_NEXT4": "NEXT", "T_TRACE1": "TRACE", "T_TRACE2": "TRACE",
             "T_STAIN": "STAIN", "T_NONE": "NONE"}
AFFINITY_COEFF = {"T_NEXT1": 1100, "T_NEXT2": 1000, "T_NEXT3": 900, "T_NEXT4": 800}
TRACE_COEFF = {"T_TRACE1": 1300, "T_TRACE2": 1000}
STAIN_COEFF = 500
PAN_HALF_PCT = 50
CONC_STEP_PPM = 20
VOID_VISIBLE_PCT = 5
VOID_CHARGE_MOD_PCT = -30
OVERLOAD_COOLDOWN_MOD_PCT = 20
ENTROPY_K = 30
YELLOW_MARGIN_TENTHS = 20
MVP_AVAILABLE_LAWS = ("LAW_FIRE",)

# 术式名（S1 §3.1）：当主/代主
TECH_NAME = {0: "生", 1: "爆", 2: "垒", 3: "锋", 4: "流", 5: "妄"}
TECH_NAME_EN = {0: "Sprout", 1: "Blast", 2: "Rampart", 3: "Lance", 4: "Stream", 5: "Unmake"}
# 附性名（S1 §3.1 当次；不进名）
AFFINITY_NAME = {0: "缠", 1: "烈", 2: "厚", 3: "锐", 4: "润"}
# 痕字（S1 §3.1 当痕/染）
TRACE_CHAR = {0: "缠", 1: "烈", 2: "厚", 3: "锐", 4: "润"}
# 逆法（S2 §3.5）
LAW_OF_ATTR = {FIRE: "LAW_FIRE", WATER: "LAW_WATER", METAL: "LAW_METAL",
               WOOD: "LAW_WOOD", EARTH: "LAW_EARTH"}
LAW_NAME_ZH = {"LAW_FIRE": "逆燃", "LAW_WATER": "凝滞", "LAW_METAL": "折锋",
               "LAW_WOOD": "瞬生", "LAW_EARTH": "崩解", "LAW_FULL_HEX": "全逆·六合"}
LAW_NAME_EN = {"LAW_FIRE": "Backfire", "LAW_WATER": "Stasis", "LAW_METAL": "Folded Edge",
               "LAW_WOOD": "Instant Bloom", "LAW_EARTH": "Sunder",
               "LAW_FULL_HEX": "Full Reversal: Sixfold"}
WARN_ARGLEN = {"WARN_CLIFF_DROP": 4, "WARN_VOID_LOST": 1, "WARN_NEAR_UP": 3,
               "WARN_NEAR_DOWN": 2, "WARN_SEAT_FULL": 4, "WARN_OVERLOAD": 2,
               "WARN_PURE_PAN": 0, "INFO_LAW_NOT_PRESENT": 0}

# 名字表一律取 S5（S5 §4.6 唯一落值处）—— S2 §3.4 字表与之必须一致（见 self_check）
MAIN_CHAR = {a: S5.NAME_TABLE["name.char.main." + S5.ELEM_CODE[a]][0] for a in range(5)}
MAIN_CHAR_EN = {a: S5.NAME_TABLE["name.char.main." + S5.ELEM_CODE[a]][1] for a in range(5)}
# 虚作「代主字」（泛相态最高档落在虚上）时名字用 S5 主字表的虚行（妄 / Unmake）
MAIN_CHAR[VOID] = S5.NAME_TABLE["name.char.main.VOID"][0]
MAIN_CHAR_EN[VOID] = S5.NAME_TABLE["name.char.main.VOID"][1]
TRACE_CHAR_ZH = {a: S5.NAME_TABLE["name.char.trace." + S5.ELEM_CODE[a]][0] for a in range(5)}
TRACE_CHAR_EN = {a: S5.NAME_TABLE["name.char.trace." + S5.ELEM_CODE[a]][1] for a in range(5)}
COMBINE_ZH = {S5.NAME_TABLE[k][0]: S5.NAME_TABLE[k][1] for k in S5.NAME_TABLE
              if k.startswith("name.char.combine.")}
SCALE_ZH = {k.split(".")[-1]: S5.NAME_TABLE[k][0] for k in S5.NAME_TABLE
            if k.startswith("name.scale.")}
SCALE_EN = {k.split(".")[-1]: S5.NAME_TABLE[k][1] for k in S5.NAME_TABLE
            if k.startswith("name.scale.")}
PAN_ZH, PAN_EN = S5.NAME_TABLE["name.core.PAN"]
PERFECT_ZH, PERFECT_EN = S5.NAME_TABLE["name.core.PERFECT"]
VOID_ONLY_ZH, VOID_ONLY_EN = S5.NAME_TABLE["name.core.VOID_ONLY"]
VOID_MAIN_ZH, VOID_MAIN_EN = S5.NAME_TABLE["name.core.VOID_MAIN"]
VOID_SUFFIX_ZH, VOID_SUFFIX_EN = S5.NAME_TABLE["name.suffix.VOID"]
SEP = "·"


def combine_key(a: int, b: int) -> str:
    lo, hi = (a, b) if a < b else (b, a)
    return S5.ELEM_CODE[lo] + "_" + S5.ELEM_CODE[hi]


def relation_of(a: int, b: int) -> str:
    """GDD-S3 §3.1：先虚 → 乱；再 d = (b−a) mod 5 分派。"""
    if a == VOID or b == VOID:
        return "CHAOS"
    d = (b - a) % 5
    return {0: "STACK", 1: "GENERATE", 2: "CLASH", 3: "OPPRESS", 4: "RECEIVE"}[d]


CLASH_TAG = {(WATER, FIRE): "蒸爆", (FIRE, METAL): "熔断", (METAL, WOOD): "伐",
             (WOOD, EARTH): "破土", (EARTH, WATER): "截流"}
GEN_TAG = {(FIRE, EARTH): "焦土", (WOOD, FIRE): "薪火", (EARTH, METAL): "矿脉",
           (METAL, WATER): "凝露", (WATER, WOOD): "抽枝"}


# ---------------------------------------------------------------- S1
def scale_of(w_sum: int) -> tuple[str, int]:
    for cap, code, mult in SCALE_RULES:
        if w_sum <= cap:
            return code, mult
    raise ValueError(f"W={w_sum} 超 {COST_CAP}")


def casting_of(total_cost: int) -> dict:
    return {"cooldownMs": total_cost * COOL_MS_PER_COST,
            "overloaded": total_cost >= OVERLOAD_COST,
            "overloadStunMs": OVERLOAD_STUN_MS if total_cost >= OVERLOAD_COST else 0}


# ---------------------------------------------------------------- S3
def adjacency(segments) -> dict:
    runes = [{"elemIdx": i, "attr": a, "w": w, "cLeft": 0, "cRight": 0}
             for i, (a, w) in enumerate(segments)]
    bounds = []
    for i in range(len(segments) - 1):
        a, b = segments[i][0], segments[i + 1][0]
        rel = relation_of(a, b)
        cp, cn = CONTRIB[rel]
        bounds.append({"boundaryIdx": i, "prevAttr": a, "nextAttr": b, "relation": rel,
                       "cPrev": cp, "cNext": cn,
                       "clashTag": CLASH_TAG.get((a, b)) if rel == "CLASH" else None,
                       "generateTag": GEN_TAG.get((a, b)) if rel == "GENERATE" else None})
        runes[i]["cRight"] = cp
        runes[i + 1]["cLeft"] = cn
    for r in runes:
        c_raw = r["cLeft"] + r["cRight"]
        c = max(CLAMP_MIN, min(CLAMP_MAX, c_raw))
        r["cRaw"] = c_raw
        r["c"] = c
        r["e100"] = r["w"] * (SCALE + c)
    a_attr = [0] * 6
    for r in runes:
        a_attr[r["attr"]] += r["e100"]
    return {"boundaries": bounds, "runes": runes,
            "eAttrSum": a_attr, "eTotal": sum(a_attr)}


# ---------------------------------------------------------------- S2 判定
def tier_of(a: int, t: int) -> str:
    if t <= 0:
        return "T_NONE"
    for th in (40, 35, 30, 25, 20, 15, 10, 5):
        if a * 100 >= th * t:
            return "T_" + {40: "MAIN", 35: "NEXT1", 30: "NEXT2", 25: "NEXT3",
                           20: "NEXT4", 15: "TRACE1", 10: "TRACE2", 5: "STAIN"}[th]
    return "T_NONE"


def p_permille(a: int, t: int) -> int:
    return (2 * a * 1000 + t) // (2 * t)


def vis_void(a: list[int], t: int) -> bool:
    return a[VOID] > 0 and a[VOID] * 100 >= VOID_VISIBLE_PCT * t


def detect_main_state(a: list[int], t: int, tier: list[str]) -> str:
    vv = vis_void(a, t)
    if a[VOID] == t and a[VOID] > 0:
        return "VOID_ONLY"
    if vv and a[VOID] * 100 >= 40 * t:
        return "VOID_MAIN"
    n_main = sum(1 for x in a if x * 100 >= 40 * t)
    if n_main == 2:
        return "DUAL_MAIN"
    if n_main == 1:
        return "SINGLE_MAIN"
    if (not vv) and all(a[x] * 100 >= 15 * t for x in range(5)):
        return "PERFECT"
    if max(TIER_RANK[tier[x]] for x in range(6)) >= 4:
        return "PAN"
    return "PURE_PAN"


def sort_key(a: list[int], x: int) -> tuple:
    return (-a[x], 0 if x == VOID else 1, x)


def allocate_seats(state: str, a: list[int], tier: list[str]) -> dict:
    empty = {"main": [], "next": [], "trace": [], "stain": []}
    if state == "PERFECT":
        dropped = [{"attr": x, "tier": tier[x], "reason": "PERFECT_STATE"}
                   for x in range(6) if tier[x] != "T_NONE"]
        return {"seats": empty, "dropped": dropped, "coMainBase": None, "compositionCount": 0}
    if state == "VOID_ONLY":
        return {"seats": {"main": [VOID], "next": [], "trace": [], "stain": []},
                "dropped": [], "coMainBase": None, "compositionCount": 1}

    caps = {"MAIN": 1, "NEXT": 2, "TRACE": 2, "STAIN": 1}
    if state == "DUAL_MAIN":
        caps["MAIN"], caps["NEXT"] = 2, 1
    seats = {"main": [], "next": [], "trace": [], "stain": []}
    cand = {"MAIN": [], "NEXT": [], "TRACE": [], "STAIN": []}
    dropped, co_main = [], None
    if state == "VOID_MAIN":
        caps["NEXT"] = 2
        seats["main"] = [VOID]

    for x in sorted([x for x in range(6) if a[x] > 0], key=lambda x: sort_key(a, x)):
        if state == "VOID_MAIN" and x == VOID:
            continue
        k = SEAT_KIND[tier[x]]
        if k == "NONE":
            continue
        if state == "VOID_MAIN" and tier[x] == "T_MAIN":
            co_main = x
            dropped.append({"attr": x, "tier": tier[x], "reason": "VOID_COMAIN"})
            continue
        if k == "STAIN" and x == VOID:
            continue
        cand[k].append(x)

    def push_drop(lst):
        dropped.extend({"attr": x, "tier": tier[x], "reason": "SEAT_FULL"} for x in lst)

    if state == "PAN":
        # v0.5.2 · DEF-07：max 取最大 → vote 须 1-if-虚 才等于 §4.3-4「虚优先」
        #（原写 0-if-虚 是 §3.2 升序 sortKey 的写法，误用到 max，导致虚在并列时靠后）
        leader = max([x for x in range(6) if a[x] > 0],
                     key=lambda x: (TIER_RANK[tier[x]], a[x], 1 if x == VOID else 0, -x))
        seats["main"] = [leader]
        push_drop([x for x in cand["MAIN"] if x != leader])
        for key, k in (("next", "NEXT"), ("trace", "TRACE"), ("stain", "STAIN")):
            c = [x for x in cand[k] if x != leader]
            seats[key] = c[:caps[k]]
            push_drop(c[caps[k]:])
    else:
        for key, k in (("main", "MAIN"), ("next", "NEXT"), ("trace", "TRACE"), ("stain", "STAIN")):
            seats[key] = cand[k][:caps[k]]
            push_drop(cand[k][caps[k]:])

    if state == "PURE_PAN":
        seats["main"] = []
    comp = len(seats["main"]) + len(seats["next"]) + len(seats["trace"])
    return {"seats": seats, "dropped": dropped, "coMainBase": co_main,
            "compositionCount": comp, "caps": caps}


def void_laws(a: list[int], t: int, state: str, available_laws) -> dict:
    if not (a[VOID] * 100 >= VOID_VISIBLE_PCT * t):
        return {"laws": [], "fullHex": False, "lawNotPresent": False, "N": None}
    same = sorted([x for x in range(5) if a[x] * 100 >= 5 * t],
                  key=lambda x: (-a[x], x))
    n_full = 1 + (10 * a[VOID]) // t
    if state == "VOID_MAIN" and len(same) == 5:
        return {"laws": [LAW_OF_ATTR[x] for x in same], "fullHex": True,
                "lawNotPresent": False, "N": n_full}
    n = min(n_full, len(same))
    picked = same[:n]
    laws = [LAW_OF_ATTR[x] for x in picked if LAW_OF_ATTR[x] in available_laws]
    return {"laws": laws, "fullHex": False, "lawNotPresent": laws == [], "N": n_full}


def assemble_form(state, seats, a, t, tier, available_laws) -> dict:
    technique, conc = None, 0
    if state == "SINGLE_MAIN":
        m = seats["main"][0]
        k = (100 * a[m] - 40 * t) // (5 * t)
        conc = CONC_STEP_PPM * k
        technique = {"kind": "主", "attrs": [m], "label": TECH_NAME[m],
                     "coeffPpm": 1000 + conc, "concPpm": conc}
    elif state == "VOID_MAIN":
        k = (100 * a[VOID] - 40 * t) // (5 * t)
        conc = CONC_STEP_PPM * k
        technique = {"kind": "虚主", "attrs": [VOID], "label": "妄",
                     "coeffPpm": 1000 + conc, "concPpm": conc}
    elif state == "DUAL_MAIN":
        pair = combine_key(seats["main"][0], seats["main"][1])
        technique = {"kind": "合体", "attrs": list(seats["main"]),
                     "label": S5.NAME_TABLE["name.char.combine." + pair][0],
                     "coeffPpm": 500, "concPpm": 0}
    elif state == "PAN":
        m = seats["main"][0]
        technique = {"kind": "代主", "attrs": [m], "label": TECH_NAME[m],
                     "coeffPpm": 500, "concPpm": 0}

    pan = state in ("PAN", "PURE_PAN")
    mul = PAN_HALF_PCT if pan else 100
    affinities = [{"attr": x, "tier": tier[x], "label": AFFINITY_NAME[x],
                   "coeffPpm": AFFINITY_COEFF[tier[x]] * mul // 100}
                  for x in seats["next"] if x != VOID]
    traces = [{"attr": x, "tier": tier[x], "label": TRACE_CHAR[x],
               "coeffPpm": TRACE_COEFF[tier[x]] * mul // 100}
              for x in seats["trace"] if x != VOID]
    stain = None
    if seats["stain"] and seats["stain"][0] != VOID:
        x = seats["stain"][0]
        stain = {"attr": x, "tier": tier[x], "label": TRACE_CHAR[x], "coeffPpm": STAIN_COEFF}

    vl = void_laws(a, t, state, available_laws)
    return {"technique": technique, "affinities": affinities, "traces": traces,
            "stain": stain, "inverseLaws": [{"lawId": l, "name": LAW_NAME_ZH[l],
                                             "baseAttr": None} for l in vl["laws"]],
            "fullHex": vl["fullHex"], "panBalancePpm": 100 if (pan or state == "PERFECT") else 0,
            "lawNotPresent": vl["lawNotPresent"], "lawN": vl["N"]}


def build_name(scale_code: str, state: str, seats, a, form) -> dict:
    """§4.8 文法；同时产出 nameSlots（S5 §4.8 文法据此拼 en 名）。"""
    nx = seats["next"][0] if seats["next"] else None
    tx = seats["trace"][0] if seats["trace"] else None
    next_zh = "" if (nx is None or nx == VOID) else MAIN_CHAR[nx]
    trace_zh = "" if (tx is None or tx == VOID) else TRACE_CHAR_ZH[tx]
    next_en = "" if (nx is None or nx == VOID) else MAIN_CHAR_EN[nx]
    trace_en = "" if (tx is None or tx == VOID) else TRACE_CHAR_EN[tx]

    if state == "SINGLE_MAIN":
        m = seats["main"][0]
        core_zh, core_en = MAIN_CHAR[m], MAIN_CHAR_EN[m]
    elif state == "DUAL_MAIN":
        pair = combine_key(seats["main"][0], seats["main"][1])
        core_zh, core_en = S5.NAME_TABLE["name.char.combine." + pair]
    elif state == "VOID_MAIN":
        return {"zh": SCALE_ZH[scale_code] + SEP + VOID_MAIN_ZH,
                "en": SCALE_EN[scale_code] + SEP + VOID_MAIN_EN,
                "slots": {"mainSlot": VOID_MAIN_ZH, "nextSlot": "", "traceSlot": "",
                          "voidSuffix": False}, "core": VOID_MAIN_ZH}
    elif state == "PAN":
        core_zh, core_en = PAN_ZH + MAIN_CHAR[seats["main"][0]], PAN_EN + MAIN_CHAR_EN[seats["main"][0]]
    elif state == "PURE_PAN":
        core_zh, core_en = PAN_ZH, PAN_EN
    elif state == "PERFECT":
        core_zh, core_en = PERFECT_ZH, PERFECT_EN
    else:  # VOID_ONLY
        core_zh, core_en = VOID_ONLY_ZH, VOID_ONLY_EN

    body_zh, body_en = core_zh, core_en
    if state in ("SINGLE_MAIN", "DUAL_MAIN"):      # §4.8：泛相/纯泛/圆满/虚主/全虚 永不拼次/痕字
        body_zh += next_zh
        body_en += next_en
        if trace_zh:
            sep = SEP if next_zh else ""
            body_zh += sep + trace_zh
            body_en += sep + trace_en
    else:
        next_zh = next_en = trace_zh = trace_en = ""

    vv = vis_void(a, sum(a))
    suffix = vv and state != "VOID_MAIN"
    zh = SCALE_ZH[scale_code] + SEP + body_zh + (VOID_SUFFIX_ZH if suffix else "")
    en = SCALE_EN[scale_code] + SEP + body_en + (VOID_SUFFIX_EN if suffix else "")
    return {"zh": zh, "en": en,
            "slots": {"mainSlot": core_zh, "nextSlot": next_zh, "traceSlot": trace_zh,
                      "voidSuffix": suffix}, "core": core_zh}


# ---------------------------------------------------------------- S2 元数据
def next_tier_gap(a_attr: int, t: int) -> dict:
    th_up = None
    for th in THRESHOLDS:
        if th * t > 100 * a_attr:
            th_up = th
            break
    if th_up is None:
        return {"upThresholdPct": None, "gapTenths": None}
    num = th_up * t - 100 * a_attr
    return {"upThresholdPct": th_up, "gapTenths": (20 * num + t) // (2 * t)}


def num_up(a_attr: int, t: int) -> int | None:
    for th in THRESHOLDS:
        if th * t > 100 * a_attr:
            return th * t - 100 * a_attr
    return None


def num_dn(a_attr: int, t: int, tier: str) -> int:
    return 100 * a_attr - TIER_LB[tier] * t


def fmt_p(pm: int) -> str:
    return f"{pm // 10}.{pm % 10}"


def fmt_tenths(x: int) -> str:
    return f"{x // 10}.{x % 10}"


def _warn(code: str, args: list[str], level: str, **extra) -> dict:
    assert len(args) == WARN_ARGLEN[code], (code, args)
    w = {"code": code, "level": level, "messageKey": "template.warn." + code, "args": args}
    w.update(extra)
    return w


def static_warnings(state, dropped, casting, form, vv) -> list[dict]:
    out = []
    for d in dropped:
        if d["reason"] != "SEAT_FULL":
            continue
        kind_zh = {"MAIN": "主", "NEXT": "次", "TRACE": "痕", "STAIN": "染"}[SEAT_KIND[d["tier"]]]
        cap = {"MAIN": 1, "NEXT": 2, "TRACE": 2, "STAIN": 1}[SEAT_KIND[d["tier"]]]
        out.append(_warn("WARN_SEAT_FULL",
                         [kind_zh, str(cap), ELEM_ZH[d["attr"]], d["_p"]], "info"))
    if casting["overloaded"]:
        out.append(_warn("WARN_OVERLOAD",
                         [str(casting["_totalCost"]), str(casting["overloadStunMs"])], "info"))
    if state == "PURE_PAN":
        out.append(_warn("WARN_PURE_PAN", [], "info"))
    if vv and form["inverseLaws"] == []:
        out.append(_warn("INFO_LAW_NOT_PRESENT", [], "info"))
    return out


def diff_warnings(before: dict, after: dict) -> list[dict]:
    out = []
    for x in range(6):
        tb, ta = before["effective"]["tier"][x], after["effective"]["tier"][x]
        rb, ra = TIER_RANK[tb], TIER_RANK[ta]
        if ra < rb:
            out.append(_warn("WARN_CLIFF_DROP",
                             [ELEM_ZH[x], str(TIER_LB[tb]),
                              fmt_p(before["effective"]["pPermille"][x]),
                              fmt_p(after["effective"]["pPermille"][x])], "red",
                             attr=x, thresholdPct=TIER_LB[tb]))
        elif ra == rb:
            t_b, t_a = before["effective"]["T"], after["effective"]["T"]
            nu_b = num_up(before["effective"]["A_attr"][x], t_b)
            nu_a = num_up(after["effective"]["A_attr"][x], t_a)
            if nu_a is not None and nu_b is not None \
                    and 10 * nu_a <= YELLOW_MARGIN_TENTHS * t_a \
                    and nu_a * t_b < nu_b * t_a:
                th = next_tier_gap(after["effective"]["A_attr"][x], t_a)["upThresholdPct"]
                gap = (20 * nu_a + t_a) // (2 * t_a)
                out.append(_warn("WARN_NEAR_UP", [ELEM_ZH[x], str(th), fmt_tenths(gap)],
                                 "yellow", attr=x))
            if ra >= 1:
                nd_a = num_dn(after["effective"]["A_attr"][x], t_a, ta)
                nd_b = num_dn(before["effective"]["A_attr"][x], t_b, tb)
                if 10 * nd_a <= YELLOW_MARGIN_TENTHS * t_a and nd_a * t_b < nd_b * t_a:
                    gap = (20 * nd_a + t_a) // (2 * t_a)
                    out.append(_warn("WARN_NEAR_DOWN", [ELEM_ZH[x], fmt_tenths(gap)],
                                     "yellow", attr=x))
    if vis_void(before["effective"]["A_attr"], before["effective"]["T"]) and \
            not vis_void(after["effective"]["A_attr"], after["effective"]["T"]):
        out.append(_warn("WARN_VOID_LOST", ["虚"], "red", attr=VOID))
    return out


def build_trace(rs: dict) -> list[dict]:
    """§4.11 九 key，args 全 string；顺序 1→9。"""
    rows = []
    sc = rs["scale"]
    rows.append({"key": "trace.scale",
                 "args": [SCALE_ZH[sc["scale"]], str(rs["base"]["wSum"]),
                          str(rs["base"]["totalCost"]), str(sc["multPpm"] // 10)]})
    for x in range(6):
        rows.append({"key": "trace.tier",
                     "args": [TIER_ZH[rs["effective"]["tier"][x]], ELEM_ZH[x],
                              fmt_p(rs["effective"]["pPermille"][x]),
                              str(TIER_LB[rs["effective"]["tier"][x]])]})
    for af in rs["form"]["affinities"]:
        rows.append({"key": "trace.affinity",
                     "args": [ELEM_ZH[af["attr"]], af["label"], str(af["coeffPpm"])]})
    for tr in rs["form"]["traces"]:
        rows.append({"key": "trace.trace",
                     "args": [ELEM_ZH[tr["attr"]], tr["label"], str(tr["coeffPpm"])]})
    if rs["form"]["stain"]:
        st = rs["form"]["stain"]
        rows.append({"key": "trace.stain",
                     "args": [ELEM_ZH[st["attr"]], st["label"], str(st["coeffPpm"])]})
    for b in rs["adjacency"]["boundaries"]:
        rows.append({"key": "trace.correction",
                     "args": [ELEM_ZH[b["prevAttr"]], _rel_zh(b["relation"]),
                              _signed(b["cPrev"]), _signed(b["cNext"])]})
    ms = rs["mainState"]
    if ms == "SINGLE_MAIN":
        rows.append({"key": "trace.mainState", "args": ["单主", ELEM_ZH[rs["form"]["technique"]["attrs"][0]]]})
    elif ms == "DUAL_MAIN":
        m = rs["form"]["technique"]
        rows.append({"key": "trace.mainState",
                     "args": ["并主", ELEM_ZH[m["attrs"][0]], ELEM_ZH[m["attrs"][1]], m["label"]]})
    elif ms == "VOID_MAIN":
        co = rs["_coMainBase"]
        rows.append({"key": "trace.mainState",
                     "args": ["虚主", "虚", ELEM_ZH[co] if co is not None else "—"]})
    elif ms == "PAN":
        rows.append({"key": "trace.mainState", "args": ["泛相", ELEM_ZH[rs["form"]["technique"]["attrs"][0]]]})
    elif ms == "PURE_PAN":
        rows.append({"key": "trace.mainState", "args": ["纯泛"]})
    elif ms == "PERFECT":
        rows.append({"key": "trace.mainState", "args": ["五行圆满"]})
    else:
        rows.append({"key": "trace.mainState", "args": ["全虚"]})
    if vis_void(rs["effective"]["A_attr"], rs["effective"]["T"]):
        laws = rs["form"]["inverseLaws"]
        laws_s = "+".join(l["name"] for l in laws) if laws else "—"
        n_s = "—" if ms == "VOID_ONLY" else str(rs["form"]["lawN"])
        rows.append({"key": "trace.void",
                     "args": ["虚显", fmt_p(rs["effective"]["pPermille"][VOID]),
                              n_s, laws_s, str(rs["ext"]["entropyDelta"])]})
    for d in rs["effective"]["dropped"]:
        if d["reason"] != "SEAT_FULL":
            continue
        kind_zh = {"MAIN": "主", "NEXT": "次", "TRACE": "痕", "STAIN": "染"}[SEAT_KIND[d["tier"]]]
        cap = {"MAIN": 1, "NEXT": 2, "TRACE": 2, "STAIN": 1}[SEAT_KIND[d["tier"]]]
        rows.append({"key": "trace.seatFull",
                     "args": [kind_zh, str(cap), ELEM_ZH[d["attr"]],
                              fmt_p(rs["effective"]["pPermille"][d["attr"]])]})
    return rows


def _rel_zh(rel: str) -> str:
    return {"STACK": "叠", "GENERATE": "生", "RECEIVE": "承",
            "CLASH": "激", "OPPRESS": "役", "CHAOS": "乱"}[rel]


def _signed(x: int) -> str:
    """§4.11 例证口径：正数带 `+`，0 渲 `0`（不写 `+0`），负数原样 `-25`。"""
    return f"+{x}" if x > 0 else str(x)


# ---------------------------------------------------------------- 主流程
def resolve(segments, modifier_cost: int = 0,
            available_laws=MVP_AVAILABLE_LAWS, before: dict | None = None) -> dict:
    """segments: [(attrIdx, w), ...]（线序）。返回 ResolvedSpell 子集（S2 侧全字段）。"""
    if len(segments) > MAX_ELEMENT_RUNES:
        raise ValueError(f"元素爻数上限 {MAX_ELEMENT_RUNES}（S1 MAX_ELEMENT_RUNES）")
    w_sum = sum(w for _a, w in segments)
    total_cost = w_sum + modifier_cost
    if total_cost > COST_CAP:
        raise ValueError(f"总念费 {total_cost} 超上限 {COST_CAP}")
    sc_code, mult = scale_of(w_sum)

    adj = adjacency(segments)
    a_attr, t = adj["eAttrSum"], adj["eTotal"]
    tier = [tier_of(a_attr[x], t) for x in range(6)]
    p = [p_permille(a_attr[x], t) for x in range(6)]
    state = detect_main_state(a_attr, t, tier)
    alloc = allocate_seats(state, a_attr, tier)
    form = assemble_form(state, alloc["seats"], a_attr, t, tier, available_laws)
    name = build_name(sc_code, state, alloc["seats"], a_attr, form)
    vv = vis_void(a_attr, t)
    base_cast = casting_of(total_cost)
    charge = VOID_CHARGE_MOD_PCT if vv else 0
    final_cd = base_cast["cooldownMs"] * (
        100 + charge + (OVERLOAD_COOLDOWN_MOD_PCT if base_cast["overloaded"] else 0)) // 100
    entropy = (ENTROPY_K * a_attr[VOID] + t - 1) // t if vv else 0

    casting = {"cooldownMs": base_cast["cooldownMs"], "overloaded": base_cast["overloaded"],
               "overloadStunMs": base_cast["overloadStunMs"], "chargeModPct": charge,
               "finalCooldownMs": final_cd, "_totalCost": total_cost}

    dropped = [dict(d, _p=fmt_p(p[d["attr"]])) for d in alloc["dropped"]]
    rs = {
        "spellName": name["zh"], "spellNameEn": name["en"],
        "scale": {"scale": sc_code, "multPpm": mult, "overloaded": base_cast["overloaded"]},
        "mainState": state,
        "base": {"wSum": w_sum, "elementCost": w_sum, "modifierCost": modifier_cost,
                 "totalCost": total_cost, "elementCount": len(segments),
                 "runes": [{"attr": seg[0], "w": seg[1]} for seg in segments]},
        "adjacency": {"boundaries": adj["boundaries"], "runes": adj["runes"],
                      "eAttrSum": a_attr, "eTotal": t},
        "effective": {"A_attr": a_attr, "T": t, "pPermille": p, "tier": tier,
                      "seats": alloc["seats"], "dropped": dropped,
                      "compositionCount": alloc["compositionCount"]},
        "form": dict(form, nameSlots=name["slots"]),
        "casting": casting,
        "ext": {"entropyDelta": entropy, "virtualSeed": 0},
        "warnings": [],
        "nextTierGap": [next_tier_gap(a_attr[x], t) for x in range(6)],
        "_coMainBase": alloc["coMainBase"],
    }
    rs["warnings"] = static_warnings(state, dropped, casting, form, vv)
    if before is not None:
        rs["warnings"] += diff_warnings(before, rs)
    rs["verdictTrace"] = build_trace(rs)
    return rs


# ---------------------------------------------------------------- 自检（与 S2 §3.4 字表对照）
def self_check() -> list[str]:
    bad = []
    s2_main = {0: "苍", 1: "炎", 2: "垒", 3: "锋", 4: "渊"}
    s2_trace = {0: "缠", 1: "烈", 2: "厚", 3: "锐", 4: "润"}
    for k, v in s2_main.items():
        if MAIN_CHAR[k] != v:
            bad.append(f"主字 {k}: S5={MAIN_CHAR[k]} S2={v}")
    for k, v in s2_trace.items():
        if TRACE_CHAR_ZH[k] != v:
            bad.append(f"痕字 {k}: S5={TRACE_CHAR_ZH[k]} S2={v}")
    s2_combine = {"木火": "炽", "木土": "芽", "木水": "滋", "火土": "焦", "火金": "熔",
                  "火水": "沸", "土金": "矿", "土水": "泥", "金水": "淬", "木金": "伐"}
    for k, v in s2_combine.items():
        key = "name.char.combine." + {"木火": "WOOD_FIRE", "木土": "WOOD_EARTH",
                                      "木水": "WOOD_WATER", "火土": "FIRE_EARTH",
                                      "火金": "FIRE_METAL", "火水": "FIRE_WATER",
                                      "土金": "EARTH_METAL", "土水": "EARTH_WATER",
                                      "金水": "METAL_WATER", "木金": "WOOD_METAL"}[k]
        if S5.NAME_TABLE[key][0] != v:
            bad.append(f"合体字 {k}: S5={S5.NAME_TABLE[key][0]} S2={v}")
    return bad


if __name__ == "__main__":
    bad = self_check()
    print("[s2] 字表对照:", "OK" if not bad else bad)
    ex3 = [(FIRE, 3), (FIRE, 3), (FIRE, 1), (EARTH, 2), (METAL, 1)]
    r = resolve(ex3)
    print(f"[s2] Ex3 → {r['spellName']} / {r['spellNameEn']} | "
          f"A={r['effective']['A_attr']} T={r['effective']['T']} | "
          f"coeff={r['form']['technique']['coeffPpm']}")
    for t in r["verdictTrace"]:
        print("   ", t["key"], t["args"])
