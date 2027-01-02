# M0-03 验收：GDScript 内核 vs 参考实现基线（tests/golden/s2_vectors.json）
# ---------------------------------------------------------------------------
# 基线来源：tools/gen_s2_baseline.py（GDD §8.2 表逐字段核对通过 + 参考实现 + golden 子集自证）
# 跑法：
#   Godot_v4.7.2-stable_win64_console.exe --headless --path code/godot_game \
#       --script res://tests/unit/test_s2_vectors.gd
# 退出码：0 全 PASS / 1 有 FAIL
extends SceneTree

const FACADE := preload("res://src/core/resolve_facade.gd")
const BASELINE := "res://tests/golden/s2_vectors.json"
const TIER_NAMES := ["未成", "染", "痕二", "痕一", "次四", "次三", "次二", "次一", "主"]

var _checks := 0
var _fails: Array[String] = []
var _facade


# ---------------------------------------------------------------- 比较工具
func _eq(a, b) -> bool:
	var ta := typeof(a)
	var tb := typeof(b)
	var na: bool = ta == TYPE_INT or ta == TYPE_FLOAT
	var nb: bool = tb == TYPE_INT or tb == TYPE_FLOAT
	if na and nb:
		return absf(float(a) - float(b)) < 0.0001
	if ta == TYPE_ARRAY and tb == TYPE_ARRAY:
		if a.size() != b.size():
			return false
		for i in a.size():
			if not _eq(a[i], b[i]):
				return false
		return true
	if ta == TYPE_DICTIONARY and tb == TYPE_DICTIONARY:
		if a.size() != b.size():
			return false
		for k in b:
			if not a.has(k):
				return false
			if not _eq(a[k], b[k]):
				return false
		return true
	return a == b


func _c(label: String, got, want) -> void:
	_checks += 1
	if not _eq(got, want):
		_fails.append("%s: got %s want %s" % [label, str(got), str(want)])


func _c_all(label: String, got: Dictionary, want: Dictionary) -> void:
	for k in want:
		if not got.has(k):
			_checks += 1
			_fails.append("%s/%s: 结果缺字段" % [label, k])
			continue
		_c("%s/%s" % [label, k], got[k], want[k])


