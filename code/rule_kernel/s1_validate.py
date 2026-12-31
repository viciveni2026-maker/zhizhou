#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 的**最小参考实现**：`validateLine` + `RuneCatalog` / `ModifierCatalog`（MVP 口径）。

只实现 S6 校验器需要的部分：合法性判定（§5.1 逐行）、`scaleOf`（§5.2）、`castingOf`（§5.3）。
规则数值一律照 GDD-S1，不在本文件另立常量（`COST_CAP` / `MAX_ELEMENT_RUNES` / `SCALE`
直接读 `s2_resolve`，保证单源）。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s2_resolve as S2  # noqa: E402

COST_CAP = S2.COST_CAP                                  # 12（S1 §3.6）
MAX_ELEMENT_RUNES = S2.MAX_ELEMENT_RUNES                # 6（S1 §3.6）
SCALE = S2.SCALE                                        # 100

WOOD, FIRE, EARTH, METAL, WATER, VOID = range(6)
ELEM_CODE = {WOOD: "WOOD", FIRE: "FIRE", EARTH: "EARTH", METAL: "METAL", WATER: "WATER", VOID: "VOID"}

# ---- §3.3 MVP 爻符清单（11 枚）：5 属性 × {1,3} + 虚 2（秘传解锁）
RUNE_CATALOG: dict[str, dict] = {}
for _a, _code in [(WOOD, "WOOD"), (FIRE, "FIRE"), (EARTH, "EARTH"), (METAL, "METAL"), (WATER, "WATER")]:
    for _w in (1, 3):
        RUNE_CATALOG[f"RUNE_{_code}_{_w}"] = {"runeId": f"RUNE_{_code}_{_w}", "element": _a,
                                             "baseWeight": _w, "secretUnlockId": None,
                                             "source": "STARTER", "scope": "MVP"}
RUNE_CATALOG["RUNE_VOID_2"] = {"runeId": "RUNE_VOID_2", "element": VOID, "baseWeight": 2,
                               "secretUnlockId": "SECRET_VOID", "source": "SECRET_UNLOCK",
                               "scope": "MVP"}

# ---- §3.3 修饰表（MVP：裂 2 / 延 1 / 穿 1；1.0 4 个）
MODIFIER_CATALOG: dict[str, dict] = {
    "MOD_SPLIT": {"modifierId": "MOD_SPLIT", "name": "裂", "cost": 2, "scope": "MVP"},
    "MOD_DELAY": {"modifierId": "MOD_DELAY", "name": "延", "cost": 1, "scope": "MVP"},
    "MOD_PIERCE": {"modifierId": "MOD_PIERCE", "name": "穿", "cost": 1, "scope": "MVP"},
    "MOD_PULL": {"modifierId": "MOD_PULL", "name": "引", "cost": 1, "scope": "V1"},
    "MOD_RETURN": {"modifierId": "MOD_RETURN", "name": "返", "cost": 1, "scope": "V1"},
    "MOD_BURST": {"modifierId": "MOD_BURST", "name": "爆", "cost": 2, "scope": "V1"},
    "MOD_QUENCH": {"modifierId": "MOD_QUENCH", "name": "镇", "cost": 1, "scope": "V1"},
}

ERR_CLASS = {"E-01": "UI_BLOCK", "E-02": "UI_BLOCK", "E-03": "UI_BLOCK", "E-04": "UI_BLOCK",
             "E-05": "UI_BLOCK", "E-06": "DATA", "E-07": "DATA", "E-08": "UI_BLOCK",
             "E-09": "BUILD"}
ERR_ENUM = {"E-01": "EMPTY_LINE", "E-02": "NO_ELEMENT", "E-03": "TRAILING_MODIFIER",
            "E-04": "COST_OVER", "E-05": "ELEMENT_OVER", "E-06": "WEIGHT_OUT_OF_RANGE",
            "E-07": "UNKNOWN_RUNE", "E-08": "LOCKED_RUNE", "E-09": "MODIFIER_NOT_IN_SCOPE"}


def _fail(code: str) -> dict:
    return {"ok": False, "code": code, "codeClass": ERR_CLASS[code], "enumName": ERR_ENUM[code]}


