"""M0-03 基线生成器：GDD §8.2 十四组向量 + golden S1/S2 子集 + 随机样本 → JSON
=====================================================================================
三方一致（缺一即报错，不静默）：
  1. **GDD §8.2 表**：线序 / W·T / p%·档位 / 主态 / 浓度 —— 解析出来做交叉核对；
  2. **参考实现** `s2_resolve.resolve()`（Python 金标准，已被 CI 12 步与 46 断言验证）；
  3. 输出给 GDScript 侧重放比对。

为什么由参考实现生成基线而不是手抄：
  Ex 表的表里只有 W/T/p/档/主态/名，没有 `seats` `dropped` `nextTierGap` `lawN` `finalCooldownMs`
  这些同样要「逐值一致」的字段；手抄 21 条 × 十几个字段必错，且抄错无法自证。

用法：
  python -X utf8 code/godot_game/tools/gen_s2_baseline.py
  → code/godot_game/tests/golden/s2_vectors.json
"""

from __future__ import annotations

import io
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "rule_kernel"))

import s2_resolve as S2  # noqa: E402

GDD = os.path.join(ROOT, "design", "gdd", "systems", "ratio-resolver.md")
GOLDEN = os.path.join(ROOT, "code", "rule_kernel", "golden_vectors.json")
OUT = os.path.join(ROOT, "code", "godot_game", "tests", "golden", "s2_vectors.json")

ATTR_OF = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4, "虚": 5}
STATE_OF = {"单主": "SINGLE_MAIN", "并主": "DUAL_MAIN", "虚主": "VOID_MAIN",
            "五行圆满": "PERFECT", "泛相": "PANGENERIC_PAN_PLACEHOLDER", "纯泛": "PURE_PAN",
            "全虚": "VOID_ONLY"}
TIER_IDX = {"T_NONE": 0, "T_STAIN": 1, "T_TRACE2": 2, "T_TRACE1": 3, "T_NEXT4": 4,
            "T_NEXT3": 5, "T_NEXT2": 6, "T_NEXT1": 7, "T_MAIN": 8}
TIER_NAME = {0: "未成", 1: "染", 2: "痕二", 3: "痕一", 4: "次四", 5: "次三",
             6: "次二", 7: "次一", 8: "主"}


class BaselineError(Exception):
    pass


def parse_line_cell(cell):
    """`[火3][火3][火1][土2][金1]` → (segments, modifier_cost)。无数字方括号 = 修饰（1 念）。"""
    parts = re.findall(r"\[([^\]]+)\]", cell)
    if not parts:
        raise BaselineError(f"线序单元格解析失败：{cell!r}")
    segs, mod = [], 0
    for p in parts:
        m = re.fullmatch(r"([木火土金水虚])(\d+)", p)
        if m:
            segs.append([ATTR_OF[m.group(1)], int(m.group(2))])
        else:
            mod += 1          # 修饰（如 [裂]）：不进元素爻，计 1 念
    return segs, mod


def parse_p_cell(cell):
    """`木 16.7（痕一）· 火/土/金/水 20.8（次四）` → ({attr: tenths}, {attr: tier_name})"""
    ps, ts = {}, {}
    for chunk in cell.split("·"):
        chunk = chunk.strip()
        m = re.match(r"([木火土金水虚/]+)\s+(\d+\.\d)\s*[（(]([^）)]+)[）)]", chunk)
        if not m:
            continue
        attrs = m.group(1).split("/")
        tenths = int(round(float(m.group(2)) * 10))
        tname = m.group(3).split("→")[0].replace("*", "").strip()
        for a in attrs:
            if a not in ATTR_OF:
                raise BaselineError(f"属性字非法：{a!r}（{cell!r}）")
            ps[ATTR_OF[a]] = tenths
            ts[ATTR_OF[a]] = tname
    return ps, ts


def parse_state_cell(cell):
    s = cell.replace("*", "").strip()
    if "圆满" in s:
        return "PERFECT"
    if "并主" in s:
        return "DUAL_MAIN"
    if "虚主" in s:
        return "VOID_MAIN"
    if "单主" in s:
        return "SINGLE_MAIN"
    if "纯泛" in s:
        return "PURE_PAN"
    if "泛相" in s:
        return "PAN"
    if "全虚" in s:
        return "VOID_ONLY"
    raise BaselineError(f"主态单元格解析失败：{cell!r}")


