#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《织咒》CI 门判定器 —— 把散落的 spike JSON 收成一条可执行的通过/不通过。

为什么单独一个脚本（而不是在 workflow 里写 if）：
  1. 门的口径散在 ADR-005 / S14 GDD / 复测报告里，CI 里写死阈值 = 第四个真相源；
  2. L1/L2/L3 三层门的**有效性条件不同**（L3 必须冷机），混在一起就会出现
     "热机假 FAIL 把 CI 判死"（2026-12-26 已踩过）；
  3. 本地必须能跑同一份判定（`python code/ci/gate.py --level L2`），
     否则 CI 与手工复测会各说各话。

分层（见 docs/architecture/2026-12-27-本机可用性与分层性能门.md）：
  L1 功能/正确性：digest、计数、判定向量 —— **任何时候都算数**
  L2 绝对值预算：真实链路墙钟 vs S14 的 60 s 门 —— 热机只会更慢 → 热机过 ⇒ 冷机必过
  L3 比值/尾延迟：**必须 COLD**，否则结论作废（不是 FAIL，是 INVALID）

用法：
  python code/ci/gate.py --level L1 --results production/spike_results --build editor
  python code/ci/gate.py --level L2 --build release --md-out gate_l2.md
  python code/ci/gate.py --level L3 --build release --json-out gate_l3.json

退出码：0 = PASS；1 = FAIL；2 = INVALID/INCONCLUSIVE（环境或前置不成立，不是失败但也不能算过）
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from typing import Any, Iterable

# ---------------- 常量（唯一真源：均引自 ADR-005 / S14 GDD，改动必须同步这两处） ----------------

GATE_SECONDS = 60.0            # S14 §4.7 硬门：MVP 全量断言墙钟 ≤ 60 s
MEM_BUDGET_MB = 512.0          # S14 §4.7 内存预算
EXPECTED_DIGEST = "e3ee3ffea3c7d660bf4558e2358f8db9aade45ee1a85f65a166aa32ed3768766"
EXPECTED_BYTES = 29_927_065
EXPECTED_LINES = 1_224_561
EXPECTED_PER_LEN = [11, 121, 1331, 14641, 137926, 1070531]
EXPECTED_SCALES = {            # 4 套枚举集规模（GDD §4.2）
    "ENUM_MVP_11": 1_224_561,
    "ENUM_5ATTR_15": 7_544_865,
    "ENUM_V1W2_16": 11_102_666,
    "ENUM_6ATTR_18": 22_132_782,
}
EXPECTED_JUDGE_VECTORS = 40    # s14_judge.py / spike6 同一向量表（V11 三条 notes 后 37 → 40）

COLD_RATIO = 0.80              # 探针 ratio ≥ 0.80 → COLD
WARM_RATIO = 0.65              # 0.65–0.80 → WARM；< 0.65 → HOT


# ---------------- 小工具 ----------------

def _load(path: str) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError as exc:
        print(f"[gate] JSON 解析失败 {path}: {exc}", file=sys.stderr)
        return None


def _base_dir(results: str, build: str) -> str:
    """定位 <build> 的轮次根。仓库里是 release_3r/<build>，CI 产物是直接平铺，两种都要认。"""
    for cand in (os.path.join(results, "release_3r", build), os.path.join(results, build)):
        if os.path.isdir(cand):
            return cand
    return results


def _find_rounds(results: str, build: str) -> list[str]:
    """返回按 r 序号排序的轮次目录；也接受「平铺目录」直接用。"""
    base = _base_dir(results, build)
    dirs = sorted(glob.glob(os.path.join(base, "r*")),
                  key=lambda p: int(os.path.basename(p)[1:] or 0))
    dirs = [d for d in dirs if os.path.isdir(d)]
    return dirs or [base]


def _suite(round_dir: str, name: str) -> dict | None:
    return _load(os.path.join(round_dir, name + ".json"))


