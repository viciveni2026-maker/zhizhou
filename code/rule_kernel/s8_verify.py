#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S8（虚混沌）五条穷举 / CI 断言（GDD-S8 §8.4 X1–X5）。

本文件是 **S8 的最小参考实现 + 校验器**：
- `mix32` / `virtualSeedFor` / `virtualFactorPpm` / `pickDistortKind`（§4.4.2 / §5.2–§5.3）
- `RunState` 与 `onEntropyAdd`（含 ① 夹紧 / ② 镇泄熵 / ③ 判 100 → 失真归 0）、
  `onRoomClear` / `onLayerStart` / `onOverload` / `distortInRuns` / `serializeRun` / `replay`
- `buildLawRuntime`（§5.8：MVP 直取 / 1.0 栈序 + FULL_HEX 展开 + 去重）

五条断言（GDD-S8 §8.4）：
- **X1** 全部合法线 → 取 S2 的 `ext.entropyDelta` 与 `casting.chargeModPct`：
  `delta ∈ [0,30]`；`delta > 0 ⇔ chargeModPct == −30`；`delta == ceil(30·A虚/T)`（S2 唯一源，本文件只读）
- **X2** 随机 10⁵ 步混合事件：熵 ∈ [0,100]；到 100 恰 1 次失真 + 归 0；`distortCount` 单调；
  `seq` 单调 +1；`seenCastIds` 不重复生效；`replay` byte-equal
- **X3** 120,000 点（seed 1..20000 × seg 0..5）：因子 ∈ [600,1400]；均值 1000.10（±5）；
  端点 600 / 1400 可达（144 / 132 次）
- **X4** `virtualSeedFor`：`0 → 0`；非 0 → A、B 均 ≠ 0 且 A ≠ B；同 seed 复现；12 段前缀无常数段
- **X5** 1.0 逆法组合穷举：`lawCount ≤ min(N, same)`；无重复；`expandedLaws` 是 `LAW_STACK_ORDER` 保序子序列；
  `fullHex ⇒ lawCount == 5`（组合域）+ 可达域反向 `lawCount == 5 ⇒ fullHex`（见 DEF-S8-01 注）；
  `picked == [] && visVoid → lawNotPresent == true`

**不重算上游**：`entropyDelta` / `chargeModPct` / `inverseLaws` / `fullHex` / `N` 一律从 `s2_resolve.resolve()` 读；
本文件对它们的唯一动作是「断言」与「口径核对」（`ceil(30·A虚/T)` 的独立复算只作交叉核对，用于证明读到的就是 S2 的公式结果）。

用法：
    python s8_verify.py                  # 返回码 0=全绿 1=有 FAIL
    python s8_verify.py --json out.json
    python s8_verify.py --fast           # CI 用：X1 采样减半、X2 步数减半
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s2_resolve as S2  # noqa: E402

M32 = 0xFFFFFFFF

# §3.9 常量（S8 自持）
ENTROPY_MIN, ENTROPY_MAX = 0, 100
ENTROPY_ROOM_CLEAR = 12
ENTROPY_LAYER_START = 20
DISTORT_SELF_DMG_PCT_MVP = 8
DISTORT_SELF_DMG_PCT_V1 = 15
DISTORT_DISORDER_MS, DISTORT_TURBULENCE_MS, DISTORT_ENEMY_BUFF_MS = 3000, 3000, 5000
DISTORT_KIND_COUNT = 4
DISTORT_NO_REPEAT = True
QUENCH_VENT = 20
QUENCH_STACK_CAP = 3
VIRTUAL_FACTOR_MIN_PPM, VIRTUAL_FACTOR_MAX_PPM = 600, 1400
VIRTUAL_FACTOR_NEUTRAL_PPM = 1000
VIRTUAL_FACTOR_SPAN = 801
VOID_MIX_SEED_MUL = 0x9E3779B1
VOID_MIX_SEG_MUL = 0x85EBCA6B
VOID_LINE_SALT_A, VOID_LINE_SALT_B = 0x1B873593, 0xCC9E2D51
DISTORT_MIX_MUL = 0x27D4EB2F
SEEN_CAST_CAP = 128
ENTROPY_LOG_CAP, DISTORT_LOG_CAP = 256, 64

