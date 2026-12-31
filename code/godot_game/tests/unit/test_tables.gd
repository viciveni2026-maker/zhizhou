# M0-02 运行时证据：Godot 真能加载 data/config/*.tres 且字段值正确
# 跑法（headless，无需渲染）：
#   Godot_v4.7.2-stable_win64_console.exe --headless --path code/godot_game \
#       --script res://tests/unit/test_tables.gd
# 退出码：0 全 PASS / 1 有 FAIL
extends SceneTree

const PATHS := {
	"thresholds": "res://data/config/thresholds.tres",
	"tier_coeffs": "res://data/config/tier_coeffs.tres",
	"casting_consts": "res://data/config/casting_consts.tres",
	"contrib_table": "res://data/config/contrib_table.tres",
	"char_tables": "res://data/config/char_tables.tres",
}

var _fails: Array[String] = []
var _checks := 0


func _c(label: String, got, want) -> void:
	_checks += 1
	if got != want:
		_fails.append("%s: got %s want %s" % [label, str(got), str(want)])


func _initialize() -> void:
	# 1) 5 个表都能 load，且类型/脚本挂上
	var tabs := {}
	for k in PATHS:
		var r = load(PATHS[k])
		if r == null:
			_fails.append("load 失败：%s" % PATHS[k])
			continue
		tabs[k] = r
		_c("%s 有脚本" % k, (r as Resource).get_script() != null, true)

	# 2) 关键值抽查（完整逐值比对在 Python 侧 m0_check_tables.py）
	if tabs.has("thresholds"):
		var th = tabs["thresholds"]
		_c("thresholds", th.thresholds, PackedInt32Array([5, 10, 15, 20, 25, 30, 35, 40]))
		_c("tier_names.size", th.tier_names.size(), 9)
		_c("tier_names[0]", th.tier_names[0], "未成")
		_c("tier_names[8]", th.tier_names[8], "主")
		_c("tier_ranks", th.tier_ranks, PackedInt32Array([0, 1, 2, 3, 4, 5, 6, 7, 8]))
		_c("seat_caps", th.seat_caps, PackedInt32Array([0, 1, 2, 2, 2, 2, 2, 2, 1]))
		_c("void_visible_pct", th.void_visible_pct, 5)
		_c("void_law_step_pct", th.void_law_step_pct, 10)
		_c("yellow_margin_tenths", th.yellow_margin_tenths, 20)

	if tabs.has("tier_coeffs"):
		var tc = tabs["tier_coeffs"]
		_c("affinity_coeff", tc.affinity_coeff, PackedInt32Array([1100, 1000, 900, 800]))
		_c("trace_coeff", tc.trace_coeff, PackedInt32Array([1300, 1000]))
		_c("stain_coeff", tc.stain_coeff, 500)
		_c("pan_half_pct", tc.pan_half_pct, 50)
		_c("pan_balance_ppm", tc.pan_balance_ppm, 100)
		_c("conc_step_ppm", tc.conc_step_ppm, 20)

	if tabs.has("casting_consts"):
		var cc = tabs["casting_consts"]
		_c("scale", cc.scale, 100)
		_c("cooldown_ms_per_cost", cc.cooldown_ms_per_cost, 250)
		_c("overload_cost", cc.overload_cost, 10)
		_c("overload_stun_ms", cc.overload_stun_ms, 1200)
		_c("cost_cap", cc.cost_cap, 12)
		_c("c_clamp_lo", cc.c_clamp_lo, -40)
		_c("c_clamp_hi", cc.c_clamp_hi, 25)
		_c("void_charge_mod_pct", cc.void_charge_mod_pct, -30)
		_c("overload_cooldown_mod_pct", cc.overload_cooldown_mod_pct, 20)
		_c("entropy_k", cc.entropy_k, 30)

	if tabs.has("contrib_table"):
		var co = tabs["contrib_table"]
		_c("relation_ids.size", co.relation_ids.size(), 6)
		_c("relation_names", co.relation_names,
			PackedStringArray(["叠", "生", "承", "役", "激", "乱"]))
		_c("c_prev", co.c_prev, PackedInt32Array([0, 0, 0, -25, -25, 0]))
		_c("c_next", co.c_next, PackedInt32Array([25, 25, 10, 25, -25, 0]))

	if tabs.has("char_tables"):
		var ch = tabs["char_tables"]
		_c("main_chars", ch.main_chars, PackedStringArray(["苍", "炎", "垒", "锋", "渊", "妄"]))
		_c("main_chars.size", ch.main_chars.size(), 6)
		_c("combine_chars.size", ch.combine_chars.size(), 10)
		_c("trace_chars.size", ch.trace_chars.size(), 5)
		_c("pan_prefix", ch.pan_prefix, "泛")
		_c("perfect_name", ch.perfect_name, "圆满")
		_c("void_only_name", ch.void_only_name, "无相")
		_c("void_suffix", ch.void_suffix, "·妄")

	# 3) 字表互锁：主字 6 个互不相同
	if tabs.has("char_tables"):
		var seen := {}
		for c in tabs["char_tables"].main_chars:
			_c("main_chars 唯一性(%s)" % c, seen.has(c), false)
			seen[c] = true
		_c("seen.size", seen.size(), 6)
	print("[tables] checks=%d fails=%d" % [_checks, _fails.size()])
	for f in _fails:
		print("[tables][FAIL] ", f)
	print("[tables] " + ("OK" if _fails.is_empty() else "FAILED"))
	quit(0 if _fails.is_empty() else 1)
