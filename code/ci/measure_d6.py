#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADR-005 D6 的 CI 重测器 —— 在**目标 CI 机器**上把「默认并行度」重新量一遍。

为什么必须有它（ADR-005 V5 的兑现方式）：
  D6 现值 `max(2, min(8, 逻辑核数))`（ADR-005 v1.5 定稿；v1.5 之前写的是"物理核数"，见 ADR §5.4 的 DEF-02 处置）。
  D6 原文自带一句"**若 CI 机器不同，本 ADR 的并行度与余量必须重测后修订**"。
  所以 D6 不能靠人记，要每次在 CI 机器上跑完 spike4 后自动给出比对结论。

判定口径（全部机械可复算，不含主观"差不多"）：
  · 绝对耗时最优并行度 = 各 worker 数里墙钟最小的那个（D6 原文即"绝对时间优先"）
  · 平台期最小值 = 墙钟 ≤ 1.05 × 最优 的最小 worker 数（尾延迟更稳，线程更省）
  · 余量 = 60 s / 外推 46 断言（< 1.5× 触发 ADR-005 D7 复检：是否要重启 GDExtension）
  · 公式值 vs 实测值：一致 → KEEP；不一致 → ADJUST / REOPEN-D7

用法：
  python code/ci/measure_d6.py --results production/spike_results --build release
  python code/ci/measure_d6.py --physical-cores 8 --json-out d6.json

退出码：0 = KEEP（公式值可用）；1 = 需修订（ADJUST 或 REOPEN-D7）；2 = 无数据
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys

GATE_SECONDS = 60.0
HEADROOM_FLOOR = 1.5        # ADR-005 D7 的被动触发线
PLATEAU_TOL = 1.05          # 平台期容差
MODES = ("calls", "inline", "control")