# ---------------------------------------------------------------- 结果归一
## 把 resolve_ratio 的返回压成与基线同键的扁平字典
func _norm(rs: Dictionary) -> Dictionary:
	var ev: Dictionary = rs["effective"]
	var form: Dictionary = rs["form"]
	var cast: Dictionary = rs["casting"]
	var tech = form["technique"]
	var tiers: Array = ev["tier"]
	var names: Array = []
	for x in tiers:
		names.append(TIER_NAMES[int(x)])
	var aff: Array = []
	for a in form["affinities"]:
		aff.append(int(a["coeffPpm"]))
	var trc: Array = []
	for t in form["traces"]:
		trc.append(int(t["coeffPpm"]))
	var laws: Array = []
	for l in form["inverseLaws"]:
		laws.append(l["lawId"])
	var gaps: Array = []
	for g in rs["nextTierGap"]:
		gaps.append(int(g["gapTenths"]))
	# —— M0-03b：命名 / 警告 / 判定明细 ——
	var warn_codes: Array = []
	var warn_levels: Array = []
	var warn_full: Array = []
	for w in rs["warnings"]:
		warn_codes.append(str(w["code"]))
		warn_levels.append(str(w["level"]))
		var e := {"code": str(w["code"]), "level": str(w["level"]), "args": w["args"]}
		if w.has("attr"):
			e["attr"] = int(w["attr"])
		warn_full.append(e)
	var vkeys: Array = []
	var vargs: Array = []
	for r in rs["verdictTrace"]:
		vkeys.append(str(r["key"]))
		vargs.append(r["args"])
	var aff_labels: Array = []
	for a in form["affinities"]:
		aff_labels.append(str(a["label"]))
	var trc_labels: Array = []
	for t2 in form["traces"]:
		trc_labels.append(str(t2["label"]))
	var law_names: Array = []
	for l in form["inverseLaws"]:
		law_names.append(str(l["name"]))
	return {
		"wSum": int(rs["base"]["wSum"]),
		"totalCost": int(rs["base"]["totalCost"]),
		"modifierCost": int(rs["base"]["modifierCost"]),
		"T": int(ev["T"]),
		"A_attr": ev["A_attr"],
		"pPermille": ev["pPermille"],
		"tier": tiers,
		"tierNames": names,
		"mainState": rs["mainState"],
		"seats": ev["seats"],
		"dropped": ev["dropped"],
		"compositionCount": int(ev["compositionCount"]),
		"coMainBase": int(ev["coMainBase"]),
		"scaleCode": rs["scale"]["code"],
		"scaleMultPpm": int(rs["scale"]["multPpm"]),
		"techniqueKind": (null if tech == null else tech["kind"]),
		"concPpm": (0 if tech == null else int(tech["concPpm"])),
		"coeffPpm": (0 if tech == null else int(tech["coeffPpm"])),
		"affinityCoefs": aff,
		"traceCoefs": trc,
		"stainCoef": (-1 if form["stain"] == null else int(form["stain"]["coeffPpm"])),
		"inverseLaws": laws,
		"fullHex": form["fullHex"],
		"lawN": int(form["lawN"]),
		"panBalancePpm": int(form["panBalancePpm"]),
		"cooldownMs": int(cast["cooldownMs"]),
		"overloaded": cast["overloaded"],
		"chargeModPct": int(cast["chargeModPct"]),
		"finalCooldownMs": int(cast["finalCooldownMs"]),
		"entropyDelta": int(rs["ext"]["entropyDelta"]),
		"nextTierGap": gaps,
		"spellName": str(rs["spellName"]),
		"spellNameEn": str(rs["spellNameEn"]),
		"nameSlots": form["nameSlots"],
		"warnCodes": warn_codes,
		"warnLevels": warn_levels,
		"warnings": warn_full,
		"verdictKeys": vkeys,
		"verdictArgs": vargs,
		"techniqueLabel": (null if tech == null else str(tech["label"])),
		"affinityLabels": aff_labels,
		"traceLabels": trc_labels,
		"stainLabel": (null if form["stain"] == null else str(form["stain"]["label"])),
		"lawNames": law_names,
	}


