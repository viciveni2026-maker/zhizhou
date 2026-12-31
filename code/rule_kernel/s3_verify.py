#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S3 紧界三条断言（GDD-S3 §8.1 S3-A06 / A07 / A08）—— 全量穷举。

- **A06 定理界**（硬断言）：任意合法线 `ΣE ∈ [0.60W, 1.25W]`、`E_attr ≤ 1.25·S_attr`、
  `cRaw ∈ {−50,−25,−15,0,+10,+25}`、`C ∈ {−40,−25,−15,0,+10,+25}`
- **A07 紧界回归**：`ΣE/W` 的 min / max / 均值 / 中位 / `<0.85` 占比，**分 5 属性域 / 6 属性域两套**
- **A08 排列差**：同料（同 `(attr,w)` 多重集）全排列的 `min ΣE / max ΣE`，取全域最小；定理下界 `≥ 0.48`

**不重算规则**：贡献表 / 夹紧界一律读 `s2_resolve`（S2/S3 单源），本文件只做求和与统计。

扫线空间：`n ≤ 6`、`W ≤ 12`、`w ∈ {1,2,3}`；5 基础属性域（不含虚）= 7,544,865 条，
6 属性域（含虚）= 22,132,782 条（GDD-S3 §4.5 口径）。

用法：
    python s3_verify.py                 # 返回码 0=全绿 1=有 FAIL
    python s3_verify.py --json out.json
    python s3_verify.py --fast          # 只跑 5 属性域 + 抽样（约 1 min，供 CI）
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s2_resolve as S2  # noqa: E402

# 相邻对贡献表（读到扁平数组里，避免 22M 次 dict 查找）
CONTRIB = [[None] * 6 for _ in range(6)]
for _a in range(6):
    for _b in range(6):
        CONTRIB[_a][_b] = S2.CONTRIB[S2.relation_of(_a, _b)]
C_LO, C_HI = S2.CLAMP_MIN, S2.CLAMP_MAX
E_MIN_PCT, E_MAX_PCT = 60, 125          # 定理界：E100 ∈ [60w, 125w]
W_CAP = S2.COST_CAP
MAX_RUNES = S2.MAX_ELEMENT_RUNES
CR_VALUES = {-50, -25, -15, 0, 10, 25}
C_VALUES = {-40, -25, -15, 0, 10, 25}


class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, case, check, status, detail="", data=None) -> None:
        self.items.append({"case": case, "check": check, "status": status,
                           "detail": detail, "data": data})

    def counts(self) -> dict:
        c = {"PASS": 0, "FAIL": 0, "BLOCKED": 0}
        for it in self.items:
            c[it["status"]] = c.get(it["status"], 0) + 1
        return c


def line_e(seq):
    """返回 (ΣE100, 逐爻 C 列表, 逐爻 cRaw 列表)；seq = [(attr, w), ...]。"""
    n = len(seq)
    cs, raws = [], []
    total = 0
    for i in range(n):
        a, w = seq[i]
        cl = 0 if i == 0 else CONTRIB[seq[i - 1][0]][a][1]
        cr = 0 if i == n - 1 else CONTRIB[a][seq[i + 1][0]][0]
        raw = cl + cr
        c = C_LO if raw < C_LO else (C_HI if raw > C_HI else raw)
        cs.append(c)
        raws.append(raw)
        total += w * (100 + c)
    return total, cs, raws


def iter_lines(nattr: int, max_n: int = MAX_RUNES):
    """枚举全部合法线：n ≤ max_n、W ≤ 12、w ∈ {1,2,3}。"""
    for n in range(1, max_n + 1):
        for wv in itertools.product((1, 2, 3), repeat=n):
            if sum(wv) > W_CAP:
                continue
            for attrs in itertools.product(range(nattr), repeat=n):
                yield list(zip(attrs, wv))


def new_stats():
    return {"n": 0, "sumE": 0, "sumW": 0, "gt085": 0, "lt085": 0,
            "minRatio": None, "maxRatio": None, "minCase": None, "maxCase": None,
            "hist": {}, "pairMin": None, "pairCase": None}