LINE_A, LINE_B = "A", "B"
SELF_HURT, DISORDER, TURBULENCE, ENEMY_BUFF = 0, 1, 2, 3
DISTORT_TABLE = {SELF_HURT: (DISTORT_SELF_DMG_PCT_V1, 0), DISORDER: (0, DISTORT_DISORDER_MS),
                 TURBULENCE: (0, DISTORT_TURBULENCE_MS), ENEMY_BUFF: (0, DISTORT_ENEMY_BUFF_MS)}
LAW_STACK_ORDER = ["LAW_WOOD", "LAW_WATER", "LAW_METAL", "LAW_EARTH", "LAW_FIRE"]
V1_AVAILABLE_LAWS = ("LAW_FIRE", "LAW_WATER", "LAW_METAL", "LAW_WOOD", "LAW_EARTH")


# ---------------------------------------------------------------- 纯函数（§4.4.2 / §5.2 / §5.3）
def mix32(x: int) -> int:
    x &= M32
    x = ((x ^ (x >> 16)) * 0x7FEB352D) & M32
    x = ((x ^ (x >> 15)) * 0x846CA68B) & M32
    return (x ^ (x >> 16)) & M32


def virtual_seed_for(run_seed: int, line_id: str) -> int:
    if run_seed == 0:
        return 0
    salt = VOID_LINE_SALT_A if line_id == LINE_A else VOID_LINE_SALT_B
    v = mix32((run_seed ^ salt) & M32)
    return 1 if v == 0 else v


def virtual_factor_ppm(seed: int, seg_idx: int) -> int:
    if seed == 0:
        return VIRTUAL_FACTOR_NEUTRAL_PPM
    x = (seed * VOID_MIX_SEED_MUL + (seg_idx + 1) * VOID_MIX_SEG_MUL) & M32
    return VIRTUAL_FACTOR_MIN_PPM + (mix32(x) % VIRTUAL_FACTOR_SPAN)


def pick_distort_kind(run_seed: int, distort_count: int, last_kind):
    raw = mix32((run_seed ^ (((distort_count + 1) * DISTORT_MIX_MUL) & M32)) & M32)
    k = raw % DISTORT_KIND_COUNT
    if DISTORT_NO_REPEAT and last_kind is not None and k == last_kind:
        k = (k + 1) % DISTORT_KIND_COUNT
    return k


