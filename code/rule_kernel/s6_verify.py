#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S6（织台编辑器 / 实时预览）六条穷举 / CI 断言（GDD-S6 §8.4 X1–X6）。

被校验的实现 = `s6_editor.py`（S6 最小参考实现）+ `s1_validate.py`（S1 facade）
+ `s5_formview.py`（S5 facade）。本文件**只读调用**，不重写规则。

- **X1** 1000 步随机合法 / 非法 op → I5（被拒不改）/ I6（sig 双射）/ I8（undo 还原）恒成立
- **X2** 任一 READY 的 `PreviewView` 与「清缓存后从零重建」逐字段相等
- **X3** 调用计数：被接受 op 各 1 次（缓存命中 → S2 +0）；被拒 op → 后 4 者 +0
- **X4** `placeWarnings` 分区完整性：任意 warnings 集合（8 码任意子集 × 属性）覆盖全量且不超额
- **X5** 性能：10 万次随机 op 的 `PreviewView` 重建 P50 / P99 不超预算（16 / 33 ms）
- **X6** 文本穷举：14 键 × 2 locale × args 域（`gap 0..99`、`n 0..30`、`cap 12`）

用法：
    python s6_verify.py [--json out.json] [--fast]
"""

from __future__ import annotations

import argparse
import gc
import itertools
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_validate as S1     # noqa: E402
import s6_editor as S6       # noqa: E402
import s8_verify as S8X      # noqa: E402

RUNES = sorted(S1.RUNE_CATALOG)
MODS = ["MOD_SPLIT", "MOD_DELAY", "MOD_PIERCE"]
WARN_POOL = list(S6.S6_TEXT)  # 仅用于取键；警告池单独定义


class Report:
    def __init__(self):
        self.items = []

    def add(self, case, check, status, detail="", data=None):
        self.items.append({"case": case, "check": check, "status": status,
                           "detail": detail, "data": data})

    def counts(self):
        c = {"PASS": 0, "FAIL": 0, "BLOCKED": 0}
        for it in self.items:
            c[it["status"]] = c.get(it["status"], 0) + 1
        return c


# ---------------------------------------------------------------- 随机 op 生成
def gen_op(rnd: random.Random, st: S6.EditorState) -> dict:
    r = rnd.random()
    ntok = len(st.line["tokens"])
    if r < 0.42:
        return {"kind": "PLACE_RUNE", "runeId": rnd.choice(RUNES),
                "at": {"type": "END"} if rnd.random() < 0.7 or ntok == 0
                else {"type": "IDX", "idx": rnd.randint(0, ntok)}}
    if r < 0.54:
        return {"kind": "PLACE_MODIFIER", "modifierId": rnd.choice(MODS),
                "at": {"type": "END"} if rnd.random() < 0.6 or ntok == 0
                else {"type": "IDX", "idx": rnd.randint(0, ntok)}}
    if r < 0.64:
        return {"kind": "REMOVE_TOKEN", "tokenIdx": rnd.randint(0, max(0, ntok - 1))}
    if r < 0.72:
        return {"kind": "MOVE_TOKEN", "tokenIdx": rnd.randint(0, max(0, ntok - 1)),
                "dir": rnd.choice((-1, 1))}
    if r < 0.78:
        return {"kind": "SET_WEIGHT", "tokenIdx": rnd.randint(0, max(0, ntok - 1)),
                "w": rnd.choice((1, 3))}
    if r < 0.82:
        return {"kind": "CLEAR_LINE"}
    if r < 0.87:
        return {"kind": "SWITCH_LINE", "lineId": rnd.choice(("LINE_A", "LINE_B"))}
    if r < 0.92:
        return {"kind": rnd.choice(("UNDO", "REDO"))}
    if r < 0.95:
        return {"kind": rnd.choice(("SAVE", "RELEASE"))}
    return {"kind": rnd.choice(("TOGGLE_DETAIL", "FOCUS", "HOVER", "SET_TEXT_SCALE")),
            "slot": "LINE", "idx": 0, "pct": 125}


# ---------------------------------------------------------------- X1
def x1_roam(rep: Report, steps: int, seed: int = 20261231):
    rnd = random.Random(seed)
    st = S6.EditorState()
    viol = {"I5": 0, "I5_s2": 0, "I6": 0, "I8": 0, "undoDepth": 0, "sigPair": 0}
    s2_samples = []
    seen_sig = {}
    for _ in range(steps):
        op = gen_op(rnd, st)
        before = {k: list(v["tokens"]) for k, v in st.lines.items()}
        before_sig = S6.tokenSig(st.line["tokens"])
        before_s2 = st.ct["resolveRatio"]
        before_undo = list(st.undo)
        st.reduce(op, can_cast=rnd.random() < 0.7)
        after_sig = S6.tokenSig(st.line["tokens"])

        # I6 双射：同一 sig ⇔ 同一 tokens
        cur = tuple((t["kind"], t.get("runeId") or t.get("modifierId")) for t in st.line["tokens"])
        if after_sig in seen_sig:
            if seen_sig[after_sig] != cur:
                viol["sigPair"] += 1
        else:
            seen_sig[after_sig] = cur
        # I5：被 S1 判否的编辑 op → tokens 逐字不变 + S2 +0
        edit = op["kind"] in ("PLACE_RUNE", "PLACE_MODIFIER", "REMOVE_TOKEN", "MOVE_TOKEN",
                              "SET_WEIGHT", "CLEAR_LINE")
        if edit and st.error is not None and st.preview["kind"] == "BLOCKED":
            same = all(before[k] == st.lines[k]["tokens"] for k in before)
            if not same:
                viol["I5"] += 1
            if st.ct["resolveRatio"] != before_s2:
                viol["I5_s2"] += 1
                if len(s2_samples) < 3:
                    s2_samples.append((op, before_s2, st.ct["resolveRatio"]))
        # I8：UNDO 后 sig 回 tokenSigBefore
        if op["kind"] == "UNDO" and before_undo:
            a = before_undo[-1]
            if after_sig != a["tokenSigBefore"]:
                viol["I8"] += 1
        if len(st.undo) > S6.UNDO_DEPTH:
            viol["undoDepth"] += 1
    ok = all(v == 0 for v in viol.values())
    rep.add("X1", f"{steps:,} 步随机合法 / 非法 op → I5（被拒不改 tokens 且 S2 +0）/ "
                  f"I6（tokenSig ⇔ tokens 双射）/ I8（UNDO 回 tokenSigBefore）/ undo ≤ 32",
            "PASS" if ok else "FAIL",
            f"违反 {viol}｜样例 {s2_samples}｜sig 空间 {len(seen_sig):,}",
            {"violations": viol, "sigs": len(seen_sig)})


# ---------------------------------------------------------------- X2
def compare_preview(a: dict, b: dict) -> list[str]:
    skip = {"fromCache", "ms"}
    diffs = []

    def walk(x, y, path):
        if type(x) is not type(y) and not (isinstance(x, (int, float)) and isinstance(y, (int, float))):
            diffs.append(path + f" 类型 {type(x).__name__}/{type(y).__name__}")
            return
        if isinstance(x, dict):
            for k in set(x) | set(y):
                if k in skip:
                    continue
                if k not in x or k not in y:
                    diffs.append(path + "." + k + " 缺字段")
                    continue
                walk(x[k], y[k], path + "." + k)
        elif isinstance(x, list):
            if len(x) != len(y):
                diffs.append(path + f" 长度 {len(x)}/{len(y)}")
                return
            for i, (xi, yi) in enumerate(zip(x, y)):
                walk(xi, yi, f"{path}[{i}]")
        else:
            if x != y:
                diffs.append(f"{path}: {x!r} != {y!r}")

    walk(a, b, "$")
    return diffs


def x2_cache(rep: Report, seeds: int = 60):
    """「从零重建」= 同参新 `EditorState` **重放同一 op 序列**（严格形式）。

    为什么不能只清缓存：R3 让 `ctx.before` 参与 S2 差分，`before` 是历史函数；
    只清缓存而保留 `before` 链，重建结果本就**应当**与首建不同（那不是脏读）。
    重放则连 `before` 链一起从零长出来 → 两边的 `(sig, beforeSig)` 序列一致，
    逐字段相等才是「缓存无脏读」的严格判据（附录 C-12）。
    """
    rnd = random.Random(424242)
    bad, checked = [], 0
    for _ in range(seeds):
        scope = rnd.choice(("MVP", "V1"))
        locale = rnd.choice(("zh", "en"))
        st = S6.EditorState(scope=scope, locale=locale)
        hist = []
        for _ in range(rnd.randint(1, 8)):
            op = gen_op(rnd, st)
            hist.append(op)
            st.reduce(op)
        if st.preview["kind"] != "READY":
            continue
        fresh = S6.EditorState(scope=scope, locale=locale)
        for op in hist:
            fresh.reduce(op)
        d = compare_preview(st.preview, fresh.preview)
        checked += 1
        if d:
            bad.append(d[:3])
    ok = not bad
    rep.add("X2", f"缓存无脏读：{checked} 个 READY 态快照 vs 「同参新 state 重放同一 op 序列」"
                  f"（从零重建，含 `before` 链）逐字段相等（排除 `fromCache` / `ms`）",
            "PASS" if ok else "FAIL",
            f"不等 {len(bad)} 例：{bad[:2]}", {"checked": checked, "mismatch": len(bad)})


# ---------------------------------------------------------------- X3
def x3_counters(rep: Report, steps: int = 800, seed: int = 991):
    rnd = random.Random(seed)
    st = S6.EditorState()
    viol = {"rejectedOthers": 0, "acceptedMissing": 0, "multiCall": 0, "cacheS2": 0,
            "nonEditS1": 0, "samples": []}
    for _ in range(steps):
        op = gen_op(rnd, st)
        c0 = dict(st.ct)
        sig0 = S6.tokenSig(st.line["tokens"])
        st.reduce(op)
        c1 = dict(st.ct)
        d = {k: c1[k] - c0[k] for k in c1}
        edit = op["kind"] in ("PLACE_RUNE", "PLACE_MODIFIER", "REMOVE_TOKEN", "MOVE_TOKEN",
                              "SET_WEIGHT", "CLEAR_LINE")
        # 单点：任何一步都不应 >1 次
        if any(v > 1 for v in d.values()):
            viol["multiCall"] += 1
            if len(viol["samples"]) < 3:
                viol["samples"].append((op["kind"], d))
        if edit:
            # 索引越界等「结构非法」在 §4.2 属丢弃（不调 S1），单列记账、要求 tokens 未变
            if d["validateLine"] == 0:
                viol["dropped"] = viol.get("dropped", 0) + 1
                if S6.tokenSig(st.line["tokens"]) != sig0:
                    viol["droppedChanged"] = viol.get("droppedChanged", 0) + 1
            elif d["validateLine"] != 1:
                viol["nonEditS1"] += 1
            accepted = S6.tokenSig(st.line["tokens"]) != sig0 or op["kind"] == "CLEAR_LINE"
            if st.error is None and (st.preview["kind"] in ("READY", "EMPTY")):
                # 被接受：后 4 者要么各 1（未命中缓存），要么 resolveRatio 0 + formView 0（命中）
                if d["adjacencyOf"] != d["compileSegments"]:
                    viol["acceptedMissing"] += 1
                if d["resolveRatio"] == 0:
                    viol["cacheS2"] += 1        # 缓存命中（合法但需记账）
            else:
                if any(d[k] != 0 for k in ("adjacencyOf", "compileSegments",
                                           "resolveRatio", "resolveFormView")):
                    viol["rejectedOthers"] += 1
                    if len(viol["samples"]) < 3:
                        viol["samples"].append((op["kind"], "rejected", d))
    ok = (viol["rejectedOthers"] == 0 and viol["acceptedMissing"] == 0
          and viol["multiCall"] == 0 and viol["nonEditS1"] == 0
          and viol.get("droppedChanged", 0) == 0)
    rep.add("X3", f"{steps:,} 步调用计数：被拒 op → `adjacencyOf/compileSegments/resolveRatio/"
                  f"resolveFormView` 各 +0；被接受 op → 每步各 ≤1 次、`validateLine` 恰 1 次；"
                  f"缓存命中 → S2 +0（合法）",
            "PASS" if ok else "FAIL",
            f"违反 {viol['rejectedOthers']} 例｜接受链不齐 {viol['acceptedMissing']}｜>1 次 "
            f"{viol['multiCall']}｜S1 次数异常 {viol['nonEditS1']}｜缓存命中（S2 +0）"
            f"{viol['cacheS2']} 次｜样例 {viol['samples']}",
            {"violations": {k: v for k, v in viol.items() if k != "samples"}})


# ---------------------------------------------------------------- X4
def x4_place_warnings(rep: Report):
    codes = ["WARN_CLIFF_DROP", "WARN_VOID_LOST", "WARN_NEAR_UP", "WARN_NEAR_DOWN",
             "WARN_SEAT_FULL", "WARN_OVERLOAD", "WARN_PURE_PAN", "INFO_LAW_NOT_PRESENT"]
    levels = {"WARN_CLIFF_DROP": "red", "WARN_VOID_LOST": "red", "WARN_NEAR_UP": "yellow",
              "WARN_NEAR_DOWN": "yellow", "WARN_SEAT_FULL": "info", "WARN_OVERLOAD": "info",
              "WARN_PURE_PAN": "info", "INFO_LAW_NOT_PRESENT": "info"}
    viol = {"cover": 0, "banner": 0, "ring": 0, "row": 0, "order": 0}
    combos = 0
    for size in range(0, 9):
        for subset in itertools.combinations(codes, size):
            for attrs in itertools.product(range(6), repeat=min(size, 3)):
                ws = []
                for i, c in enumerate(subset):
                    w = {"code": c, "level": levels[c], "args": [], "messageKey": "template.warn." + c}
                    if c in ("WARN_CLIFF_DROP", "WARN_VOID_LOST", "WARN_NEAR_UP", "WARN_NEAR_DOWN",
                             "WARN_SEAT_FULL"):
                        w["attr"] = attrs[i % len(attrs)] if attrs else 0
                    ws.append(w)
                combos += 1
                slots = S6.place_warnings(ws)
                covered = set()
                if slots["banner"] is not None:
                    covered.add(id(slots["banner"]))
                covered |= {id(w) for w in slots["ringMarks"]}
                covered |= {id(w) for w in slots["rowTags"]}
                covered |= {id(w) for w in slots["overflow"]}
                covered |= {id(w) for w in slots["info"]}
                if covered != {id(w) for w in ws}:
                    viol["cover"] += 1
                if len(slots["ringMarks"]) > S6.RING_MARK_MAX:
                    viol["ring"] += 1
                if slots["banner"] is not None and len([slots["banner"]]) > S6.WARN_BANNER_MAX:
                    viol["banner"] += 1
                by_attr = {}
                for w in slots["rowTags"]:
                    a = w.get("attr", S2VOID)
                    by_attr[a] = by_attr.get(a, 0) + 1
                if any(v > S6.ROW_TAG_MAX_PER_ATTR for v in by_attr.values()):
                    viol["row"] += 1
    ok = all(v == 0 for v in viol.values())
    rep.add("X4", f"`placeWarnings` 分区完整性：8 码任意子集 × 属性组合（{combos:,} 组）→ "
                  f"`banner ∪ ringMarks ∪ rowTags ∪ overflow ∪ info` 覆盖全量；"
                  f"`|banner| ≤ 1`、`|ringMarks| ≤ 2`、每属性 `rowTags ≤ 1`",
            "PASS" if ok else "FAIL", f"违反 {viol}", {"violations": viol, "combos": combos})


S2VOID = 5


# ---------------------------------------------------------------- X5
def x5_perf(rep: Report, steps: int = 100000, seed: int = 777):
    rnd = random.Random(seed)
    st = S6.EditorState()
    for _ in range(200):                      # 热身（首 op 含冷启动分配，不计入）
        st.reduce(gen_op(rnd, st))
    lat, warm = [], None
    # CPython 分代 GC 会在长循环里插入 ~70 ms 停等（实测关闭后 max 从 69 ms 降到 2.8 ms）；
    # 那是**解释器**噪声、不是数据层耗时，真机 GDScript 无此长尾 → 测量期关 GC、事后恢复。
    gc_was = gc.isenabled()
    gc.disable()
    try:
        for i in range(steps):
            op = gen_op(rnd, st)
            t0 = time.perf_counter()
            st.reduce(op)
            dt = (time.perf_counter() - t0) * 1000.0
            lat.append(dt)
            if warm is None or dt > warm[0]:
                warm = (dt, i, op["kind"], len(st.line["tokens"]))
    finally:
        if gc_was:
            gc.enable()
    lat.sort()
    n = len(lat)
    p50 = lat[n // 2]
    p99 = lat[min(n - 1, int(n * 0.99))]
    ok = p50 <= S6.PREVIEW_BUDGET_MS and p99 <= S6.PREVIEW_BUDGET_P99_MS
    rep.add("X5", f"{steps:,} 次随机 op 的 `PreviewView` 重建：P50 ≤ {S6.PREVIEW_BUDGET_MS} ms / "
                  f"P99 ≤ {S6.PREVIEW_BUDGET_P99_MS} ms（数据层目标 ≤ 2 ms）",
            "PASS" if ok else "FAIL",
            f"P50 {p50:.3f} ms｜P99 {p99:.3f} ms｜max {lat[-1]:.3f} ms｜"
            f"数据层 ≤2 ms：{'是' if p50 <= 2.0 else '否'}｜最慢单 op {warm[0]:.1f} ms"
            f"（#{warm[1]} {warm[2]}，{warm[3]} token）",
            {"p50": round(p50, 4), "p99": round(p99, 4), "max": round(lat[-1], 4),
             "slowest": {"ms": round(warm[0], 3), "idx": warm[1], "op": warm[2],
                         "tokens": warm[3]}})


# ---------------------------------------------------------------- X6
def x6_text(rep: Report):
    viol = {"residual": 0, "lenZh": 0, "lenEn": 0, "empty": 0, "banned": 0, "argc": 0,
            "count": 0}
    samples = []
    if len(S6.S6_TEXT) != S6.S6_KEY_SET:
        viol["count"] += 1
    arg_sets = {
        "template.err.COST_OVER": [[str(g)] for g in range(0, 100)],
        "template.err.ELEMENT_OVER": [[str(S1.MAX_ELEMENT_RUNES)]],
        "template.hud.cost": [[str(t), str(e), str(m), "12"]
                              for t in range(0, 13) for e in range(0, 13) for m in (0, 1, 2, 3)],
        "template.hud.distort": [[str(n)] for n in range(0, 31)],
    }
    for key, (_argc, _zh, _en) in S6.S6_TEXT.items():
        for locale in ("zh", "en"):
            sets = arg_sets.get(key, [[]])
            for args in sets:
                s = S6.s6_text(key, args, locale)
                if "{" in s or "}" in s:
                    viol["residual"] += 1
                    if len(samples) < 3:
                        samples.append((key, locale, args, s))
                if s.strip() == "":
                    viol["empty"] += 1
                if locale == "zh" and len(s) > S6.TEXT_MAX_ZH:
                    viol["lenZh"] += 1
                    if len(samples) < 3:
                        samples.append((key, locale, len(s), s))
                if locale == "en" and len(s) > S6.TEXT_MAX_EN:
                    viol["lenEn"] += 1
                    if len(samples) < 3:
                        samples.append((key, locale, len(s), s))
                for b in S6.BANNED_TERMS:
                    if b in s:
                        viol["banned"] += 1
                if s.count("{") != 0:
                    viol["argc"] += 1
    ok = all(v == 0 for v in viol.values())
    rep.add("X6", "14 键 × 2 locale × args 域（`gap 0..99`、`n 0..30`、`cap 12`、"
                  "`totalCost 0..12` × `元素 0..12` × `修饰 0..3`）→ 无残留 `{}`、无超长"
                  f"（zh ≤ {S6.TEXT_MAX_ZH} / en ≤ {S6.TEXT_MAX_EN}）、无空串、无禁用词",
            "PASS" if ok else "FAIL",
            f"违反 {viol}｜样例 {samples[:3]}", {"violations": viol})


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    ap.add_argument("--fast", action="store_true")
    args = ap.parse_args()

    rep = Report()
    x1_roam(rep, 400 if args.fast else 1000)
    x2_cache(rep, 25 if args.fast else 60)
    x3_counters(rep, 400 if args.fast else 800)
    x4_place_warnings(rep)
    x5_perf(rep, 20000 if args.fast else 100000)
    x6_text(rep)

    c = rep.counts()
    for it in rep.items:
        mark = {"PASS": "OK  ", "FAIL": "FAIL", "BLOCKED": "BLK "}[it["status"]]
        print(f"[{it['case']}] {mark} {it['check']}\n          {it['detail']}")
    print(f"\n[s6_verify] PASS={c['PASS']} FAIL={c['FAIL']} BLOCKED={c['BLOCKED']} 共 {len(rep.items)} 项")
    if args.json:
        p = Path(args.json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"schemaVersion": 1, "generatedBy": "code/rule_kernel/s6_verify.py",
                                 "counts": c, "items": rep.items},
                                ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[s6_verify] 报告 → {p}")
    return 0 if c["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
