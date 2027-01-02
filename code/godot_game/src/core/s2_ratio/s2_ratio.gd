# S2 · 九档 / 席位 / 主态 / 法相 / 逆法 / 熵 / 冷却合成（纯 RefCounted）
# 口径来源：GDD-S2 §3.1 九档 / §3.2 席位 / §3.3 主态 / §3.4 系数 / §3.5 逆法 / §4.6 浓度 / §4.9 冷却
# 纪律：只读上游（S1/S3）与本表；不判名字（名字表属 S5 §4.6，M0-03b 落盘后再接）。
class_name S2Ratio
extends RefCounted

const VOID := 5
const ATTR_COUNT := 6

# 档索引（= ThresholdTable 的 rank，0..8；档名一律从 .tres 读，源码不留字面量）
const T_NONE := 0
const T_STAIN := 1
const T_TRACE2 := 2
const T_TRACE1 := 3
const T_NEXT4 := 4
const T_NEXT3 := 5
const T_NEXT2 := 6
const T_NEXT1 := 7
const T_MAIN := 8

# GDD-S2 §3.4：technique.coeffPpm = 1000 + concPpm；并主/代主系数 500‰
const BASE_COEFF_PPM := 1000
const DUAL_PAN_COEFF_PPM := 500

# GDD-S2 §3.5 逆法：属性 → lawId
const LAW_OF_ATTR := {
	1: "LAW_FIRE", 4: "LAW_WATER", 3: "LAW_METAL", 0: "LAW_WOOD", 2: "LAW_EARTH",
}

# 档 → 系数表下标（GDD-S2 §3.4 的四档 1100/1000/900/800 与两档 1300/1000；值只在 .tres）
const AFFINITY_SLOT := {7: 0, 6: 1, 5: 2, 4: 3}
const TRACE_SLOT := {3: 0, 2: 1}

var _th
var _tc
var _cc
var _s1
var _s3
var _nt = null      # NameTables（M0-03b 注入后填 label / 逆法名）
var _nb = null       # NameBuilder


## M0-03b：注入名字构建器后，assemble_form 会把 label / 逆法名填上真实字符
func set_name_builder(name_builder, name_tables) -> void:
	_nb = name_builder
	_nt = name_tables


func _init(thresholds, tier_coeffs, casting_consts, s1, s3) -> void:
	_th = thresholds
	_tc = tier_coeffs
	_cc = casting_consts
	_s1 = s1
	_s3 = s3


# ---------------------------------------------------------------- 基础判定
## 九档：判定一律 A×100 ≥ th×T（恰等算入该档）
func tier_of(a: int, t: int) -> int:
	if t <= 0:
		return T_NONE
	for i in range(_th.thresholds.size() - 1, -1, -1):
		if a * 100 >= _th.thresholds[i] * t:
			return i + 1
	return T_NONE


## 档下界（%）：rank 0 恒 0，其余取该档阈值（阈值只在 .tres）
func tier_lb(idx: int) -> int:
	return 0 if idx == T_NONE else _th.thresholds[idx - 1]


## 显示用占比（‰，1 位小数四舍五入前先 ×10）
func p_permille(a: int, t: int) -> int:
	if t <= 0:
		return 0
	return (2 * a * 1000 + t) / (2 * t)


## 虚显：有虚爻 且 A[VOID]×100 ≥ VOID_VISIBLE_PCT×T
func vis_void(a_attr: Array, t: int) -> bool:
	return a_attr[VOID] > 0 and a_attr[VOID] * 100 >= _th.void_visible_pct * t


func seat_kind(idx: int) -> String:
	return _th.seat_kinds[idx]


func seat_cap_of_kind(kind: String) -> int:
	for i in _th.seat_kinds.size():
		if _th.seat_kinds[i] == kind:
			return _th.seat_caps[i]
	return 0


## GDD-S2 §3.3：按顺序先中先得
func detect_main_state(a_attr: Array, t: int, tiers: Array) -> String:
	var vv: bool = vis_void(a_attr, t)
	if a_attr[VOID] == t and a_attr[VOID] > 0:
		return "VOID_ONLY"
	if vv and a_attr[VOID] * 100 >= 40 * t:
		return "VOID_MAIN"
	var n_main := 0
	for x in ATTR_COUNT:
		if a_attr[x] * 100 >= 40 * t:
			n_main += 1
	if n_main == 2:
		return "DUAL_MAIN"
	if n_main == 1:
		return "SINGLE_MAIN"
	var all_up := true
	for x in 5:
		if a_attr[x] * 100 < 15 * t:
			all_up = false
			break
	if (not vv) and all_up:
		return "PERFECT"
	var max_rank := 0
	for x in ATTR_COUNT:
		if tiers[x] > max_rank:
			max_rank = tiers[x]
	if max_rank >= T_NEXT4:
		return "PAN"
	return "PURE_PAN"