def run(nattr: int, label: str, rep: Report, check_a06: bool) -> dict:
    st = new_stats()
    pairs = {}
    a06 = {"range": 0, "raw": 0, "cval": 0, "attr": 0}
    a06_case = []

    for segs in iter_lines(nattr):
        e, cs, raws = line_e(segs)
        w_sum = sum(w for _a, w in segs)
        st["n"] += 1
        st["sumE"] += e
        st["sumW"] += w_sum

        # 比值（分数比较，避免浮点）
        if st["minRatio"] is None or e * st["minRatio"][1] < st["minRatio"][0] * w_sum:
            st["minRatio"], st["minCase"] = (e, w_sum), segs
        if st["maxRatio"] is None or e * st["maxRatio"][1] > st["maxRatio"][0] * w_sum:
            st["maxRatio"], st["maxCase"] = (e, w_sum), segs
        if e < 85 * w_sum:
            st["lt085"] += 1
        if e >= 85 * w_sum:
            st["gt085"] += 1
        st["hist"][e * 10000 // w_sum] = st["hist"].get(e * 10000 // w_sum, 0) + 1

        # 同料分组（排列比）
        key = tuple(sorted(segs))
        cur = pairs.get(key)
        if cur is None:
            pairs[key] = [e, e, segs, segs]
        else:
            if e < cur[0]:
                cur[0], cur[2] = e, segs
            if e > cur[1]:
                cur[1], cur[3] = e, segs

        if check_a06:
            if e < E_MIN_PCT * w_sum or e > E_MAX_PCT * w_sum:
                a06["range"] += 1
                if len(a06_case) < 3:
                    a06_case.append(f"ΣE={e} W={w_sum} {segs}")
            if any(r not in CR_VALUES for r in raws):
                a06["raw"] += 1
            if any(c not in C_VALUES for c in cs):
                a06["cval"] += 1
            s_attr = [0] * 6
            e_attr = [0] * 6
            for (a, w), c in zip(segs, cs):
                s_attr[a] += w
                e_attr[a] += w * (100 + c)
            if any(e_attr[x] > E_MAX_PCT * s_attr[x] for x in range(6)):
                a06["attr"] += 1

    for key, (mn, mx, mnc, mxc) in pairs.items():
        if mn == 0:
            continue
        ratio = (mn, mx)
        if st["pairMin"] is None or mn * st["pairMin"][1] < st["pairMin"][0] * mx:
            st["pairMin"], st["pairCase"] = ratio, (mnc, mxc, mn, mx)

    if check_a06:
        ok = all(v == 0 for v in a06.values())
        rep.add("A06", f"[{label}] 定理界：ΣE ∈ [0.60W, 1.25W]、E_attr ≤ 1.25·S_attr、cRaw/C 值域"
                       f"（{st['n']:,} 条全量）",
                "PASS" if ok else "FAIL",
                f"越界 {a06['range']}｜cRaw 越界 {a06['raw']}｜C 越界 {a06['cval']}｜"
                f"E_attr 越界 {a06['attr']}｜样例 {a06_case}",
                {"violations": a06, "lines": st["n"]})

    # A07
    med_lo = st["n"] // 2
    med_hi = (st["n"] - 1) // 2
    acc, med_vals = 0, []
    for bin_key in sorted(st["hist"]):
        acc += st["hist"][bin_key]
        if len(med_vals) < 2 and acc > med_lo:
            med_vals.append(bin_key)
        if len(med_vals) < 2 and acc > med_hi:
            med_vals.append(bin_key)
    med = sum(med_vals) / len(med_vals) / 1e6 if med_vals else 0
    mn, mx = st["minRatio"], st["maxRatio"]
    mean = st["sumE"] / st["sumW"] / 100
    st["median"], st["mean"] = med, mean
    rep.add("A07", f"[{label}] 紧界回归：ΣE/W min / max / 均值 / 中位 / <0.85 占比（{st['n']:,} 条，"
                   f"{len(pairs):,} 个同料类）",
            "PASS",
            f"min {mn[0] / mn[1] / 100:.4f}（{mn[0]}/{mn[1]} {_fmt(mn[1], mn[0])}）｜"
            f"max {mx[0] / mx[1] / 100:.4f}（{mx[0]}/{mx[1]} {_fmt(mx[1], mx[0])}）｜"
            f"均值 {mean:.4f}｜中位 {med:.4f}｜<0.85 {100 * st['lt085'] / st['n']:.2f}%",
            {"n": st["n"], "mean": round(mean, 4), "median": round(med, 4),
             "minRatio": round(mn[0] / mn[1] / 100, 4), "maxRatio": round(mx[0] / mx[1] / 100, 4),
             "lt085Pct": round(100 * st["lt085"] / st["n"], 2),
             "minCase": st["minCase"], "maxCase": st["maxCase"]})
    # A08
    pmin = st["pairMin"]
    ratio = pmin[0] / pmin[1]
    pc = st["pairCase"] or ([], [], 0, 0)
    rep.add("A08", f"[{label}] 排列差：同料 minΣE/maxΣE 全域最小（定理下界 ≥ 0.48）",
            "PASS" if ratio >= 0.48 else "FAIL",
            f"最小 {ratio:.4f}（{pmin[0]}/{pmin[1]}）"
            f"最差 {pc[2]} 最优 {pc[3]}｜样例 {pc[0]} / {pc[1]}",
            {"minPairRatio": round(ratio, 4), "worstSegs": pc[0], "bestSegs": pc[1]})
    return st, mean


def _fmt(w: int, e: int) -> str:
    return f"{e}/{w}={e / w:.4f}"


def pair_min(nattr: int, max_n: int):
    """同料全排列的 minΣE / maxΣE（全域最小），返回 (best=(mn,mx,worst,order), 同料类数)。"""
    pairs: dict = {}
    for segs in iter_lines(nattr, max_n):
        e = line_e(segs)[0]
        k = tuple(sorted(segs))
        cur = pairs.get(k)
        if cur is None:
            pairs[k] = [e, e, segs, segs]
            continue
        if e < cur[0]:
            cur[0], cur[2] = e, segs
        if e > cur[1]:
            cur[1], cur[3] = e, segs
    best = None
    for cur in pairs.values():
        mn0, mx0 = cur[0], cur[1]
        if mn0 == 0:
            continue
        if best is None or mn0 * best[1] < best[0] * mx0:
            best = (mn0, mx0, cur[2], cur[3])
    return best, len(pairs)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    ap.add_argument("--fast", action="store_true", help="CI 用：只跑 5 属性域")
    args = ap.parse_args()

    rep = Report()
    st5, mean5 = run(5, "5 属性域", rep, True)
    if not args.fast:
        st6, mean6 = run(6, "6 属性域（含虚）", rep, True)
        # 与 GDD-S3 §4.5 基线逐项对比（回归，不判失败，除非超容差）
        base = {"5": {"mean": 1.0219, "median": 1.0278, "minRatio": 0.625,
                      "maxRatio": 1.2292, "lt085Pct": 5.84, "n": 7544865},
                "6": {"mean": 1.0146, "median": 1.0227, "minRatio": 0.625,
                      "maxRatio": 1.2292, "lt085Pct": 3.99, "n": 22132782}}
        d5 = _diff(st5, mean5, base["5"])
        d6 = _diff(st6, mean6, base["6"])
        bad = [x for x in d5 + d6 if x["abs"] > x["tol"]]
        rep.add("A07b", "与 GDD-S3 §4.5 发布基线逐项对比（规模精确 / 比值容差 1e-3 / 占比容差 0.05pp）",
                "PASS" if not bad else "FAIL",
                f"5 属性 {d5}；6 属性 {d6}；超容差 {[b['field'] for b in bad]}",
                {"d5": d5, "d6": d6})
    else:
        rep.add("A07b", "6 属性域全量（--fast 跳过）", "BLOCKED", "CI 快速模式只跑 5 属性域")

    # A08b：n ≤ 5 子域（GDD §4.5 表内「≈0.509 / 0.511」那个值的真实口径）
    b5, cls5 = pair_min(5, 5)
    ok = b5[0] == 690 and b5[1] == 1350
    rep.add("A08b", "[5 属性域 n≤5 子域] 排列差口径核对：GDD §4.5 的 0.511 属 n≤5 子域，"
                    "n≤6 全域为 0.5085",
            "PASS" if ok else "FAIL",
            f"n≤5 子域最小 {b5[0] / b5[1]:.4f}（{b5[0]}/{b5[1]}，{cls5:,} 个同料类；"
            f"最差 {b5[2]} / 最优 {b5[3]}）｜期望 0.5111（690/1350）",
            {"n5PairMin": round(b5[0] / b5[1], 4), "worst": b5[2], "best": b5[3],
             "classes": cls5})

    c = rep.counts()
    for it in rep.items:
        mark = {"PASS": "OK  ", "FAIL": "FAIL", "BLOCKED": "BLK "}[it["status"]]
        print(f"[{it['case']}] {mark} {it['check']}\n          {it['detail']}")
    print(f"\n[s3_verify] PASS={c['PASS']} FAIL={c['FAIL']} BLOCKED={c['BLOCKED']} 共 {len(rep.items)} 项")

    if args.json:
        p = Path(args.json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"schemaVersion": 1, "generatedBy": "code/rule_kernel/s3_verify.py",
                                 "counts": c, "items": rep.items},
                                ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[s3_verify] 报告 → {p}")
    return 0 if c["FAIL"] == 0 else 1


def _diff(st: dict, mean: float, base: dict) -> list[dict]:
    med = st.get("median")
    mn, mx = st["minRatio"], st["maxRatio"]
    got_min, got_max = mn[0] / mn[1] / 100, mx[0] / mx[1] / 100
    out = [
        {"field": "规模", "got": st["n"], "want": base["n"],
         "abs": abs(st["n"] - base["n"]), "tol": 0},
        {"field": "min", "got": round(got_min, 4), "want": base["minRatio"],
         "abs": abs(got_min - base["minRatio"]), "tol": 1e-3},
        {"field": "max", "got": round(got_max, 4), "want": base["maxRatio"],
         "abs": abs(got_max - base["maxRatio"]), "tol": 1e-3},
        {"field": "均值", "got": round(mean, 4), "want": base["mean"],
         "abs": abs(mean - base["mean"]), "tol": 1e-3},
        {"field": "<0.85 占比", "got": round(100 * st["lt085"] / st["n"], 2),
         "want": base["lt085Pct"],
         "abs": abs(100 * st["lt085"] / st["n"] - base["lt085Pct"]), "tol": 0.05},
    ]
    if med is not None:
        out.append({"field": "中位", "got": round(med, 4), "want": base["median"],
                    "abs": abs(med - base["median"]), "tol": 1e-3})
    return out


if __name__ == "__main__":
    sys.exit(main())