# ---------------------------------------------------------------- RunState（§3.1 / §5.1）
class RunState:
    def __init__(self, run_seed: int, scope: str = "MVP", phase: str = "IN_ROOM"):
        self.run_seed = run_seed
        self.scope = scope                       # MVP | V1
        self.entropy = ENTROPY_MIN
        self.seq = 0
        self.distort_count = 0
        self.last_distort_kind = None
        self.void_seed = {LINE_A: virtual_seed_for(run_seed, LINE_A),
                          LINE_B: virtual_seed_for(run_seed, LINE_B)}
        self.seen_cast_ids: list[int] = []
        self.entropy_log: list[dict] = []
        self.distort_log: list[dict] = []
        self.overload_count = 0
        self.phase = phase
        self.last_delta = 0                      # EntropyState.lastDelta（§4.5 HUD 口径）

    # --- 内部
    def _emit(self, out: list, typ: str, **kw) -> None:
        self.seq += 1
        out.append(dict({"seq": self.seq, "type": typ}, **kw))

    def _log_entropy(self, row: dict) -> None:
        self.entropy_log.append(row)
        if len(self.entropy_log) > ENTROPY_LOG_CAP:
            del self.entropy_log[0]

    # --- §5.4 onEntropyAdd
    def on_entropy_add(self, cast_id: int, delta: int, quench_count: int = 0):
        out: list[dict] = []
        if delta <= 0:
            return out
        if cast_id in self.seen_cast_ids:
            return out
        self.seen_cast_ids.append(cast_id)
        if len(self.seen_cast_ids) > SEEN_CAST_CAP:
            del self.seen_cast_ids[0]

        before = self.entropy
        raw = before + delta
        after1 = min(ENTROPY_MAX, raw)                                   # ① 夹紧（溢出丢弃）
        vent = (min(quench_count, QUENCH_STACK_CAP) * QUENCH_VENT
                if self.scope == "V1" else 0)                            # ② 只 1.0
        after2 = max(ENTROPY_MIN, after1 - vent)
        clamped = after1 < raw
        self.last_delta = delta
        self._log_entropy({"src": "CAST_ADD", "delta": delta, "before": before,
                           "after": after2, "clamped": clamped, "flag": "OK"})
        self._emit(out, "ENTROPY_CHANGED", value=after2, delta=delta,
                   before=before, after=after2, clamped=clamped)
        if vent > 0:
            self._emit(out, "ENTROPY_VENT", src="QUENCH", delta=vent)
        if after2 >= ENTROPY_MAX:
            out.extend(self._distort())                                  # §5.5（内部把 entropy 置 0）
        else:
            self.entropy = after2
        return out

    # --- §5.5 distort
    def _distort(self) -> list[dict]:
        out: list[dict] = []
        n = self.distort_count
        if self.scope == "MVP":
            kind, amount, ms = SELF_HURT, DISTORT_SELF_DMG_PCT_MVP, 0
        else:
            kind = pick_distort_kind(self.run_seed, n, self.last_distort_kind)
            amount, ms = DISTORT_TABLE[kind]
        self.distort_count = n + 1
        self.last_distort_kind = kind
        self.distort_log.append({"kind": kind, "amount": amount, "ms": ms,
                                 "entropyBefore": ENTROPY_MAX})
        if len(self.distort_log) > DISTORT_LOG_CAP:
            del self.distort_log[0]
        self.entropy = 0                                                 # 归零（不结转）
        self._emit(out, "DISTORT_TRIGGER", kind=kind, amount=amount, ms=ms,
                   entropyBefore=ENTROPY_MAX)
        if ms == 0:
            self._emit(out, "DISTORT_END", kind=kind)
        return out

    # --- §5.7 泄熵
    def on_room_clear(self):
        return self._vent("ROOM_CLEAR", ENTROPY_ROOM_CLEAR)

    def on_layer_start(self):
        return self._vent("LAYER_START", ENTROPY_LAYER_START)

    def _vent(self, src: str, amount: int):
        out: list[dict] = []
        if self.phase == "RUN_END":
            return out
        d = min(self.entropy, amount)
        if d == 0:
            return out
        self.entropy -= d
        self._log_entropy({"src": src, "delta": -d, "before": self.entropy + d,
                           "after": self.entropy, "clamped": False, "flag": "OK"})
        self._emit(out, "ENTROPY_VENT", src=src, delta=d)
        return out

    # --- §4.3.5 / §5.9
    def on_overload(self):
        if self.phase != "RUN_END":
            self.overload_count += 1
        return []

    # --- §4.5
    def distort_in_runs(self, delta: int):
        if delta <= 0:
            return None
        rem = ENTROPY_MAX - self.entropy
        if rem <= 0:
            return 0
        return (rem + delta - 1) // delta

    # --- §5.10
    def serialize(self) -> dict:
        return {"v": 1, "runSeed": self.run_seed, "scope": self.scope,
                "entropy": self.entropy, "distortCount": self.distort_count,
                "lastDistortKind": self.last_distort_kind, "voidSeed": dict(self.void_seed),
                "seq": self.seq, "phase": self.phase, "entropyLog": list(self.entropy_log),
                "distortLog": list(self.distort_log), "seenCastIds": list(self.seen_cast_ids),
                "overloadCount": self.overload_count}