# ---------------------------------------------------------------- 不变量
## E1–E5 + E8 抽样（E6 警告同源 / E7 句法依赖 warnings 与名字表，挂 M0-05 / M0-03b）
func _invariants(label: String, rs: Dictionary) -> void:
	var ev: Dictionary = rs["effective"]
	var form: Dictionary = rs["form"]
	var state: String = rs["mainState"]
	var tiers: Array = ev["tier"]
	var a_attr: Array = ev["A_attr"]
	var t: int = ev["T"]

	# E1 零空：七态闭集
	_c(label + "/E1_state", ["SINGLE_MAIN", "DUAL_MAIN", "VOID_MAIN", "PERFECT", "PAN",
		"PURE_PAN", "VOID_ONLY"].has(state), true)

	# E2 九档互斥完备：ΣA == T，且档位独立复算一致（不依赖被测算术）
	var sum_a := 0
	for x in a_attr:
		sum_a += int(x)
	_c(label + "/E2_sumA", sum_a, t)
	for x in 6:
		var want := 0
		for i in range(_facade.thresholds.thresholds.size() - 1, -1, -1):
			if int(a_attr[x]) * 100 >= _facade.thresholds.thresholds[i] * t:
				want = i + 1
				break
		_c(label + "/E2_tier%d" % x, int(tiers[x]), want)

	# E3 席位上限
	var seats: Dictionary = ev["seats"]
	var cap_main := 2 if state == "DUAL_MAIN" else 1
	var cap_next := 1 if state == "DUAL_MAIN" else 2
	_c(label + "/E3_main", seats["main"].size() <= cap_main, true)
	_c(label + "/E3_next", seats["next"].size() <= cap_next, true)
	_c(label + "/E3_trace", seats["trace"].size() <= 2, true)
	_c(label + "/E3_stain", seats["stain"].size() <= 1, true)
	_c(label + "/E3_comp", int(ev["compositionCount"]) <= 5, true)
	for key in ["main", "next", "trace", "stain"]:
		for x in seats[key]:
			_c(label + "/E3_nodup", seats[key].count(x), 1)

	# E4 无冗余锁死：PERFECT 无席；PURE_PAN 无术式；VOID_ONLY 无附性/痕/逆法
	if state == "PERFECT":
		_c(label + "/E4_perfect", seats["main"].size() + seats["next"].size()
			+ seats["trace"].size() + seats["stain"].size(), 0)
	if state == "PURE_PAN":
		_c(label + "/E4_purepan", form["technique"] == null, true)
	if state == "VOID_ONLY":
		_c(label + "/E4_voidonly_laws", form["inverseLaws"].size(), 0)

	# E5 逆法界：M0 只放行 LAW_FIRE；虚显⇔无逆法来源
	for l in form["inverseLaws"]:
		_c(label + "/E5_law_in_mvp", ["LAW_FIRE"].has(l["lawId"]), true)
	var vv: bool = rs["visVoid"]
	var n_void: int = int(a_attr[5])
	if n_void > 0 and n_void * 100 >= _facade.thresholds.void_visible_pct * t:
		_c(label + "/E5_lawN", int(form["lawN"]), 1 + (10 * n_void) / t)
	else:
		_c(label + "/E5_lawN0", int(form["lawN"]), -1)
	_c(label + "/E5_vv", vv, n_void > 0 and n_void * 100 >= _facade.thresholds.void_visible_pct * t)

	# E6 警告八码闭集：码 ∈ name_tables.warn_codes，level ∈ {info,yellow,red}，args 长度=表定
	var wn = _facade.name_tables
	for w in rs["warnings"]:
		var code: String = str(w["code"])
		var ci: int = wn.warn_codes.find(code)
		_c(label + "/E6_code", ci >= 0, true)
		_c(label + "/E6_level", ["info", "yellow", "red"].has(str(w["level"])), true)
		if ci >= 0:
			_c(label + "/E6_args|%s" % code, w["args"].size(), int(wn.warn_arglen[ci]))
		_c(label + "/E6_key", str(w["messageKey"]), "template.warn." + code)

	# E7 命名文法：规模名 · 体（+ ·妄）；VOID_MAIN 不叠后缀；泛相/纯泛/圆满/全虚 不拼次痕字
	var nm: String = str(rs["spellName"])
	var sep: String = str(wn.sep)
	_c(label + "/E7_has_sep", nm.find(sep) > 0, true)
	var suffix: bool = bool(rs["form"]["nameSlots"]["voidSuffix"])
	_c(label + "/E7_suffix", suffix, vv and state != "VOID_MAIN")
	_c(label + "/E7_suffix_tail", nm.ends_with(str(wn.name_zh[wn.name_keys.find("name.suffix.VOID")])), suffix)
	if state != "SINGLE_MAIN" and state != "DUAL_MAIN":
		_c(label + "/E7_no_next", str(rs["form"]["nameSlots"]["nextSlot"]), "")
		_c(label + "/E7_no_trace", str(rs["form"]["nameSlots"]["traceSlot"]), "")

	# E8 判定明细：九类 key 顺序唯一且相邻两类不交叉（scale → tier*6 → … → seatFull）
	var keys: Array = []
	for r in rs["verdictTrace"]:
		keys.append(str(r["key"]))
	var order: Array = ["trace.scale", "trace.tier", "trace.affinity", "trace.trace",
		"trace.stain", "trace.correction", "trace.mainState", "trace.void", "trace.seatFull"]
	var last: int = -1
	var ordered_ok := true
	for k in keys:
		var oi: int = order.find(k)
		if oi < 0 or oi < last:
			ordered_ok = false
		last = maxi(last, oi)
	_c(label + "/E8_order", ordered_ok, true)
	_c(label + "/E8_tier6", keys.count("trace.tier"), 6)


