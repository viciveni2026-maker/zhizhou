"""M0-02 反向校验器：data/config/*.tres  ↔  GDD 表格
=====================================================
与 gen_config_tres.py 独立：**重解一遍 GDD**，再解析 .tres 文本，
逐字段比对，差异必须为 0；另跑 5 条结构不变量 + kernel.py 交叉核对。

判定严格（M0 纪律 §5）：
  - 任何字段缺、多、值不同 → FAIL（退出码 1），逐条打印 期望/实际；
  - 不许「总数相同就放过」，逐索引比。

用法：
  python -X utf8 code/godot_game/tools/m0_check_tables.py
  python -X utf8 code/godot_game/tools/m0_check_tables.py --json production/m0/report/tables_check.json
"""

from __future__ import annotations

import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gdd_tables  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "rule_kernel"))
import kernel  # noqa: E402

CFG = os.path.join("code", "godot_game", "data", "config")
TABLES = ["thresholds", "tier_coeffs", "casting_consts", "contrib_table", "char_tables"]


def parse_tres(path):
    """极简 .tres 读取：只认 `[resource]` 段里的 `key = value` 字面量。"""
    if not os.path.isfile(path):
        raise RuntimeError(f"缺文件 {path}")
    text = io.open(path, encoding="utf-8").read()
    if '[gd_resource type="Resource"' not in text:
        raise RuntimeError(f"{path} 不是 gd_resource")
    m = re.search(r"\[resource\]\s*(.*)$", text, re.S)
    if not m:
        raise RuntimeError(f"{path} 无 [resource] 段")
    out = {}
    for line in m.group(1).split("\n"):
        line = line.strip()
        if not line or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = _value(v.strip())
    return out


def _value(v):
    if v.startswith("ExtResource"):
        return v
    m = re.fullmatch(r"PackedInt32Array\((.*)\)", v)
    if m:
        body = m.group(1).strip()
        return [int(x) for x in body.split(",")] if body else []
    m = re.fullmatch(r'PackedStringArray\((.*)\)', v)
    if m:
        body = m.group(1).strip()
        return re.findall(r'"([^"]*)"', body) if body else []
    m = re.fullmatch(r'"([^"]*)"', v)
    if m:
        return m.group(1)
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    raise RuntimeError(f"无法解析的值：{v!r}")


def expect_map(data):
    """GDD → 期望的 .tres 字段（与生成器同一投影口径）。"""
    s1, s2, s3, ch = data["S1"], data["S2"], data["S3"], data["S2"]["chars"]
    tiers = s2["tiers_asc"]
    return {
        "thresholds": {
            "thresholds": s2["thresholds"],
            "tier_names": [t["name_zh"] for t in tiers],
            "tier_ranks": [t["rank"] for t in tiers],
            "seat_kinds": [t["seat_kind"] for t in tiers],
            "seat_caps": [t["seat_cap"] for t in tiers],
            "void_visible_pct": s2["void_visible_pct"],
            "void_law_step_pct": s2["void_law_step_pct"],
            "yellow_margin_tenths": s2["yellow_margin_tenths"],
        },
        "tier_coeffs": {
            "affinity_coeff": s2["affinity_coeff"],
            "trace_coeff": s2["trace_coeff"],
            "stain_coeff": s2["stain_coeff"],
            "pan_half_pct": s2["pan_half_pct"],
            "pan_balance_ppm": s2["pan_balance_ppm"],
            "conc_step_ppm": s2["conc_step_ppm"],
        },
        "casting_consts": {
            "scale": s1["scale"],
            "cooldown_ms_per_cost": s1["cooldown_ms_per_cost"],
            "overload_cost": s1["overload_cost"],
            "overload_stun_ms": s1["overload_stun_ms"],
            "cost_cap": s1["cost_cap"],
            "c_clamp_lo": s3["c_clamp_lo"],
            "c_clamp_hi": s3["c_clamp_hi"],
            "void_charge_mod_pct": s2["void_charge_mod_pct"],
            "overload_cooldown_mod_pct": s2["overload_cooldown_mod_pct"],
            "entropy_k": s2["entropy_k"],
            "scale_caps": s1["scale_caps"],
            "scale_codes": s1["scale_codes"],
            "scale_mults_ppm": s1["scale_mults_ppm"],
        },
        "contrib_table": {
            "relation_ids": [r["code"] for r in s3["relations"]],
            "relation_names": [r["name_zh"] for r in s3["relations"]],
            "c_prev": [r["c_prev"] for r in s3["relations"]],
            "c_next": [r["c_next"] for r in s3["relations"]],
        },
        "char_tables": {
            "main_chars": ch["main_chars"],
            "combine_keys": ch["combine_keys"],
            "combine_chars": ch["combine_chars"],
            "trace_chars": ch["trace_chars"],
            "pan_prefix": ch["pan_prefix"],
            "perfect_name": ch["perfect_name"],
            "void_only_name": ch["void_only_name"],
            "void_suffix": ch["void_suffix"],
        },
    }