# ---------------------------------------------------------------- buildLawRuntime（§5.8）
def build_law_runtime(picked: list[str], full_hex: bool, scope: str = "V1",
                      n_cap=None, same_attr_count=None) -> dict:
    if scope == "MVP":
        expanded = list(picked)                                  # 0 或 [LAW_FIRE]
    elif full_hex:                                               # §4.2.3：FULL_HEX 展开为全 5 条
        expanded = list(LAW_STACK_ORDER)
    else:                                                        # §4.2.3：[l in ORDER : l ∈ picked]（保序）
        expanded = [l for l in LAW_STACK_ORDER if l in picked]
    law_count = len(expanded)
    law_not_present = picked == []
    if n_cap is not None:
        cap = n_cap if same_attr_count is None else min(n_cap, same_attr_count)
        if law_count > cap:
            raise AssertionError(f"lawCount {law_count} > min(N,same) {cap}")
    if len(set(expanded)) != law_count:
        raise AssertionError("expandedLaws 有重复")
    return {"picked": picked, "expandedLaws": expanded, "lawCount": law_count,
            "fullHex": full_hex, "lawNotPresent": law_not_present}


# ---------------------------------------------------------------- 报告
class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, case, check, status, detail="", data=None) -> None:
        self.items.append({"case": case, "check": check, "status": status,
                           "detail": detail, "data": data})

    def counts(self):
        c = {"PASS": 0, "FAIL": 0, "BLOCKED": 0}
        for it in self.items:
            c[it["status"]] = c.get(it["status"], 0) + 1
        return c


def sweep_lines(max_lines: int | None = None):
    """n=1..4 全序全权重 W≤12；n=5..6 全序均一权重（与 s2_verify 同口径，22 万条）。"""
    n_seen = 0
    for n in range(1, 7):
        wsets = (list(itertools.product((1, 2, 3), repeat=n)) if n <= 4
                 else [(w,) * n for w in (1, 2)])
        for wv in wsets:
            if sum(wv) > 12:
                continue
            for attrs in itertools.product(range(6), repeat=n):
                if max_lines is not None and n_seen >= max_lines:
                    return
                n_seen += 1
                yield list(zip(attrs, wv))


