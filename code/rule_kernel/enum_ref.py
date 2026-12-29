#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S14 真实枚举器 · Python 参考实现（ADR-005 V4 基准）

严格照 design/gdd/systems/balance-validator.md：
  §4.2  4 套枚举集 / 封闭计数 n(L) = #{seq ∈ S^L : Σw ≤ 12}，n = Σ_{L=1..6} n(L)
  §5.1  symbols 排序 (attrIdx 升序, weight 升序)；DFS；cost+w ≤ 12 剪枝；L=1..6
        顺序即 ordinal（线长升序 → 字典序）
  §5.2  canonicalBytes：每爻 u16 attrIdx + u8 weight + u8 modCount + u8[modCount] mods + 线末 0xFF
        enumDigest = sha256(按 ordinal 全序拼接的字节流).hex()

本文件只做两件事：
  1. 用 DP 精确算 4 套的 n(1..6) 与合计，逐项比对 GDD §4.2 表（不符即 FAIL）
  2. 对 ENUM_MVP_11 做完整 DFS 枚举 + canonicalBytes + sha256，给出基准 digest 与字节总量

用法： python enum_ref.py
"""

import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

# 属性序：火 金 木 土 水 虚 → attrIdx 0..5
# 注：S14 只规定字节布局（u16 attrIdx），未规定 attrIdx 的编号来源；
#     本 Spike 取 S1 属性序，已在报告里登记为待上游确认的口径。
ATTR = {"火": 0, "金": 1, "木": 2, "土": 3, "水": 4, "虚": 5}

CAP = 12          # totalCost ≤ 12
MAX_LEN = 6

def syms_weights(spec):
    """spec: [(attrName, weight), ...] → 按 (attrIdx, weight) 升序的 [(attrIdx, weight)]"""
    out = [(ATTR[a], w) for (a, w) in spec]
    out.sort(key=lambda t: (t[0], t[1]))
    return out

SETS = {
    # [1,3]×5 属性 + [2] 虚
    "ENUM_MVP_11":   syms_weights([(a, w) for a in ["火", "金", "木", "土", "水"] for w in (1, 3)] + [("虚", 2)]),
    # [1,2,3]×5
    "ENUM_5ATTR_15": syms_weights([(a, w) for a in ["火", "金", "木", "土", "水"] for w in (1, 2, 3)]),
    # [1,2,3]×5 + [2] 虚
    "ENUM_V1W2_16":  syms_weights([(a, w) for a in ["火", "金", "木", "土", "水"] for w in (1, 2, 3)] + [("虚", 2)]),
    # [1,2,3]×6（含虚）
    "ENUM_6ATTR_18": syms_weights([(a, w) for a in ["火", "金", "木", "土", "水", "虚"] for w in (1, 2, 3)]),
}

# GDD §4.2 表（字面）
GDD = {
    "ENUM_MVP_11":   [11, 121, 1331, 14641, 137926, 1070531],
    "ENUM_5ATTR_15": [15, 225, 3375, 50625, 693750, 6796875],
    "ENUM_V1W2_16":  [16, 256, 4096, 65536, 966076, 10066686],
    "ENUM_6ATTR_18": [18, 324, 5832, 104976, 1726272, 20295360],
}


def counts_dp(symbols):
    """n(L) = #(长度 L 的序列，Σw ≤ 12)。DP over (pos, cost)。"""
    # cnt[c] = 以代价 c 结尾的序列数
    res = []
    cnt = [0] * (CAP + 1)
    for (_, w) in symbols:
        if w <= CAP:
            cnt[w] += 1
    res.append(sum(cnt))                      # L = 1
    for L in range(2, MAX_LEN + 1):
        nxt = [0] * (CAP + 1)
        for c in range(CAP + 1):
            k = cnt[c]
            if k == 0:
                continue
            for (_, w) in symbols:
                if c + w <= CAP:
                    nxt[c + w] += k
        cnt = nxt
        res.append(sum(cnt))
    return res


def counts_dfs(symbols):
    """DFS 精确计数（与 §5.1 伪码同构），用于交叉验证 DP。"""
    per_len = []
    for L in range(1, MAX_LEN + 1):
        n = 0
        stack = [0]            # 显式栈：每层当前 cost
        # 用递归更直白，L ≤ 6 深度浅
        def dfs(pos, cost):
            nonlocal n
            if pos == L:
                n += 1
                return
            for (_, w) in symbols:
                if cost + w <= CAP:
                    dfs(pos + 1, cost + w)
        dfs(0, 0)
        per_len.append(n)
    return per_len


def canonical_bytes(tokens):
    """tokens: [(attrIdx, w)] → bytes（modCount = 0，枚举线不含修饰，§5.1 末条）"""
    b = bytearray()
    for (a, w) in tokens:
        b += a.to_bytes(2, "little")   # u16 attrIdx
        b.append(w)                    # u8 weight
        b.append(0)                    # u8 modCount = 0
    b.append(0xFF)
    return b


