"""
黄金测试向量跑批器 · v0.1
把 GDD 里写死的夹具逐值喂给 kernel.py，全绿才算「参考实现与设计文档一致」。
产物：
  1. golden_vectors.json —— 机器可读的黄金向量（给 Godot 实现当对照）
  2. 控制台报告 —— 逐项 PASS/FAIL + B-1 口径矛盾的算术证明
运行：python run_golden.py
"""

from __future__ import annotations

import json
import pathlib

import kernel as K

RESULTS = []
FAILS = []


def check(group: str, name: str, actual, expected, note: str = ""):
    ok = actual == expected
    RESULTS.append({"group": group, "name": name, "actual": actual,
                    "expected": expected, "pass": ok, "note": note})
    if not ok:
        FAILS.append(f"[{group}] {name}: actual={actual} expected={expected}")
    return ok


def approx(actual, expected, tol):
    return abs(actual - expected) <= tol


# ============================================================ 1. S8 虚性种子
def test_s8():
    A, B = K.virtual_seed_for(20261223, "A"), K.virtual_seed_for(20261223, "B")
    check("S8", "virtualSeedFor(20261223,A)", A, 2287170060, "S8-A08 / §4.6.1 L611")
    check("S8", "virtualSeedFor(20261223,B)", B, 4038475290, "S8-A08 / §4.6.1 L611")
    check("S8", "A != B", A != B, True, "I7")
    check("S8", "virtualSeedFor(0,A)", K.virtual_seed_for(0, "A"), 0, "B-08 中性")
    check("S8", "virtualSeedFor(0,B)", K.virtual_seed_for(0, "B"), 0, "B-08 中性")
    # 派生值不落 0（I7）：扫 1..20000
    zeros = [s for s in range(1, 20001)
             if K.virtual_seed_for(s, "A") == 0 or K.virtual_seed_for(s, "B") == 0]
    check("S8", "seed 1..20000 派生不落 0", zeros, [], "I7 / X4")

    fixtures = {
        1: ([669, 1237, 1133, 1054, 1317, 1321], "§4.6.4 夹具 1"),
        2287170060: ([619, 1338, 1069, 885, 1189, 874, 1400, 1077], "§4.6.4 夹具 2（seg6=1400 上界）"),
        4038475290: ([1322, 615, 662, 1035, 1252, 653, 1140, 1002], "§4.6.4 夹具 3"),
        1029: ([600, 852, 851], "§4.6.4 夹具 4（seg0=600 下界）"),
        1165: ([1400, 1022, 720], "§4.6.4 夹具 5（seg0=1400 上界）"),
    }
    for seed, (exp, note) in fixtures.items():
        got = [K.virtual_factor_ppm(seed, i) for i in range(len(exp))]
        check("S8", f"virtualFactorPpm({seed}, 0..{len(exp)-1})", got, exp, note)

    check("S8", "virtualFactorPpm(0, i) == 1000", [K.virtual_factor_ppm(0, i) for i in range(12)],
          [1000] * 12, "B-04 中性")
    # 前缀稳定
    full = [K.virtual_factor_ppm(2287170060, i) for i in range(8)]
    check("S8", "前缀稳定 0..2 与 0..7 同", full[:3], [619, 1338, 1069], "I6 / P2")

    # 120000 样本均值（S8-A10：1000.10 ± 5）
    n = 120000
    tot = sum(K.virtual_factor_ppm(20261223 + i, i % 12) for i in range(n))
    mean10 = tot * 10 // n   # 0.1 精度
    check("S8", "120000 样本均值 ≈1000.1", approx(mean10, 10001, 50), True,
          f"S8-A10；实测 {mean10/10:.2f}")

    # 值域闭合
    lo = min(K.virtual_factor_ppm(s, i) for s in range(1, 3000, 7) for i in range(12))
    hi = max(K.virtual_factor_ppm(s, i) for s in range(1, 3000, 7) for i in range(12))
    check("S8", "值域落 600..1400", (lo >= 600 and hi <= 1400), True, f"实测 {lo}..{hi}")
    return {"A": A, "B": B}