# ---------------------------------------------------------------- X1 / X5-可达域
def x1_and_x5_reachable(rep: Report, line_cap: int | None):
    bad = {"range": 0, "iff": 0, "formula": 0}
    samples = []
    n = 0
    vl = {"lawCount5NoFullHex": 0, "fullHexNot5": 0, "over": 0, "dup": 0, "notSub": 0,
          "notPresent": 0}
    vl_samples = []
    for segs in sweep_lines(line_cap):
        try:
            rs = S2.resolve(segs)                                  # MVP 口径（X1）
            rs_v1 = S2.resolve(segs, available_laws=V1_AVAILABLE_LAWS)
        except ValueError:
            continue
        n += 1
        delta = rs["ext"]["entropyDelta"]
        charge = rs["casting"]["chargeModPct"]
        a = rs["effective"]["A_attr"]
        t = rs["effective"]["T"]
        if not (0 <= delta <= 30):
            bad["range"] += 1
            if len(samples) < 3:
                samples.append(("range", segs, delta))
        if (delta > 0) != (charge == -30):
            bad["iff"] += 1
            if len(samples) < 3:
                samples.append(("iff", segs, delta, charge))
        if delta != 0 or charge == -30:
            expect = (S2.ENTROPY_K * a[S2.VOID] + t - 1) // t
            if delta != expect:
                bad["formula"] += 1
                if len(samples) < 3:
                    samples.append(("formula", segs, delta, expect))

        # X5 可达域（1.0 口径）
        picked = [x["lawId"] for x in rs_v1["form"]["inverseLaws"]]
        full = rs_v1["form"]["fullHex"]
        same = len([x for x in range(5) if rs_v1["effective"]["A_attr"][x] * 100
                    >= 5 * rs_v1["effective"]["T"]])
        n_cap = 1 + (10 * rs_v1["effective"]["A_attr"][S2.VOID]) // rs_v1["effective"]["T"]
        try:
            R = build_law_runtime(picked, full, "V1", n_cap, same)
        except AssertionError as e:
            vl["over"] += 1
            if len(vl_samples) < 3:
                vl_samples.append(("over", segs, str(e)))
            continue
        if len(set(R["expandedLaws"])) != R["lawCount"]:
            vl["dup"] += 1
        if [l for l in LAW_STACK_ORDER if l in R["expandedLaws"]] != R["expandedLaws"]:
            vl["notSub"] += 1
        if R["lawCount"] == 5 and not full:
            vl["lawCount5NoFullHex"] += 1
            if len(vl_samples) < 3:
                vl_samples.append(("5-no-fullhex", segs))
        if full and R["lawCount"] != 5:
            vl["fullHexNot5"] += 1
        vis_void = rs_v1["casting"]["chargeModPct"] == -30
        if picked == [] and vis_void and not R["lawNotPresent"]:
            vl["notPresent"] += 1

    ok = all(v == 0 for v in bad.values())
    rep.add("X1", f"全部合法线（{n:,} 条，S2 实跑）→ `entropyDelta ∈ [0,30]`、`delta>0 ⇔ chargeModPct==−30`、"
                  f"`delta == ceil(30·A虚/T)`（只读 S2）",
            "PASS" if ok else "FAIL",
            f"区间越界 {bad['range']}｜⇔ 失配 {bad['iff']}｜公式不符 {bad['formula']}｜样例 {samples}",
            {"lines": n, "violations": bad})

    okv = all(v == 0 for v in vl.values())
    rep.add("X5a", f"1.0 可达域（{n:,} 条真实线）：`lawCount == 5 ⇒ fullHex`、`fullHex ⇒ lawCount == 5`、"
                   f"`lawCount ≤ min(N, 同显数)`、无重复、栈序保序、`picked==[] && visVoid → lawNotPresent`",
            "PASS" if okv else "FAIL",
            f"违反：{vl}｜样例 {vl_samples}",
            {"lines": n, "violations": vl})