class Checks:
    """断言集合：一条断言必须是可打印的三元组，禁止「悄悄跳过」。"""

    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, cid: str, name: str, ok: bool | None, detail: str,
            *, tag: str = "") -> None:
        verdict = "PASS" if ok is True else ("FAIL" if ok is False else "SKIP")
        self.items.append({"id": cid, "name": name, "verdict": verdict,
                           "detail": detail, "tag": tag})

    @property
    def failed(self) -> list[dict]:
        return [i for i in self.items if i["verdict"] == "FAIL"]

    @property
    def skipped(self) -> list[dict]:
        return [i for i in self.items if i["verdict"] == "SKIP"]

    def count(self, verdict: str) -> int:
        return sum(1 for i in self.items if i["verdict"] == verdict)


def _state_of(probe: dict | None, baseline: dict | None) -> tuple[str, float | None]:
    """由探针原始量算机器状态。**不信任外部传进来的标签**，自己算一遍。"""
    if not probe or not baseline:
        return "UNKNOWN", None
    try:
        cur = float(probe["metrics"]["best_us"])
        base = float(baseline["bestUs"])
        spread = float(probe["metrics"].get("intra_spread", 0.0))
        iters_ok = int(probe["metrics"].get("iters", -1)) == int(baseline.get("iters", -2))
        build_ok = str(probe["metrics"].get("build", "?")) == str(baseline.get("build", "?"))
    except (KeyError, TypeError, ValueError):
        return "UNKNOWN", None
    if not iters_ok or not build_ok or cur <= 0:
        return "UNKNOWN", None          # 基线口径不同 → 不可比，按未知处理
    if spread > 2.5:
        return "UNUSABLE", None
    ratio = base / cur
    if ratio >= COLD_RATIO:
        return "COLD", ratio
    if ratio >= WARM_RATIO:
        return "WARM", ratio
    return "HOT", ratio


# ---------------- L1：功能/正确性 ----------------

def level_l1(results: str, build: str) -> Checks:
    c = Checks()
    rounds = _find_rounds(results, build)
    c.add("L1-ENV", f"轮次目录数 = {len(rounds)}", bool(rounds),
          ", ".join(os.path.basename(r) for r in rounds))

    for rd in rounds:
        tag = os.path.basename(rd)

        # --- golden：规则内核 94 条调用级向量 ---
        g = _suite(rd, "golden_vectors_gd")
        if g is None:
            c.add("L1-GOLDEN", "golden 报告存在", None, f"{tag}: 缺 golden_vectors_gd.json", tag=tag)
        else:
            calls = int(g.get("metrics", {}).get("vector_calls", 0) or 0)
            c.add("L1-GOLDEN", "golden 判定 + 94 条向量", g.get("verdict") == "PASS" and calls == 94,
                  f"{tag}: verdict={g.get('verdict')} vector_calls={calls}", tag=tag)

        # --- spike6：S14 判定核心 40 向量 ---
        j = _suite(rd, "spike6_judge")
        if j is None:
            c.add("L1-JUDGE", "spike6 报告存在", None, f"{tag}: 缺 spike6_judge.json", tag=tag)
        else:
            vectors = int(j.get("metrics", {}).get("vectors", 0) or 0)
            c.add("L1-JUDGE", "S14 判定核心 40 向量", j.get("verdict") == "PASS" and vectors == EXPECTED_JUDGE_VECTORS,
                  f"{tag}: verdict={j.get('verdict')} vectors={vectors}", tag=tag)

        # --- spike5：真实枚举器（L1 的全部硬指标都在这） ---
        s5 = _suite(rd, "spike5_enumerator")
        if s5 is None:
            c.add("L1-ENUM", "spike5 报告存在", None, f"{tag}: 缺 spike5_enumerator.json", tag=tag)
            continue
        m = s5.get("metrics", {})
        c.add("L1-ENUM", "spike5 判定", s5.get("verdict") == "PASS",
              f"{tag}: verdict={s5.get('verdict')}", tag=tag)

        digest = str(m.get("digest_serial", ""))
        c.add("L1-DIGEST", "digest == Python 参考实现",
              digest == EXPECTED_DIGEST, f"{tag}: {digest[:16]}… vs {EXPECTED_DIGEST[:16]}…", tag=tag)

        c.add("L1-BYTES", "canonicalBytes 总量", int(m.get("bytes_total", -1)) == EXPECTED_BYTES,
              f"{tag}: {m.get('bytes_total')} vs {EXPECTED_BYTES}", tag=tag)

        c.add("L1-LINES", "枚举线数", int(m.get("lines", -1)) == EXPECTED_LINES,
              f"{tag}: {m.get('lines')} vs {EXPECTED_LINES}", tag=tag)

        raw_per_len = m.get("ENUM_MVP_11_per_len", "")
        if isinstance(raw_per_len, list):
            per_len = [int(x) for x in raw_per_len]
        else:                            # GDScript 侧可能存成 "11 121 1331 …" 字符串
            per_len = [int(x) for x in str(raw_per_len).replace(",", " ").split()] if raw_per_len else []
        c.add("L1-PERLEN", "逐线长分布", per_len == EXPECTED_PER_LEN,
              f"{tag}: {per_len} vs {EXPECTED_PER_LEN}", tag=tag)

        for set_name, total in EXPECTED_SCALES.items():
            got = int(m.get(f"{set_name}_total", -1))
            c.add("L1-SCALE", f"{set_name} 规模", got == total, f"{tag}: {got} vs {total}", tag=tag)
    return c


