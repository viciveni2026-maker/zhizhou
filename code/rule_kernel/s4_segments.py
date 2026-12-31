#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 的**最小参考实现**：`compileSegments(lineVerdict, adjacency, tokens) → SegmentList`
（GDD-S4 §5.1 / §3.4 / §4.5）。

纪律：
- `e100` / `c` **只读** S3（`adjacency.runes[i]`）；`isCoda` / `pulls` / `reactionMarks` 是本层职责
- `reactionMarks.formId` 一律由 `TAG_TO_FORM_ID`（= S5 §4.5.4 的「名 → formId」表，**唯一定名处**）搬运，
  S4 不另造名表（§3.5 / v0.3 · R-03）
- 数值不在此处合成（`codaMultiplierPpm` 只是把 S4 的占位常量搬出来，乘不乘由 S7 定）
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_validate as S1     # noqa: E402
import s2_resolve as S2      # noqa: E402
import s5_registry as S5     # noqa: E402

CODA_MULTIPLIER_PPM = 1200
ATTACH_RULE = "FOLLOWING_ELEMENT"
STACK_RULE = "MULTIPLICATIVE_IN_WRITTEN_ORDER"
MVP_MODIFIERS = ("MOD_SPLIT", "MOD_DELAY", "MOD_PIERCE")
V1_MODIFIERS = ("MOD_PULL", "MOD_RETURN", "MOD_BURST", "MOD_QUENCH")

# GDD-S4 §3.3 修饰数据表（S4 拥有；S7 只读，不另造数值 —— I12）
MODIFIER_PARAMS = {
    "MOD_SPLIT":  {"splitCount": 3, "perShotScalePpm": 400},
    "MOD_DELAY":  {"delayMs": 500},
    "MOD_PIERCE": {"pierceAdd": 2},
    "MOD_PULL":   {"pullNextSegment": True},
    "MOD_RETURN": {"returnScalePpm": 500},
    "MOD_BURST":  {"radiusCells": 2},
    "MOD_QUENCH": {"entropyRelief": 20, "stackCap": 3},
}

# 只读 S5：名（中文）→ formId（10 行；§4.5.4 唯一定名处）
TAG_TO_FORM_ID = {}
for _e in S5.ENTRIES:
    if _e["formId"].startswith("CLASH_") or _e["formId"].startswith("GEN_"):
        TAG_TO_FORM_ID[_e["nameZh"]] = _e["formId"]
assert len(TAG_TO_FORM_ID) == 10, TAG_TO_FORM_ID

SINK_OF_KIND = {"CLASH": "EVENT", "GENERATE": "ON_TARGET"}


def compile_segments(tokens, adjacency, scope="MVP"):
    """§5.1：tokens + S3 结果 → SegmentList（不改任何 S1/S2/S3 字段）。"""
    runes = adjacency["runes"]
    segs = []
    for i, r in enumerate(runes):
        segs.append({
            "index": i, "elemIdx": i, "tokenIdx": r["tokenIdx"] if "tokenIdx" in r else r.get("elemIdx", i),
            "runeId": r.get("runeId", ""), "element": r["attr"], "w": r["w"],
            "e100": r["e100"], "c": r["c"],
            "modifiers": [], "isCoda": False, "pulls": None, "pulledBy": [],
            "reactionMarks": [],
        })
    # 修饰：附着「其后最近元素爻」（FOLLOWING_ELEMENT）
    pending = []
    elem_cursor = -1
    for idx, t in enumerate(tokens):
        if t["kind"] == "ELEMENT":
            elem_cursor += 1
            if elem_cursor < len(segs):
                segs[elem_cursor]["tokenIdx"] = idx
                segs[elem_cursor]["runeId"] = t["runeId"]
        else:
            pending.append((idx, t["modifierId"]))
    # 重新按位置落修饰：对其后第一个元素爻
    for idx, mid in pending:
        target = None
        for j in range(idx + 1, len(tokens)):
            if tokens[j]["kind"] == "ELEMENT":
                target = sum(1 for k in range(j) if tokens[k]["kind"] == "ELEMENT")
                break
        if target is None or target >= len(segs):
            continue                                  # S1 已拦（E-03），此处不兜底
        seg = segs[target]
        seg["modifiers"].append({"tokenIdx": idx, "modifierId": mid,
                                 "order": len(seg["modifiers"])})
        if mid == "MOD_PULL" and target + 1 < len(segs):
            seg["pulls"] = target + 1
            segs[target + 1]["pulledBy"].append(target)

    n = len(segs)
    for s in segs:
        s["isCoda"] = (s["index"] == n - 1)

    # 相激标记：逐边界挂到「后段」
    for b in adjacency["boundaries"]:
        nxt = b["nextAttr"]
        kind = "CLASH" if b.get("clashTag") else ("GENERATE" if b.get("generateTag") else None)
        if kind is None:
            continue
        tag = b.get("clashTag") or b.get("generateTag")
        form_id = TAG_TO_FORM_ID.get(tag)
        if form_id is None:
            raise AssertionError("TAG_TO_FORM_ID 缺键：" + str(tag))
        back = b["boundaryIdx"] + 1
        if back >= n:
            continue
        segs[back]["reactionMarks"].append({
            "kind": kind, "tag": tag, "formId": form_id,
            "boundaryIdx": b["boundaryIdx"], "sink": SINK_OF_KIND[kind],
        })

    modifier_cost = sum(S1.MODIFIER_CATALOG[m["modifierId"]]["cost"]
                        for s in segs for m in s["modifiers"])
    return {
        "segments": segs, "codaIdx": n - 1 if n else -1,
        "codaMultiplierPpm": CODA_MULTIPLIER_PPM, "modifierCost": modifier_cost,
        "pullEdges": [{"from": s["index"], "to": s["pulls"]} for s in segs if s["pulls"] is not None],
        "hasCoda": n > 0,
    }


def has_modifier(seg, mid: str) -> bool:
    return any(m["modifierId"] == mid for m in seg["modifiers"])


def modifier_chain(seg):
    return [m["modifierId"] for m in sorted(seg["modifiers"], key=lambda m: m["order"])]


if __name__ == "__main__":
    toks = [{"kind": "ELEMENT", "runeId": "RUNE_FIRE_3"}, {"kind": "MODIFIER", "modifierId": "MOD_SPLIT"},
            {"kind": "ELEMENT", "runeId": "RUNE_WATER_3"}]
    segs = [(e["element"], e["w"]) for e in
            [{"element": 1, "w": 3}, {"element": 4, "w": 3}]]
    adj = S2.adjacency(segs)
    sl = compile_segments(toks, adj)
    assert len(sl["segments"]) == 2 and sl["segments"][0]["isCoda"] is False
    assert sl["segments"][1]["isCoda"] is True
    assert has_modifier(sl["segments"][1], "MOD_SPLIT")   # 裂 挂「其后最近元素爻」= 水3（段 1）
    assert sl["modifierCost"] == S1.MODIFIER_CATALOG["MOD_SPLIT"]["cost"]
    print("s4_segments self-check OK:", sl["modifierCost"], "| marks",
          [len(s["reactionMarks"]) for s in sl["segments"]])