# ---------------------------------------------------------------- 主流程
func _initialize() -> void:
	var txt := FileAccess.get_file_as_string(BASELINE)
	if txt.is_empty():
		print("[FAIL] 读不到基线 %s（先跑 tools/gen_s2_baseline.py）" % BASELINE)
		quit(1)
		return
	var data = JSON.parse_string(txt)
	if data == null:
		print("[FAIL] 基线 JSON 解析失败")
		quit(1)
		return

	_facade = FACADE.create()
	if _facade == null:
		print("[FAIL] ResolveFacade.create() 返回 null")
		quit(1)
		return

	# ---- 1) golden S1/S2 子集重放（36 条）
	var g_ok := 0
	for c in data["golden_s1s2"]:
		var fn: String = c["fn"]
		var args: Array = c["args"]
		var got
		match fn:
			"tier_of":
				got = TIER_NAMES[int(_facade.s2.tier_of(int(args[0]), int(args[1])))]
			"e100":
				got = _facade.s1.e100(int(args[0]), int(args[1]))
			"clamp_c":
				got = _facade.s1.clamp_c(int(args[0]))
			"final_cooldown_ms":
				got = _facade.s1.final_cooldown_ms(int(args[0]), int(args[1]), bool(args[2]))
			"casting_cooldown":
				got = _facade.s1.casting_of(int(args[0]))["cooldownMs"]
			"casting_overloaded":
				got = _facade.s1.casting_of(int(args[0]))["overloaded"]
			_:
				got = null
				_fails.append("未知 golden fn: %s" % fn)
		_c("golden/%s%s" % [fn, str(args)], got, c["expect"])
		g_ok += 1

	# ---- 2) GDD §8.2 十四组 Ex 向量逐字段
	for e in data["ex"]:
		var segs: Array = []
		for s in e["segments"]:
			segs.append([int(s[0]), int(s[1])])
		var rs: Dictionary = _facade.resolve_ratio(segs, int(e["modifierCost"]))
		_c_all("Ex/%s" % e["id"], _norm(rs), e["expect"])
		_invariants("Ex/%s" % e["id"], rs)

	# ---- 3) 随机样本 500 条逐字段
	for i in data["samples"].size():
		var e2 = data["samples"][i]
		var segs2: Array = []
		for s in e2["segments"]:
			segs2.append([int(s[0]), int(s[1])])
		var rs2: Dictionary = _facade.resolve_ratio(segs2, int(e2["modifierCost"]))
		_c_all("S%d" % i, _norm(rs2), e2["expect"])
		_invariants("S%d" % i, rs2)

	# ---- 4) PAN 代主并列（DEF-07）：按 GDD §4.3-4 文字「虚优先」断言，参考实现待修
	var pan_defs: int = 0
	for pf in data.get("pan_tiebreak", []):
		var segs3: Array = []
		for s in pf["segments"]:
			segs3.append([int(s[0]), int(s[1])])
		var rs3: Dictionary = _facade.resolve_ratio(segs3, 0)
		_c("DEF07/%s" % str(pf["segments"]), int(rs3["effective"]["seats"]["main"][0]),
			int(pf["gddLeader"]))
		pan_defs += 1

	# ---- 5) 确认基线里的 BLOCKED 项（GDD 内部冲突，未纳入本套）
	var blocked: Array = data.get("ex_blocked", [])
	for b in blocked:
		print("[BLOCKED-IN-BASELINE] %s：%s" % [b["id"], b["reason"]])

	print("")
	print("=== M0-03 S2 向量重放 ===")
	print("golden 重放 %d 条｜Ex 向量 %d 组｜随机样本 %d 条（含 E1–E5 不变量）｜DEF-07 并列 %d 条"
		% [g_ok, data["ex"].size(), data["samples"].size(), pan_defs])
	print("checks=%d fails=%d" % [_checks, _fails.size()])
	if _fails.is_empty():
		print("RESULT: PASS")
	else:
		var n: int = mini(_fails.size(), 40)
		for i in n:
			print("  FAIL ", _fails[i])
		if _fails.size() > n:
			print("  ... 另有 %d 条" % (_fails.size() - n))
		print("RESULT: FAIL")
	quit(0 if _fails.is_empty() else 1)