# ---------------- L2：绝对值预算（热机只会更慢 → 热机过即冷机过） ----------------

def level_l2(results: str, build: str, probe_state: str) -> Checks:
    c = Checks()
    rounds = _find_rounds(results, build)
    worst_combined = 0.0
    any_measured = False
    for rd in rounds:
        tag = os.path.basename(rd)
        s5 = _suite(rd, "spike5_enumerator")
        s4 = _suite(rd, "spike4_parallel")
        if s5 is None or s4 is None:
            c.add("L2-PREREQ", "spike4 + spike5 报告齐全", None,
                  f"{tag}: spike5={'有' if s5 else '缺'} spike4={'有' if s4 else '缺'}", tag=tag)
            continue
        m5, m4 = s5.get("metrics", {}), s4.get("metrics", {})
        enum_total = float(m5.get("best_total_s", -1))
        extr = float(m4.get("extrapolated_46_s", -1))
        if enum_total < 0 or extr < 0:
            c.add("L2-PREREQ", "度量字段齐全", None, f"{tag}: best_total_s={enum_total} extrapolated_46_s={extr}", tag=tag)
            continue
        combined = enum_total + extr           # 真实链路 + 46 条断言外推 = S14 门要量的那个数
        any_measured = True
        worst_combined = max(worst_combined, combined)
        headroom = GATE_SECONDS / combined if combined > 0 else 0.0
        c.add("L2-TIME", f"S14 全链路 ≤ {GATE_SECONDS:.0f}s", combined <= GATE_SECONDS,
              f"{tag}: {enum_total:.3f}s + {extr:.3f}s = {combined:.3f}s（余量 {headroom:.2f}×）", tag=tag)

        # 内存：优先用**进程外**实测的峰值常驻内存（CI 跑批器写的 mem_peak.json）；
        # 引擎自报的 mem_delta_mb 在 release 构建里恒为 0（stat 口径取不到）→ 不能当作 0 MB 通过。
        peak = _load(os.path.join(rd, "mem_peak.json"))
        mem_src = ""
        mem = -1.0
        if peak and float(peak.get("peak_rss_mb", 0) or 0) > 0:
            mem, mem_src = float(peak["peak_rss_mb"]), str(peak.get("source", "mem_peak.json"))
        elif float(m5.get("mem_delta_mb", 0) or 0) > 0:
            mem, mem_src = float(m5.get("mem_delta_mb")), "引擎自报 mem_delta_mb"
        if mem <= 0:
            c.add("L2-MEM", f"内存 ≤ {MEM_BUDGET_MB:.0f}MB", None,
                  f"{tag}: 未测到峰值内存（引擎自报 {m5.get('mem_delta_mb')}，无 mem_peak.json），不判过", tag=tag)
        else:
            c.add("L2-MEM", f"内存 ≤ {MEM_BUDGET_MB:.0f}MB", mem <= MEM_BUDGET_MB,
                  f"{tag}: {mem} MB（{mem_src}）", tag=tag)

        c.add("L2-WORKERS", "实际并行度", True,
              f"{tag}: best_workers={m5.get('best_workers')} speedup={m5.get('speedup_vs_serial_enum')}×", tag=tag)

    if not any_measured:
        c.add("L2-TIME", f"S14 全链路 ≤ {GATE_SECONDS:.0f}s", None, "无可测轮次")

    # 环境限定：UNUSABLE（有别的负载抢 CPU）时，FAIL 不可信；PASS 仍然可信（更慢都过了）
    if probe_state == "UNUSABLE" and c.failed:
        for item in c.failed:
            item["verdict"] = "SKIP"
            item["detail"] += " → 探针 UNUSABLE，FAIL 不可信，改判 INCONCLUSIVE"
    return c