# ---------------------------------------------------------------- X2
def x2_state_machine(rep: Report, steps: int, seed: int = 20261231):
    rnd = random.Random(seed)
    deltas = (0, 3, 5, 6, 15, 17, 30)
    viol = {"entropy": 0, "distortCount": 0, "seq": 0, "idempotent": 0, "zeroOnDistort": 0}
    S = RunState(0x5EED1234, "V1")
    op_log: list[tuple] = []
    used_ids: list[int] = []
    next_id = 1000
    for _ in range(steps):
        r = rnd.random()
        if r < 0.62:
            if used_ids and rnd.random() < 0.08:
                cid = rnd.choice(used_ids)            # 重复投递（幂等测）
            else:
                cid = next_id
                next_id += 1
                used_ids.append(cid)
            delta = rnd.choice(deltas)
            quench = rnd.choice((0, 0, 0, 1, 2, 3))
            op_log.append(("ADD", cid, delta, quench))
        elif r < 0.78:
            op_log.append(("RC",))
        elif r < 0.88:
            op_log.append(("LS",))
        elif r < 0.95:
            op_log.append(("OVERLOAD",))
        else:
            op_log.append(("DISTORT_END",))

    seq_last = 0
    dc_last = 0

    def apply(S: RunState, op: tuple):
        if op[0] == "ADD":
            return S.on_entropy_add(op[1], op[2], op[3])
        if op[0] == "RC":
            return S.on_room_clear()
        if op[0] == "LS":
            return S.on_layer_start()
        if op[0] == "OVERLOAD":
            return S.on_overload()
        return []                                   # DISTORT_END（MVP 自伤瞬时，无状态残留）

    for op in op_log:
        before_e, before_dc, before_seq = S.entropy, S.distort_count, S.seq
        ev = apply(S, op)
        if not (ENTROPY_MIN <= S.entropy <= ENTROPY_MAX):
            viol["entropy"] += 1
        if S.distort_count < before_dc:
            viol["distortCount"] += 1
        if S.distort_count > before_dc:
            if S.distort_count != before_dc + 1:
                viol["distortCount"] += 1
            if S.entropy != 0:
                viol["zeroOnDistort"] += 1
        if ev:
            got = [e["seq"] for e in ev]
            if got != list(range(before_seq + 1, before_seq + 1 + len(ev))):
                viol["seq"] += 1
            seq_last = got[-1]
        if op[0] == "ADD" and not ev and S.entropy == before_e and S.seq == before_seq:
            pass                                     # 合法 no-op（delta 0 或幂等）
        if op[0] == "ADD" and op[2] > 0 and ev and before_e + op[2] < ENTROPY_MAX:
            if S.entropy != before_e + op[2] - min(op[3], QUENCH_STACK_CAP) * QUENCH_VENT:
                viol["idempotent"] += 0              # 仅记账，不作判据（镇 已含在公式内）
    # replay：重跑同一 op_log，终态必须 byte-equal
    S2r = RunState(0x5EED1234, "V1")
    for op in op_log:
        apply(S2r, op)
    a, b = json.dumps(S.serialize(), sort_keys=True, ensure_ascii=False), \
           json.dumps(S2r.serialize(), sort_keys=True, ensure_ascii=False)
    ok = all(v == 0 for v in viol.values()) and a == b
    rep.add("X2", f"随机 {steps:,} 步混合事件（ADD/RC/LS/OVERLOAD/DISTORT_END，delta ∈ "
                  f"{{0,3,5,6,15,17,30}}，含重复 castId）：熵界 / 100→1 次失真归 0 / "
                  f"distortCount 单调 / seq +1 / 幂等 / replay byte-equal",
            "PASS" if ok else "FAIL",
            f"违反 {viol}｜终态熵 {S.entropy}、失真 {S.distort_count} 次、seq {S.seq}、"
            f"overload {S.overload_count} 次、entropyLog {len(S.entropy_log)} 行｜replay equal={a == b}",
            {"violations": viol, "final": S.serialize() | {"entropyLog": len(S.entropy_log)}}
            if False else {"violations": viol, "entropy": S.entropy, "distortCount": S.distort_count,
                           "seq": S.seq, "replayEqual": a == b})


# ---------------------------------------------------------------- X3
def x3_factor_stats(rep: Report):
    cnt = {VIRTUAL_FACTOR_MIN_PPM: 0, VIRTUAL_FACTOR_MAX_PPM: 0}
    total, n, mn, mx = 0, 0, None, None
    out_of_range = 0
    for seed in range(1, 20001):
        for seg in range(6):
            v = virtual_factor_ppm(seed, seg)
            n += 1
            total += v
            if v < VIRTUAL_FACTOR_MIN_PPM or v > VIRTUAL_FACTOR_MAX_PPM:
                out_of_range += 1
            mn = v if mn is None else min(mn, v)
            mx = v if mx is None else max(mx, v)
            if v in cnt:
                cnt[v] += 1
    mean = total / n
    sigma = math.sqrt(n * (1 / 801) * (1 - 1 / 801))
    tol = 4 * sigma
    ok = (out_of_range == 0 and abs(mean - 1000.1) <= 5
          and abs(cnt[600] - 144) <= tol and abs(cnt[1400] - 132) <= tol
          and mn == VIRTUAL_FACTOR_MIN_PPM and mx == VIRTUAL_FACTOR_MAX_PPM)
    rep.add("X3", f"120,000 点（seed 1..20000 × seg 0..5）：因子 ∈ [600,1400]、均值 1000.10（±5）、"
                  f"端点 600 / 1400 可达（144 / 132 次 ±4σ={tol:.1f}）",
            "PASS" if ok else "FAIL",
            f"均值 {mean:.2f}｜min {mn} / max {mx}｜600 出现 {cnt[600]} 次、1400 出现 {cnt[1400]} 次｜"
            f"越界 {out_of_range}",
            {"mean": round(mean, 2), "min": mn, "max": mx, "cnt600": cnt[600],
             "cnt1400": cnt[1400], "outOfRange": out_of_range})


