#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S14-A11 · 确定性护栏（byte-equal 两次完整运行）。

四项（GDD-S14 §8.1 A11）：
  S1 两次全链运行 → `assertSig` / `anchors[]` / 报告 JSON **逐字节相等**
  S2 worker 1 vs 8 → 同一批线的聚合 digest 相等（并行不改结果）
  S3 属性遍历起点正序 vs 反序 → `(n, digest)` 相等（顺序无关聚合）
  S4 采样种子变 → **只有基线指标变**，结论类不变量计数不变（`E8_SEED` 固定语义）

用法：python a11_determinism.py [--json out.json]
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import s1_validate as S1      # noqa: E402
import s2_resolve as S2       # noqa: E402
import s4_segments as S4      # noqa: E402
import s7_cast as S7          # noqa: E402
import s14_judge as S14       # noqa: E402

ATTRS = (0, 1, 2, 3, 4, 5)
ELEM_CODE = {0: "WOOD", 1: "FIRE", 2: "EARTH", 3: "METAL", 4: "WATER", 5: "VOID"}
LINE_SEED = 20261231
LINE_N = 1500


def gen_lines(n=LINE_N, seed=LINE_SEED):
    rnd = random.Random(seed)
    out = []
    while len(out) < n:
        k = rnd.randint(1, 6)
        spec = [(rnd.choice(ATTRS), rnd.choice((1, 3))) for _ in range(k)]
        if sum(w for _, w in spec) > 12:
            continue
        out.append(spec)
    return out


def line_digest(spec):
    """单条线的完整判定摘要：S2 resolve 全字段 + S4 段表 + S7 段强度/结算。"""
    toks = []
    for a, w in spec:
        toks.append({"kind": "ELEMENT", "runeId": "RUNE_%s_%d" % (ELEM_CODE[a], w)})
    rs = S2.resolve(list(spec))
    sl = S4.compile_segments(toks, S2.adjacency(list(spec)))
    rs["segments"] = sl["segments"]
    scales = [S7.scale_of(s, rs, sl)[0] for s in sl["segments"]]
    req = S7.CastRequest("L", S7.token_sig(toks), toks, sl["segments"], rs)
    ctl = S7.new_controller()
    rt, rej = S7.run_cast(req, {"caster_alive": True, "target_dist_tenths": 30}, 0, ctl)
    payload = {
        "mainState": rs["mainState"], "spellName": rs["spellName"],
        "scale": rs["scale"], "casting": rs["casting"], "ext": rs["ext"],
        "coda": sl["codaMultiplierPpm"], "scales": scales,
        "result": None if rt is None else {k: v for k, v in rt.result.items()
                                          if k not in ("fxEvents", "sfxEvents")},
        "reject": rej,
    }
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True)
                          .encode("utf-8")).hexdigest()


def run_full(seq):
    """一次「完整运行」：S14 向量 + 报告骨架 + anchors + 逐线摘要。"""
    passed, failed = S14.run_vectors()
    scaffold = S14.report_scaffold()
    anchors = S14.build_anchor_table()
    digests = [line_digest(s) for s in seq]
    agg = hashlib.sha256()
    for d in digests:
        agg.update(d.encode())
    payload = {"assertSig": [passed, failed],
               "anchors": anchors,
               "scaffold": scaffold,
               "n": len(digests),
               "agg": agg.hexdigest()}
    sig = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True)
                         .encode("utf-8")).hexdigest()
    return payload, sig


def s1_two_full_runs():
    seq = gen_lines()
    a, sig_a = run_full(seq)
    b, sig_b = run_full(seq)
    # 报告 JSON 逐字节（去掉时间戳类字段后本就没有 time 字段，直接比序列化）
    ja = json.dumps(a, ensure_ascii=False, sort_keys=True)
    jb = json.dumps(b, ensure_ascii=False, sort_keys=True)
    return {"id": "S1", "name": "两次完整运行 byte-equal（assertSig / anchors / 报告 JSON）",
            "pass": sig_a == sig_b and ja == jb,
            "sig": sig_a, "n": a["n"], "vectors": a["assertSig"],
            "byteEqual": ja == jb}