def parse_ex_table():
    text = io.open(GDD, encoding="utf-8").read()
    i, j = text.find("### 8.2"), text.find("### 8.3")
    if i < 0 or j < 0:
        raise BaselineError("找不到 GDD §8.2 / §8.3")
    rows = []
    for line in text[i:j].split("\n"):
        s = line.strip()
        if not s.startswith("|"):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) != 7:
            continue
        cid = cols[0].replace("*", "").strip()
        if not re.fullmatch(r"Ex\d+[ABab]?(-\d)?", cid):
            continue
        segs, mod = parse_line_cell(cols[1])
        wt = re.findall(r"\d+", cols[2])
        if len(wt) < 2:
            raise BaselineError(f"{cid}: W/T 解析失败 {cols[2]!r}")
        ps, ts = parse_p_cell(cols[3])
        state = parse_state_cell(cols[4])
        gdd_name = cols[5].replace("*", "").strip()
        extra = cols[6]
        conc_m = re.search(r"浓度\s*\+(\d+)%", extra)
        rows.append({"id": cid, "segments": segs, "modifierCost": mod,
                     "gdd": {"wSum": int(wt[0]), "T": int(wt[1]), "p": ps, "tier": ts,
                             "mainState": state, "spellName": gdd_name,
                             "concPpm": 10 * int(conc_m.group(1)) if conc_m else None,
                             "sumEOverW": re.search(r"ΣE/W\s*([\d.]+)", extra).group(1)
                             if re.search(r"ΣE/W\s*([\d.]+)", extra) else None}})
    if len(rows) < 14:
        raise BaselineError(f"§8.2 只解析出 {len(rows)} 组，少于 14")
    return rows


def expect_of(rs, mod, deep=True):
    """deep=True：Ex 向量逐字段（名字 + 警告 args + 判定明细 args 全比）；
    deep=False：随机样本只比名字与「码/键序列」（控体量，仍能抓结构性回归）。"""
    ev = rs["effective"]
    d = {
        "wSum": rs["base"]["wSum"], "totalCost": rs["base"]["totalCost"],
        "modifierCost": mod,
        "T": ev["T"], "A_attr": ev["A_attr"],
        "pPermille": ev["pPermille"],
        "tier": [TIER_IDX[x] for x in ev["tier"]],
        "tierNames": [TIER_NAME[TIER_IDX[x]] for x in ev["tier"]],
        "mainState": rs["mainState"],
        "seats": ev["seats"], "dropped": [{"attr": d["attr"], "tier": TIER_IDX[d["tier"]],
                                           "reason": d["reason"]} for d in ev["dropped"]],
        "compositionCount": ev["compositionCount"],
        "coMainBase": rs["_coMainBase"] if rs.get("_coMainBase") is not None else -1,
        "scaleCode": rs["scale"]["scale"], "scaleMultPpm": rs["scale"]["multPpm"],
        "techniqueKind": (rs["form"]["technique"] or {}).get("kind"),
        "concPpm": (rs["form"]["technique"] or {}).get("concPpm", 0),
        "coeffPpm": (rs["form"]["technique"] or {}).get("coeffPpm", 0),
        "affinityCoefs": [a["coeffPpm"] for a in rs["form"]["affinities"]],
        "traceCoefs": [t["coeffPpm"] for t in rs["form"]["traces"]],
        "stainCoef": rs["form"]["stain"]["coeffPpm"] if rs["form"]["stain"] else -1,
        "inverseLaws": [l["lawId"] for l in rs["form"]["inverseLaws"]],
        "fullHex": rs["form"]["fullHex"], "lawN": rs["form"]["lawN"]
        if rs["form"]["lawN"] is not None else -1,
        "panBalancePpm": rs["form"]["panBalancePpm"],
        "cooldownMs": rs["casting"]["cooldownMs"],
        "overloaded": rs["casting"]["overloaded"],
        "chargeModPct": rs["casting"]["chargeModPct"],
        "finalCooldownMs": rs["casting"]["finalCooldownMs"],
        "entropyDelta": rs["ext"]["entropyDelta"],
        "nextTierGap": [g["gapTenths"] if g["gapTenths"] is not None else -1
                        for g in rs["nextTierGap"]],
        # —— M0-03b：命名 / 警告 / 判定明细 ——
        "spellName": rs["spellName"], "spellNameEn": rs["spellNameEn"],
        "nameSlots": rs["form"]["nameSlots"],
        "warnCodes": [w["code"] for w in rs["warnings"]],
        "warnLevels": [w["level"] for w in rs["warnings"]],
        "verdictKeys": [r["key"] for r in rs["verdictTrace"]],
    }
    if deep:
        d["warnings"] = [{"code": w["code"], "level": w["level"], "args": w["args"],
                          **({"attr": w["attr"]} if "attr" in w else {})}
                         for w in rs["warnings"]]
        d["verdictArgs"] = [r["args"] for r in rs["verdictTrace"]]
        d["techniqueLabel"] = (rs["form"]["technique"] or {}).get("label")
        d["affinityLabels"] = [a["label"] for a in rs["form"]["affinities"]]
        d["traceLabels"] = [t2["label"] for t2 in rs["form"]["traces"]]
        d["stainLabel"] = rs["form"]["stain"]["label"] if rs["form"]["stain"] else None
        d["lawNames"] = [l["name"] for l in rs["form"]["inverseLaws"]]
    return d


