"""
《织咒》规则内核参考实现 · v0.1
=================================
用途：把 GDD 中「有逐字伪码 + 有夹具」的确定性基础层实现出来，作为
      Godot 正式实现（.gd）的对照标准（golden reference），并用于提前
      暴露口径矛盾。

覆盖范围（v0.1，仅此五块，不做规则扩展）：
  1. S8  void-chaos.md      §4.6  mix32 / virtualSeedFor / virtualFactorPpm
  2. S9  enemies-modifiers.md §5.6 waveBudget / checkTemplate
  3. S1  attribute-weight-model.md §4.1 E100 / §5.3 castingOf
  4. S2  ratio-resolver.md  §4.2 THRESHOLDS 九档判定（只判档，不判席位/命名）
  5. S12 share-code-seed.md §5.1 packBits / base32 / checksum32 / 码长

纪律：
  - 全整数、无浮点、无 rand、无墙钟、无遍历序依赖（架构 C-2 / C-3）。
  - 只读上游 GDD 的数值，不在此处另立第二份常量表；常量来源逐条标注。
  - 未覆盖 S3 相邻修正（C 值由调用方注入）、S2 席位与命名、S14 canonicalBytes。
"""

from __future__ import annotations

M32 = 0xFFFFFFFF

# ---------------------------------------------------------------- S8 常量
# 来源：design/gdd/systems/void-chaos.md §3 常量表 L285-290
VOID_MIX_SEED_MUL = 0x9E3779B1   # L288
VOID_MIX_SEG_MUL = 0x85EBCA6B    # L289
VOID_LINE_SALT_A = 0x1B873593    # L290
VOID_LINE_SALT_B = 0xCC9E2D51    # L290
VIRTUAL_FACTOR_MIN_PPM = 600     # L285
VIRTUAL_FACTOR_MAX_PPM = 1400    # L285
VIRTUAL_FACTOR_NEUTRAL_PPM = 1000
VIRTUAL_FACTOR_SPAN = VIRTUAL_FACTOR_MAX_PPM - VIRTUAL_FACTOR_MIN_PPM + 1  # 801


# ---------------------------------------------------------------- S8 算法
def mix32(x: int) -> int:
    """void-chaos.md §4.6.2 L619-623：32 位整数混洗（lowbias32 型终点器）。"""
    x &= M32
    x = ((x ^ (x >> 16)) * 0x7FEB352D) & M32
    x = ((x ^ (x >> 15)) * 0x846CA68B) & M32
    x = (x ^ (x >> 16)) & M32
    return x


def virtual_seed_for(run_seed: int, line_id: str) -> int:
    """§4.6.1 L604-608：每线一支；runSeed==0 → 0；派生值不落 0。"""
    if run_seed == 0:
        return 0
    salt = VOID_LINE_SALT_A if line_id.upper() == "A" else VOID_LINE_SALT_B
    v = mix32(run_seed ^ salt)
    return 1 if v == 0 else v


def virtual_factor_ppm(seed: int, seg_idx: int) -> int:
    """§4.6.2 L625-629：纯函数、无缓存、前缀稳定；值域 600..1400 闭区间。"""
    if seed == 0:
        return VIRTUAL_FACTOR_NEUTRAL_PPM
    x = (seed * VOID_MIX_SEED_MUL + (seg_idx + 1) * VOID_MIX_SEG_MUL) & M32
    h = mix32(x)
    return VIRTUAL_FACTOR_MIN_PPM + (h % VIRTUAL_FACTOR_SPAN)


# ---------------------------------------------------------------- S9 常量
# 来源：design/gdd/systems/enemies-modifiers.md §3 常量表 L461-464
ROOM_HP_BUDGET_MILLISU = 600_000
BOSS_HP_BUDGET_MILLISU = 900_000
ROOM_STEP_PPM = 100
LAYER_HP_MULT_PPM = (1000, 1250, 1500)   # L1226 [1000, 1250, 1500]


def wave_budget(layer_idx: int, room_idx: int, is_boss: bool) -> int:
    """§5.6 L1224-1228。roomIdx 为层内 0..4（C-5：全局 roomSeq 不进此函数）。"""
    base = BOSS_HP_BUDGET_MILLISU if is_boss else ROOM_HP_BUDGET_MILLISU
    li = max(0, min(layer_idx, 2))
    t1 = base * LAYER_HP_MULT_PPM[li] // 1000
    t2 = t1 * (1000 + room_idx * ROOM_STEP_PPM) // 1000
    return t2