def diff_table(name, got, want):
    """逐字段、逐索引比对：返回差异字符串列表与比对计数。"""
    fails = []
    checked = 0
    for k, wv in want.items():
        if k not in got:
            fails.append(f"{name}.{k}: 缺失（期望 {wv!r}）")
            continue
        gv = got[k]
        if isinstance(wv, list):
            if not isinstance(gv, list):
                fails.append(f"{name}.{k}: 类型不是数组（实际 {gv!r}）")
                continue
            if len(gv) != len(wv):
                fails.append(f"{name}.{k}: 长度 {len(gv)} != {len(wv)}")
            for i, (a, b) in enumerate(zip(gv, wv)):
                checked += 1
                if a != b:
                    fails.append(f"{name}.{k}[{i}]: 实际 {a!r} != GDD {b!r}")
        else:
            checked += 1
            if gv != wv:
                fails.append(f"{name}.{k}: 实际 {gv!r} != GDD {wv!r}")
    extra = [k for k in got if k not in want and k != "script"]
    if extra:
        fails.append(f"{name}: .tres 有 GDD 没有的字段 {extra}（防手改夹带）")
    return fails, checked


def invariants(tabs):
    """结构不变量 I1–I5（数值对得上之外，口径也得自洽）。"""
    fails = []
    th = tabs["thresholds"]
    # I1 阈值 8 个、严格递增、与 kernel 一致
    if len(th["thresholds"]) != 8:
        fails.append(f"I1: thresholds 应 8 个，实 {len(th['thresholds'])}")
    if any(b <= a for a, b in zip(th["thresholds"], th["thresholds"][1:])):
        fails.append(f"I1: thresholds 非严格递增 {th['thresholds']}")
    if th["thresholds"] != list(kernel.THRESHOLDS):
        fails.append("I1: thresholds != kernel.THRESHOLDS")
    # I2 九档结构
    if not (len(th["tier_names"]) == len(th["tier_ranks"]) == len(th["seat_kinds"])
            == len(th["seat_caps"]) == 9):
        fails.append("I2: 九档各字段长度必须都是 9")
    if th["tier_ranks"] != list(range(9)):
        fails.append(f"I2: tier_ranks 应 0..8，实 {th['tier_ranks']}")
    if th["tier_names"] != list(kernel.TIER_NAMES):
        fails.append("I2: tier_names != kernel.TIER_NAMES")
    legal_kinds = {"MAIN", "NEXT", "TRACE", "STAIN", "NONE"}
    bad = [k for k in th["seat_kinds"] if k not in legal_kinds]
    if bad:
        fails.append(f"I2: 非法 seatKind {bad}")
    # I3 贡献表结构 + 值域 {0,+10,+25,-25}
    co = tabs["contrib_table"]
    if len(co["relation_ids"]) != 6 or co["relation_names"] != list(gdd_tables.RELATIONS_ZH):
        fails.append(f"I3: 关系表不是 6 行或中文序不符 {co['relation_names']}")
    if co["relation_ids"] != list(gdd_tables.RELATIONS_CODE):
        fails.append(f"I3: relation_ids 与代码枚举序不符 {co['relation_ids']}")
    legal_c = {0, 10, 25, -25, 40}
    bad = [v for v in co["c_prev"] + co["c_next"] if v not in legal_c]
    if bad:
        fails.append(f"I3: 修正分越界 {bad}")
    # I4 字表结构
    ch = tabs["char_tables"]
    if len(ch["main_chars"]) != 6:
        fails.append("I4: main_chars 应 6")
    if len(ch["trace_chars"]) != 5:
        fails.append("I4: trace_chars 应 5")
    if not (len(ch["combine_keys"]) == len(ch["combine_chars"]) == 10):
        fails.append("I4: combine 应 10 组且键值等长")
    attrs = set(gdd_tables.ATTRS_ZH)
    for k in ch["combine_keys"]:
        if len(k) != 2 or set(k) > attrs or k[0] == k[1]:
            fails.append(f"I4: 合体字键非法 {k}")
    if len(set(ch["combine_chars"])) != len(ch["combine_chars"]):
        fails.append("I4: 合体字有重复字")
    # I5 施法常量与 kernel 一致
    ca = tabs["casting_consts"]
    pairs = [("scale", kernel.SCALE), ("cooldown_ms_per_cost", kernel.COOL_MS_PER_COST),
             ("overload_cost", kernel.OVERLOAD_COST), ("overload_stun_ms", kernel.OVERLOAD_STUN_MS),
             ("cost_cap", kernel.COST_CAP), ("c_clamp_lo", kernel.C_CLAMP_LO),
             ("c_clamp_hi", kernel.C_CLAMP_HI)]
    for k, kv in pairs:
        if ca[k] != kv:
            fails.append(f"I5: {k}={ca[k]} != kernel {kv}")
    # I6 阈值/档名不得硬编码在 src/（data 脚本外）：验收卡「硬编码 → lint FAIL」
    game_root = os.path.join("code", "godot_game")
    src_root = os.path.join(game_root, "src")
    banned = ["未成", "痕二", "痕一", "次四", "次三", "次二", "次一", "5, 10, 15, 20"]
    for dirpath, _dirs, files in os.walk(src_root):
        rel = os.path.relpath(dirpath, game_root).replace("\\", "/")
        if rel.startswith("src/core/data"):
            continue
        for fn in files:
            if not fn.endswith(".gd"):
                continue
            p = os.path.join(dirpath, fn)
            txt = io.open(p, encoding="utf-8").read()
            for kw in banned:
                if kw in txt:
                    fails.append(f"I6: {p} 含阈值/档名字面量 {kw!r}（必须从 .tres 读）")
    return fails