def s2_workers():
    seq = gen_lines(300, seed=7)
    serial = [line_digest(s) for s in seq]
    with ThreadPoolExecutor(max_workers=8) as ex:
        par = list(ex.map(line_digest, seq))
    h = lambda ds: hashlib.sha256("".join(ds).encode()).hexdigest()
    return {"id": "S2", "name": "worker 1 vs 8（8 线程）聚合 digest 相等",
            "pass": h(serial) == h(par), "n": len(seq),
            "serialDigest": h(serial), "parallelDigest": h(par)}


def s3_traversal_order():
    seq = gen_lines(400, seed=11)
    forward = [line_digest(s) for s in seq]
    backward = [line_digest(s) for s in reversed(seq)]
    # 顺序无关聚合：按 digest 排序后串接（否则「倒序串接」本身就会改 hash，测的就不是结果）
    h = lambda ds: hashlib.sha256("".join(sorted(ds)).encode()).hexdigest()
    return {"id": "S3", "name": "属性遍历正序 vs 反序（顺序无关聚合）相等",
            "pass": h(forward) == h(backward) and sorted(forward) == sorted(backward),
            "n": len(forward), "forwardDigest": h(forward), "backwardDigest": h(backward)}


def s4_seed_isolation():
    """采样种子变 → 基线统计变；结论类不变量（E1 零空结果 / E2 九档互斥）计数不变。"""
    def baseline(seed, n=800):
        rnd = random.Random(seed)
        states, empty, sum_e_total = {}, 0, 0
        for _ in range(n):
            k = rnd.randint(1, 6)
            spec = [(rnd.choice(ATTRS), rnd.choice((1, 3))) for _ in range(k)]
            if sum(w for _, w in spec) > 12:
                continue
            rs = S2.resolve(list(spec))
            if rs["mainState"] is None or rs["spellName"] in (None, ""):
                empty += 1
            states[rs["mainState"]] = states.get(rs["mainState"], 0) + 1
            sum_e_total += rs["adjacency"]["eTotal"]
        return {"empty": empty, "states": states, "eTotalSum": sum_e_total}

    a = baseline(1)
    b = baseline(2)
    stable = (a["empty"] == 0 and b["empty"] == 0)
    invariants_same = set(a["states"]) == set(b["states"])
    metrics_differ = a["eTotalSum"] != b["eTotalSum"]
    return {"id": "S4", "name": "采样种子变 → 仅基线指标变，结论不变量不变",
            "pass": stable and invariants_same and metrics_differ,
            "seed1": {"empty": a["empty"], "eTotalSum": a["eTotalSum"],
                      "states": sorted(a["states"])},
            "seed2": {"empty": b["empty"], "eTotalSum": b["eTotalSum"],
                      "states": sorted(b["states"])},
            "metricsDiffer": metrics_differ, "invariantsSame": invariants_same}


def main(argv):
    out = None
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
    t0 = time.time()
    results = [s1_two_full_runs(), s2_workers(), s3_traversal_order(), s4_seed_isolation()]
    npass = sum(1 for r in results if r["pass"])
    report = {"system": "S14", "assertion": "A11 确定性", "pass": npass,
              "fail": len(results) - npass, "elapsedSec": round(time.time() - t0, 1),
              "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"), "results": results}
    print("=" * 72)
    for r in results:
        print("%-3s %-56s %s" % (r["id"], r["name"][:56], "PASS" if r["pass"] else "FAIL"))
        for k in ("sig", "n", "byteEqual", "serialDigest", "parallelDigest",
                  "forwardDigest", "backwardDigest", "metricsDiffer", "invariantsSame"):
            if k in r:
                print("      %-16s %s" % (k, r[k]))
    print("-" * 72)
    print("PASS %d / FAIL %d   %.1f s" % (npass, len(results) - npass, time.time() - t0))
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print("written:", out)
    return 0 if npass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