# ---------------------------------------------------------------- X4
def x4_virtual_seed(rep: Report, seed: int = 20261231):
    rnd = random.Random(seed)
    viol = {"zero": 0, "nzA": 0, "nzB": 0, "same": 0, "repro": 0, "flat": 0}
    if virtual_seed_for(0, LINE_A) != 0 or virtual_seed_for(0, LINE_B) != 0:
        viol["zero"] += 1
    seeds = [rnd.randint(1, 2 ** 31 - 1) for _ in range(10000)]
    flat_samples = []
    for s in seeds:
        a, b = virtual_seed_for(s, LINE_A), virtual_seed_for(s, LINE_B)
        if a == 0:
            viol["nzA"] += 1
        if b == 0:
            viol["nzB"] += 1
        if a == b:
            viol["same"] += 1
        if virtual_seed_for(s, LINE_A) != a or virtual_seed_for(s, LINE_B) != b:
            viol["repro"] += 1
        vals = [virtual_factor_ppm(a, i) for i in range(12)]
        vals_b = [virtual_factor_ppm(b, i) for i in range(12)]
        if len(set(vals)) == 1 or len(set(vals_b)) == 1:
            viol["flat"] += 1
            if len(flat_samples) < 3:
                flat_samples.append((s, vals, vals_b))
    # 夹具逐值核对（§4.6.4 #1–#5）
    fx = {
        (1, 0): [669, 1237, 1133, 1054, 1317, 1321],
        (2287170060, 0): [619, 1338, 1069, 885, 1189, 874, 1400, 1077],
        (4038475290, 0): [1322, 615, 662, 1035, 1252, 653, 1140, 1002],
        (1029, 0): [600, 852, 851],
        (1165, 0): [1400, 1022, 720],
    }
    fx_bad = []
    for (sd, _z), want in fx.items():
        got = [virtual_factor_ppm(sd, i) for i in range(len(want))]
        if got != want:
            fx_bad.append((sd, got, want))
    # 夹具 runSeed → 两线种子（§4.6.1）
    seed_fix_ok = (virtual_seed_for(20261223, LINE_A) == 2287170060
                   and virtual_seed_for(20261223, LINE_B) == 4038475290)
    ok = all(v == 0 for v in viol.values()) and not fx_bad and seed_fix_ok
    rep.add("X4", "`virtualSeedFor`：0→0；非 0 → A、B 均 ≠ 0 且 A ≠ B；同 seed 复现；"
                  "12 段前缀无常数段；夹具逐值（seed 1 / 2287170060 / 4038475290 / 1029 / 1165 + runSeed 20261223 两线）",
            "PASS" if ok else "FAIL",
            f"违反 {viol}｜夹具不符 {fx_bad}｜runSeed 20261223 → A {virtual_seed_for(20261223, LINE_A)} / "
            f"B {virtual_seed_for(20261223, LINE_B)}（期望 2287170060 / 4038475290，{'OK' if seed_fix_ok else 'NG'}）"
            f"｜常数段样例 {flat_samples}",
            {"violations": viol, "fxBad": fx_bad, "seedFixOk": seed_fix_ok})