# ---------------------------------------------------------------- 席位
func _sort_key_less(a_attr: Array, x: int, y: int) -> bool:
	if a_attr[x] != a_attr[y]:
		return a_attr[x] > a_attr[y]
	var vx: int = 0 if x == VOID else 1
	var vy: int = 0 if y == VOID else 1
	if vx != vy:
		return vx < vy
	return x < y


func _pan_leader(a_attr: Array, tiers: Array) -> int:
	var best := -1
	for x in ATTR_COUNT:
		if a_attr[x] <= 0:
			continue
		if best < 0:
			best = x
			continue
		var ok := false
		if tiers[x] != tiers[best]:
			ok = tiers[x] > tiers[best]
		elif a_attr[x] != a_attr[best]:
			ok = a_attr[x] > a_attr[best]
		elif (x == VOID) != (best == VOID):
			ok = x == VOID
		else:
			ok = x < best
		if ok:
			best = x
	return best


func allocate_seats(state: String, a_attr: Array, tiers: Array) -> Dictionary:
	var seats := {"main": [], "next": [], "trace": [], "stain": []}
	if state == "PERFECT":
		var dropped: Array = []
		for x in ATTR_COUNT:
			if tiers[x] != T_NONE:
				dropped.append({"attr": x, "tier": tiers[x], "reason": "PERFECT_STATE"})
		return {"seats": seats, "dropped": dropped, "coMainBase": -1, "compositionCount": 0}
	if state == "VOID_ONLY":
		return {"seats": {"main": [VOID], "next": [], "trace": [], "stain": []},
			"dropped": [], "coMainBase": -1, "compositionCount": 1}

	var caps := {
		"MAIN": seat_cap_of_kind("MAIN"), "NEXT": seat_cap_of_kind("NEXT"),
		"TRACE": seat_cap_of_kind("TRACE"), "STAIN": seat_cap_of_kind("STAIN"),
	}
	if state == "DUAL_MAIN":
		# 并主特例（GDD-S2 §3.1 表）：MAIN 2 / NEXT 1
		caps["MAIN"] = 2
		caps["NEXT"] = 1
	var cand := {"MAIN": [], "NEXT": [], "TRACE": [], "STAIN": []}
	var dropped2: Array = []
	var co_main := -1
	if state == "VOID_MAIN":
		seats["main"] = [VOID]

	var xs: Array = []
	for x in ATTR_COUNT:
		if a_attr[x] > 0:
			xs.append(x)
	xs.sort_custom(func(x, y): return _sort_key_less(a_attr, x, y))

	for x in xs:
		if state == "VOID_MAIN" and x == VOID:
			continue
		var kind: String = seat_kind(tiers[x])
		if kind == "NONE":
			continue
		if state == "VOID_MAIN" and tiers[x] == T_MAIN:
			co_main = x
			dropped2.append({"attr": x, "tier": tiers[x], "reason": "VOID_COMAIN"})
			continue
		if kind == "STAIN" and x == VOID:
			continue
		cand[kind].append(x)

	if state == "PAN":
		var leader: int = _pan_leader(a_attr, tiers)
		seats["main"] = [leader]
		for x in cand["MAIN"]:
			if x != leader:
				dropped2.append({"attr": x, "tier": tiers[x], "reason": "SEAT_FULL"})
		for pair in [["next", "NEXT"], ["trace", "TRACE"], ["stain", "STAIN"]]:
			var key: String = pair[0]
			var kind: String = pair[1]
			var c: Array = []
			for x in cand[kind]:
				if x != leader:
					c.append(x)
			seats[key] = c.slice(0, caps[kind])
			for x in c.slice(caps[kind]):
				dropped2.append({"attr": x, "tier": tiers[x], "reason": "SEAT_FULL"})
	else:
		for pair in [["main", "MAIN"], ["next", "NEXT"], ["trace", "TRACE"], ["stain", "STAIN"]]:
			var key2: String = pair[0]
			var kind2: String = pair[1]
			seats[key2] = cand[kind2].slice(0, caps[kind2])
			for x in cand[kind2].slice(caps[kind2]):
				dropped2.append({"attr": x, "tier": tiers[x], "reason": "SEAT_FULL"})

	if state == "PURE_PAN":
		seats["main"] = []
	var comp: int = seats["main"].size() + seats["next"].size() + seats["trace"].size()
	return {"seats": seats, "dropped": dropped2, "coMainBase": co_main, "compositionCount": comp}