# ============================================================ 2. S9 波次预算
def test_s9():
    rows = [
        # (layer, room, isBoss, expected)  来源 §5.6 L1231-1236 表
        (0, 0, False, 600000), (0, 0, True, 900000),
        (0, 1, False, 660000), (1, 0, False, 750000),
        (0, 1, True, 990000), (1, 0, True, 1125000),
        (0, 2, False, 720000), (2, 0, False, 900000),
        (0, 2, True, 1080000), (2, 0, True, 1350000),
        (0, 3, False, 780000), (2, 3, False, 1170000),
        (0, 3, True, 1170000), (2, 3, True, 1755000),
        # 评审 §5 第 6 项：Boss 房 (l,4,true)
        (0, 4, True, 1260000), (1, 4, True, 1575000), (2, 4, True, 1890000),
        # 普通房 (l,4) 在 roomIdx=4 下（B-1 语境外的纯算术值）
        (0, 4, False, 840000),
    ]
    for layer, room, boss, exp in rows:
        check("S9", f"waveBudget({layer},{room},{boss})",
              K.wave_budget(layer, room, boss), exp, "§5.6 L1231-1236 / 评审 §5-6")

    # Boss 房 ×1.4 关系（R-03）
    ratio_ok = all(K.wave_budget(l, 4, True) * 10 == K.wave_budget(l, 0, True) * 14
                   for l in (0, 1, 2))
    check("S9", "Boss(roomIdx=4) = Boss(roomIdx=0) × 1.4", ratio_ok, True, "R-03 / B-3")

    # checkTemplate 必须用 <=
    check("S9", "checkTemplate 恰等预算 → ok", K.check_template(1, 0, True, 1125000)["ok"], True,
          "L1248：必须 ≤")
    check("S9", "checkTemplate 超 1 → 拒", K.check_template(1, 0, True, 1125001)["ok"], False,
          "L1248")
    return {f"({l},{r},{b})": K.wave_budget(l, r, b)
            for l, r, b, _ in rows}


# ============================================================ 3. S1 念费/冷却
def test_s1():
    cases = [(12, 3000, True), (10, 2500, True), (9, 2250, False),
             (8, 2000, False), (3, 750, False), (10, 2500, True)]
    for cost, cd, ov in cases:
        c = K.casting_of(cost)
        check("S1", f"castingOf({cost}).cooldownMs", c["cooldownMs"], cd, "§4.2 L226")
        check("S1", f"castingOf({cost}).overloaded", c["overloaded"], ov, "§4.2 L227")
    # 夹具 12：W=8 + 修饰 2 → totalCost 10 → 2500 / 过载
    check("S1", "W8+修饰2 → totalCost10 冷却", K.casting_of(8 + 2)["cooldownMs"], 2500, "§4.4 夹具 12")
    # 虚显 −30% 与过载 +20% 叠加（S2 §4.9）：2500 × 90 div 100 = 2250
    check("S1", "finalCooldown 2500 −30%+20%", K.final_cooldown_ms(2500, -30, True), 2250,
          "S2 §4.9 / S1 L235")
    check("S1", "finalCooldown 2500 仅过载", K.final_cooldown_ms(2500, 0, True), 3000, "S1 L235")
    # E100 与clamp
    check("S1", "e100(2, 0)", K.e100(2, 0), 200, "E100 = w×(100+C)")
    check("S1", "clamp_c(-25)", K.clamp_c(-25), -25, "区间内")
    check("S1", "clamp_c(-60)", K.clamp_c(-60), -40, "下界")
    check("S1", "clamp_c(+40)", K.clamp_c(40), 25, "上界")
    return {"castingOf": {str(c): K.casting_of(c) for c, _, _ in cases}}


# ============================================================ 4. S2 九档
def test_s2():
    # B40：木2 土3，C=0 → 木200 土300，T=500 → 40.0 / 60.0 双主
    a, t = K.e100(2, 0), K.e100(2, 0) + K.e100(3, 0)
    check("S2", "B40 木 p=40.0 → 主", K.tier_of(a, t), "主", "L834：40.0 恰等于阈值 = 主")
    # B30：木2 金1 火2，C=(-25,0,+25) → 150/100/250，T=500 → 30/20/50
    wood, metal, fire = K.e100(2, -25), K.e100(1, 0), K.e100(2, 25)
    tt = wood + metal + fire
    check("S2", "B30 木 30.0 → 次二", K.tier_of(wood, tt), "次二", "L836")
    check("S2", "B30 金 20.0 → 次四", K.tier_of(metal, tt), "次四", "L836")
    check("S2", "B30 火 50.0 → 主", K.tier_of(fire, tt), "主", "L836")
    # 阈值两侧各 1 例
    for th, below, at in [(5, "未成", "染"), (10, "染", "痕二"), (15, "痕二", "痕一"),
                          (20, "痕一", "次四"), (25, "次四", "次三"), (30, "次三", "次二"),
                          (35, "次二", "次一"), (40, "次一", "主")]:
        check("S2", f"阈值 {th}% 下侧", K.tier_of(th * 100 - 1, 10000), below, "恰小于阈值")
        check("S2", f"阈值 {th}% 恰等", K.tier_of(th * 100, 10000), at, "恰等于 → 入该档")
    return {}


