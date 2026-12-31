#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S14 判定核心参考实现（Python）。

只实现 S14 **自有**的判定逻辑，不实现 S1–S8 语义：
  - 量锚 ±20% 整数判定（§3.2 / §5.4）
  - 门限判定 PASS / CONCERNS / FAIL（§4.7 / §5.6）
  - topViolations 全序排序（§5.7）
  - 标定占位门 H5/S5（§4.7 / §8.1 A10）

所有取整一律 floor（S14 §5 全文「全整数」；判定式本身无除法，除法只出现在
deviationPpm 显示与锚点换算，按 GDScript `div` = 截断toward zero 对齐）。
"""
from __future__ import annotations

# ── 常量（S14 字面锚，§3.2 / §3.8） ──────────────────────────────────────
ANCHOR_BASE_MICROSU = 8_000_000          # 8 SU/念，字面锚（CN-002 §8.2）
ANCHOR_TOL_PPM = 200                     # ±20%，规则字面，不是占位

SCALES = [                               # (scale, multPpm)  4 行
    ("SHU", 1000),                       # 术  W ≤ 3
    ("FA", 1250),                        # 法  W 4–6
    ("ZONG", 1500),                      # 宗  W 7–9
    ("JIN", 1800),                       # 禁  W ≥ 10
]

FAMILIES = [                             # (family, familyPpm)  6 行（[初始锚点·待试玩标定]）
    ("WOOD", 1000),
    ("FIRE", 1000),
    ("METAL", 1000),
    ("EARTH", 850),
    ("WATER", 700),
    ("VOID", 1000),
]

JUDGMENT_MAIN_STATES = {"SINGLE_MAIN", "DUAL_MAIN", "VOID_MAIN", "PAN"}
NON_INCLUDED_MAIN_STATES = {"PURE_PAN", "PERFECT", "VOID_ONLY"}

# ── §3.4 ③ 三条固定锚点注（notes[]，逐条落盘，I12 / S14-A12 文本校验） ──
# 文本**只读自 GDD-S14 §3.4**，S14 不产数值、不改 CN-002 读表注。
REPORT_NOTES = [
    {
        "id": "anchor.purepan",
        "text": ("PURE_PAN（纯泛）锚点行：MVP 集 0 命中（1,224,561 条）；"
                 "1.0 权重 2 集 990 例（11,102,666 条）。S6 保留实现 + 夹具 S6-A18；"
                 "S14 不改 CN-002 读表注；本表记 1 行（回归行，不入判定）"),
        "landing": "quant.exceptionRows[PURE_PAN] + 本注",
    },
    {
        "id": "anchor.cn7nine",
        "text": ("CN-002 §7 的 14 组示例，MVP 编辑器只能逐字复现 9 组；"
                 "S14 读例只读这 9 组；规则层以 S2 §8.2 全 21 行为准"),
        "landing": "notes[] + §4.2 注",
    },
    {
        "id": "anchor.fullvoidcd",
        "text": ("全虚冷却随 totalCost 变、不固定：[虚3][虚3][虚2][虚1]（totalCost 9）→ 1575；"
                 "[虚3]×4（totalCost 12）→ 2700（finalCooldownMs 属 S2，S14 只读，不产冷却）"),
        "landing": "notes[] + §3.2 例外行",
    },
]
NOTE_IDS = tuple(n["id"] for n in REPORT_NOTES)


def report_scaffold() -> dict:
    """报告骨架：notes[] 三条固定注 + 锚点表 + 空覆盖（S14 只写覆盖与报告）。"""
    return {
        "schemaVersion": 1,
        "notes": [dict(n) for n in REPORT_NOTES],
        "anchors": build_anchor_table(),
        "overrides": {},
        "assertions": [],
    }


def tdiv(a: int, b: int) -> int:
    """截断除法（对齐 GDScript `int / int`：-7/2 == -3）。"""
    if b == 0:
        raise ZeroDivisionError("tdiv by zero")
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


# ── 锚点表 ────────────────────────────────────────────────────────────────
def anchor_microsu(mult_ppm: int) -> int:
    """anchorMicroSU(势) = 8,000,000 × multPpm div 1000。"""
    return tdiv(ANCHOR_BASE_MICROSU * mult_ppm, 1000)


def family_anchor_microsu(scale_mult_ppm: int, family_ppm: int) -> int:
    """familyAnchorMicroSU = anchorMicroSU(势) × familyPpm div 1000。"""
    return tdiv(anchor_microsu(scale_mult_ppm) * family_ppm, 1000)


def build_anchor_table() -> dict:
    rows = [
        {"scale": s, "multPpm": m, "anchorMicroSU": anchor_microsu(m)}
        for s, m in SCALES
    ]
    family_rows = [
        {
            "family": f,
            "familyPpm": p,
            "familyAnchorMicroSU": {
                s: family_anchor_microsu(m, p) for s, m in SCALES
            },
        }
        for f, p in FAMILIES
    ]
    return {
        "baseMicroSU": ANCHOR_BASE_MICROSU,
        "tolPpm": ANCHOR_TOL_PPM,
        "rows": rows,
        "familyRows": family_rows,
    }


# ── §5.4 checkAnchor ─────────────────────────────────────────────────────
def included(cast: dict) -> bool:
    """D-1：量锚只判无修饰线，且主态不在排除集（§3.2）。"""
    if cast.get("modifierCost", 0) != 0:
        return False
    if cast.get("mainState") in NON_INCLUDED_MAIN_STATES:
        return False
    return True


def expected_output_millisu(cast: dict) -> int:
    """D-2：三项互斥相加。"""
    return (
        int(cast["damageMilliSU"])
        + int(cast["dotMilliSU"])
        + int(cast["backfireMilliSU"])
    )


def check_anchor_row(casts: list[dict], anchor_microsu_value: int, judgment_row: bool) -> dict:
    """单行聚合 → AnchorRow（§5.4 逐行照译）。"""
    num_sum = 0
    den_sum = 0
    n = 0
    for c in casts:
        if not included(c):
            continue
        num_sum += expected_output_millisu(c) * 1000
        den_sum += int(c["totalCost"])
        n += 1

    row = {
        "n": n,
        "numSum": num_sum,
        "denSum": den_sum,
        "anchorMicroSU": anchor_microsu_value,
        "informationalOnly": not judgment_row,
        "withinTol": None,
        "deviationPpm": None,
        "verdict": None,
    }

    if n == 0:
        row["verdict"] = "SKIPPED"          # SOFT，S3
        return row
    if den_sum <= 0:
        row["verdict"] = "FAIL"             # DIV0_GUARD（B-09），不抛异常
        row["reason"] = "DIV0_GUARD"
        return row

    a = anchor_microsu_value
    deviated = 5 * abs(num_sum - a * den_sum) > a * den_sum   # int64 交叉乘，无除法
    row["withinTol"] = not deviated
    # deviationPpm 仅用于显示（A08 不判此值）。
    # ⚠ 口径差异已登记（DEF-01）：S14 §3.2 末与 §5.4 的显示式写作
    #   `((numSum × 1000 div denSum) − A) × 1000 div A`，
    #   但 numSum 已在 §3.2 定义为 `Σ(expectedOutputMilliSU × 1000)`（µSU），
    #   再 ×1000 会双重放大 → 实际得到 399000 而非 200（+20%）。
    #   同一节的**判定式**（无除法交叉乘）自洽，故不影响任何门。
    #   本实现取量纲自洽的 `(numSum div denSum − A) × 1000 div A`，
    #   并在报告中标 DEF-01，**不修改 design/**。
    mean_microsu = tdiv(num_sum, den_sum)
    row["deviationPpm"] = tdiv((mean_microsu - a) * 1000, a)
    row["deviationFormula"] = "(mean − A) × 1000 div A [DEF-01]"
    row["verdict"] = "ANCHOR_DEVIATION" if deviated else "OK"
    return row


# ── §5.7 topViolations 全序 ──────────────────────────────────────────────
KIND_ORDER = [
    "ANCHOR_DEVIATION", "ANCHOR_MISSING", "BUDGET_OVER_CAP", "HASH_MISMATCH",
    "UPSTREAM_MUTATED", "STATE_GATE", "SHAPE_DRIFT", "BASELINE_DIFF",
    "SAMPLE_INSUFFICIENT", "PERF_BUDGET", "DIV0_GUARD",
]


def sort_violations(violations: list[dict]) -> list[dict]:
    """sortKey = (severity HARD 先, −|dev|, kindIdx, rowIndex)；取前 20。"""
    def key(v):
        sev = 0 if v["severity"] == "HARD" else 1
        dev = abs(int(v.get("deviationPpm") or 0))
        kind = KIND_ORDER.index(v["kind"]) if v["kind"] in KIND_ORDER else len(KIND_ORDER)
        return (sev, -dev, kind, int(v.get("rowIndex", 0)))

    ordered = sorted(violations, key=key)[:20]
    for i, v in enumerate(ordered):
        v["rank"] = i + 1
    return ordered


# ── §5.6 judge ───────────────────────────────────────────────────────────
def judge(gates_hard: list[tuple], gates_soft: list[tuple], mode: str = "DEV") -> dict:
    """gates_* = [(gateId, ok, detail)]。

    mode==RELEASE 时 H5/S5 作为硬门；DEV 时降为软门（§4.7 H5 注）。
    """
    hard = [(gid, ok, d) for gid, ok, d in gates_hard
            if not (gid in ("H5",) and mode != "RELEASE")]
    soft = [(gid, ok, d) for gid, ok, d in gates_soft
            if not (gid == "S5" and mode == "RELEASE")]
    if mode == "RELEASE":
        for gid, ok, d in gates_soft:
            if gid == "S5":
                hard.append((gid, ok, d))

    hard_broken = [gid for gid, ok, _ in hard if not ok]
    soft_broken = [gid for gid, ok, _ in soft if not ok]

    if hard_broken:
        verdict = "FAIL"
    elif soft_broken:
        verdict = "CONCERNS"
    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "hard": [{"gateId": g, "ok": ok, "detail": d} for g, ok, d in hard],
        "soft": [{"gateId": g, "ok": ok, "detail": d} for g, ok, d in soft],
        "verdictReasons": [
            *[f"HARD:{g}" for g in hard_broken],
            *[f"SOFT:{g}" for g in soft_broken],
        ],
    }


def calibration_gate(state: str, placeholder_count: int, pending_families: list[str],
                     pending_keys: list[str], mode: str = "DEV") -> dict:
    """H5 / S5 标定占位门（§4.7 / A10）：release 未标定 → FAIL(STATE_GATE)。"""
    ok = state == "FROZEN" and placeholder_count == 0 and len(pending_families) == 0
    gate_id = "H5" if mode == "RELEASE" else "S5"
    return {
        "gateId": gate_id,
        "ok": ok,
        "detail": {
            "state": state,
            "placeholderCount": placeholder_count,
            "pendingFamilies": list(pending_families),
            "pendingKeys": list(pending_keys),
        },
        "note": "release: FAIL(STATE_GATE)" if not ok else "calibrated",
    }


# ── 黄金向量 ─────────────────────────────────────────────────────────────
def _cast(dmg=0, dot=0, bf=0, cost=1, modcost=0, main="SINGLE_MAIN"):
    return {
        "damageMilliSU": dmg, "dotMilliSU": dot, "backfireMilliSU": bf,
        "totalCost": cost, "modifierCost": modcost, "mainState": main,
    }


def _casts_at_mean(mean_microsu: int, cost: int, count: int) -> list[dict]:
    """构造使 numSum/denSum 恰为 mean_microsu（µSU/念）的样本。"""
    total_microsu = mean_microsu * cost          # 单条期望输出（µSU）
    assert total_microsu % 1000 == 0, "mean×cost 必须是 1000 的倍数才能用 mSU 表达"
    out_millisu = total_microsu // 1000          # µSU → mSU
    return [_cast(dmg=out_millisu, cost=cost) for _ in range(count)]


def run_vectors() -> tuple[int, int]:
    passed = failed = 0
    results = []

    def check(name, actual, expected):
        nonlocal passed, failed
        ok = actual == expected
        if ok:
            passed += 1
        else:
            failed += 1
        results.append((ok, name, actual, expected))

    # V1 · 量锚 4 势（P05，字面锚）
    table = build_anchor_table()
    check("V1 术 anchorMicroSU", table["rows"][0]["anchorMicroSU"], 8_000_000)
    check("V1 法 anchorMicroSU", table["rows"][1]["anchorMicroSU"], 10_000_000)
    check("V1 宗 anchorMicroSU", table["rows"][2]["anchorMicroSU"], 12_000_000)
    check("V1 禁 anchorMicroSU", table["rows"][3]["anchorMicroSU"], 14_400_000)

    # V2 · 家族锚（P06：木/火/金/虚 = 势锚；土 ×850‰；水 ×700‰）
    fam = {r["family"]: r for r in table["familyRows"]}
    check("V2 土 术家族锚", fam["EARTH"]["familyAnchorMicroSU"]["SHU"], 6_800_000)
    check("V2 水 术家族锚", fam["WATER"]["familyAnchorMicroSU"]["SHU"], 5_600_000)
    check("V2 火 禁家族锚", fam["FIRE"]["familyAnchorMicroSU"]["JIN"], 14_400_000)
    check("V2 虚 宗家族锚", fam["VOID"]["familyAnchorMicroSU"]["ZONG"], 12_000_000)

    # V3 · ±20% 判定六例（P07 / A08），A = 8,000,000
    a = 8_000_000
    for label, mean, want_within in [
        ("dev 0 (8,000,000)", 8_000_000, True),
        ("+20.0% (9,600,000)", 9_600_000, True),      # 恰 20% → 带内（`>` 才违规）
        ("+20.1% (9,608,000)", 9_608_000, False),
        ("−20.1% (6,392,000)", 6_392_000, False),
        ("−20.0% (6,400,000)", 6_400_000, True),
    ]:
        row = check_anchor_row(_casts_at_mean(mean, 3, 4), a, True)
        check(f"V3 {label} withinTol", row["withinTol"], want_within)

    # V3b · deviationPpm 显示值（+20.0% → 200‰）
    row = check_anchor_row(_casts_at_mean(9_600_000, 3, 2), a, True)
    check("V3b deviationPpm(+20%)", row["deviationPpm"], 200)
    row = check_anchor_row(_casts_at_mean(6_400_000, 3, 2), a, True)
    check("V3b deviationPpm(−20%)", row["deviationPpm"], -200)

    # V4 · n == 0 → SKIPPED（B-06 / P14）；不进 H2
    row = check_anchor_row([], a, True)
    check("V4 n=0 verdict", row["verdict"], "SKIPPED")
    check("V4 n=0 deviationPpm", row["deviationPpm"], None)

    # V5 · denSum <= 0 → DIV0_GUARD（B-09），不抛异常
    row = check_anchor_row([_cast(dmg=1000, cost=0)], a, True)
    check("V5 denSum=0 verdict", row["verdict"], "FAIL")
    check("V5 denSum=0 reason", row.get("reason"), "DIV0_GUARD")

    # V6 · D-1：带修饰线 / 排除主态不进 numSum
    casts = [_cast(dmg=8000, cost=3, modcost=2), _cast(dmg=8000, cost=3, main="PURE_PAN"),
             _cast(dmg=8000, cost=3)]
    row = check_anchor_row(casts, a, True)
    check("V6 D-1 只算 1 条", row["n"], 1)
    check("V6 D-1 numSum", row["numSum"], 8000 * 1000)

    # V7 · judge 三态（P08）
    hard_ok = [("H1", True, ""), ("H2", True, ""), ("H3", True, ""), ("H4", True, ""), ("H5", True, ""), ("H6", True, "")]
    soft_ok = [("S1", True, ""), ("S2", True, ""), ("S3", True, ""), ("S4", True, ""), ("S5", True, ""), ("S6", True, "")]
    check("V7 H全过+S全过", judge(hard_ok, soft_ok, "DEV")["verdict"], "PASS")
    soft_s1_broken = [("S1", False, "shape"), *soft_ok[1:]]
    check("V7 H全过+S1破", judge(hard_ok, soft_s1_broken, "DEV")["verdict"], "CONCERNS")
    hard_h2_broken = [("H1", True, ""), ("H2", False, "quant +23.1%"), *hard_ok[2:]]
    check("V7 H2破", judge(hard_h2_broken, soft_ok, "DEV")["verdict"], "FAIL")

    # V8 · H5 在 DEV 记 SOFT、在 RELEASE 记 HARD（P09）
    cal_unfrozen = calibration_gate("PLAYTEST", 47, ["WOOD", "FIRE", "METAL", "EARTH", "WATER", "VOID"], [f"k{i}" for i in range(47)], "DEV")
    check("V8 dev 门 id", cal_unfrozen["gateId"], "S5")
    dev_res = judge(hard_ok, [*soft_ok[:4], ("S5", cal_unfrozen["ok"], ""), soft_ok[5]], "DEV")
    check("V8 dev 未标定 → CONCERNS", dev_res["verdict"], "CONCERNS")
    rel_cal = calibration_gate("PLAYTEST", 47, ["WOOD", "FIRE", "METAL", "EARTH", "WATER", "VOID"], [f"k{i}" for i in range(47)], "RELEASE")
    check("V8 release 门 id", rel_cal["gateId"], "H5")
    rel_res = judge(hard_ok, [*soft_ok[:4], ("S5", rel_cal["ok"], ""), soft_ok[5]], "RELEASE")
    check("V8 release 未标定 → FAIL", rel_res["verdict"], "FAIL")
    check("V8 release 未标定 → STATE_GATE 原因", rel_res["verdictReasons"], ["HARD:S5"])

    # V9 · topViolations 全序（硬先、|dev| 降序、kind、rowIndex），确定性
    vs = [
        {"severity": "SOFT", "kind": "SHAPE_DRIFT", "deviationPpm": 900, "rowIndex": 3},
        {"severity": "HARD", "kind": "ANCHOR_DEVIATION", "deviationPpm": 231, "rowIndex": 7},
        {"severity": "HARD", "kind": "ANCHOR_DEVIATION", "deviationPpm": 231, "rowIndex": 2},
        {"severity": "SOFT", "kind": "PERF_BUDGET", "deviationPpm": None, "rowIndex": 0},
        {"severity": "HARD", "kind": "ANCHOR_MISSING", "deviationPpm": None, "rowIndex": 5},
    ]
    ordered = sort_violations(list(vs))
    check("V9 首项 = HARD 且 |dev| 最大", (ordered[0]["severity"], ordered[0]["rowIndex"]), ("HARD", 2))
    check("V9 次项 rowIndex 升序破平局", (ordered[1]["severity"], ordered[1]["rowIndex"]), ("HARD", 7))
    check("V9 第三项 = HARD 无 dev", ordered[2]["kind"], "ANCHOR_MISSING")
    check("V9 第四项 = SOFT |dev| 大者", (ordered[3]["severity"], ordered[3]["rowIndex"]), ("SOFT", 3))
    check("V9 末项 = SOFT 无 dev", ordered[4]["kind"], "PERF_BUDGET")
    check("V9 rank 从 1 起", [v["rank"] for v in ordered], [1, 2, 3, 4, 5])

    # V9b · 20 条上限
    many = [{"severity": "SOFT", "kind": "SHAPE_DRIFT", "deviationPpm": i, "rowIndex": i} for i in range(30)]
    check("V9b 上限 20", len(sort_violations(many)), 20)

    # V10 · int64 界（B-10）：最大锚 × 最大 denSum 不溢出
    check("V10 A×denSum 上界", 14_400_000 * 12 * 1_000_000 <= 2**63 - 1, True)

    # V11 · notes[] 三条固定锚点注在（I12 / S14-A12）
    scaffold = report_scaffold()
    check("V11 notes 三条", [n["id"] for n in scaffold["notes"]],
          ["anchor.purepan", "anchor.cn7nine", "anchor.fullvoidcd"])
    check("V11 notes 无空串", all(n["text"].strip() for n in scaffold["notes"]), True)
    check("V11 notes 落点非空", all(n["landing"].strip() for n in scaffold["notes"]), True)

    for ok, name, actual, expected in results:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            print(f"[{mark}] {name}: actual={actual!r} expected={expected!r}")
        else:
            print(f"[{mark}] {name}")
    print(f"\n{passed} passed, {failed} failed, {passed + failed} total")
    return passed, failed


if __name__ == "__main__":
    p, f = run_vectors()
    raise SystemExit(0 if f == 0 else 1)