# ---------------------------------------------------------------- 逆法 / 法相
func void_laws(a_attr: Array, t: int, state: String, available_laws: Array) -> Dictionary:
	if not (a_attr[VOID] * 100 >= _th.void_visible_pct * t):
		return {"laws": [], "fullHex": false, "lawNotPresent": false, "N": -1}
	var same: Array = []
	for x in 5:
		if a_attr[x] * 100 >= 5 * t:
			same.append(x)
	same.sort_custom(func(x, y):
		if a_attr[x] != a_attr[y]:
			return a_attr[x] > a_attr[y]
		return x < y)
	var n_full: int = 1 + (10 * a_attr[VOID]) / t
	if state == "VOID_MAIN" and same.size() == 5:
		var laws_all: Array = []
		for x in same:
			laws_all.append(LAW_OF_ATTR[x])
		return {"laws": laws_all, "fullHex": true, "lawNotPresent": false, "N": n_full}
	var n: int = mini(n_full, same.size())
	var picked: Array = same.slice(0, n)
	var laws: Array = []
	for x in picked:
		if available_laws.has(LAW_OF_ATTR[x]):
			laws.append(LAW_OF_ATTR[x])
	return {"laws": laws, "fullHex": false, "lawNotPresent": laws.is_empty(), "N": n_full}


func assemble_form(state: String, seats: Dictionary, a_attr: Array, t: int,
		tiers: Array, available_laws: Array) -> Dictionary:
	var technique = null
	var conc := 0
	if state == "SINGLE_MAIN":
		var m: int = seats["main"][0]
		var k: int = (100 * a_attr[m] - 40 * t) / (5 * t)
		conc = _tc.conc_step_ppm * k
		technique = {"kind": "主", "attrs": [m], "coeffPpm": BASE_COEFF_PPM + conc,
			"concPpm": conc, "label": _nb.technique_zh(m) if _nb != null else ""}
	elif state == "VOID_MAIN":
		var k2: int = (100 * a_attr[VOID] - 40 * t) / (5 * t)
		conc = _tc.conc_step_ppm * k2
		technique = {"kind": "虚主", "attrs": [VOID], "coeffPpm": BASE_COEFF_PPM + conc,
			"concPpm": conc, "label": _nb.main_zh(VOID) if _nb != null else ""}
	elif state == "DUAL_MAIN":
		technique = {"kind": "合体", "attrs": [seats["main"][0], seats["main"][1]],
			"coeffPpm": DUAL_PAN_COEFF_PPM, "concPpm": 0,
			"label": _nb.combine_zh(int(seats["main"][0]), int(seats["main"][1])) if _nb != null else ""}
	elif state == "PAN":
		technique = {"kind": "代主", "attrs": [seats["main"][0]],
			"coeffPpm": DUAL_PAN_COEFF_PPM, "concPpm": 0,
			"label": _nb.technique_zh(int(seats["main"][0])) if _nb != null else ""}

	var pan: bool = state in ["PAN", "PURE_PAN"]
	var mul: int = _tc.pan_half_pct if pan else 100
	var affinities: Array = []
	for x in seats["next"]:
		if x == VOID:
			continue
		affinities.append({"attr": x, "tier": tiers[x],
			"label": _nb.affinity_zh(x) if _nb != null else "",
			"coeffPpm": _tc.affinity_coeff[AFFINITY_SLOT[tiers[x]]] * mul / 100})
	var traces: Array = []
	for x in seats["trace"]:
		if x == VOID:
			continue
		traces.append({"attr": x, "tier": tiers[x],
			"label": _nb.trace_zh(x) if _nb != null else "",
			"coeffPpm": _tc.trace_coeff[TRACE_SLOT[tiers[x]]] * mul / 100})
	var stain = null
	if (not seats["stain"].is_empty()) and seats["stain"][0] != VOID:
		var sx: int = seats["stain"][0]
		stain = {"attr": sx, "tier": tiers[sx],
			"label": _nb.trace_zh(sx) if _nb != null else "", "coeffPpm": _tc.stain_coeff}

	var vl: Dictionary = void_laws(a_attr, t, state, available_laws)
	var inverse_laws: Array = []
	for l in vl["laws"]:
		inverse_laws.append({"lawId": l,
			"name": _nb.law_zh_by_code(str(l)) if _nb != null else "", "baseAttr": -1})
	var balance: int = _tc.pan_balance_ppm if (pan or state == "PERFECT") else 0
	return {"technique": technique, "affinities": affinities, "traces": traces,
		"stain": stain, "inverseLaws": inverse_laws, "fullHex": vl["fullHex"],
		"panBalancePpm": balance, "lawNotPresent": vl["lawNotPresent"], "lawN": vl["N"]}