def main():
    want_json = None
    if "--json" in sys.argv:
        want_json = sys.argv[sys.argv.index("--json") + 1]

    data = gdd_tables.parse_all(".")
    want = expect_map(data)

    fails = []
    tabs = {}
    total_checked = 0
    for name in TABLES:
        path = os.path.join(CFG, name + ".tres")
        try:
            got = parse_tres(path)
        except RuntimeError as e:
            fails.append(str(e))
            continue
        tabs[name] = got
        f, n = diff_table(name, got, want[name])
        fails += f
        total_checked += n
        print(f"[{'PASS' if not f else 'FAIL'}] {name}.tres  字段比对 {n} 项")

    inv = invariants(tabs) if len(tabs) == len(TABLES) else ["跳过：有表解析失败"]
    if inv:
        fails += inv
    print(f"[{'PASS' if not inv else 'FAIL'}] 结构不变量 I1–I6  "
          f"{'全部成立' if not inv else str(len(inv)) + ' 条不成立'}")

    verdict = "PASS" if not fails else "FAIL"
    print(f"\n=== M0-02 反向校验：{verdict}  差异 {len(fails)} 条 / 逐值比对 {total_checked} 项 ===")
    for x in fails:
        print("  -", x)

    ev = {"task": "M0-02", "checker": "m0_check_tables.py", "verdict": verdict,
          "value_compared": total_checked, "diff_count": len(fails),
          "invariants": {"total": 6, "failed": len(inv)},
          "diffs": fails}
    out = want_json or os.path.join("production", "m0", "report", "tables_check.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ev, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("[write]", out)
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