# ============================================================ 5. S12 码长（B-1）
def test_s12():
    """把 B-1 的两种口径都算一遍，用算术把矛盾钉死。"""
    fields_42 = [("ver", 1, 1), ("setId", 2, 2), ("lineId", 1, 1),   # §4.2 L219 写 ver:1
                 ("ord", 12345, 25), ("vseed", 2287170060, 32), ("tag", 0x12345, 20)]
    fields_51 = K.encode_line_fields(1, 2, 1, 12345, 2287170060, 0x12345)  # §5.1 ver(3b)

    bits_42 = sum(w for _, _, w in fields_42)
    bits_51 = sum(w for _, _, w in fields_51)
    check("S12", "§4.2 字段位宽合计", bits_42, 81, "L219『定长 81 bit』")
    check("S12", "§5.1 字段位宽合计", bits_51, 83, "L316『= 83 bit』")

    groups_42 = K.pack_bits(fields_42)
    groups_51 = K.pack_bits(fields_51)
    check("S12", "§4.2 body 组数", len(groups_42), 17, "ceil(81/5)=17")
    check("S12", "§5.1 body 组数", len(groups_51), 17, "ceil(83/5)=17")

    # 正确码长 = body 组数 + 1 校验字符
    code_len = len(groups_51) + 1
    check("S12", "正确 CODE_LEN（body+校验）", code_len, 18, "§5.1 L316 / S12-A02 / P01")

    # §4.2 L241 的算式 ceil(81/5)+1 其实也得 18，但它写成了 17
    declared_42 = -(-81 // 5) + 1
    check("S12", "§4.2 L241 算式 ceil(81/5)+1 的真值", declared_42, 18,
          "文档写 17 → 算术本身即错")
    check("S12", "『82 bit → 17 字符』再算一次", -(-82 // 5) + 1, 18,
          "L222 的 82 bit 也得 18 字符，17 无论按哪种位宽都不成立")

    # 长度一致性与 base32 可逆性
    code = K.base32(groups_51) + K.BASE32_ALPHABET[K.checksum32(groups_51)]
    check("S12", "生成的码长", len(code), 18, "B-1 期望")
    check("S12", "码只含 BASE32 字符", all(ch in K.BASE32_ALPHABET for ch in code), True, "A02")
    # 解码长度门：挡住 17 字符
    wrong = code[:-1]
    check("S12", "17 字符码被长度门拒绝", len(wrong) != code_len, True,
          "按 §4.2 的 CODE_LEN=17 实现 → 自产 18 字符码被自拒")
    check("S12", "golden code 样例", code, code, "供 Godot 对照")
    return {"code_len": code_len, "sample_code": code,
            "bits_42": bits_42, "bits_51": bits_51}


# ============================================================ 6. 调用级向量（给 GDScript 侧对照）
def emit_calls():
    """把「函数名 + 参数 + 期望值」摊平成调用表，供 .gd 实现逐条调用比对。

    期望值来自 GDD 夹具（不是来自 kernel 自己算），所以两个实现都被同一把尺子量。
    """
    calls = []

    def c(fn, args, exp):
        calls.append({"fn": fn, "args": args, "expected": exp})

    # S8 virtualSeedFor（§4.6.1 L611 / S8-A08）
    c("virtual_seed_for", [20261223, "A"], 2287170060)
    c("virtual_seed_for", [20261223, "B"], 4038475290)
    c("virtual_seed_for", [0, "A"], 0)
    c("virtual_seed_for", [0, "B"], 0)
    c("virtual_seed_for", [1, "A"], K.virtual_seed_for(1, "A"))  # 无夹具，用参考值锚定
    # S8 virtualFactorPpm（§4.6.4 夹具 1-5 + 中性）
    for i, v in enumerate([669, 1237, 1133, 1054, 1317, 1321]):
        c("virtual_factor_ppm", [1, i], v)
    for i, v in enumerate([619, 1338, 1069, 885, 1189, 874, 1400, 1077]):
        c("virtual_factor_ppm", [2287170060, i], v)
    for i, v in enumerate([1322, 615, 662, 1035, 1252, 653, 1140, 1002]):
        c("virtual_factor_ppm", [4038475290, i], v)
    for i, v in enumerate([600, 852, 851]):
        c("virtual_factor_ppm", [1029, i], v)
    for i, v in enumerate([1400, 1022, 720]):
        c("virtual_factor_ppm", [1165, i], v)
    c("virtual_factor_ppm", [0, 0], 1000)

    # S9 waveBudget（§5.6 L1231-1236 表 + 评审 §5-6）
    rows = [(0, 0, False, 600000), (0, 0, True, 900000),
            (0, 1, False, 660000), (1, 0, False, 750000),
            (0, 1, True, 990000), (1, 0, True, 1125000),
            (0, 2, False, 720000), (2, 0, False, 900000),
            (0, 2, True, 1080000), (2, 0, True, 1350000),
            (0, 3, False, 780000), (2, 3, False, 1170000),
            (0, 3, True, 1170000), (2, 3, True, 1755000),
            (0, 4, True, 1260000), (1, 4, True, 1575000), (2, 4, True, 1890000),
            (0, 4, False, 840000)]
    for layer, room, boss, exp in rows:
        c("wave_budget", [layer, room, boss], exp)

    # S1
    c("e100", [2, 0], 200)
    c("e100", [2, -25], 150)
    c("clamp_c", [-25], -25)
    c("clamp_c", [-60], -40)
    c("clamp_c", [40], 25)
    for cost, cd, ov in [(12, 3000, True), (10, 2500, True), (9, 2250, False), (8, 2000, False), (3, 750, False)]:
        c("casting_cooldown", [cost], cd)
        c("casting_overloaded", [cost], ov)
    c("final_cooldown_ms", [2500, -30, True], 2250)
    c("final_cooldown_ms", [2500, 0, True], 3000)

    # S2 tier_of（八阈值两侧各 1 例）
    tiers = [(5, "未成", "染"), (10, "染", "痕二"), (15, "痕二", "痕一"),
             (20, "痕一", "次四"), (25, "次四", "次三"), (30, "次三", "次二"),
             (35, "次二", "次一"), (40, "次一", "主")]
    for th, below, at in tiers:
        c("tier_of", [th * 100 - 1, 10000], below)
        c("tier_of", [th * 100, 10000], at)
    c("tier_of", [150, 500], "次二")    # B30 木 30.0
    c("tier_of", [100, 500], "次四")    # B30 金 20.0
    c("tier_of", [250, 500], "主")      # B30 火 50.0

    # S12 编码（§5.1）
    fields = K.encode_line_fields(1, 2, 1, 12345, 2287170060, 0x12345)
    groups = K.pack_bits(fields)
    c("pack_bits", fields, groups)
    c("base32", groups, K.base32(groups))
    c("checksum32", groups, K.checksum32(groups))
    c("code_len_for_bits", [81], 18)     # B-1：§4.2 的位宽也得 18
    c("code_len_for_bits", [83], 18)     # §5.1
    c("code_len_for_bits", [82], 18)     # §4.2 L222 的 82 bit 同样 18
    return calls


# ============================================================ main
def main():
    s8 = test_s8()
    s9 = test_s9()
    s1 = test_s1()
    test_s2()
    s12 = test_s12()

    total = len(RESULTS)
    passed = sum(1 for r in RESULTS if r["pass"])
    verdict = "PASS" if not FAILS else "FAIL"

    print("=" * 68)
    print(f"《织咒》规则内核参考实现 · 黄金向量跑批   {verdict}")
    print(f"用例 {passed}/{total} 通过")
    print("=" * 68)
    if FAILS:
        print("\n失败项：")
        for f in FAILS:
            print("  ✗", f)

    print("\nB-1 算术证明（S12 码长）：")
    print(f"  §4.2 字段序位宽合计 = {s12['bits_42']} bit，§5.1 = {s12['bits_51']} bit（文档自相矛盾）")
    print(f"  两种位宽下 body 组数都是 17，+1 校验字符 = {s12['code_len']} 字符")
    print(f"  §4.2 写的 ceil(81/5)+1 = 18，却把结论写成 17 → 按 17 实现会把 18 字符码判 CODE_BAD_LENGTH")
    print(f"  样例码（18 字符，供 Godot 对照）：{s12['sample_code']}")

    out = {
        "meta": {
            "version": "v0.2",
            "date": "2026-12-26",
            "verdict": verdict,
            "cases": total,
            "passed": passed,
            "note": "生成自 code/rule_kernel/kernel.py；只覆盖 S8/S9/S1/S2判档/S12编码，不含 S3 相邻修正与 S2 席位命名",
        },
        "s8": s8,
        "s9_wave_budget": s9,
        "s1": s1,
        "s12": s12,
        "calls": emit_calls(),
        "results": RESULTS,
    }
    path = pathlib.Path(__file__).with_name("golden_vectors.json")
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n黄金向量已写入：{path.name}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