def check_against_gdd(row, exp):
    g = row["gdd"]
    errs = []
    if g.get("spellName") and g["spellName"] != exp.get("spellName"):
        errs.append(f"名 {exp.get('spellName')} != GDD {g['spellName']}")
    if g["wSum"] != exp["wSum"]:
        errs.append(f"W {exp['wSum']} != GDD {g['wSum']}")
    if g["T"] != exp["T"]:
        errs.append(f"T {exp['T']} != GDD {g['T']}")
    if exp["mainState"] != g["mainState"]:
        errs.append(f"mainState {exp['mainState']} != GDD {g['mainState']}")
    for attr, tenths in g["p"].items():
        if exp["pPermille"][attr] != tenths:
            errs.append(f"p[{attr}] {exp['pPermille'][attr]} != GDD {tenths}")
        if exp["tierNames"][attr] != g["tier"][attr]:
            errs.append(f"tier[{attr}] {exp['tierNames'][attr]} != GDD {g['tier'][attr]}")
    if g["concPpm"] is not None and exp["concPpm"] != g["concPpm"]:
        errs.append(f"concPpm {exp['concPpm']} != GDD {g['concPpm']}")
    if g["sumEOverW"] is not None and exp["wSum"] > 0:
        want = round(exp["T"] / exp["wSum"] / 100, 4)
        if abs(want - float(g["sumEOverW"])) > 1e-3:
            errs.append(f"ΣE/W {want} != GDD {g['sumEOverW']}")
    return errs


def golden_s1s2():
    d = json.load(io.open(GOLDEN, encoding="utf-8"))
    out = []
    for c in d["calls"]:
        fn, args = c["fn"], c["args"]
        if fn == "tier_of":
            out.append({"fn": "tier_of", "args": args, "expect": c["expected"]})
        elif fn in ("e100", "clamp_c", "final_cooldown_ms", "casting_cooldown",
                    "casting_overloaded"):
            out.append({"fn": fn, "args": args, "expect": c["expected"]})
    return out


def replay_golden(cases):
    """在 Python 侧先自证一遍（基线本身要能对上 golden），再交给 GDScript。"""
    for c in cases:
        fn, args = c["fn"], c["args"]
        if fn == "tier_of":
            got = S2.tier_of(args[0], args[1])
            got = TIER_NAME[{"T_NONE": 0, "T_STAIN": 1, "T_TRACE2": 2, "T_TRACE1": 3,
                             "T_NEXT4": 4, "T_NEXT3": 5, "T_NEXT2": 6, "T_NEXT1": 7,
                             "T_MAIN": 8}[got]]
        elif fn == "e100":
            got = S2.SCALE * 0 + args[0] * (S2.SCALE + args[1])
        elif fn == "clamp_c":
            got = max(S2.CLAMP_MIN, min(S2.CLAMP_MAX, args[0]))
        elif fn == "final_cooldown_ms":
            got = args[0] * (100 + args[1] + (20 if args[2] else 0)) // 100
        elif fn == "casting_cooldown":
            got = args[0] * 250
        elif fn == "casting_overloaded":
            got = args[0] >= 10
        else:
            raise BaselineError(f"未处理的 golden fn：{fn}")
        if got != c["expect"]:
            raise BaselineError(f"golden 自证失败 {fn}{args}: {got} != {c['expect']}")
    return len(cases)


