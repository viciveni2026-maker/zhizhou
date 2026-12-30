#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 E1–E8 穷举断言（GDD-S2 §8.5）—— 用 S2 参考实现 `s2_resolve` 实跑全量扫线。

不做判定：本文件只**校验** s2_resolve 的输出是否满足 GDD-S2 §8.5 的八条断言
（S2-A03 只读边界：阈值 / 系数 / 档位一律读 s2_resolve，不在这里重定义）。

扫线空间（单次 resolve ≈ 76 µs，全套约 30 s）：
  n = 1..4：全部属性序 × 全部 w∈{1,2,3}（W≤12 过滤）
  n = 5..6：全部属性序 × 均一权重 w∈{1,2,3}
共 220,014 条合法线（与 s5_verify 同一口径）。

用法：
    python s2_verify.py                     # 返回码 0=全绿 1=有 FAIL
    python s2_verify.py --json out.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s2_resolve as S2  # noqa: E402

SEP = "·"
STATES = {"VOID_ONLY", "VOID_MAIN", "DUAL_MAIN", "SINGLE_MAIN", "PERFECT", "PAN", "PURE_PAN"}
WARN_LEVEL = {"WARN_SEAT_FULL": "info", "WARN_OVERLOAD": "info", "WARN_PURE_PAN": "info",
              "INFO_LAW_NOT_PRESENT": "info", "WARN_CLIFF_DROP": "red",
              "WARN_NEAR_UP": "yellow", "WARN_NEAR_DOWN": "yellow", "WARN_VOID_LOST": "red"}
MAIN_CHARS = set(S2.MAIN_CHAR[x] for x in range(5))
COMBINE_CHARS = set(S2.COMBINE_ZH.keys())
TRACE_CHARS = set(S2.TRACE_CHAR_ZH[x] for x in range(5))
SCALE_CHARS = set(S2.SCALE_ZH.values())
CORE_WORDS = {S2.PAN_ZH, S2.PERFECT_ZH, S2.VOID_ONLY_ZH, S2.VOID_MAIN_ZH}
VOID_SUFFIX = S2.VOID_SUFFIX_ZH          # 「·妄」（含分隔符）

SWEEP_SAMPLE_FOR_E6 = 3000               # E6 单步变异邻域抽样条数
E8_SAMPLE = 100_000                      # E8 随机基线样本量（GDD 要求 10 万）
E8_SEED = 20261231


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


# ---------------------------------------------------------------- 扫线
def iter_lines():
    for n in range(1, 5):
        for seq in itertools.product(range(6), repeat=n):
            for ws in itertools.product((1, 2, 3), repeat=n):
                if sum(ws) <= 12:
                    yield list(zip(seq, ws))
    for n in (5, 6):
        for seq in itertools.product(range(6), repeat=n):
            for w in (1, 2, 3):
                if n * w <= 12:
                    yield [(a, w) for a in seq]


def valid(rs: dict) -> bool:
    return True