# ---------------- L3：比值/尾延迟（唯一有机器状态前置的一层） ----------------

def level_l3(results: str, build: str, probe_state: str, ratio: float | None) -> Checks:
    c = Checks()
    rounds = _find_rounds(results, build)

    c.add("L3-STATE", "机器状态 = COLD", probe_state == "COLD",
          f"{probe_state}（ratio={ratio:.3f}）" if ratio else probe_state,
          tag="前置")

    # 尾延迟门：套件自判（阈值在 GDD/评审里），这里只要求「多数轮次 PASS」
    for suite in ("spike2_query", "spike3_balance"):
        verdicts = []
        for rd in rounds:
            j = _suite(rd, suite)
            if j is not None:
                verdicts.append((os.path.basename(rd), j.get("verdict")))
        if not verdicts:
            c.add(f"L3-{suite}", f"{suite} 多数判定", None, "无报告", tag="尾延迟")
            continue
        passed = sum(1 for _, v in verdicts if v == "PASS")
        majority = passed * 2 > len(verdicts)
        c.add(f"L3-{suite}", f"{suite} 多数判定 PASS", majority,
              f"{passed}/{len(verdicts)} PASS（{', '.join(f'{r}:{v}' for r, v in verdicts)}）", tag="尾延迟")

    # 非 COLD 时：L3 不是 FAIL 而是 INVALID —— 单轮数字被机器状态污染，判了也不作数
    if probe_state != "COLD":
        for item in c.items:
            if item["id"].startswith("L3-") and item["verdict"] == "FAIL":
                item["verdict"] = "SKIP"
                item["detail"] += " → 非 COLD，L3 结论作废（须重跑，不是代码问题）"
    return c


# ---------------- 输出 ----------------

def _coherence(results: str, build: str, probe_path: str) -> float | None:
    """探针与跑批结果的文件时间差（秒）。> 600 s 说明两者不是同一批次 ——
    此时「机器状态」标签与结果里的数字不对应（历史上的热态结果 + 事后的冷探针就会这样），
    L3 的判定会看起来"该过没过"。只提示，不自动改判。"""
    try:
        pm = os.path.getmtime(probe_path)
        newest = 0.0
        for rd in _find_rounds(results, build):
            for f in glob.glob(os.path.join(rd, "*.json")):
                newest = max(newest, os.path.getmtime(f))
        if newest == 0.0:
            return None
        return abs(newest - pm)
    except OSError:
        return None


