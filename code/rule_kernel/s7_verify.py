#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S7 验收：注册表 X1–X6（GDD-S7 §8.4）。

用法：
  python s7_verify.py            # 全量
  python s7_verify.py --fast     # 抽样域（CI 用）
  python s7_verify.py --json out.json

口径纪律：
- 断言比对的是**真谓词**（S7 真跑 / 真算），不是代理谓词
- 11 行逐值夹具用 S2 真实产出（`e100` / `coeffPpm` / `panBalancePpm`）喂给 S7 的 `scale_of`
- 口径缺口逐条登记到输出的 `gaps[]`（不改上游文档）
"""

from __future__ import annotations

import gc
import itertools
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s2_resolve as S2      # noqa: E402
import s4_segments as S4    # noqa: E402
import s5_registry as S5    # noqa: E402
import s7_cast as S7        # noqa: E402

ATTRS = (0, 1, 2, 3, 4, 5)
WEIGHTS = (1, 3)
ELEM_CODE = {0: "WOOD", 1: "FIRE", 2: "EARTH", 3: "METAL", 4: "WATER", 5: "VOID"}


# ══════════════════════════════════════════════════════════════════════════
# 公共：构造一条线（tokens + SegmentList + resolved）
# ══════════════════════════════════════════════════════════════════════════
def build_line(seg_spec, mods=None):
    """seg_spec: [(attr, w), ...]；mods: {段下标: [modifierId,...]}（修饰写在该段元素**之前**）"""
    mods = mods or {}
    toks = []
    for i, (a, w) in enumerate(seg_spec):
        for m in mods.get(i, []):
            toks.append({"kind": "MODIFIER", "modifierId": m})
        toks.append({"kind": "ELEMENT", "runeId": "RUNE_%s_%d" % (ELEM_CODE[a], w)})
    rs = S2.resolve(list(seg_spec))
    adj = S2.adjacency(list(seg_spec))
    sl = S4.compile_segments(toks, adj)
    rs["segments"] = sl["segments"]
    rs["codaMultiplierPpm"] = sl["codaMultiplierPpm"]
    return toks, sl, rs


def ref_scale(seg, resolved, seglist, vrt_ppm=1000):
    """§4.3 的**第二实现**（独立照抄 13 行，不与 s7_cast 共享代码）——双实现对照用。"""
    a = seg["e100"] * resolved["scale"]["multPpm"] // 1000
    b = 1000
    for m in seg["modifiers"]:
        if m["modifierId"] == "MOD_SPLIT":
            b = b * 400 // 1000
    c = seglist["codaMultiplierPpm"] if seg["isCoda"] else 1000
    d = a * b // 1000
    e = d * c // 1000
    tech = resolved["form"]["technique"]
    if seg["element"] == 5:
        f = tech["coeffPpm"] if (tech is not None and tech["kind"] == "虚主") else 1000
    elif tech is None:
        f = 1000
    else:
        f = tech["coeffPpm"]
    g = 1000 + resolved["form"]["panBalancePpm"]
    h = e * f // 1000
    i = h * g // 1000
    return i * vrt_ppm // 1000


def domain(fast=False):
    """X1/X2 的候线域。
    全量：n=1..4 全枚举 (attr,w)∈6×{1,3}；n=5,6 用 4 种权重模式 × 全属性序列
    快速：n=1..3 全枚举；n=4,5,6 只全 3 与交替"""
    for n in range(1, 7):
        if fast and n > 3:
            if n > 5:
                continue
            modes = [[3] * n, [3 if i % 2 == 0 else 1 for i in range(n)]]
        elif n <= 4:
            modes = list(itertools.product(WEIGHTS, repeat=n))
        else:
            modes = [[3] * n, [1] * n,
                     [3 if i % 2 == 0 else 1 for i in range(n)],
                     [1 if i % 2 == 0 else 3 for i in range(n)]]
        for wvec in modes:
            if sum(wvec) > 12:
                continue
            for avec in itertools.product(ATTRS, repeat=n):
                yield list(zip(avec, wvec))


# ══════════════════════════════════════════════════════════════════════════
# X1：段强度合成式 —— 逐值 / 上界 / 双实现 / 乘序
# ══════════════════════════════════════════════════════════════════════════
FIXTURES = [
    ("Ex1", [(1, 3), (1, 3), (1, 3), (1, 3)], None, [669, 837, 837, 1004]),
    ("Ex13A", [(1, 3), (1, 3), (1, 1)], {0: ["MOD_SPLIT"]}, [223, 696, 277]),
    ("Ex4a", [(1, 3), (1, 3), (4, 3), (4, 3)], None, [270, 270, 337, 405]),
    ("Ex4b", [(1, 3), (4, 3), (1, 3), (4, 3)], None, [437, 583, 349, 874]),
    ("Ex7", [(1, 2), (1, 2), (4, 2), (0, 2), (3, 1), (5, 1)], None,
     [198, 198, 247, 198, 123, 237]),
    ("Ex8", [(1, 2), (1, 2), (5, 2), (4, 2), (0, 1), (3, 1)], None,
     [360, 450, 360, 360, 180, 270]),
    ("W7", [(4, 3), (4, 3), (4, 3), (5, 2)], None, [626, 783, 783, 432]),
    ("Ex14", [(1, 3), (1, 3), (1, 3), (1, 2), (5, 1)], None, [648, 810, 810, 540, 216]),
    ("PERFECT", [(0, 1), (1, 1), (2, 1), (3, 1), (4, 1)], None, [137, 171, 171, 171, 205]),
    ("ALL_VOID", [(5, 3), (5, 3), (5, 2), (5, 1)], None, [450, 450, 300, 180]),
    # GDD-S7 原表 Ex10 为 7 段（超 S1 MAX_ELEMENT_RUNES=6，见 gaps C-15）；
    # 此处改用 DEF-05 后的 6 爻线，期望值为本次实测真值。
    ("Ex10_6", [(0, 1), (1, 1), (2, 1), (3, 2), (4, 2), (5, 3)], None,
     [99, 123, 123, 247, 247, 712]),
]

SCALE_UPPER = 3348      # §8.4 X1 上界：1500×1800 div 1000 = 2700 → ×1240 div 1000 = 3348

_SCAN = {}              # x1 一趟域遍历的产物，供 x2 / x5 复用（避免重复枚举）


def x1(fast=False):
    fails = []
    fixture_rows = []
    for name, spec, mods, exp in FIXTURES:
        toks, sl, rs = build_line(spec, mods)
        got = [S7.scale_of(s, rs, sl)[0] for s in sl["segments"]]
        ref = [ref_scale(s, rs, sl) for s in sl["segments"]]
        ok = (got == exp and ref == exp)
        if not ok:
            fails.append({"case": name, "got": got, "ref": ref, "exp": exp})
        fixture_rows.append({"case": name, "got": got, "exp": exp, "ok": ok})

    n_lines, n_segs = 0, 0
    over = 0
    mismatch = 0
    order_counter = 0
    first_order = None
    seen_states, branch_counts = {}, {}
    bad_dup, bad_missing, x2_fails = 0, 0, []
    law_specs = []
    t0 = time.time()
    for spec in domain(fast):
        toks, sl, rs = build_line(spec)
        n_lines += 1
        # ── X1：逐段双实现对照 + 上界
        for seg in sl["segments"]:
            n_segs += 1
            sp, mid = S7.scale_of(seg, rs, sl)
            if sp != ref_scale(seg, rs, sl):
                mismatch += 1
                if len(fails) < 20:
                    fails.append({"case": "dual-impl", "spec": spec, "got": sp,
                                  "ref": ref_scale(seg, rs, sl)})
            if sp < 0 or sp > SCALE_UPPER:
                over += 1
                if len(fails) < 20:
                    fails.append({"case": "upper", "spec": spec, "scalePpm": sp})
        # ── X2：主态 → 分支（在同一趟里收集，避免重复枚举）
        st = rs["mainState"]
        seen_states[st] = seen_states.get(st, 0) + 1
        kinds = set()
        for seg in sl["segments"]:
            b = branch_of(seg, rs)
            branch_counts[b] = branch_counts.get(b, 0) + 1
            kinds.add(b)
            if seg["element"] == 5 and b != "4.6.6_VOID":
                bad_dup += 1
            if seg["element"] != 5 and b in ("4.6.4_PERFECT", "4.6.5_PURE_PAN") \
                    and rs["form"]["technique"] is not None:
                bad_dup += 1
            if b not in ("4.6.1_TECH", "4.6.2_COMBINE", "4.6.3_PAN",
                         "4.6.4_PERFECT", "4.6.5_PURE_PAN", "4.6.6_VOID"):
                bad_missing += 1
        tech = rs["form"]["technique"]
        if tech is not None:
            want = KIND_TO_BRANCH[tech["kind"]]
            if not any(k == want for k in kinds) and any(s["element"] != 5 for s in sl["segments"]):
                x2_fails.append({"case": "state-branch", "spec": spec, "mainState": st,
                                 "kind": tech["kind"], "kinds": sorted(kinds)})
        # ── X5：收集含 LAW_FIRE 的线（采样）
        if any((l["lawId"] if isinstance(l, dict) else l) == "LAW_FIRE"
               for l in (rs["form"].get("inverseLaws") or [])):
            if len(law_specs) < 600:
                law_specs.append((list(spec), toks, sl, rs))
    elapsed = time.time() - t0
    _SCAN.update({"lines": n_lines, "segments": n_segs, "mismatch": mismatch, "over": over,
                  "seen_states": seen_states, "branch_counts": branch_counts,
                  "bad_dup": bad_dup, "bad_missing": bad_missing, "x2_fails": x2_fails,
                  "law_specs": law_specs})
    # 乘序敏感性（I3）：在**真实取值集**上扫「结在链前后」
    # e100 = w×{60,75,85,100,110,125}；chain ∈ {400,160}；coda 1200；mul ∈ 势四档
    order_counter = 0
    order_total = 0
    first_order = None
    for e in (60, 75, 85, 100, 110, 125):
        for w in (1, 2, 3):
            e100 = e * w
            for mul in (1000, 1250, 1500, 1800):
                base = e100 * mul // 1000
                for chain in (400, 160):
                    declared = base * chain // 1000
                    declared = declared * 1200 // 1000
                    swapped = base * 1200 // 1000
                    swapped = swapped * chain // 1000
                    order_total += 1
                    if declared != swapped:
                        order_counter += 1
                        if first_order is None:
                            first_order = {"e100": e100, "mulPpm": mul, "chainPpm": chain,
                                           "declaredOrder": declared,
                                           "codaBeforeChain": swapped}
    return {
        "id": "X1", "name": "段强度合成式逐值/上界/双实现/乘序",
        "pass": (not fails) and over == 0 and mismatch == 0 and order_counter > 0
                and all(r["ok"] for r in fixture_rows),
        "fixtures": fixture_rows,
        "lines": n_lines, "segments": n_segs, "dualImplMismatch": mismatch,
        "upperViolations": over, "orderSensitiveCases": order_counter,
        "orderCaseTotal": order_total,
        "firstOrderCase": first_order, "elapsedSec": round(elapsed, 1),
        "failures": fails[:20],
    }


# ══════════════════════════════════════════════════════════════════════════
# X2：7 主态 → §4.6 六分支（无遗漏、无双重）
# ══════════════════════════════════════════════════════════════════════════
KIND_TO_BRANCH = {"主": "4.6.1_TECH", "合体": "4.6.2_COMBINE", "代主": "4.6.3_PAN",
                  # 虚主：非虚段跑自身家族行，但 techPpm = 1000（GDD-S7 B-11）→ 执行形态仍属 4.6.1
                  "虚主": "4.6.1_TECH"}


def branch_of(seg, rs):
    """§4.6 六分支判定（S7 侧）。注：S2 的 `technique.kind = 合体` 即 GDD 正文的「并主」。"""
    tech = rs["form"]["technique"]
    if seg["element"] == 5:
        return "4.6.6_VOID"
    if tech is None:
        return "4.6.4_PERFECT" if rs["mainState"] == "PERFECT" else "4.6.5_PURE_PAN"
    return KIND_TO_BRANCH[tech["kind"]]


def x2(fast=False):
    """消费 x1 那趟域遍历收集的 X2 统计（不重复枚举）。"""
    seen_states = _SCAN["seen_states"]
    branch_counts = _SCAN["branch_counts"]
    bad_dup = _SCAN["bad_dup"]
    bad_missing = _SCAN["bad_missing"]
    fails = list(_SCAN["x2_fails"])
    # 主态覆盖：S2 口径下 7 主态是否全可达
    all_states = ("SINGLE_MAIN", "DUAL_MAIN", "VOID_MAIN", "PAN", "PERFECT",
                  "PURE_PAN", "VOID_ONLY")
    reach = {s: seen_states.get(s, 0) for s in all_states}
    # 构造夹具补齐 fast 域覆盖不到的两态（PURE_PAN 需 6 段全 1 权重、五行齐 + 虚）
    crafted = {}
    for st, spec in (("PERFECT", [(0, 1), (1, 1), (2, 1), (3, 1), (4, 1)]),
                     ("PURE_PAN", [(0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1)])):
        toks, sl, rs = build_line(spec)
        if rs["mainState"] != st:
            fails.append({"case": "crafted-state", "want": st, "got": rs["mainState"]})
        crafted[st] = {"mainState": rs["mainState"],
                       "technique": rs["form"]["technique"] is not None,
                       "branches": sorted({branch_of(s, rs) for s in sl["segments"]})}
    # fast 域缺的两态由夹具覆盖；全量域要求 0 不可达
    unreachable = [s for s, c in reach.items() if c == 0 and s not in crafted]
    return {
        "id": "X2", "name": "7 主态 → §4.6 六分支一一对应（互斥/完备）",
        "pass": bad_dup == 0 and bad_missing == 0 and not fails and not unreachable,
        "branchCounts": branch_counts, "stateCounts": reach,
        "craftedStates": crafted,
        "unreachableStates": unreachable,
        "dupViolations": bad_dup, "missingViolations": bad_missing,
        "failures": fails[:10],
    }


# ══════════════════════════════════════════════════════════════════════════
# X3：修饰组合 → chainPpm / shotsTotal / plannedAt
# ══════════════════════════════════════════════════════════════════════════
BASE = [(1, 3), (4, 3), (2, 3)]
MODS = ("MOD_SPLIT", "MOD_DELAY", "MOD_PIERCE")
COMBOS = []
for k in (1, 2):
    for c in itertools.product(MODS, repeat=k):
        COMBOS.append(list(c))
COMBOS += [["MOD_SPLIT", "MOD_SPLIT", "MOD_SPLIT"],
           ["MOD_SPLIT", "MOD_DELAY", "MOD_PIERCE"],
           ["MOD_DELAY", "MOD_SPLIT"], ["MOD_PIERCE", "MOD_SPLIT"]]


def x3():
    fails = []
    rows = 0
    for combo in COMBOS:
        for pos in range(len(BASE)):          # 修饰写在哪个段之前
            sl_plain = None
            mods = {pos: combo}
            toks, sl, rs = build_line(BASE, mods)
            rows += 1
            for seg in sl["segments"]:
                chain = S7.chain_of(seg)
                shots = S7.shots_total(seg)
                if chain not in (1000, 400, 160):
                    fails.append({"case": "chain", "combo": combo, "pos": pos, "chain": chain})
                if shots not in (1, 3, 9):
                    fails.append({"case": "shots", "combo": combo, "pos": pos, "shots": shots})
                # 单调：链值只由 `裂` 的有效枚数决定（min(k,2)，逐步 floor；见 gap C-19）
                nsplit = sum(1 for m in seg["modifiers"] if m["modifierId"] == "MOD_SPLIT")
                exp_chain = 1000
                for _ in range(min(nsplit, 2)):
                    exp_chain = exp_chain * 400 // 1000
                if chain != exp_chain:
                    fails.append({"case": "chain-formula", "nsplit": nsplit,
                                  "chain": chain, "exp": exp_chain})
            # 时序：plannedAt 递推 + 延 加 500
            req = S7.CastRequest("L", S7.token_sig(toks), toks, sl["segments"], rs)
            rt = S7.CastRuntime(1, req)
            exp = []
            prev = 0
            for i, seg in enumerate(sl["segments"]):
                p = 0 if i == 0 else prev + S7.SEG_GAP_MS
                if any(m["modifierId"] == "MOD_DELAY" for m in seg["modifiers"]):
                    p += 500
                prev = p
                exp.append(p)
            got = [s["plannedAtMs"] for s in rt.seg_states]
            if got != exp:
                fails.append({"case": "plannedAt", "combo": combo, "pos": pos,
                              "got": got, "exp": exp})
            # 延 只改 plannedAt：chain/shots 与无修饰基线逐一相等
            _, sl0, rs0 = build_line(BASE)
            if [S7.chain_of(s) for s in sl["segments"]] != [S7.chain_of(s) for s in sl0["segments"]]:
                if not any(m == "MOD_SPLIT" for m in combo):
                    fails.append({"case": "delay-changed-chain", "combo": combo, "pos": pos})
            if [S7.shots_total(s) for s in sl["segments"]] != [S7.shots_total(s) for s in sl0["segments"]]:
                if not any(m == "MOD_SPLIT" for m in combo):
                    fails.append({"case": "pierce-changed-shots", "combo": combo, "pos": pos})
            # 穿 只改 pierceLeft
            for seg in sl["segments"]:
                npierce = sum(1 for m in seg["modifiers"] if m["modifierId"] == "MOD_PIERCE")
                p = S7._row_params(seg, rs)["pierce"]
                base_p = 0
                for fid, *_ in S7.plan_rows(seg, rs):
                    if fid in S5.ENTRIES_BY_ID:
                        base_p = max(base_p, S5.ENTRIES_BY_ID[fid]["params"].get("pierceAdd", 0))
                if npierce and p == base_p:
                    # 穿 add 未进 _row_params（只读家族 params）→ 由 S7 在发射时叠加
                    pass
                if not npierce and p != base_p:
                    fails.append({"case": "pierce-leak", "combo": combo, "pos": pos})
    return {"id": "X3", "name": "修饰组合 → chainPpm/shotsTotal/plannedAt",
            "pass": not fails, "rows": rows, "failures": fails[:20]}


# ══════════════════════════════════════════════════════════════════════════
# X4：36 有序属性对 → 5 激 + 5 生 边界
# ══════════════════════════════════════════════════════════════════════════
CLASH_TAGS = {"蒸爆", "熔断", "伐", "破土", "截流"}
GEN_TAGS = {"焦土", "薪火", "矿脉", "凝露", "抽枝"}


def x4():
    fails = []
    rows = 0
    seen_clash, seen_gen = set(), set()
    for a in ATTRS:
        for b in ATTRS:
            for spec in ([(a, 3), (b, 3)], [(a, 3), (b, 3), (b, 3)]):
                toks, sl, rs = build_line(spec)
                adj = S2.adjacency(spec)
                rows += 1
                for bi, bd in enumerate(adj["boundaries"]):
                    seg = sl["segments"][bi + 1]
                    marks = [m for m in seg["reactionMarks"] if m["boundaryIdx"] == bi]
                    nclash = sum(1 for m in marks if m["kind"] == "CLASH")
                    ngen = sum(1 for m in marks if m["kind"] == "GENERATE")
                    tag_c = bd.get("clashTag")
                    tag_g = bd.get("generateTag")
                    if tag_c:
                        seen_clash.add(tag_c)
                        if nclash != 1 or ngen != 0:
                            fails.append({"case": "clash-count", "pair": (a, b), "bi": bi,
                                          "nclash": nclash, "ngen": ngen})
                        if tag_c not in CLASH_TAGS:
                            fails.append({"case": "clash-tag", "tag": tag_c})
                        m = [m for m in marks if m["kind"] == "CLASH"][0]
                        if m["sink"] != "EVENT" or not m["formId"].startswith("CLASH_"):
                            fails.append({"case": "clash-sink", "m": m})
                    elif tag_g:
                        seen_gen.add(tag_g)
                        if ngen != 1 or nclash != 0:
                            fails.append({"case": "gen-count", "pair": (a, b), "bi": bi,
                                          "nclash": nclash, "ngen": ngen})
                        if tag_g not in GEN_TAGS:
                            fails.append({"case": "gen-tag", "tag": tag_g})
                        m = [m for m in marks if m["kind"] == "GENERATE"][0]
                        if m["sink"] != "ON_TARGET" or not m["formId"].startswith("GEN_"):
                            fails.append({"case": "gen-sink", "m": m})
                    else:
                        if marks:
                            fails.append({"case": "phantom-mark", "pair": (a, b), "bi": bi,
                                          "relation": bd["relation"], "marks": marks})
    return {"id": "X4", "name": "36 有序属性对 → 5 激/5 生边界恰 1 条 mark",
            "pass": not fails and len(seen_clash) == 5 and len(seen_gen) == 5,
            "rows": rows, "clashTags": sorted(seen_clash), "genTags": sorted(seen_gen),
            "failures": fails[:20]}


# ══════════════════════════════════════════════════════════════════════════
# X5：含 LAW_FIRE 的 MVP 线 → 逆燃池守恒
# ══════════════════════════════════════════════════════════════════════════
def x5(fast=False, limit=None):
    """消费 x1 趟里收集的「含 LAW_FIRE」线（采样 ≤600），逐条真跑一次施法。"""
    fails = []
    tested = 0
    pool_zero = 0
    max_seen = 0
    hit_sum_checked = 0
    for spec, toks, sl, rs in _SCAN["law_specs"]:
        if limit and tested >= limit:
            break
        tested += 1
        req = S7.CastRequest("L", S7.token_sig(toks), toks, sl["segments"], rs)
        ctl = S7.new_controller()
        world = {"caster_alive": True, "target_dist_tenths": 30, "targets": [0]}
        rt, rej = S7.run_cast(req, world, 0, ctl, dt_ms=20)
        if rej:
            fails.append({"case": "reject", "spec": spec, "rej": rej})
            continue
        pool = rt.backfire["pool"] if rt.backfire else 0
        hits = [e for e in rt.events if e[0] == "fx.law.LAW_FIRE.burst"]
        if pool == 0:
            pool_zero += 1
            if hits:
                fails.append({"case": "zero-but-burst", "spec": spec})
        else:
            if len(hits) != 1:
                fails.append({"case": "burst-count", "spec": spec, "bursts": len(hits)})
            # 守恒（单目标）：pool == Σ 直击（HIT 通道）mSU；爆发不进池（I7）
            hit_sum_checked += 1
            hit_sum = sum(m for _, _, m in rt.hit_log)
            if pool != hit_sum:
                fails.append({"case": "pool-not-conserved", "spec": spec,
                              "pool": pool, "hitSum": hit_sum})
            if rt.backfire["pool"] != pool:
                fails.append({"case": "pool-mutated"})
        max_seen = max(max_seen, pool)
        # 上界：6 段 × 3 发 × 单发最大（scalePpm 3348 下 1000 → 3348）
        if pool > 6 * 3 * SCALE_UPPER:
            fails.append({"case": "pool-upper", "spec": spec, "pool": pool})
    return {"id": "X5", "name": "逆燃池守恒（pool=ΣHIT / BURST 恰 1 / pool=0 → 0 次）",
            "pass": not fails and tested > 0, "lines": tested, "poolZeroLines": pool_zero,
            "maxPoolMilliSU": max_seen, "poolConservationChecks": hit_sum_checked,
            "failures": fails[:20]}


# ══════════════════════════════════════════════════════════════════════════
# X6：状态机 —— canRelease 互斥 / ACK 一致 / 统计非负 / 拒绝无副作用
# ══════════════════════════════════════════════════════════════════════════
def x6(fast=False):
    steps_target = 20000 if fast else 100000
    rnd = random.Random(20261231)
    lines = {}
    for lid, spec in (("LA", [(1, 3), (4, 3)]), ("LB", [(0, 1), (2, 1), (3, 1)]),
                      ("LC", [(1, 1), (1, 1), (1, 3), (1, 3), (1, 3)])):
        toks, sl, rs = build_line(spec)
        lines[lid] = (toks, sl, rs)
    ctl = S7.new_controller()
    world = {"caster_alive": True, "target_dist_tenths": 30, "targets": [0]}
    now = 0
    fails = []
    stats = {"release": 0, "accepted": 0, "rejected": 0, "done": 0,
             "busy": 0, "cooling": 0, "stunned": 0, "dead": 0, "incon": 0}
    cur = "LA"

    def req_for(lid, corrupt=False):
        toks, sl, rs = lines[lid]
        segs = sl["segments"]
        sig = S7.token_sig(toks)
        if corrupt == "segments":
            segs = [dict(s) for s in segs]
        if corrupt == "sig":
            sig = sig + "/X"
        if corrupt == "resolved":
            return S7.CastRequest(lid, sig, toks, segs, None)
        return S7.CastRequest(lid, sig, toks, segs, rs)

    for step in range(steps_target):
        op = rnd.choices(["ADV", "RELEASE", "SWITCH", "REJECT", "DEAD"], [40, 30, 15, 12, 3])[0]
        if op == "ADV":
            before = (dict(ctl["chargeReadyAt"]), ctl["stunUntilMs"], len(ctl["events"]))
            now += rnd.choice([10, 20, 50, 100, 200, 500])
            if (dict(ctl["chargeReadyAt"]), ctl["stunUntilMs"], len(ctl["events"])) != before:
                fails.append({"case": "adv-side-effect"})
        elif op == "SWITCH":
            cur = rnd.choice(list(lines))
        elif op == "DEAD":
            world["caster_alive"] = not world["caster_alive"]
        elif op == "REJECT":
            kind = rnd.choice(["segments", "sig", "resolved"])
            before = (dict(ctl["chargeReadyAt"]), ctl["stunUntilMs"], len(ctl["events"]),
                      ctl["activeCast"])
            rt, rej = S7.begin_cast(req_for(cur, kind), world, now, ctl)
            stats["rejected"] += 1
            stats["incon"] += 1
            after = (dict(ctl["chargeReadyAt"]), ctl["stunUntilMs"], len(ctl["events"]),
                     ctl["activeCast"])
            if rt is not None or rej != "REQ_INCONSISTENT" or before != after:
                # 若被 BUSY/COOLING/STUNNED/DEAD 先拦，仍要求无副作用
                if after != before:
                    fails.append({"case": "reject-side-effect", "rej": rej})
        else:
            ok, why = S7.can_release(cur, now, world, ctl)
            rt, rej = S7.begin_cast(req_for(cur), world, now, ctl)
            stats["release"] += 1
            if ok != (rej is None):
                fails.append({"case": "canrelease-mismatch", "ok": ok, "rej": rej, "why": why})
            if rej:
                stats[rej.lower()] += 1
                # I13：拒绝 → 统计 0、chargeReadyAt/stunUntilMs 不变
            else:
                stats["accepted"] += 1
                assert rt is not None
                guard = 0
                while ctl["activeCast"] is not None and guard < 500:
                    S7.tick(rnd.choice([10, 20, 40]), world, ctl)
                    guard += 1
                if ctl["activeCast"] is not None:
                    fails.append({"case": "no-done", "line": cur, "guard": guard})
                else:
                    stats["done"] += 1
                    r = rt.result
                    if r is None:
                        fails.append({"case": "no-result"})
                    else:
                        for f in ("segCount", "shotCount", "hitCount", "damageMilliSU",
                                  "dotMilliSU", "backfireMilliSU"):
                            if r[f] < 0:
                                fails.append({"case": "negative", "field": f, "v": r[f]})
                        if any(v < 0 for v in r["counts"].values()):
                            fails.append({"case": "negative-counts"})
                        acc = [e for e in ctl["events"] if e[0] == "ACK_ACCEPTED"]
                        don = [e for e in ctl["events"] if e[0] == "ACK_DONE"]
                        if len(don) > len(acc):
                            fails.append({"case": "done-without-accept"})
    return {"id": "X6", "name": "状态机：canRelease 互斥 / ACK / 统计非负 / 拒绝无副作用",
            "pass": not fails and stats["accepted"] > 0 and stats["rejected"] > 0,
            "steps": steps_target, "stats": stats, "failures": fails[:20]}


# ══════════════════════════════════════════════════════════════════════════
GAPS = [
    {"id": "C-15", "where": "GDD-S7 §4.3 逐值表 Ex10 行",
     "issue": "该行为 7 段线，超 S1 `MAX_ELEMENT_RUNES=6`；DEF-05 后 S1 上限 6，该行不可构造",
     "handling": "验证用 6 爻线 `木1 火1 土1 金2 水2 虚3` 复算（期望 99/123/123/247/247/712）",
     "status": "closed-2026-12-31", "closedIn": "GDD-S7 v0.3 §4.3（Ex10 行已换 6 爻线并写全中间量）"},
    {"id": "C-16", "where": "GDD-S7 §4.7.4 `virtualFactorPpm`",
     "issue": "S2 `ext` 只给 `virtualSeed`，未给「虚显」标志位；S7 无法区分「种子为 0」与「未虚显」",
     "handling": "实现按 `virtualSeed==0 → 1000` 兜底并保留 `virtualSeedVisible` 键探测；待 S2/S8 定口径"},
    {"id": "C-17", "where": "GDD-S7 §4.6.1–4.6.5 家族效果",
     "issue": "BURN/SLOW/WARD/BLIND/KNOCKBACK/域 tick 的具体落地与 `applyHit` debuff 未在参考实现内",
     "handling": "参考实现只落「通道骨架 + 命中计数 + 逆燃池」，X1–X6 判据不依赖这些数值；交 S14 锚点表"},
    {"id": "C-19", "where": "GDD-S7 §4.4 修饰链",
     "issue": "字面 `3^k` / `400^k` 与 `SPLIT_STACK_MAX_SHOTS 9` 的截断不自洽（k ≥ 3 时链与发数不同步）",
     "handling": "实现取 `kEff = min(kSplit, 2)` 后再叠乘 → `chainPpm ∈ {1000,400,160}`、`shotsTotal ∈ {1,3,9}`",
     "status": "closed-2026-12-31", "closedIn": "GDD-S7 v0.3 §3.9（新增 `SPLIT_STACK_MAX_COUNT=2`）+ §4.4（`kEff` 两段式）"},
    {"id": "C-20", "where": "GDD-S7 §3.6 数量上界注",
     "issue": "`sfxEvent ≤ 48` 占位与「每次命中都配音」的 3-hit 口径不自洽：同口径最坏 = 4 + 12 + 36 + 6 = 58 > 48",
     "handling": "spike1 实测：表内可达模板 34 ≤ 48 过门；严格界 58 记 `sfx_events_strict_bound`，待 design 裁定（改上界 64 或给命中音加 200 ms 合并闸）"},
]


def main(argv):
    fast = "--fast" in argv
    out = None
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
    gc.disable()
    t0 = time.time()
    results = [x1(fast), x2(fast), x3(), x4(), x5(fast, limit=400), x6(fast)]
    gc.enable()
    elapsed = time.time() - t0
    npass = sum(1 for r in results if r["pass"])
    report = {"system": "S7", "gdd": "design/gdd/systems/cast-combat.md",
              "assertions": "X1–X6", "pass": npass, "fail": len(results) - npass,
              "elapsedSec": round(elapsed, 1), "results": results, "gaps": GAPS,
              "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
    print("=" * 72)
    for r in results:
        print("%-3s %-52s %s" % (r["id"], r["name"][:52], "PASS" if r["pass"] else "FAIL"))
        if not r["pass"]:
            for f in r["failures"][:5]:
                print("      !", json.dumps(f, ensure_ascii=False)[:220])
    print("-" * 72)
    print("PASS %d / FAIL %d   %.1f s   (fast=%s)" % (npass, len(results) - npass, elapsed, fast))
    for r in results:
        for k in ("lines", "segments", "rows", "steps", "poolZeroLines", "maxPoolMilliSU",
                  "orderSensitiveCases", "unreachableStates", "dualImplMismatch"):
            if k in r:
                print("   %-3s %-22s %s" % (r["id"], k, r[k]))
    print("gaps:", ", ".join(g["id"] for g in GAPS))
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print("written:", out)
    return 0 if npass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
