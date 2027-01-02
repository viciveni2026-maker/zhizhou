extends SceneTree
## M0-04 比例环几何单测（headless，不需要真实渲染）
## 跑法：godot --headless --path code/godot_game --script res://tests/unit/test_ratio_ring.gd
## 断言来源：ART-001 §5.3（8 刻 / 段宽阶梯 / 染点 / ⚠✕ ≤2）+ A11Y-REQ-001 §4（96/48/24）
##           + 任务卡 M0-04 验收（三档刻度 8 / 3 / 0、环心 glyph + 档位 + 双记号可见）

const RING_SCRIPT = preload("res://src/ui/hud/ratio_ring.gd")

var checks := 0
var fails := 0
var _detail: Array = []

func _ok(cond: bool, name: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		_detail.append(name)

func _initialize() -> void:
	var ring = RING_SCRIPT.new()
	ring._load_tables()
	_ok(ring._th != null, "thresholds.tres 可加载")

	# ——— 1. 三档刻度数：单段（土 21.3%，下档 25%、顶档 40%）→ 8 / 3 / 0 ———
	var single := {
		"size_px": 96,
		"segments": [{"attr": "EARTH", "p_permille": 213, "tier_rank": 5, "seat": "NEXT"}],
		"main_attr": "EARTH", "main_p_permille": 213, "center_glyph": "土",
	}
	ring.configure(single)
	for sz in [96, 48, 24]:
		var v := single.duplicate(true)
		v["size_px"] = sz
		ring.configure(v)
		var prim: Array = ring.build_primitives(sz)
		var ticks := _count(prim, "tick")
		var want: int = {96: 8, 48: 3, 24: 0}[sz]
		_ok(ticks == want, "刻度数 %dpx=%d（实际 %d）" % [sz, want, ticks])

	# ——— 2. 段长 ∝ 有效占比（不做等分格）———
	var three := {
		"size_px": 96,
		"segments": [
			{"attr": "FIRE", "p_permille": 681, "seat": "MAIN"},
			{"attr": "EARTH", "p_permille": 213, "seat": "NEXT"},
			{"attr": "JIN", "p_permille": 57, "seat": "STAIN"},
		],
		"main_attr": "FIRE", "main_p_permille": 681, "center_glyph": "火",
		"casting_points": 6,
	}
	ring.configure(three)
	var p96: Array = ring.build_primitives(96)
	var arcs: Array = _of(p96, "arc")
	var holl: Array = _of(p96, "arc_hollow")
	_ok(arcs.size() == 2, "96px 主+次 各 1 段实弧（实际 %d）" % arcs.size())
	_ok(holl.size() == 1, "96px 染段走空心描边弧（实际 %d）" % holl.size())
	var span_fire: float = abs(float(arcs[0]["to"]) - float(arcs[0]["from"]))
	_ok(abs(span_fire - 681.0 * 0.001 * 360.0) < 0.01, "主段弧长 ∝ p（68.1%% → 245.2°，实际 %.2f）" % span_fire)
	# 段序：金 → 木 → 水 → 火 → 土 → 虚，顺时针共用 12 点起点；未成段不占弧
	var span_stain: float = abs(float(holl[0]["to"]) - float(holl[0]["from"]))
	_ok(abs(span_stain - 57.0 * 0.001 * 360.0) < 0.01, "染段弧长 ∝ p（5.7%% → 20.5°）")

	# ——— 3. 段宽阶梯：主 100% > 次 80% > 痕 60%，不新增色相 ———
	_ok(float(arcs[0]["w"]) > float(arcs[1]["w"]), "主段宽 > 次段宽")
	var trace_case := {
		"size_px": 96,
		"segments": [
			{"attr": "FIRE", "p_permille": 400, "seat": "MAIN"},
			{"attr": "WOOD", "p_permille": 150, "seat": "TRACE"},
		],
		"main_attr": "FIRE", "main_p_permille": 400, "center_glyph": "火",
	}
	ring.configure(trace_case)
	var pt: Array = ring.build_primitives(96)
	var arcs2: Array = _of(pt, "arc")
	var w_main := -1.0
	var w_trace := -1.0
	for a in arcs2:
		if str(a["attr"]) == "FIRE":
			w_main = float(a["w"])
		elif str(a["attr"]) == "WOOD":
			w_trace = float(a["w"])
	_ok(w_main > 0.0 and w_trace > 0.0 and w_trace < w_main,
		"痕段宽 < 主段宽（痕 %.2f / 主 %.2f）" % [w_trace, w_main])

	# ——— 4. 环心：glyph + 有效占比 + 档位名（都来自 .tres）———
	_ok(_count(p96, "center_glyph") == 1, "环心 glyph 存在")
	_ok(_count(p96, "center_text") == 1, "环心有效占比数字存在")
	var ct: Array = _of(p96, "center_text")
	_ok(str(ct[0]["text"]) == "68.1%", "有效占比格式 1 位小数（实际 %s）" % str(ct[0]["text"]))
	var tag: Array = _of(p96, "tier_tag")
	_ok(tag.size() == 1 and str(tag[0]["text"]) == ring.tier_name_of(681), "档位标取自 tier_names（%s）" % (str(tag[0]["text"]) if tag.size() > 0 else "-"))
	_ok(ring.tier_name_of(681) != "" and ring.tier_name_of(40 * 10) == ring.tier_name_of(681), "恰等阈值算入该档（400‰ 与 681‰ 同档）")

	# ——— 5. 双记号：环内只写有效占比，念点记号在环外（ART「环上不写念点」）———
	_ok(_count(p96, "casting_outside") == 1, "念点记号存在且为环外独立字段")
	var co: Array = _of(p96, "casting_outside")
	_ok(str(co[0]["text"]) == "念 6", "念点数字正确（%s）" % str(co[0]["text"]))
	var inside_texts: Array = []
	for p in p96:
		if str(p["kind"]) in ["center_glyph", "center_text", "tier_tag"]:
			inside_texts.append(str(p["text"]))
	_ok(not inside_texts.has("念 6"), "环内文本不含念点（ART 约束）")

	# ——— 6. 虚段：断线弧 + 空心；虚显失效 → 不画段 + 灰「舍」———
	var void_case := {
		"size_px": 96,
		"segments": [
			{"attr": "FIRE", "p_permille": 600, "seat": "MAIN"},
			{"attr": "VOID", "p_permille": 71, "seat": "STAIN", "is_void": true},
		],
		"main_attr": "FIRE", "main_p_permille": 600, "center_glyph": "火",
	}
	ring.configure(void_case)
	var pv: Array = ring.build_primitives(96)
	_ok(_count(pv, "arc_dashed") + _count(pv, "arc_hollow") >= 1, "虚 5–10%% 走断线/空心（不填实、不发光）")
	_ok(_count(pv, "void_lost_mark") == 0, "虚显在场时不出现「舍」刻")
	var lost := void_case.duplicate(true)
	lost["segments"] = [{"attr": "FIRE", "p_permille": 600, "seat": "MAIN"}]
	lost["void_lost"] = true
	ring.configure(lost)
	var pl: Array = ring.build_primitives(96)
	_ok(_count(pl, "void_lost_mark") == 1, "虚显失效 → 灰「舍」刻")
	_ok(_count(pl, "arc_dashed") == 0, "虚显失效 → 不画虚段")

	# ——— 7. 悬崖双态：环外缘同时 ≤ 2 枚，红优先于黄 ———
	var cliff_case := {
		"size_px": 96,
		"segments": [{"attr": "FIRE", "p_permille": 389, "seat": "NEXT"}],
		"main_attr": "FIRE", "main_p_permille": 389, "center_glyph": "火",
		"cliff": [
			{"attr": "FIRE", "mark": "tri", "deg_pct": 38, "gap_tenths": 10},
			{"attr": "EARTH", "mark": "cross", "deg_pct": 60, "gap_tenths": 9},
			{"attr": "JIN", "mark": "cross", "deg_pct": 80, "gap_tenths": 11},
		],
	}
	ring.configure(cliff_case)
	var pc: Array = ring.build_primitives(96)
	var marks: Array = _of(pc, "cliff")
	_ok(marks.size() == 2, "环外缘悬崖标 ≤2 枚（实际 %d）" % marks.size())
	_ok(marks.size() == 2 and str(marks[0]["mark"]) == "cross" and str(marks[1]["mark"]) == "cross",
		"红优先：两枚红压掉黄（G12①）")

	# ——— 8. 24px 降级：只画主/次实弧，痕/染改外缘点，外缘点合计 ≤3 ———
	var small := {
		"size_px": 24,
		"segments": [
			{"attr": "FIRE", "p_permille": 500, "seat": "MAIN"},
			{"attr": "EARTH", "p_permille": 250, "seat": "NEXT"},
			{"attr": "JIN", "p_permille": 150, "seat": "TRACE"},
			{"attr": "WOOD", "p_permille": 70, "seat": "STAIN"},
		],
		"main_attr": "FIRE", "main_p_permille": 500, "center_glyph": "火",
	}
	ring.configure(small)
	var ps: Array = ring.build_primitives(24)
	_ok(_count(ps, "arc") == 2, "24px 只画主/次实弧（实际 %d）" % _count(ps, "arc"))
	_ok(_count(ps, "tick") == 0, "24px 无阈值刻")
	_ok(_count(ps, "outside_dot") <= 3, "24px 外缘点合计 ≤3（实际 %d）" % _count(ps, "outside_dot"))

	# ——— 9. 尺寸冻结 = A11Y §4.3 ———
	for sz in [96, 48, 24]:
		var v := single.duplicate(true)
		v["size_px"] = sz
		ring.configure(v)
		_ok(int(ring.custom_minimum_size.x) == sz and int(ring.custom_minimum_size.y) == sz,
			"尺寸冻结 %dpx 生效" % sz)

	# ——— 10. 未成段（<5%）不画弧、只剩外缘值 ———
	var tiny := {
		"size_px": 96,
		"segments": [{"attr": "FIRE", "p_permille": 600, "seat": "MAIN"},
			{"attr": "WOOD", "p_permille": 40, "seat": "NONE"}],
		"main_attr": "FIRE", "main_p_permille": 600, "center_glyph": "火",
	}
	ring.configure(tiny)
	var pti: Array = ring.build_primitives(96)
	_ok(_count(pti, "arc") == 1, "未成段不画弧（实际实弧 %d）" % _count(pti, "arc"))

	print("M0-04 比例环几何：checks=%d fails=%d" % [checks, fails])
	if fails > 0:
		for d in _detail:
			print("  FAIL: ", d)
		print("RESULT: FAIL")
		quit(1)
	else:
		print("RESULT: PASS")
		quit(0)

func _count(prim: Array, kind: String) -> int:
	var n := 0
	for p in prim:
		if str(p.get("kind", "")) == kind:
			n += 1
	return n

func _of(prim: Array, kind: String) -> Array:
	var out: Array = []
	for p in prim:
		if str(p.get("kind", "")) == kind:
			out.append(p)
	return out