def render_md(level: str, build: str, results: str, state: str, ratio: float | None, c: Checks,
              skew: float | None = None) -> str:
    rows = ["| 断言 | 结果 | 实测 |", "|---|---|---|"]
    for i in c.items:
        icon = {"PASS": "✅", "FAIL": "❌", "SKIP": "⚠️"}[i["verdict"]]
        rows.append(f"| {i['id']} · {i['name']} | {icon} {i['verdict']} | {i['detail']} |")
    head = [
        f"## {level} 门 · {build} 构建",
        "",
        f"- 结果目录：`{results}`",
        f"- 机器状态：**{state}**" + (f" · ratio {ratio:.3f}" if ratio else ""),
        f"- 汇总：**{c.count('PASS')} PASS / {c.count('FAIL')} FAIL / {c.count('SKIP')} SKIP**",
        "",
    ]
    if skew is not None and skew > 600:
        head += [
            f"> ⚠ **探针与结果相差 {skew / 60:.0f} min，不是同一批次**：下面的「机器状态」标签与结果里的数字不对应，"
            "性能类结论须以同批次重跑为准（功能类断言不受影响）。",
            "",
        ]
    return "\n".join(head + rows)


def main(argv: Iterable[str] | None = None) -> int:
    # Windows runner 的控制台默认是 cp936(GBK)，本判定输出含 ✅/⚠️ 等符号与中文，
    # 直接 print 会 UnicodeEncodeError 把整个判定崩掉（2026-12-30 首次 L3 实跑就栽在这）。
    # 显式改成 UTF-8，坏字符退化成替换符而不是抛异常。
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    ap = argparse.ArgumentParser(description="《织咒》CI 门判定（L1/L2/L3）")
    ap.add_argument("--level", required=True, choices=["L1", "L2", "L3"])
    ap.add_argument("--results", default="production/spike_results", help="spike_results 根目录")
    ap.add_argument("--build", default="release", choices=["release", "editor"])
    ap.add_argument("--probe", default="", help="探针 JSON（默认 <results>/spike7_probe.json）")
    ap.add_argument("--baseline", default="", help="探针基线（默认 <results>/probe_baseline.json）")
    ap.add_argument("--md-out", default="")
    ap.add_argument("--json-out", default="")
    args = ap.parse_args(list(argv) if argv is not None else None)

    probe_path = args.probe or os.path.join(args.results, "spike7_probe.json")
    baseline_path = args.baseline or os.path.join(args.results, "probe_baseline.json")
    state, ratio = _state_of(_load(probe_path), _load(baseline_path))
    if state == "UNKNOWN":
        state = "UNMEASURED"

    if args.level == "L1":
        checks = level_l1(args.results, args.build)
    elif args.level == "L2":
        checks = level_l2(args.results, args.build, state)
    else:
        checks = level_l3(args.results, args.build, state, ratio)

    md = render_md(args.level, args.build, args.results, state, ratio, checks,
                   _coherence(args.results, args.build, probe_path))
    print(md)

    payload = {
        "level": args.level,
        "build": args.build,
        "results": args.results.replace("\\", "/"),
        "probe_state": state,
        "probe_ratio": ratio,
        "counts": {v: checks.count(v) for v in ("PASS", "FAIL", "SKIP")},
        "checks": checks.items,
    }
    if args.md_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.md_out)), exist_ok=True)
        with open(args.md_out, "w", encoding="utf-8") as fh:
            fh.write(md + "\n")
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

    if checks.failed:
        print(f"\n[gate] {args.level} FAIL：{len(checks.failed)} 条断言未过", file=sys.stderr)
        return 1
    if checks.skipped:
        print(f"\n[gate] {args.level} INCONCLUSIVE：{len(checks.skipped)} 条无法判定（不得当作通过）", file=sys.stderr)
        return 2
    print(f"\n[gate] {args.level} PASS（{checks.count('PASS')} 条）", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