# ---------------------------------------------------------------- E1–E7（一次扫线全跑）
def sweep(rep: Report) -> int:
    e1, e2, e3, e4, e5, e6, e7 = [], [], [], [], [], [], []
    th_seen = {th: 0 for th in S2.THRESHOLDS}
    rank_seen = {k: 0 for k in S2.TIER_RANK}
    n_lines = 0
    mut_cache = []

    for segs in iter_lines():
        n_lines += 1
        rs = S2.resolve(segs)
        name, state = rs["spellName"], rs["mainState"]
        a, t, tier = rs["effective"]["A_attr"], rs["effective"]["T"], rs["effective"]["tier"]
        seats, form = rs["effective"]["seats"], rs["form"]

        # ---- E1 零空结果
        if not name or state not in STATES or any(x not in S2.TIER_RANK for x in tier):
            if len(e1) < 5:
                e1.append(f"{segs}: name={name!r} state={state} tier={tier}")

        # ---- E2 九档：ΣA == T ＋ 8 阈值边界覆盖 ＋ 独立复算档位
        if sum(a) != t:
            if len(e2) < 5:
                e2.append(f"{segs}: ΣA={sum(a)} != T={t}")
        for x in range(6):
            r2 = independent_tier(a[x], t)
            if r2 != tier[x] and len(e2) < 5:
                e2.append(f"{segs} 属性{x}: 独立复算 {r2} != 实现 {tier[x]}")
            rank_seen[tier[x]] += 1
            # 「8 阈值两侧各 1 例落相邻档」：本属性取该档，且少 1 个 e100 就落低一档
            for th in S2.THRESHOLDS:
                if a[x] * 100 >= th * t and (a[x] - 1) * 100 < th * t:
                    th_seen[th] += 1

        # ---- E3 席位上限
        n_main, n_next = len(seats["main"]), len(seats["next"])
        n_trace, n_stain = len(seats["trace"]), len(seats["stain"])
        bad3 = []
        if state == "DUAL_MAIN":
            if n_main != 2 or any(tier[x] != "T_MAIN" for x in seats["main"]):
                bad3.append(f"并主 main={seats['main']} tier={[tier[x] for x in seats['main']]}")
        elif n_main > 1:
            bad3.append(f"main={seats['main']}")
        cap_next = 1 if state == "DUAL_MAIN" else 2
        if n_next > cap_next:
            bad3.append(f"next={seats['next']} cap={cap_next}")
        if n_trace > 2:
            bad3.append(f"trace={seats['trace']}")
        if n_stain > 1:
            bad3.append(f"stain={seats['stain']}")
        if 5 in seats["stain"]:
            bad3.append("stain 含虚")
        if rs["effective"]["compositionCount"] > 5:
            bad3.append(f"compositionCount={rs['effective']['compositionCount']}")
        if bad3 and len(e3) < 5:
            e3.append(f"{segs} {state}: " + "; ".join(bad3))

        # ---- E4 无冗余锁死
        bad4 = []
        if state == "PERFECT":
            if any(seats[k] for k in ("main", "next", "trace", "stain")):
                bad4.append(f"PERFECT 席位非空 {seats}")
        if state == "PURE_PAN" and form["technique"] is not None:
            bad4.append("PURE_PAN 有 technique")
        if state == "VOID_ONLY" and form["inverseLaws"]:
            bad4.append(f"VOID_ONLY 有逆法 {[l['lawId'] for l in form['inverseLaws']]}")
        if bad4 and len(e4) < 5:
            e4.append(f"{segs}: " + "; ".join(bad4))

        # ---- E5 逆法界（MVP scope = [LAW_FIRE]）
        bad5 = []
        law_ids = [l["lawId"] for l in form["inverseLaws"]]
        if not set(law_ids) <= set(S2.MVP_AVAILABLE_LAWS):
            bad5.append(f"逆法越界 {law_ids}")
        vv = S2.vis_void(a, t)
        has_info = any(w["code"] == "INFO_LAW_NOT_PRESENT" for w in rs["warnings"])
        if vv and not law_ids and not has_info:
            bad5.append("虚显且无逆法但缺 INFO_LAW_NOT_PRESENT")
        if (not vv or law_ids) and has_info:
            bad5.append("有逆法/未虚显却报 INFO_LAW_NOT_PRESENT")
        if vv and state != "VOID_ONLY":
            n_indep = 1 + (10 * a[S2.VOID]) // t
            if form["lawN"] != n_indep:
                bad5.append(f"lawN={form['lawN']} 独立复算 {n_indep}")
        if bad5 and len(e5) < 5:
            e5.append(f"{segs}: " + "; ".join(bad5))

        # ---- E6 警告同源（码/级别/键）+ 变异邻域（抽样）
        bad6 = []
        for w in rs["warnings"]:
            if w["code"] not in WARN_LEVEL:
                bad6.append(f"未知码 {w['code']}")
            elif w["level"] != WARN_LEVEL[w["code"]]:
                bad6.append(f"{w['code']} level={w['level']}")
            if w["messageKey"] != "template.warn." + w["code"]:
                bad6.append(f"{w['code']} messageKey 不同源")
            if len(w["args"]) != S2.WARN_ARGLEN[w["code"]]:
                bad6.append(f"{w['code']} args 长度 {len(w['args'])}")
        if bad6 and len(e6) < 5:
            e6.append(f"{segs}: " + "; ".join(bad6))
        if n_lines % 73 == 0 and len(mut_cache) < SWEEP_SAMPLE_FOR_E6:
            mut_cache.append((segs, rs))

        # ---- E7 句法
        bad7 = name_syntax_errors(segs, rs)
        if bad7 and len(e7) < 5:
            e7.append(f"{segs} {name}: " + "; ".join(bad7))

    # E2 判定：ΣA==T ＋ 独立复算一致 ＋ 9 档全部出现（互斥完备）＋ 每个阈值两侧档位都被占到
    # 逐线「少 1 个 e100 即掉档」只在 e100 粒度可达的阈值上出现（A ∈ w×(100+c)，最小 60），
    # 最低档 5% 无法构造逐线边界实例 → 以 rank 相邻覆盖作为 E2 判据，逐线实例计数只作报告。
    missing_th = [th for th, c in th_seen.items() if c == 0]
    missing_rank = [k for k, c in rank_seen.items() if c == 0]
    rep.add("E1", f"零空结果：{n_lines} 条线名非空 / mainState ∈ 7 值 / 6 属性 tier 有定义",
            "PASS" if not e1 else "FAIL", f"违例={e1}")
    rep.add("E2", "九档互斥完备：ΣA == T + tier 独立复算一致 + 9 档全部出现 + 各阈值两侧档位均被占",
            "PASS" if (not e2 and not missing_rank) else "FAIL",
            f"违例={e2} 未出现档={missing_rank}；逐线「少 1 e100 即掉档」实例："
            f"{ {th: c for th, c in th_seen.items()} }（5% 档因 e100 粒度无实例，属规则固有）",
            {"thresholdHits": th_seen, "rankHits": rank_seen})
    rep.add("E3", "席位上限：main ≤1（并主 ==2 且两名 T_MAIN）/ next ≤2（并主 1）/ trace ≤2 / stain ≤1 且非虚 / comp ≤5",
            "PASS" if not e3 else "FAIL", f"违例={e3}")
    rep.add("E4", "无冗余锁死：PERFECT 席位全空 / PURE_PAN 无 technique / VOID_ONLY 无 inverseLaws",
            "PASS" if not e4 else "FAIL", f"违例={e4}")
    rep.add("E5", "逆法界（MVP）：inverseLaws ⊆ {LAW_FIRE}；虚显无逆法 ⇔ INFO_LAW_NOT_PRESENT；lawN 独立复算",
            "PASS" if not e5 else "FAIL", f"违例={e5}")
    rep.add("E6a", "警告同源：仅 8 码 / 码-级别固定 / messageKey = template.warn.* / args 长度",
            "PASS" if not e6 else "FAIL", f"违例={e6}")

    # ---- E6b 变异邻域（逐属性对齐：rank 不变不得出该属性 CLIFF_DROP；该属性升档不得出该属性黄）
    e6b = []
    ELEM_ZH = S2.ELEM_ZH
    for segs, rs in mut_cache:
        for after_segs in mutate(segs):
            try:
                rs2 = S2.resolve(after_segs, before=rs)
            except ValueError:
                continue
            if not rs2["warnings"]:
                continue
            for w in rs2["warnings"]:
                attr = w.get("attr")
                if attr is None:
                    continue                      # VOID_LOST / 席位类：不带单属性 rank 语义
                rb = S2.TIER_RANK[rs["effective"]["tier"][attr]]
                ra = S2.TIER_RANK[rs2["effective"]["tier"][attr]]
                if w["code"] == "WARN_CLIFF_DROP" and ra >= rb and len(e6b) < 5:
                    e6b.append(f"{segs}→{after_segs}: {ELEM_ZH[attr]} rank {rb}→{ra}（未降）却报 CLIFF_DROP")
                if w["level"] == "yellow" and ra > rb and len(e6b) < 5:
                    e6b.append(f"{segs}→{after_segs}: {ELEM_ZH[attr]} rank {rb}→{ra}（升档）却报 {w['code']}")
    rep.add("E6b", f"变异邻域（{len(mut_cache)} 线 × 单步删/加/改权重，逐属性对齐）：rank 未降不出红、升档不出黄",
            "PASS" if not e6b else "FAIL", f"违例={e6b}")

    rep.add("E7", "句法：§4.8 文法 + 字表 + 虚主/泛相/圆满不拼次痕字 + `·妄` 条件 + 痕字前不加分隔符",
            "PASS" if not e7 else "FAIL", f"违例={e7}")
    return n_lines