def check_template(layer_idx: int, room_idx: int, is_boss: bool,
                   need: int) -> dict:
    """§5.6 L1238-1246 的判定内核（need 由调用方按模板 groups 求和给出）。

    注意 L1248：必须用 <= 而不是 <（两张 Boss 模板恰等于预算）。
    """
    b = wave_budget(layer_idx, room_idx, is_boss)
    ok = need <= b
    return {"ok": ok, "need": need, "budget": b,
            "reason": "OK" if ok else "TEMPLATE_OVER_BUDGET"}


# ---------------------------------------------------------------- S1 常量/算法
# 来源：design/gdd/systems/attribute-weight-model.md §4.1 L190 / §4.2 L222-227
SCALE = 100
COOL_MS_PER_COST = 250
OVERLOAD_COST = 10
OVERLOAD_STUN_MS = 1200
C_CLAMP_LO = -40
C_CLAMP_HI = 25
COST_CAP = 12


def e100(base_w: int, c: int) -> int:
    """§4.1：E100 = w × (SCALE + C)。C 由 S3 相邻修正给出（本内核注入）。"""
    return base_w * (SCALE + c)


def clamp_c(c_left_plus_right: int) -> int:
    """C = clamp(左+右, −40, +25)；只影响 E100，不影响 w / W / totalCost。"""
    return max(C_CLAMP_LO, min(C_CLAMP_HI, c_left_plus_right))


def casting_of(total_cost: int) -> dict:
    """§5.3 L317-320：冷却与过载只认 totalCost，不看 C / E。"""
    return {
        "cooldownMs": total_cost * COOL_MS_PER_COST,
        "overloaded": total_cost >= OVERLOAD_COST,
        "overloadStunMs": OVERLOAD_STUN_MS if total_cost >= OVERLOAD_COST else 0,
    }


def final_cooldown_ms(cooldown_ms: int, charge_mod_pct: int, overloaded: bool) -> int:
    """S2 §4.9 独占口径（S1 不产）：cooldownMs × (100 + chargeModPct + 20?) div 100。"""
    return cooldown_ms * (100 + charge_mod_pct + (20 if overloaded else 0)) // 100


# ---------------------------------------------------------------- S2 九档
# 来源：design/gdd/systems/ratio-resolver.md §4.2 L81 THRESHOLDS（唯一定义处）
THRESHOLDS = (5, 10, 15, 20, 25, 30, 35, 40)
TIER_NAMES = ("未成", "染", "痕二", "痕一", "次四", "次三", "次二", "次一", "主")


def tier_of(a_e100: int, t_e100: int) -> str:
    """九档判定：判定一律 A×100 ≥ th×T（恰等于 → 算入该档，L81）。"""
    if t_e100 <= 0:
        raise ValueError("T must be > 0")
    idx = 0
    for i, th in enumerate(THRESHOLDS, start=1):
        if a_e100 * 100 >= th * t_e100:
            idx = i
    return TIER_NAMES[idx]


def p_permille(a_e100: int, t_e100: int) -> int:
    """显示层占比，1 位小数（round half-up），仅用于报表。"""
    return (a_e100 * 1000 * 10 + t_e100 // 2) // t_e100 if t_e100 else 0


# ---------------------------------------------------------------- S12 编码
# 来源：design/gdd/systems/share-code-seed.md §5.1 L300-317
BASE32_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"   # Crockford 型，无 I L O U


def pack_bits(fields) -> list:
    """§5.1 L305-311：按 (name, value, width) 顺序打包成 5-bit 组，末组补 0。"""
    acc = 0
    bit_count = 0
    out = []
    for _name, value, width in fields:
        if value < 0 or value >= (1 << width):
            raise ValueError(f"field {_name}={value} 超出 {width} bit")
        acc = (acc << width) | value
        bit_count += width
        while bit_count >= 5:
            out.append((acc >> (bit_count - 5)) % 32)
            bit_count -= 5
    if bit_count > 0:
        out.append((acc << (5 - bit_count)) % 32)
    return out


def base32(groups) -> str:
    """§5.1 L312。"""
    return "".join(BASE32_ALPHABET[g] for g in groups)


def checksum32(groups) -> int:
    """§5.1 L313：位置权求和 mod 32，纯整数。"""
    return sum(g * (i + 1) for i, g in enumerate(groups)) % 32


def encode_line_fields(ver: int, set_id: int, line_id: int, ordinal: int,
                       vseed: int, tag: int):
    """两种口径都构造一遍，用于暴露 B-1（见 run_golden.py）。"""
    return [
        ("ver", ver, 3), ("setId", set_id, 2), ("lineId", line_id, 1),
        ("ord", ordinal, 25), ("vseed", vseed, 32), ("tag", tag, 20),
    ]


def code_len_for_bits(bits: int) -> int:
    """码长 = ceil(bits/5) 个 body 组 + 1 个校验字符（§5.1 L316）。"""
    return -(-bits // 5) + 1
