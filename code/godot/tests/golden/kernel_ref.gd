extends RefCounted
## GDScript 版规则内核（对照实现）
## 与 code/rule_kernel/kernel.py 逐函数对应，用途是让「.gd 实现 vs Python 参考实现」
## 在同一份黄金向量上互相验证——任一侧算错都会红。
##
## 纪律对齐（架构评审 §4）：
##   C-1 单源：常量标注 GDD 行号，不另立第二份定义
##   C-2 整数：全 int，无浮点；u32 语义用 & 0xFFFFFFFF 模拟
##   C-3 全序：无字典遍历依赖

const M32 := 0xFFFFFFFF

# --- S8 常量：void-chaos.md §3 常量表 L285-290 ---
const VOID_MIX_SEED_MUL := 0x9E3779B1
const VOID_MIX_SEG_MUL := 0x85EBCA6B
const VOID_LINE_SALT_A := 0x1B873593
const VOID_LINE_SALT_B := 0xCC9E2D51
const VIRTUAL_FACTOR_MIN_PPM := 600
const VIRTUAL_FACTOR_MAX_PPM := 1400
const VIRTUAL_FACTOR_NEUTRAL_PPM := 1000
const VIRTUAL_FACTOR_SPAN := 801

# --- S9 常量：enemies-modifiers.md §3 L461-464 ---
const ROOM_HP_BUDGET_MILLISU := 600000
const BOSS_HP_BUDGET_MILLISU := 900000
const ROOM_STEP_PPM := 100
const LAYER_HP_MULT_PPM := [1000, 1250, 1500]

# --- S1 常量：attribute-weight-model.md §4.1/§4.2 ---
const SCALE := 100
const COOL_MS_PER_COST := 250
const OVERLOAD_COST := 10
const OVERLOAD_STUN_MS := 1200
const C_CLAMP_LO := -40
const C_CLAMP_HI := 25
const COST_CAP := 12

# --- S2 常量：ratio-resolver.md §4.2 L81 唯一定义处 ---
const THRESHOLDS := [5, 10, 15, 20, 25, 30, 35, 40]
const TIER_NAMES := ["未成", "染", "痕二", "痕一", "次四", "次三", "次二", "次一", "主"]

# --- S12 常量：share-code-seed.md §5.1 ---
const BASE32_ALPHABET := "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


# ================================================== S8
static func mix32(x: int) -> int:
	x = x & M32
	x = ((x ^ (x >> 16)) * 0x7FEB352D) & M32
	x = ((x ^ (x >> 15)) * 0x846CA68B) & M32
	x = (x ^ (x >> 16)) & M32
	return x


static func virtual_seed_for(run_seed: int, line_id: String) -> int:
	if run_seed == 0:
		return 0
	var salt := VOID_LINE_SALT_A if line_id.to_upper() == "A" else VOID_LINE_SALT_B
	var v := mix32(run_seed ^ salt)
	return 1 if v == 0 else v


static func virtual_factor_ppm(seed: int, seg_idx: int) -> int:
	if seed == 0:
		return VIRTUAL_FACTOR_NEUTRAL_PPM
	var x := (seed * VOID_MIX_SEED_MUL + (seg_idx + 1) * VOID_MIX_SEG_MUL) & M32
	var h := mix32(x)
	return VIRTUAL_FACTOR_MIN_PPM + (h % VIRTUAL_FACTOR_SPAN)


# ================================================== S9
static func wave_budget(layer_idx: int, room_idx: int, is_boss: bool) -> int:
	var base := BOSS_HP_BUDGET_MILLISU if is_boss else ROOM_HP_BUDGET_MILLISU
	var li := clampi(layer_idx, 0, 2)
	var t1 := base * int(LAYER_HP_MULT_PPM[li]) / 1000
	var t2 := t1 * (1000 + room_idx * ROOM_STEP_PPM) / 1000
	return t2


static func check_template(layer_idx: int, room_idx: int, is_boss: bool, need: int) -> Dictionary:
	var b := wave_budget(layer_idx, room_idx, is_boss)
	var ok := need <= b
	return {"ok": ok, "need": need, "budget": b,
		"reason": "OK" if ok else "TEMPLATE_OVER_BUDGET"}


# ================================================== S1
static func e100(base_w: int, c: int) -> int:
	return base_w * (SCALE + c)


static func clamp_c(left_plus_right: int) -> int:
	return clampi(left_plus_right, C_CLAMP_LO, C_CLAMP_HI)


static func casting_of(total_cost: int) -> Dictionary:
	return {
		"cooldownMs": total_cost * COOL_MS_PER_COST,
		"overloaded": total_cost >= OVERLOAD_COST,
		"overloadStunMs": OVERLOAD_STUN_MS if total_cost >= OVERLOAD_COST else 0,
	}


static func final_cooldown_ms(cooldown_ms: int, charge_mod_pct: int, overloaded: bool) -> int:
	return cooldown_ms * (100 + charge_mod_pct + (20 if overloaded else 0)) / 100


# ================================================== S2
static func tier_of(a_e100: int, t_e100: int) -> String:
	assert(t_e100 > 0)
	var idx := 0
	for i in range(THRESHOLDS.size()):
		var th: int = THRESHOLDS[i]
		if a_e100 * 100 >= th * t_e100:
			idx = i + 1
	return TIER_NAMES[idx]


# ================================================== S12
static func pack_bits(fields: Array) -> Array:
	var acc := 0
	var bit_count := 0
	var out: Array = []
	for f in fields:
		# 显式 cast：JSON 读入的数字是 float，这里必须回到 int（C-2 全整数）
		var value := int(f[1])
		var width := int(f[2])
		acc = (acc << width) | value
		bit_count += width
		while bit_count >= 5:
			out.append((acc >> (bit_count - 5)) % 32)
			bit_count -= 5
	if bit_count > 0:
		out.append((acc << (5 - bit_count)) % 32)
	return out


static func base32(groups: Array) -> String:
	var s := ""
	for g in groups:
		s += BASE32_ALPHABET[int(g)]
	return s


static func checksum32(groups: Array) -> int:
	var total := 0
	for i in range(groups.size()):
		total += int(groups[i]) * (i + 1)
	return total % 32


static func code_len_for_bits(bits: int) -> int:
	# ceil(bits/5) 个 body 组 + 1 个校验字符；全整数，不碰浮点（C-2）
	return ((bits + 4) / 5) + 1


static func encode_line_fields(ver: int, set_id: int, line_id: int, ordinal: int,
		vseed: int, tag: int) -> Array:
	return [
		["ver", ver, 3], ["setId", set_id, 2], ["lineId", line_id, 1],
		["ord", ordinal, 25], ["vseed", vseed, 32], ["tag", tag, 20],
	]