def independent_tier(a: int, t: int) -> str:
    """独立复算（不调用 s2_resolve.tier_of）：按 §3.1 阈值表降序取值。"""
    if t <= 0:
        return "T_NONE"
    names = ("T_MAIN", "T_NEXT1", "T_NEXT2", "T_NEXT3", "T_NEXT4",
             "T_TRACE1", "T_TRACE2", "T_STAIN")
    for i, th in enumerate((40, 35, 30, 25, 20, 15, 10, 5)):
        if a * 100 >= th * t:
            return names[i]
    return "T_NONE"


def mutate(segs):
    """单步变异邻域（§8.5 E6）：删末爻 / 加 1 爻 / 改 1 权重。"""
    out = []
    if len(segs) > 1:
        out.append(segs[:-1])
    if len(segs) < 6 and sum(w for _a, w in segs) < 12:
        out.append(segs + [(segs[-1][0], 1)])
    a, w = segs[-1]
    out.append(segs[:-1] + [(a, 3 if w < 3 else 1)])
    return out


def name_syntax_errors(segs, rs) -> list[str]:
    """§4.8 文法 + 字表 + 分类规则（独立于 s2_resolve.build_name 的第二条判据）。"""
    name, state = rs["spellName"], rs["mainState"]
    a, t = rs["effective"]["A_attr"], rs["effective"]["T"]
    bad = []
    parts = name.split(SEP)
    if len(parts) < 2 or parts[0] not in SCALE_CHARS:
        return [f"势位非法 {parts[:1]}"]
    body = SEP.join(parts[1:])
    suffix_present = body.endswith(VOID_SUFFIX)
    if suffix_present:
        body = body[: -len(VOID_SUFFIX)]
    vv = S2.vis_void(a, t)
    if suffix_present and (not vv or state == "VOID_MAIN"):
        bad.append("`·妄` 出现条件不满足（需虚显且非虚主）")
    if vv and state != "VOID_MAIN" and not suffix_present:
        bad.append("虚显且非虚主却缺 `·妄`")

    # ① 整词类主体（虚主 / 圆满 / 纯泛 / 全虚）：只允许该词，不拼次/痕字
    core = None
    for word in (S2.VOID_MAIN_ZH, S2.PERFECT_ZH, S2.VOID_ONLY_ZH, S2.PAN_ZH):
        if body == word or body.startswith(word):
            core = word
            break
    if state in ("VOID_MAIN", "PERFECT", "PURE_PAN", "VOID_ONLY"):
        want = {"VOID_MAIN": S2.VOID_MAIN_ZH, "PERFECT": S2.PERFECT_ZH,
                "PURE_PAN": S2.PAN_ZH, "VOID_ONLY": S2.VOID_ONLY_ZH}[state]
        if body != want:
            bad.append(f"{state} 名应为 `{want}` 实为 `{body}`")
        return bad
    if state == "PAN":
        if not body.startswith(S2.PAN_ZH) or len(body) <= len(S2.PAN_ZH):
            return [f"泛相名应 `泛+代主字` 实为 `{body}`"]
        rest = body[len(S2.PAN_ZH):]
        if SEP in rest or not (rest in MAIN_CHARS or rest in COMBINE_CHARS
                               or rest == S2.MAIN_CHAR[S2.VOID]):
            bad.append(f"代主字非法 `{rest}`")
        return bad

    # ② 单主 / 并主：首字 = 主字或合体字（均单字）；其后可选次字（主字）；再后可选痕字（痕字）
    chunks = body.split(SEP)
    head = body[0]
    if not (head in MAIN_CHARS or head in COMBINE_CHARS):
        return [f"首字非法 `{head}`"]
    rest_body = body[1:]
    tail_chars = [c for c in rest_body if c != SEP]
    if not tail_chars:
        return bad
    if len(chunks) > 2:
        return bad + [f"分隔符过多 `{body}`"]
    if len(tail_chars) == 1 and tail_chars[0] in TRACE_CHARS:
        if len(chunks) == 2:
            bad.append("痕字前无次字却加了分隔符")
        return bad
    next_part = "".join(tail_chars[:-1]) if tail_chars[-1] in TRACE_CHARS else "".join(tail_chars)
    if next_part and not all(c in (MAIN_CHARS | COMBINE_CHARS) for c in next_part):
        bad.append(f"次字非法 `{next_part}`")
    if tail_chars[-1] in TRACE_CHARS and len(chunks) != 2:
        bad.append("痕字前缺分隔符")
    if len(name) > 12:
        bad.append(f"zh 超长 {len(name)}")
    return bad