def _load(path: str) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def physical_cores(explicit: int | None) -> tuple[int, str]:
    if explicit:
        return explicit, "CLI --physical-cores"
    # Linux：数 (physical id, core id) 唯一对
    try:
        pairs = set()
        phys = core = None
        with open("/proc/cpuinfo", "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("physical id"):
                    phys = line.split(":")[1].strip()
                elif line.startswith("core id"):
                    core = line.split(":")[1].strip()
                elif line.strip() == "" and phys is not None and core is not None:
                    pairs.add((phys, core))
                    phys = core = None
        if pairs:
            return len(pairs), "/proc/cpuinfo"
    except OSError:
        pass
    return 0, "unknown"


def best_workers(metrics: dict, mode: str) -> tuple[int, float, list[tuple[int, float]]]:
    """返回 (最优 worker 数, 该耗时, [(workers, seconds)...]) —— 只采信实际存在的字段。"""
    series = []
    for w in (1, 2, 4, 8):
        key = f"{mode}_workers_{w}_s" if w > 1 else f"{mode}_workers_1_s"
        val = metrics.get(key)
        if val is None and w == 1:
            val = metrics.get(f"{mode}_serial_s")
        if val is not None:
            series.append((w, float(val)))
    if not series:
        return 0, -1.0, []
    series.sort(key=lambda t: t[1])
    return series[0][0], series[0][1], series


def plateau_workers(series: list[tuple[int, float]], best_s: float) -> int:
    if not series or best_s <= 0:
        return 0
    ok = [w for w, s in series if s <= best_s * PLATEAU_TOL]
    return min(ok) if ok else 0


def main() -> int:
    # Windows runner 控制台是 cp936，输出中文表格会 UnicodeEncodeError → 强制 UTF-8
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    ap = argparse.ArgumentParser(description="ADR-005 D6 并行度 CI 重测")
    ap.add_argument("--results", default="production/spike_results")
    ap.add_argument("--build", default="release", choices=["release", "editor"])
    ap.add_argument("--physical-cores", type=int, default=0)
    ap.add_argument("--json-out", default="")
    ap.add_argument("--md-out", default="")
    args = ap.parse_args()

    base = None
    for cand in (os.path.join(args.results, "release_3r", args.build),
                 os.path.join(args.results, args.build)):
        if os.path.isdir(cand):
            base = cand
            break
    base = base or args.results
    rounds = sorted(glob.glob(os.path.join(base, "r*")),
                    key=lambda p: int(os.path.basename(p)[1:] or 0))
    rounds = [d for d in rounds if os.path.isdir(d)] or [args.results]
    reports = [r for r in (_load(os.path.join(d, "spike4_parallel.json")) for d in rounds) if r]

    if not reports:
        print("[d6] 缺 spike4 报告，无法重测 D6", file=sys.stderr)
        return 2

    # 多轮取中位：单轮的最优 worker 数会被调度抖动带偏
    per_mode: dict[str, dict] = {}
    for mode in MODES:
        elapsed_by_w: dict[int, list[float]] = {}
        eff_by_w: dict[int, list[float]] = {}
        for rep in reports:
            m = rep.get("metrics", {})
            _, _, series = best_workers(m, mode)
            for w, s in series:
                elapsed_by_w.setdefault(w, []).append(s)
            for w in (2, 4, 8):
                eff = m.get(f"{mode}_workers_{w}_efficiency")
                if eff is not None:
                    eff_by_w.setdefault(w, []).append(float(eff))
        if not elapsed_by_w:
            continue
        median = {w: sorted(v)[len(v) // 2] for w, v in elapsed_by_w.items()}
        best_w = min(median, key=lambda w: median[w])
        best_s = median[best_w]
        per_mode[mode] = {
            "median_by_workers": {str(w): round(s, 3) for w, s in sorted(median.items())},
            "best_workers": best_w,
            "best_s": round(best_s, 3),
            "speedup_vs_serial": round(median[min(median)] / best_s, 2) if min(median) in median else None,
            "plateau_workers": plateau_workers(sorted(median.items()), best_s),
            "efficiency_by_workers": {str(w): round(sum(v) / len(v), 2) for w, v in sorted(eff_by_w.items())},
        }

    # D6 结论只看 inline 模式：它是 D4 规定的正式路径（先内联、后并行）
    ref = per_mode.get("inline") or next(iter(per_mode.values()), None)
    if ref is None:
        print("[d6] spike4 报告里没有任何 worker 序列，字段缺失", file=sys.stderr)
        return 2

    phys, phys_src = physical_cores(args.physical_cores or None)
    logical = int(reports[0].get("metrics", {}).get("cpu_cores", 0) or 0)
    if phys <= 0:
        phys = max(1, logical // 2) if logical else 0
        phys_src = f"未取到物理核 → 用逻辑核 {logical} // 2 估算（**不可作 ADR 依据**）"

    formula = max(2, min(8, logical or phys)) if (logical or phys) else 0
    measured = ref["best_workers"]
    extr = max((float(r.get("metrics", {}).get("extrapolated_46_s", -1)) for r in reports), default=-1)
    headroom = (GATE_SECONDS / extr) if extr > 0 else None

    if headroom is not None and headroom < HEADROOM_FLOOR:
        verdict, hint = "REOPEN-D7", f"余量 {headroom:.2f}× < {HEADROOM_FLOOR}× → 触发 ADR-005 D7 复检（是否重启 GDExtension）"
    elif formula and measured == formula:
        verdict, hint = "KEEP", "实测最优并行度 = D6 公式值，D6 无需修订"
    else:
        verdict, hint = "ADJUST", f"实测最优 {measured} worker ≠ 公式值 {formula} → 按实测修订 D6（并同步 §5 余量）"

    md = [
        "## ADR-005 D6 并行度重测（目标 CI 机器）",
        "",
        f"- 物理核：**{phys}**（来源：{phys_src}）· 逻辑核：{logical}",
        f"- D6 公式值（v1.5：按逻辑核）：`max(2, min(8, {logical or phys}))` = **{formula}**",
        f"- 实测最优（inline 模式，多轮取中位）：**{measured} worker**",
        f"- 46 断言外推：{extr:.2f} s → 余量 **{headroom:.2f}×**" if headroom else "- 46 断言外推：缺字段",
        f"- **结论：{verdict}** —— {hint}",
        "",
        "| 模式 | worker=1 | 2 | 4 | 8 | 最优 | 平台期起 | 加速比 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode, d in per_mode.items():
        mb = d["median_by_workers"]
        md.append("| {m} | {a} | {b} | {c} | {e} | **{w}** | {p} | {sp}× |".format(
            m=mode,
            a=mb.get("1", "-"), b=mb.get("2", "-"), c=mb.get("4", "-"), e=mb.get("8", "-"),
            w=d["best_workers"], p=d["plateau_workers"],
            sp=d["speedup_vs_serial"] if d["speedup_vs_serial"] is not None else "-"))
    md += ["", "> 平台期起 = 墙钟 ≤ 1.05×最优 的最小 worker 数；尾延迟优先时选它，绝对耗时优先时选「最优」列。"]

    out_md = "\n".join(md)
    print(out_md)

    payload = {
        "physical_cores": phys, "physical_cores_source": phys_src, "logical_cores": logical,
        "d6_formula": formula, "d6_measured": measured, "verdict": verdict, "hint": hint,
        "extrapolated_46_s": extr, "headroom_x": headroom, "modes": per_mode,
        "rounds": [os.path.basename(d) for d in rounds],
    }
    if args.md_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.md_out)), exist_ok=True)
        open(args.md_out, "w", encoding="utf-8").write(out_md + "\n")
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        json.dump(payload, open(args.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    return 0 if verdict == "KEEP" else 1


if __name__ == "__main__":
    sys.exit(main())
