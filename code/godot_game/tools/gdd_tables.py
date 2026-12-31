"""GDD 表格 → 结构化数值（M0-02 唯一解析入口）
=================================================
纪律：
  - 本模块**只解析 design/gdd/** 下的 markdown 表格，不存任何数值字面量
    （除「锚点标识符名」与「结构性枚举名」这类不是数值的东西）。
  - 任何一处解析不到 / 数量不对 / 顺序不单调，直接抛 GddParseError，
    绝不静默补默认值（M0 纪律 §5：不许虚构数据）。
  - 供 gen_config_tres.py（写 .tres）与 m0_check_tables.py（反向校验）共用。

为什么解析而不是照抄常量：
  若生成器里再写一份数值，就变成第三份真源；解析 GDD 才能让
  「.tres 值 == GDD 表格值」这条验收真的成立。
"""

from __future__ import annotations

import io
import os
import re

ATTRS_ZH = ["木", "火", "土", "金", "水", "虚"]
# 关系顺序 = 代码枚举顺序（src/core/const.gd）：叠/生/承/役/激/乱 →
# 注意：GDD S3 §3.1 的**表格行序**是 叠/生/承/激/役/乱（激 在 役 前），
# 与代码枚举序不同；.tres 一律按代码枚举序输出，避免索引错位。
RELATIONS_CODE = ["STACK", "GENERATE", "RECEIVE", "OPPRESS", "CLASH", "CHAOS"]
RELATIONS_ZH = ["叠", "生", "承", "役", "激", "乱"]

MINUS = "\u2212"   # GDD 里的数学减号


class GddParseError(Exception):
    pass


def _read(path):
    if not os.path.isfile(path):
        raise GddParseError(f"缺文件：{path}")
    return io.open(path, encoding="utf-8").read()


def _num(s):
    """把 GDD 里的数字串（含 U+2212 减号、全角空格、+ 号）转 int。"""
    s = s.strip().replace(MINUS, "-").replace("+", "").replace("**", "")
    s = s.replace(" ", "").replace("\u3000", "")
    if not re.fullmatch(r"-?\d+", s):
        raise GddParseError(f"不是整数：{s!r}")
    return int(s)