def gdd_pan_leader(a_attr, tier_idx):
    """GDD-S2 §4.3-4 文字口径：rank → A → **虚优先** → 相生序（index 小者先）。"""
    best, bk = None, None
    for x in range(6):
        if a_attr[x] <= 0:
            continue
        k = (tier_idx[x], a_attr[x], 1 if x == 5 else 0, -x)
        if bk is None or k > bk:
            bk, best = k, x
    return best


def random_samples(n=500, seed=20270101):
    """随机样本；PAN 代主并列含虚的样本单列（GDD 文字 vs §5.4 行 21 公式冲突，见 DEF-07）。"""
    rnd = random.Random(seed)
    cases, conflicts = [], []
    seen = set()
    guard = 0
    while len(cases) < n and guard < n * 40:
        guard += 1
        k = rnd.choice((1, 2, 3, 4, 5, 6))
        ws = [rnd.choice((1, 2, 3)) for _ in range(k)]
        if sum(ws) > 12:
            continue
        segs = [[rnd.randrange(6), w] for w in ws]
        key = tuple(map(tuple, segs))
        if key in seen:
            continue
        seen.add(key)
        rs = S2.resolve([tuple(s) for s in segs])
        exp = expect_of(rs, 0, deep=False)
        if exp["mainState"] == "PAN":
            py = exp["seats"]["main"][0]
            gdd = gdd_pan_leader(exp["A_attr"], exp["tier"])
            if py != gdd:
                conflicts.append({"segments": segs, "gddLeader": gdd, "pyLeader": py,
                                  "A": exp["A_attr"], "tier": exp["tier"]})
                continue
        cases.append({"segments": segs, "modifierCost": 0, "expect": exp})
    return cases, conflicts


def main():
    rows = parse_ex_table()
    ex_cases, problems, blocked = [], [], []
    for r in rows:
        segs = [tuple(s) for s in r["segments"]]
        try:
            rs = S2.resolve(segs, r["modifierCost"])
        except ValueError as e:
            # GDD 内部口径冲突（如 Ex10 的爻数超 MAX_ELEMENT_RUNES）：登记为 BLOCKED，
            # 不擅自截断/改数值，交 design 裁定。
            blocked.append({"id": r["id"], "segments": r["segments"],
                            "modifierCost": r["modifierCost"], "reason": str(e)})
            continue
        exp = expect_of(rs, r["modifierCost"])
        errs = check_against_gdd(r, exp)
        if errs:
            problems.append(f"{r['id']}: " + "；".join(errs))
        else:
            ex_cases.append({"id": r["id"], "segments": r["segments"],
                             "modifierCost": r["modifierCost"], "expect": exp})

    if problems:
        print("[FAIL] 参考实现与 GDD §8.2 表不一致（基线不可用）：")
        for p in problems:
            print("  -", p)
        return 1

    gold = golden_s1s2()
    n_gold = replay_golden(gold)
    samples, pan_conflicts = random_samples()

    payload = {
        "schemaVersion": 1,
        "generatedBy": "code/godot_game/tools/gen_s2_baseline.py",
        "source": ["design/gdd/systems/ratio-resolver.md §8.2",
                   "code/rule_kernel/s2_resolve.py (参考实现)",
                   "code/rule_kernel/golden_vectors.json (S1/S2 子集)"],
        "note": "名字（spellName）与 verdictTrace 不在 M0-03 数值核范围；tier 用下标 0..8、"
                "tierNames 为中文；pPermille 单位为 0.1pp（213 = 21.3%）；-1 表示 null",
        "ex": ex_cases,
        "ex_blocked": blocked,
        "golden_s1s2": gold,
        "samples": samples,
        "pan_tiebreak": pan_conflicts,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"[write] {OUT}")
    if pan_conflicts:
        print(f"[DEF-07] {len(pan_conflicts)} 条 PAN 代主并列含虚：GDD §4.3-4 文字（虚优先）"
              f"与 §5.4 行 21 公式 (a==5?0:1)+argmax（虚靠后）冲突；基线按文字口径单列，待裁定")
    print(f"[OK] Ex 向量 {len(ex_cases)} 组（GDD 表逐字段核对通过）｜"
          f"golden S1/S2 {n_gold} 条自证通过｜随机样本 {len(samples)} 条")
    if blocked:
        print(f"[BLOCKED] {len(blocked)} 组因 GDD 内部口径冲突未能复算（不擅自改数）：")
        for b in blocked:
            print("  -", b["id"], b["reason"], b["segments"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