def validate_line(tokens, unlocked=("SECRET_VOID",), scope="MVP") -> dict:
    """§5.1 逐行；同一条线只报第一个命中码（fail-fast）。tokens = [Token...]。"""
    if not tokens:
        return _fail("E-01")
    element_runes = []
    modifier_cost = 0
    w_sum = 0
    for idx, t in enumerate(tokens):
        if t["kind"] == "ELEMENT":
            r = RUNE_CATALOG.get(t.get("runeId"))
            if r is None:
                return _fail("E-07")
            if r["secretUnlockId"] is not None and r["secretUnlockId"] not in unlocked:
                return _fail("E-08")
            if r["baseWeight"] not in (1, 2, 3):
                return _fail("E-06")
            element_runes.append({"tokenIdx": idx, "runeId": r["runeId"],
                                  "element": r["element"], "w": r["baseWeight"]})
            w_sum += r["baseWeight"]
        elif t["kind"] == "MODIFIER":
            m = MODIFIER_CATALOG.get(t.get("modifierId"))
            if m is None:
                return _fail("E-07")
            if m["scope"] != "MVP" and scope == "MVP":
                return _fail("E-09")
            modifier_cost += m["cost"]
        else:
            return _fail("E-07")

    element_count = len(element_runes)
    if element_count == 0:
        return _fail("E-02")
    if element_count > MAX_ELEMENT_RUNES:
        return _fail("E-05")
    for idx, t in enumerate(tokens):
        if t["kind"] != "MODIFIER":
            continue
        if not any(x["kind"] == "ELEMENT" for x in tokens[idx + 1:]):
            return _fail("E-03")
    total_cost = w_sum + modifier_cost
    if total_cost > COST_CAP:
        return _fail("E-04")

    base_attr = [0] * 6
    for e in element_runes:
        base_attr[e["element"]] += e["w"]
    return {"ok": True, "code": None, "codeClass": None, "enumName": None,
            "wSum": w_sum, "modifierCost": modifier_cost, "totalCost": total_cost,
            "elementCount": element_count, "elementRunes": element_runes,
            "baseAttrSum": base_attr}


def scale_of(w_sum: int) -> dict:
    """§5.2（返回 S2 的 scale 枚举码）。"""
    if w_sum <= 3:
        return {"scale": "SHU", "multPct": 100}
    if w_sum <= 6:
        return {"scale": "FA", "multPct": 125}
    if w_sum <= 9:
        return {"scale": "ZONG", "multPct": 150}
    return {"scale": "JIN", "multPct": 180}


def casting_of(total_cost: int) -> dict:
    """§5.3：cooldown = totalCost × 250；totalCost ≥ 10 → 过载（硬直 1200 ms）。"""
    cooldown = total_cost * 250
    overloaded = total_cost >= 10
    return {"cooldownMs": cooldown, "overloaded": overloaded,
            "overloadStunMs": 1200 if overloaded else 0}


def segments_of(verdict: dict, tokens) -> list:
    """S4 `compileSegments` 的最小口径：元素爻按线序成段；修饰挂到**其后最近的元素爻**。"""
    segs = [{"elemIdx": i, "attr": e["element"], "w": e["w"], "modifiers": []}
            for i, e in enumerate(verdict["elementRunes"])]
    # 修饰：按 token 序，找其后最近元素爻，映射到该元素的段序号
    elem_by_token = {e["tokenIdx"]: i for i, e in enumerate(verdict["elementRunes"])}
    for idx, t in enumerate(tokens):
        if t["kind"] != "MODIFIER":
            continue
        m = MODIFIER_CATALOG[t["modifierId"]]
        target = next((j for j in range(idx + 1, len(tokens)) if tokens[j]["kind"] == "ELEMENT"), None)
        if target is None:
            continue
        segs[elem_by_token[target]]["modifiers"].append({"modifierId": m["modifierId"],
                                                        "name": m["name"], "cost": m["cost"]})
    return segs


if __name__ == "__main__":
    v = validate_line([{"kind": "ELEMENT", "runeId": "RUNE_FIRE_3"}])
    assert v["ok"] and v["totalCost"] == 3
    assert validate_line([{"kind": "MODIFIER", "modifierId": "MOD_SPLIT"},
                          {"kind": "ELEMENT", "runeId": "RUNE_FIRE_3"}])["totalCost"] == 5
    assert validate_line([{"kind": "ELEMENT", "runeId": "RUNE_FIRE_3"},
                          {"kind": "MODIFIER", "modifierId": "MOD_SPLIT"}])["code"] == "E-03"
    assert validate_line([{"kind": "MODIFIER", "modifierId": "MOD_SPLIT"}])["code"] == "E-02"
    assert validate_line([{"kind": "ELEMENT", "runeId": "RUNE_FIRE_3"},
                          {"kind": "MODIFIER", "modifierId": "MOD_SPLIT"},
                          {"kind": "MODIFIER", "modifierId": "MOD_DELAY"}] * 10)["code"] in ("E-04", "E-05")
    print("s1_validate self-check OK")