# ---------------------------------------------------------------- S2 九档
def parse_ratio_resolver(root):
    p = os.path.join(root, "design", "gdd", "systems", "ratio-resolver.md")
    text = _read(p)

    # §3.1 九档表（7 列）：枚举 | 中文 | 判定 | rank | seatKind | 席位容量 | 贡献
    # 用按列切分而非整行正则：尾列含「同上」「`1000‰`」等，正则易吞列。
    rows = []
    for line in text.split("\n"):
        s = line.strip()
        if not s.startswith("|"):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) != 7 or not re.fullmatch(r"`T_[A-Z0-9]+`", cols[0]):
            continue
        enum = cols[0].strip("`")
        zh = cols[1].replace("**", "").strip()
        judge, rank_s, seat, cap = cols[2], cols[3], cols[4].strip("`"), cols[5]
        if not rank_s.isdigit():
            raise GddParseError(f"S2 §3.1 rank 非数字：{rank_s!r}")
        th_m = re.search(r"(\d+)\s*×\s*T", judge)
        if not th_m:
            raise GddParseError(f"S2 §3.1 取不到阈值：{judge!r}")
        th = int(th_m.group(1))
        cap_m = re.search(r"\d+", cap)
        if cap_m:
            cap_v = int(cap_m.group(0))
        elif "同上" in cap:
            if not rows:
                raise GddParseError("S2 §3.1 「同上」出现在首行")
            cap_v = rows[-1]["seat_cap"]
        else:
            raise GddParseError(f"S2 §3.1 取不到席位容量：{cap!r}")
        rows.append({"enum": enum, "name_zh": zh, "threshold": th,
                     "rank": int(rank_s), "seat_kind": seat, "seat_cap": cap_v})
    if len(rows) != 9:
        raise GddParseError(f"S2 §3.1 应 9 行，实得 {len(rows)}")

    by_rank = sorted(rows, key=lambda r: r["rank"])
    if [r["rank"] for r in by_rank] != list(range(9)):
        raise GddParseError("S2 §3.1 rank 不是 0..8 连续")
    # 升序档（rank0..8）：未成..主，阈值应当单调不减
    ths = [r["threshold"] for r in by_rank]
    if ths != sorted(ths):
        raise GddParseError(f"S2 §3.1 阈值按 rank 升序不单调：{ths}")

    # THRESHOLDS 唯一定义行（8 个）
    m = re.search(r"`?THRESHOLDS`?\s*=\s*\[([0-9,\s]+)\]", text)
    if not m:
        raise GddParseError("S2 §3.1 找不到 THRESHOLDS 定义行")
    th_list = [int(x) for x in re.split(r"[,\s]+", m.group(1).strip()) if x]
    if len(th_list) != 8:
        raise GddParseError(f"THRESHOLDS 应 8 个，实得 {len(th_list)}")

    consts = _parse_const_rows(text, [
        "VOID_VISIBLE_PCT", "VOID_LAW_STEP_PCT", "CONC_STEP_PPM",
        "OVERLOAD_COST", "COOLDOWN_MS_PER_COST",
        "VOID_CHARGE_MOD_PCT", "OVERLOAD_COOLDOWN_MOD_PCT",
        "ENTROPY_K", "YELLOW_MARGIN_TENTHS",
    ])

    coeff = {}
    for key, names in (("AFFINITY_COEFF", ["次一", "次二", "次三", "次四"]),
                       ("TRACE_COEFF", ["痕一", "痕二"])):
        cell = _const_cell(text, key)
        vals = []
        for n in names:
            mm = re.search(n + r"\s*`(\d+)`", cell)
            if not mm:
                raise GddParseError(f"S2 §3.4 {key} 缺 {n} 的值：{cell!r}")
            vals.append(int(mm.group(1)))
        coeff[key] = vals
    coeff["STAIN_COEFF"] = _cell_int(text, "STAIN_COEFF")
    coeff["PAN_HALF"] = _cell_int(text, "PAN_HALF")
    coeff["PAN_BALANCE_PPM"] = _cell_int(text, "PAN_BALANCE_PPM")

    chars = _parse_char_tables(text)

    return {
        "tiers_asc": [{"name_zh": r["name_zh"], "threshold": r["threshold"],
                       "rank": r["rank"], "seat_kind": r["seat_kind"],
                       "seat_cap": r["seat_cap"]} for r in by_rank],
        "thresholds": th_list,
        "void_visible_pct": consts["VOID_VISIBLE_PCT"],
        "void_law_step_pct": consts["VOID_LAW_STEP_PCT"],
        "yellow_margin_tenths": consts["YELLOW_MARGIN_TENTHS"],
        "affinity_coeff": coeff["AFFINITY_COEFF"],
        "trace_coeff": coeff["TRACE_COEFF"],
        "stain_coeff": coeff["STAIN_COEFF"],
        "pan_half_pct": coeff["PAN_HALF"],
        "pan_balance_ppm": coeff["PAN_BALANCE_PPM"],
        "conc_step_ppm": consts["CONC_STEP_PPM"],
        "overload_cost_s2": consts["OVERLOAD_COST"],
        "cooldown_ms_per_cost_s2": consts["COOLDOWN_MS_PER_COST"],
        "void_charge_mod_pct": consts["VOID_CHARGE_MOD_PCT"],
        "overload_cooldown_mod_pct": consts["OVERLOAD_COOLDOWN_MOD_PCT"],
        "entropy_k": consts["ENTROPY_K"],
        "chars": chars,
        "src": {"ratio_resolver": p},
    }


def _const_cell(text, key):
    """取常量 KEY 所在行的 value 单元格（第一个匹配）。"""
    m = re.search(r"^\|\s*`" + re.escape(key) + r"`\s*\|\s*(.+?)\s*\|", text, re.M)
    if not m:
        raise GddParseError(f"找不到常量行 {key}")
    return m.group(1)


def _cell_int(text, key):
    """从常量单元格里取整数：优先反引号内的值，否则取首个整数。"""
    cell = _const_cell(text, key)
    m = re.search(r"`([+" + MINUS + r"\-]?\d+)`", cell) or \
        re.search(r"([+" + MINUS + r"\-]?\d+)", cell)
    if not m:
        raise GddParseError(f"常量 {key} 单元格取不到整数：{cell!r}")
    return _num(m.group(1))