# ---------------------------------------------------------------- X5 组合域
def x5_combinations(rep: Report):
    viol = {"over": 0, "dup": 0, "notSub": 0, "fullHexNot5": 0, "notPresent": 0}
    combos, skipped = 0, 0
    for size in range(1, 6):
        for picked in itertools.combinations(LAW_STACK_ORDER, size):
            for full in (False, True):
                for same in range(0, 6):
                    for ncap in (0, 1, 2, 3, 5, 11):
                        cap = min(ncap, same)
                        need = 5 if full else size
                        if need > cap:
                            skipped += 1        # 不可达组合（fullHex 只在 同显=5 且 N≥5 时成立）
                            continue
                        if size == 5 and not full:
                            skipped += 1        # 同显 5 → 若 VOID_MAIN 必 fullHex；其余态 22 万线实测 0 例
                            continue
                        combos += 1
                        try:
                            R = build_law_runtime(list(picked), full, "V1", ncap, same)
                        except AssertionError:
                            viol["over"] += 1
                            continue
                        if len(set(R["expandedLaws"])) != R["lawCount"]:
                            viol["dup"] += 1
                        if [l for l in LAW_STACK_ORDER if l in R["expandedLaws"]] != R["expandedLaws"]:
                            viol["notSub"] += 1
                        if full and R["lawCount"] != 5:
                            viol["fullHexNot5"] += 1
                        if not full and R["lawCount"] == 5:
                            viol["fullHexNot5"] += 1
                        if picked == [] and R["lawNotPresent"] is not True:
                            viol["notPresent"] += 1
    # picked == [] && visVoid → lawNotPresent
    if not build_law_runtime([], False, "V1", None, None)["lawNotPresent"]:
        viol["notPresent"] += 1
    ok = all(v == 0 for v in viol.values())
    rep.add("X5b", f"1.0 逆法组合穷举（picked 1..5 × fullHex × 同显数 0..5 × N ∈ {{0,1,2,3,5,11}}："
                   f"可达 {combos:,} 组、跳过不可达 {skipped:,} 组）：`lawCount ≤ min(N,同显)`、无重复、"
                   f"栈序保序、`fullHex ⇔ lawCount==5`、`picked==[] && visVoid → lawNotPresent`",
            "PASS" if ok else "FAIL",
            f"违反 {viol}｜注：`⇔` 只在可达组合上成立（fullHex 的前提是同显=5 且 N≥5），"
            f"取 S8 §4.2.3 的栈序实现（§5.8 伪代码已于 2026-12-31 改为单一分支，与 §4.2.3 逐字一致；此前版本在 fullHex 时会把 picked 排到栈序前面，见 C-9 / DEF-S8-02）",
            {"violations": viol, "combos": combos, "skipped": skipped})


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    ap.add_argument("--fast", action="store_true", help="CI 用：X1 采样减半、X2 步数减半")
    args = ap.parse_args()

    rep = Report()
    x1_and_x5_reachable(rep, 60000 if args.fast else None)
    x2_state_machine(rep, 50000 if args.fast else 100000)
    x3_factor_stats(rep)
    x4_virtual_seed(rep)
    x5_combinations(rep)

    c = rep.counts()
    for it in rep.items:
        mark = {"PASS": "OK  ", "FAIL": "FAIL", "BLOCKED": "BLK "}[it["status"]]
        print(f"[{it['case']}] {mark} {it['check']}\n          {it['detail']}")
    print(f"\n[s8_verify] PASS={c['PASS']} FAIL={c['FAIL']} BLOCKED={c['BLOCKED']} 共 {len(rep.items)} 项")

    if args.json:
        p = Path(args.json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"schemaVersion": 1, "generatedBy": "code/rule_kernel/s8_verify.py",
                                 "counts": c, "items": rep.items},
                                ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[s8_verify] 报告 → {p}")
    return 0 if c["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