# ---------------------------------------------------------------- 元数据
func next_tier_gap(a_attr: int, t: int) -> Dictionary:
	for th in _th.thresholds:
		if th * t > 100 * a_attr:
			var num: int = th * t - 100 * a_attr
			return {"upThresholdPct": th, "gapTenths": (20 * num + t) / (2 * t)}
	return {"upThresholdPct": -1, "gapTenths": -1}


func num_dn(a_attr: int, t: int, tier_idx: int) -> int:
	return 100 * a_attr - tier_lb(tier_idx) * t


func entropy_delta(a_attr: Array, t: int, vv: bool) -> int:
	if not vv or t <= 0:
		return 0
	return (_cc.entropy_k * a_attr[VOID] + t - 1) / t


# ---------------------------------------------------------------- 主流程（数值核）
## segments: [{"attr":int,"w":int}, ...]；返回 ResolvedSpell 的数值子集
func resolve_numeric(segments: Array, modifier_cost: int = 0,
		available_laws: Array = ["LAW_FIRE"]) -> Dictionary:
	if segments.size() > 6:
		push_error("S2.resolve: 元素爻数超上限 6")
	var w_esc: int = 0
	for s in segments:
		w_esc += int(s["w"])
	var total_cost: int = w_esc + modifier_cost
	if total_cost > _cc.cost_cap:
		push_error("S2.resolve: 总念费 %d 超上限 %d" % [total_cost, _cc.cost_cap])

	var adj: Dictionary = _s3.evaluate(segments)
	var a_attr: Array = adj["eAttrSum"]
	var t: int = adj["eTotal"]

	var tiers: Array = []
	for x in ATTR_COUNT:
		tiers.append(tier_of(a_attr[x], t))
	var p: Array = []
	for x in ATTR_COUNT:
		p.append(p_permille(a_attr[x], t))

	var state: String = detect_main_state(a_attr, t, tiers)
	var alloc: Dictionary = allocate_seats(state, a_attr, tiers)
	var form: Dictionary = assemble_form(state, alloc["seats"], a_attr, t, tiers, available_laws)

	var vv: bool = vis_void(a_attr, t)
	var base_cast: Dictionary = _s1.casting_of(total_cost)
	var charge: int = _cc.void_charge_mod_pct if vv else 0
	var final_cd: int = _s1.final_cooldown_ms(
		int(base_cast["cooldownMs"]), charge, bool(base_cast["overloaded"]))

	var gaps: Array = []
	for x in ATTR_COUNT:
		gaps.append(next_tier_gap(a_attr[x], t))

	return {
		"scale": _s1.scale_of(w_esc),
		"mainState": state,
		"base": {"wSum": w_esc, "modifierCost": modifier_cost,
			"totalCost": total_cost, "elementCount": segments.size()},
		"adjacency": adj,
		"effective": {"A_attr": a_attr, "T": t, "pPermille": p, "tier": tiers,
			"seats": alloc["seats"], "dropped": alloc["dropped"],
			"compositionCount": alloc["compositionCount"],
			"coMainBase": alloc["coMainBase"]},
		"form": form,
		"casting": {"cooldownMs": base_cast["cooldownMs"],
			"overloaded": base_cast["overloaded"],
			"overloadStunMs": base_cast["overloadStunMs"],
			"chargeModPct": charge, "finalCooldownMs": final_cd},
		"ext": {"entropyDelta": entropy_delta(a_attr, t, vv)},
		"nextTierGap": gaps,
		"visVoid": vv,
	}