def _parse_const_rows(text, keys):
    out = {}
    for k in keys:
        cell = _const_cell(text, k)
        # 单元格形如 `+100`（+10%）/ `−30` / **12** / `5`（%）
        m = re.match(r"\s*(?:\*\*|`)?\s*([+" + MINUS + r"\-]?\d+)\s*(?:\*\*|`)", cell)
        if not m:
            raise GddParseError(f"常量 {k} 取不到整数：{cell!r}")
        out[k] = _num(m.group(1))
    return out


def _parse_char_tables(text):
    def cell_of(key):
        m = re.search(r"^\|\s*`" + re.escape(key) + r"`.*?\|\s*(.+?)\s*\|\s*$", text, re.M)
        if not m:
            raise GddParseError(f"字表缺 {key}")
        return m.group(1)

    main_cell = cell_of("MAIN_CHAR")
    main = []
    for a in ATTRS_ZH:
        mm = re.search(a + r"=`([^`])`", main_cell)
        if not mm:
            raise GddParseError(f"MAIN_CHAR 缺 {a}：{main_cell!r}")
        main.append(mm.group(1))
    if len(main) != 6:
        raise GddParseError("MAIN_CHAR 应 6 个")

    comb_cell = cell_of("COMBINE_CHAR")
    pairs = re.findall(r"([\u4e00-\u9fa5]{2})=`([^`])`", comb_cell)
    if len(pairs) != 10:
        raise GddParseError(f"COMBINE_CHAR 应 10 组，实得 {len(pairs)}")
    keys = [p[0] for p in pairs]
    vals = [p[1] for p in pairs]

    trace_cell = cell_of("TRACE_CHAR")
    trace = []
    for a in ATTRS_ZH[:5]:
        mm = re.search(a + r"=`([^`])`", trace_cell)
        if not mm:
            raise GddParseError(f"TRACE_CHAR 缺 {a}：{trace_cell!r}")
        trace.append(mm.group(1))
    if len(trace) != 5:
        raise GddParseError("TRACE_CHAR 应 5 个")

    def plain(key):
        c = cell_of(key)
        mm = re.search(r"`([^`]+)`", c)
        return mm.group(1) if mm else c.strip()

    return {"main_chars": main, "combine_keys": keys, "combine_chars": vals,
            "trace_chars": trace, "pan_prefix": plain("PAN_PREFIX"),
            "perfect_name": plain("PERFECT_NAME"),
            "void_only_name": plain("VOID_ONLY_NAME"),
            "void_suffix": plain("VOID_SUFFIX")}


# ---------------------------------------------------------------- S3 贡献表
def parse_adjacency(root):
    p = os.path.join(root, "design", "gdd", "systems", "adjacency-effective-weight.md")
    text = _read(p)

    # §3.1：| `STACK` | **叠** | `a == b` | `0` | **`+25`** | 无 |
    row_re = re.compile(
        r"^\|\s*`([A-Z]+)`\s*\|\s*\*\*(.+?)\*\*\s*\|(.+?)\|\s*(.+?)\s*\|\s*(.+?)\s*\|", re.M)
    found = {}
    for m in row_re.finditer(text):
        code, zh, judge, cprev, cnext = m.groups()
        if code not in RELATIONS_CODE:
            continue

        def grab(cell):
            mm = re.search(r"`([+" + MINUS + r"\-]?\d+)`", cell)
            if not mm:
                raise GddParseError(f"S3 §3.1 {code} 取不到修正分：{cell!r}")
            return _num(mm.group(1))

        found[code] = {"name_zh": zh, "c_prev": grab(cprev), "c_next": grab(cnext)}

    missing = [c for c in RELATIONS_CODE if c not in found]
    if missing:
        raise GddParseError(f"S3 §3.1 缺关系：{missing}")
    got_zh = [found[c]["name_zh"] for c in RELATIONS_CODE]
    if got_zh != RELATIONS_ZH:
        raise GddParseError(f"S3 关系中文名/顺序不符：{got_zh}")

    # 夹紧范围：C = clamp(C_raw, −40, +25)
    m = re.search(r"clamp\(\s*C_raw\s*,\s*[" + MINUS + r"\-](\d+)\s*,\s*\+?(\d+)\s*\)", text)
    if not m:
        m = re.search(r"夹紧[^。\n]*?[" + MINUS + r"](\d+)\D{0,6}?\+?(\d+)", text)
    if not m:
        raise GddParseError("S3 找不到 C 夹紧范围")
    clamp_lo, clamp_hi = _num("-" + m.group(1)), _num(m.group(2))

    return {"relations": [{"code": c, "name_zh": found[c]["name_zh"],
                           "c_prev": found[c]["c_prev"], "c_next": found[c]["c_next"]}
                          for c in RELATIONS_CODE],
            "c_clamp_lo": clamp_lo, "c_clamp_hi": clamp_hi,
            "src": {"adjacency": p}}


