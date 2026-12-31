"""M0-02 生成器：GDD 数值表 → data/config/*.tres
==================================================
流程（三步，任何一步失败即非 0 退出，不写半个文件）：
  1. `gdd_tables.parse_all()` 解析 GDD 表格；
  2. 与 `code/rule_kernel/kernel.py`（参考实现常量）逐项交叉核对；
  3. 生成 5 个 `.tres` + `production/m0/report/tables.json`（证据）。

为什么先生成、再反向校验（m0_check_tables.py）：
  单向生成只能证明「生成器没崩」；反向校验独立重解 GDD 与 .tres，
  才能证明「.tres 里的每一个值都等于 GDD 表格里的值，差异 0」。

用法：
  python -X utf8 code/godot_game/tools/gen_config_tres.py            # 写
  python -X utf8 code/godot_game/tools/gen_config_tres.py --dry-run  # 只打印
"""

from __future__ import annotations

import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gdd_tables  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "rule_kernel"))
import kernel  # noqa: E402

OUT_DIR = os.path.join("code", "godot_game", "data", "config")
REPORT = os.path.join("production", "m0", "report", "tables.json")


def _pia(vals):
    return "PackedInt32Array(" + ", ".join(str(int(v)) for v in vals) + ")"


def _psa(vals):
    return "PackedStringArray(" + ", ".join('"%s"' % v for v in vals) + ")"


def _tres(script_rel, body):
    head = (
        '[gd_resource type="Resource" load_steps=2 format=3]\n\n'
        '[ext_resource type="Script" path="res://%s" id="1_tbl"]\n\n'
        "[resource]\n"
        'script = ExtResource("1_tbl")\n' % script_rel
    )
    return head + body


def cross_check(data):
    """与 kernel.py 交叉核对：参考实现与 GDD 解析必须一致。"""
    errs = []
    s1, s2, s3 = data["S1"], data["S2"], data["S3"]

    def eq(label, a, b):
        if a != b:
            errs.append(f"{label}: GDD={a} vs kernel={b}")

    eq("S2.thresholds", s2["thresholds"], list(kernel.THRESHOLDS))
    eq("S2.tier_names", [t["name_zh"] for t in s2["tiers_asc"]], list(kernel.TIER_NAMES))
    eq("S1.scale", s1["scale"], kernel.SCALE)
    eq("S1.cost_cap", s1["cost_cap"], kernel.COST_CAP)
    eq("S1.cooldown_ms_per_cost", s1["cooldown_ms_per_cost"], kernel.COOL_MS_PER_COST)
    eq("S1.overload_cost", s1["overload_cost"], kernel.OVERLOAD_COST)
    eq("S1.overload_stun_ms", s1["overload_stun_ms"], kernel.OVERLOAD_STUN_MS)
    eq("S3.c_clamp_lo", s3["c_clamp_lo"], kernel.C_CLAMP_LO)
    eq("S3.c_clamp_hi", s3["c_clamp_hi"], kernel.C_CLAMP_HI)

    # kernel 的 tier_of 用 THRESHOLDS 升序 + TIER_NAMES；确认两表同长
    if len(s2["thresholds"]) + 1 != len(s2["tiers_asc"]):
        errs.append("九档数 != 阈值数 + 1（S2 §3.1 结构约定被破坏）")
    # S1 §3.7 势表：4 阶、上限递增、末阶上限 == 念费上限
    caps = s1["scale_caps"]
    if len(caps) != 4 or caps != sorted(caps) or caps[-1] != s1["cost_cap"]:
        errs.append(f"势表上限非法：{caps}（末阶须 == COST_CAP {s1['cost_cap']}）")
    mults = s1["scale_mults_ppm"]
    if mults != sorted(mults) or any(x <= 0 for x in mults):
        errs.append(f"势表倍率非法：{mults}")
    if s1["scale_codes"] != ["SHU", "FA", "ZONG", "JIN"]:
        errs.append(f"势表代码序非法：{s1['scale_codes']}")
    return errs