def enum_mvp_stream(symbols):
    """按 §5.1 顺序（L 升序 → 字典序）流式产出 tokens；同时给 per_len 计数。"""
    per_len = []
    for L in range(1, MAX_LEN + 1):
        n = 0
        buf = []
        def dfs(pos, cost):
            nonlocal n
            if pos == L:
                yield list(buf)
                n += 1
                return
            for (a, w) in symbols:
                if cost + w <= CAP:
                    buf.append((a, w))
                    yield from dfs(pos + 1, cost + w)
                    buf.pop()
        yield from dfs(0, 0)
        per_len.append(n)


def main():
    t0 = time.perf_counter()
    report = {"sets": {}, "gdd_match": True}

    for sid, symbols in SETS.items():
        per = counts_dp(symbols)
        total = sum(per)
        ok = (per == GDD[sid])
        # DP vs DFS 交叉验证只对最大代价可接受的两套做（22M 的 DFS 纯计数也要几十秒）
        report["sets"][sid] = {
            "symbols": len(symbols),
            "per_len": per,
            "total": total,
            "gdd_per_len": GDD[sid],
            "gdd_total": sum(GDD[sid]),
            "match": ok,
        }
        report["gdd_match"] &= ok
        print(f"{sid:16s} symbols={len(symbols):2d} total={total:>10,d}  per_len={per}  GDD一致={ok}")

    # DFS 交叉验证（小两套）
    for sid in ("ENUM_MVP_11", "ENUM_5ATTR_15"):
        per_dfs = counts_dfs(SETS[sid])
        same = per_dfs == report["sets"][sid]["per_len"]
        print(f"  DFS 交叉验证 {sid}: {per_dfs} 与 DP 一致={same}")
        report["sets"][sid]["dfs_per_len"] = per_dfs
        report["sets"][sid]["dfs_match"] = same
        report["gdd_match"] &= same

    # ENUM_MVP_11 全量枚举 + canonicalBytes + sha256
    print("\n枚举 ENUM_MVP_11 并计算 enumDigest …")
    h = hashlib.sha256()
    total_bytes = 0
    n_lines = 0
    per_len_actual = []
    cur_len = 0
    len_n = 0
    t_enum = time.perf_counter()
    for i, toks in enumerate(enum_mvp_stream(SETS["ENUM_MVP_11"])):
        L = len(toks)
        if cur_len and L != cur_len:
            per_len_actual.append(len_n)
            len_n = 0
        cur_len = L
        cb = canonical_bytes(toks)
        h.update(cb)
        total_bytes += len(cb)
        n_lines += 1
        len_n += 1
    if cur_len:
        per_len_actual.append(len_n)
    digest = h.hexdigest()
    dur = time.perf_counter() - t_enum

    print(f"  n = {n_lines:,}  per_len = {per_len_actual}")
    print(f"  字节总量 = {total_bytes:,} B（{total_bytes/1048576:.2f} MiB）")
    print(f"  enumDigest(ENUM_MVP_11) = {digest}")
    print(f"  纯 Python 用时 = {dur:.2f} s（单线程，参考值，不作性能结论）")

    report["enum_mvp_11"] = {
        "n": n_lines,
        "per_len": per_len_actual,
        "per_len_match": per_len_actual == GDD["ENUM_MVP_11"],
        "bytes": total_bytes,
        "enumDigest": digest,
        "py_seconds": round(dur, 3),
    }
    report["gdd_match"] &= report["enum_mvp_11"]["per_len_match"]

    # 抽查头几条线的 tokenStr 与字节（便于 GDScript 侧逐字节对照）
    samples = []
    for i, toks in enumerate(enum_mvp_stream(SETS["ENUM_MVP_11"])):
        if i >= 3:
            break
        cb = canonical_bytes(toks)
        samples.append({
            "ordinal": i,
            "tokens": toks,
            "bytes_hex": cb.hex(),
        })
    report["first_samples"] = samples
    print("\n前 3 条线（GDScript 侧需逐字节一致）：")
    for s in samples:
        print(f"  ordinal={s['ordinal']} tokens={s['tokens']} bytes={s['bytes_hex']}")

    # 末尾几条（L=6 的最后几条），用于验证尾部
    tail = []
    n = 0
    last = []
    for toks in enum_mvp_stream(SETS["ENUM_MVP_11"]):
        last.append(toks)
        if len(last) > 2:
            last.pop(0)
        n += 1
    for i, toks in enumerate(last):
        cb = canonical_bytes(toks)
        tail.append({"ordinal": n - len(last) + i, "tokens": toks, "bytes_hex": cb.hex()})
    report["last_samples"] = tail
    print("末 2 条线：")
    for s in tail:
        print(f"  ordinal={s['ordinal']} tokens={s['tokens']} bytes={s['bytes_hex']}")

    total_all = time.perf_counter() - t0
    report["ok"] = bool(report["gdd_match"])
    report["py_total_seconds"] = round(total_all, 2)
    out = HERE / "enum_ref_result.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n结论：{'PASS' if report['ok'] else 'FAIL'}（总用时 {total_all:.1f} s）→ {out}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