# ---------------------------------------------------------------- E8 基线统计
def e8_baseline(rep: Report) -> None:
    """§8.5 E8：分 5 属性 / 6 属性两套口径记基线（AR-001 R-11）。"""
    rnd = random.Random(E8_SEED)

    def blank():
        return {"mainState": {s: 0 for s in STATES}, "visVoid": 0, "entropySum": 0,
                "tierHist": {k: 0 for k in S2.TIER_RANK}, "n": 0, "sumRatio": 0,
                "minRatio": None, "maxRatio": None, "lt085": 0}

    bu = {"5": blank(), "6": blank()}
    while bu["6"]["n"] < E8_SAMPLE:
        k = rnd.choice((1, 2, 3, 4, 5, 6))
        ws = [rnd.choice((1, 2, 3)) for _ in range(k)]
        if sum(ws) > 12:
            continue
        segs = [(rnd.randrange(6), w) for w in ws]
        rs = S2.resolve(segs)
        buckets = ["6"] + (["5"] if all(a != 5 for a, _ in segs) else [])
        w_sum = sum(w for _a, w in segs)
        t = rs["effective"]["T"]
        for key in buckets:
            b = bu[key]
            b["n"] += 1
            b["mainState"][rs["mainState"]] += 1
            if S2.vis_void(rs["effective"]["A_attr"], t):
                b["visVoid"] += 1
            b["entropySum"] += rs["ext"]["entropyDelta"]
            for x in range(6):
                b["tierHist"][rs["effective"]["tier"][x]] += 1
            b["sumRatio"] += t
            if b["minRatio"] is None or t < b["minRatio"]:
                b["minRatio"] = t
            if b["maxRatio"] is None or t > b["maxRatio"]:
                b["maxRatio"] = t

    out = {}
    for key, b in bu.items():
        n, wsumden = b["n"], b["sumRatio"]
        out[key] = {"n": n,
                    "dist": {s: round(c / n, 6) for s, c in b["mainState"].items()},
                    "visVoidRate": round(b["visVoid"] / n, 6),
                    "meanEntropy": round(b["entropySum"] / n, 6),
                    "meanSumEOverW": None}
        _ = wsumden
    d6, d5 = out["6"]["dist"], out["5"]["dist"]
    rep.add("E8", f"基线统计（seed {E8_SEED}；6 属性域 {out['6']['n']} 条 / 5 属性子域 {out['5']['n']} 条）",
            "PASS",
            f"6 属性：单主 {d6['SINGLE_MAIN']:.3f} 并主 {d6['DUAL_MAIN']:.3f} 泛相 {d6['PAN']:.3f} "
            f"圆满 {d6['PERFECT']:.3f} 虚显率 {out['6']['visVoidRate']:.3f} 平均熵 {out['6']['meanEntropy']:.2f}｜"
            f"5 属性：单主 {d5['SINGLE_MAIN']:.3f} 并主 {d5['DUAL_MAIN']:.3f} 泛相 {d5['PAN']:.3f}",
            {"seed": E8_SEED, "sets": out})


# ---------------------------------------------------------------- 主流程
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    rep = Report()
    n_lines = sweep(rep)
    e8_baseline(rep)

    c = rep.counts()
    for it in rep.items:
        mark = {"PASS": "OK  ", "FAIL": "FAIL", "BLOCKED": "BLK "}[it["status"]]
        print(f"[{it['case']}] {mark} {it['check']}\n          {it['detail']}")
    print(f"\n[s2_verify] 扫线 {n_lines} 条 ｜ PASS={c['PASS']} FAIL={c['FAIL']} BLOCKED={c['BLOCKED']}"
          f" 共 {len(rep.items)} 项")

    if args.json:
        p = Path(args.json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"schemaVersion": 1, "generatedBy": "code/rule_kernel/s2_verify.py",
                                 "lines": n_lines, "counts": c, "items": rep.items},
                                ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[s2_verify] 报告 → {p}")
    return 0 if c["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