def build_tres(data):
    s1, s2, s3, ch = data["S1"], data["S2"], data["S3"], data["S2"]["chars"]
    tiers = s2["tiers_asc"]

    thresholds = _tres("src/core/data/thresholds.gd",
        "thresholds = %s\n" % _pia(s2["thresholds"]) +
        "tier_names = %s\n" % _psa([t["name_zh"] for t in tiers]) +
        "tier_ranks = %s\n" % _pia([t["rank"] for t in tiers]) +
        "seat_kinds = %s\n" % _psa([t["seat_kind"] for t in tiers]) +
        "seat_caps = %s\n" % _pia([t["seat_cap"] for t in tiers]) +
        "void_visible_pct = %d\n" % s2["void_visible_pct"] +
        "void_law_step_pct = %d\n" % s2["void_law_step_pct"] +
        "yellow_margin_tenths = %d\n" % s2["yellow_margin_tenths"])

    tier_coeffs = _tres("src/core/data/tier_coeffs.gd",
        "affinity_coeff = %s\n" % _pia(s2["affinity_coeff"]) +
        "trace_coeff = %s\n" % _pia(s2["trace_coeff"]) +
        "stain_coeff = %d\n" % s2["stain_coeff"] +
        "pan_half_pct = %d\n" % s2["pan_half_pct"] +
        "pan_balance_ppm = %d\n" % s2["pan_balance_ppm"] +
        "conc_step_ppm = %d\n" % s2["conc_step_ppm"])

    casting_consts = _tres("src/core/data/casting_consts.gd",
        "scale = %d\n" % s1["scale"] +
        "cooldown_ms_per_cost = %d\n" % s1["cooldown_ms_per_cost"] +
        "overload_cost = %d\n" % s1["overload_cost"] +
        "overload_stun_ms = %d\n" % s1["overload_stun_ms"] +
        "cost_cap = %d\n" % s1["cost_cap"] +
        "c_clamp_lo = %d\n" % s3["c_clamp_lo"] +
        "c_clamp_hi = %d\n" % s3["c_clamp_hi"] +
        "void_charge_mod_pct = %d\n" % s2["void_charge_mod_pct"] +
        "overload_cooldown_mod_pct = %d\n" % s2["overload_cooldown_mod_pct"] +
        "entropy_k = %d\n" % s2["entropy_k"] +
        "scale_caps = %s\n" % _pia(s1["scale_caps"]) +
        "scale_codes = %s\n" % _psa(s1["scale_codes"]) +
        "scale_mults_ppm = %s\n" % _pia(s1["scale_mults_ppm"]))

    contrib_table = _tres("src/core/data/contrib_table.gd",
        "relation_ids = %s\n" % _psa([r["code"] for r in s3["relations"]]) +
        "relation_names = %s\n" % _psa([r["name_zh"] for r in s3["relations"]]) +
        "c_prev = %s\n" % _pia([r["c_prev"] for r in s3["relations"]]) +
        "c_next = %s\n" % _pia([r["c_next"] for r in s3["relations"]]))

    char_tables = _tres("src/core/data/char_tables.gd",
        "main_chars = %s\n" % _psa(ch["main_chars"]) +
        "combine_keys = %s\n" % _psa(ch["combine_keys"]) +
        "combine_chars = %s\n" % _psa(ch["combine_chars"]) +
        "trace_chars = %s\n" % _psa(ch["trace_chars"]) +
        'pan_prefix = "%s"\n' % ch["pan_prefix"] +
        'perfect_name = "%s"\n' % ch["perfect_name"] +
        'void_only_name = "%s"\n' % ch["void_only_name"] +
        'void_suffix = "%s"\n' % ch["void_suffix"])

    return {
        "thresholds.tres": thresholds,
        "tier_coeffs.tres": tier_coeffs,
        "casting_consts.tres": casting_consts,
        "contrib_table.tres": contrib_table,
        "char_tables.tres": char_tables,
    }


def main():
    root = "."
    dry = "--dry-run" in sys.argv
    data = gdd_tables.parse_all(root)

    errs = cross_check(data)
    if errs:
        print("[FAIL] GDD 与 kernel.py 交叉核对不一致：")
        for e in errs:
            print("  -", e)
        return 1

    files = build_tres(data)
    if dry:
        for name, body in files.items():
            print("=====", name, "=====")
            print(body)
        print("[DRY] 5 个表体已生成，未写盘")
        return 0

    os.makedirs(OUT_DIR, exist_ok=True)
    for name, body in files.items():
        path = os.path.join(OUT_DIR, name)
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        print("[write]", path)

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    ev = {
        "task": "M0-02",
        "generated_from": ["design/gdd/systems/ratio-resolver.md §3.1/§3.4",
                           "design/gdd/systems/adjacency-effective-weight.md §3.1",
                           "design/gdd/systems/attribute-weight-model.md §3.6/§5.3"],
        "cross_check_kernel": "OK",
        "files": sorted(files.keys()),
        "S1": {k: v for k, v in data["S1"].items() if k != "src"},
        "S2_thresholds": data["S2"]["thresholds"],
        "S2_tiers_asc": data["S2"]["tiers_asc"],
        "S3_relations": data["S3"]["relations"],
        "note": "S3 §3.1 表格行序为 叠/生/承/激/役/乱；.tres 按代码枚举序 叠/生/承/役/激/乱 输出",
    }
    with io.open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ev, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("[write]", REPORT)
    print("[OK] M0-02 生成完成：5 个 .tres，交叉核对 0 差异")
    return 0


if __name__ == "__main__":
    sys.exit(main())