# ---------------------------------------------------------------- S1 常量
def parse_attribute_weight(root):
    p = os.path.join(root, "design", "gdd", "systems", "attribute-weight-model.md")
    text = _read(p)
    out = {}
    out["cost_cap"] = _num(_const_cell(text, "COST_CAP"))
    out["scale"] = _num(_const_cell(text, "SCALE"))

    # §5.3 castingOf 伪码：cooldownMs = totalCost * 250 / overloaded = (totalCost >= 10) / 1200
    m = re.search(r"cooldownMs\s*=\s*totalCost\s*\*\s*(\d+)", text)
    if not m:
        raise GddParseError("S1 §5.3 取不到 cooldownMs 乘数")
    out["cooldown_ms_per_cost"] = int(m.group(1))
    m = re.search(r"overloaded\s*=\s*\(?totalCost\s*>=\s*(\d+)\)?", text)
    if not m:
        raise GddParseError("S1 §5.3 取不到过载阈值")
    out["overload_cost"] = int(m.group(1))
    m = re.search(r"overloadStunMs\s*=\s*overloaded\s*\?\s*(\d+)\s*:\s*0", text)
    if not m:
        raise GddParseError("S1 §5.3 取不到过载硬直")
    out["overload_stun_ms"] = int(m.group(1))

    # §3.7 势表：| ≤ 3 | 一阶「术」 | SHU | 术· | ×1.00（= 100%） |
    rules = []
    for line in text.split("\n"):
        s = line.strip()
        if not s.startswith("|"):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) < 5:
            continue
        mcode = re.fullmatch(r"`(SHU|FA|ZONG|JIN)`", cols[2])
        if not mcode:
            continue
        mult_m = re.search(r"×([0-9.]+)", cols[4])
        if not mult_m:
            raise GddParseError(f"S1 §3.7 取不到倍率：{cols[4]!r}")
        mult_ppm = int(round(float(mult_m.group(1)) * 1000))
        cap_cell = cols[0]
        cap_m = re.findall(r"\d+", cap_cell)
        if not cap_m:
            raise GddParseError(f"S1 §3.7 取不到势上限：{cap_cell!r}")
        caps = [int(x) for x in cap_m]
        cap = caps[-1] if "≥" not in cap_cell else out["cost_cap"]
        rules.append({"cap": cap, "code": mcode.group(1), "mult_ppm": mult_ppm})
    if len(rules) != 4:
        raise GddParseError(f"S1 §3.7 应 4 阶，实得 {len(rules)}")
    if [r["cap"] for r in rules] != sorted(r["cap"] for r in rules):
        raise GddParseError(f"S1 §3.7 势上限不递增：{[r['cap'] for r in rules]}")
    out["scale_caps"] = [r["cap"] for r in rules]
    out["scale_codes"] = [r["code"] for r in rules]
    out["scale_mults_ppm"] = [r["mult_ppm"] for r in rules]
    out["src"] = {"attribute_weight": p}
    return out


def parse_all(root):
    rr = parse_ratio_resolver(root)
    s3 = parse_adjacency(root)
    s1 = parse_attribute_weight(root)
    # 跨文件一致性：S1 与 S2 对「过载阈值 / 冷却」的口径必须同值
    if s1["overload_cost"] != rr["overload_cost_s2"]:
        raise GddParseError(f"过载阈值 S1={s1['overload_cost']} vs S2={rr['overload_cost_s2']} 不一致")
    if s1["cooldown_ms_per_cost"] != rr["cooldown_ms_per_cost_s2"]:
        raise GddParseError(
            f"冷却乘数 S1={s1['cooldown_ms_per_cost']} vs S2={rr['cooldown_ms_per_cost_s2']} 不一致")
    return {"S1": s1, "S2": rr, "S3": s3}


if __name__ == "__main__":
    import json
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    print(json.dumps(parse_all(root), ensure_ascii=False, indent=2, default=str))
