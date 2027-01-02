extends SceneTree
## M0-05 / M0-06 验收：G12 配额（≤1 行 / ≤2 枚 / 每属性 ≤1 tag）+ 悬崖双态文案
## 跑法：godot --headless --path code/godot_game --quit-after 180 \
##         --script res://tests/unit/test_warn_ui.gd -- --out <报告目录>
## 判读纪律：先看有无 SCRIPT ERROR，再看 RESULT（运行时错误会被吞，见 M0-03b 记录）。

const FACADE := preload("res://src/core/resolve_facade.gd")
const PRIORITY := preload("res://src/ui/hud/warn_priority.gd")
const CLIFF := preload("res://src/ui/hud/cliff_warn.gd")
const BAR := preload("res://src/ui/hud/warning_bar.gd")
const BASELINE := "res://tests/golden/s2_vectors.json"

var _facade
var _prio
var _cliff
var _ctx: Dictionary = {}
var _checks := 0
var _fails: Array = []
var _out_dir := "user://m0"


func _c(label: String, got, want) -> void:
	_checks += 1
	if got != want:
		_fails.append("%s: got %s want %s" % [label, str(got), str(want)])


func _c_true(label: String, got: bool) -> void:
	_checks += 1
	if not got:
		_fails.append("%s: 断言为假" % label)


func _seg(rows: Array) -> Array:
	var out: Array = []
	for r in rows:
		out.append([int(r[0]), int(r[1])])
	return out


func _warning(code: String, level: String, attr: int, args: Array) -> Dictionary:
	return {"code": code, "level": level, "messageKey": "template.warn." + code,
		"args": args, "attr": attr}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	for i in range(args.size()):
		if args[i] == "--out" and i + 1 < args.size():
			_out_dir = args[i + 1]

	_facade = FACADE.create()
	if _facade == null:
		print("[FAIL] ResolveFacade.create() 返回 null")
		quit(1)
		return
	_prio = PRIORITY.new()
	_cliff = CLIFF.new()

	var nt = _facade.name_tables
	var th = _facade.thresholds
	_ctx = {
		"elem_zh": nt.elem_zh,
		"tier_names": th.tier_names,
		"thresholds": th.thresholds,
	}

	var txt := FileAccess.get_file_as_string(BASELINE)
	var data = JSON.parse_string(txt)
	if data == null:
		print("[FAIL] 读不到基线 %s" % BASELINE)
		quit(1)
		return
	var ex: Dictionary = {}
	for e in data["ex"]:
		ex[str(e["id"])] = e

	# ---------------------------------------------------------------- T1 G12 配额
	# 构造「8 阈值同时逼近」：8 条黄覆盖 8 个阈值，分布在 6 属性上（2 属性各 2 条）
	var ths: PackedInt32Array = th.thresholds
	var nears: Array = []
	var plan_attrs := [2, 0, 3, 1, 4, 5, 0, 1]
	for i in range(ths.size()):
		var a: int = int(plan_attrs[i])
		var gap_txt: String = "0.%d" % (ths.size() - i)     # 越靠前的阈值缺口越大，造出主次
		nears.append(_warning("WARN_NEAR_UP", "yellow", a,
			[str(nt.elem_zh[a]), str(ths[i]), gap_txt]))
	var covered := {}
	for w in nears:
		covered[int(str(w["args"][1]))] = true
	_c("T1/阈值覆盖数", covered.size(), ths.size())

	var p1: Dictionary = _prio.plan(nears)
	_c("T1/alerts 去重后条数", p1["alerts"].size(), 6)
	_c("T1/全局栏条数", p1["bar"].size(), 1)
	_c("T1/环外缘枚数", p1["ring"].size(), 2)
	_c("T1/行尾 tag 属性数", p1["tags"].size(), 6)
	_c("T1/违例条数", p1["violations"].size(), 0)
	_c("T1/每属性恰 1 条 tag", p1["tags"].size(), p1["alerts"].size())
	# 距阈值最近者（缺口 0.1）应进全局栏
	var bar0: Dictionary = p1["bar"][0]
	_c("T1/全局栏取缺口最小", str(bar0["args"][2]), "0.1")

	# ---------------------------------------------------------------- T2 红压黄（同属性）
	var red_w := _warning("WARN_CLIFF_DROP", "red", 3, [str(nt.elem_zh[3]), str(ths[3]), "20.4", "19.1"])
	var yel_w := _warning("WARN_NEAR_DOWN", "yellow", 3, [str(nt.elem_zh[3]), "0.8"])
	var p2: Dictionary = _prio.plan([yel_w, red_w])
	_c("T2/同属性只留 1 条", p2["alerts"].size(), 1)
	_c("T2/留下的是红", str(p2["alerts"][0]["level"]), "red")
	var l2: Array = _cliff.lines([yel_w, red_w], _ctx)
	_c("T2/渲染行数", l2.size(), 1)
	_c("T2/渲染行是红 ✕", str(l2[0]["icon"]), "CROSS_SQUARE")

	# ---------------------------------------------------------------- T3 掉档幅度优先
	var red_big := _warning("WARN_CLIFF_DROP", "red", 1, [str(nt.elem_zh[1]), str(ths[7]), "48.9", "39.0"])
	var red_small := _warning("WARN_CLIFF_DROP", "red", 2, [str(nt.elem_zh[2]), str(ths[3]), "20.4", "19.1"])
	var p3: Dictionary = _prio.plan([red_small, red_big])
	_c("T3/全局栏取掉档幅度大者", int(p3["bar"][0]["attr"]), 1)

	# ---------------------------------------------------------------- T4 升档不报黄
	var rs_w3_b: Dictionary = _facade.resolve_ratio(_seg([[0, 3], [0, 3], [1, 3]]))
	var rs_w3_a: Dictionary = _facade.resolve_ratio(_seg([[0, 1], [0, 3], [1, 3]]), 0, ["LAW_FIRE"], rs_w3_b)
	_c_true("T4/火档位确实上升",
		int(rs_w3_a["effective"]["tier"][1]) > int(rs_w3_b["effective"]["tier"][1]))
	var up_yellow := 0
	for w in rs_w3_a["warnings"]:
		if str(w["level"]) == "yellow" and int(w.get("attr", -1)) == 1:
			up_yellow += 1
	_c("T4/升档属性的黄条数", up_yellow, 0)
	var notes: Array = _prio.climb_notes(rs_w3_b, rs_w3_a, th.tier_names)
	var note_has_fire := false
	for w in notes:
		if int(w["attr"]) == 1:
			note_has_fire = true
	_c_true("T4/升档留中性细字", note_has_fire)

	# ---------------------------------------------------------------- T5 真实红例（S2-A11 W1）
	var rs_b: Dictionary = _facade.resolve_ratio(_seg(ex["Ex12B"]["segments"]))
	var rs_a: Dictionary = _facade.resolve_ratio(_seg(ex["Ex12A"]["segments"]), 0, ["LAW_FIRE"], rs_b)
	var drops: Array = []
	for w in rs_a["warnings"]:
		if str(w["code"]) == "WARN_CLIFF_DROP":
			drops.append(w)
	_c("T5/掉档警告条数", drops.size(), 1)
	_c("T5/掉档属性", str(drops[0]["args"][0]), "火")
	_c("T5/掉档阈值", str(drops[0]["args"][1]), "40")
	var ctx_a: Dictionary = _ctx.duplicate()
	ctx_a["tier_after"] = rs_a["effective"]["tier"]
	var l5: Array = _cliff.lines(drops, ctx_a)
	_c("T5/文案", str(l5[0]["text"]), "火 失去主档（48.9% → 39.0%）")
	_c("T5/图标", str(l5[0]["icon"]), "CROSS_SQUARE")

	# ---------------------------------------------------------------- T6 虚显失效两条路径
	var rs_e8: Dictionary = _facade.resolve_ratio(_seg(ex["Ex8"]["segments"]))
	var rs_no_void: Dictionary = _facade.resolve_ratio(_seg([[1, 2], [1, 2], [4, 2], [0, 1], [3, 1]]),
		0, ["LAW_FIRE"], rs_e8)
	var void_w := {}
	for w in rs_no_void["warnings"]:
		if str(w["code"]) == "WARN_VOID_LOST":
			void_w = w
	_c_true("T6/虚显失效已触发", not void_w.is_empty())
	var path_a: String = _cliff.void_path(rs_e8, rs_no_void)
	_c("T6/路径判定（去虚爻）", path_a, "REMOVED")
	var ctx_rm: Dictionary = _ctx.duplicate()
	ctx_rm["void_path"] = path_a
	var ctx_sf: Dictionary = _ctx.duplicate()
	ctx_sf["void_path"] = "SACRIFICED"
	var txt_rm: String = _cliff.text_of(void_w, ctx_rm)
	var txt_sf: String = _cliff.text_of(void_w, ctx_sf)
	_c("T6/移除虚爻文案", txt_rm, "移除虚爻 → 虚显失效、逆法全失")
	_c("T6/虚被舍文案", txt_sf, "虚被舍 → 虚显失效、逆法全失")
	_c_true("T6/两路径文案不同", txt_rm != txt_sf)

	# ---------------------------------------------------------------- T7 8 阈值各触发 1 次
	var reds: Array = []
	for i in range(ths.size()):
		var a7: int = i % 6
		reds.append(_warning("WARN_CLIFF_DROP", "red", a7,
			[str(nt.elem_zh[a7]), str(ths[i]), "%d.4" % (int(ths[i]) + 1), "%d.1" % (int(ths[i]) - 1)]))
	var ctx_r: Dictionary = _ctx.duplicate()
	ctx_r["tier_after"] = [0, 0, 0, 0, 0, 0]
	var l7: Array = _cliff.lines(reds, ctx_r)
	var ok7: int = 0
	for line in l7:
		var s7: String = str(line["text"])
		if s7.find("失去") >= 0 and s7.find("（") >= 0 and s7.find(" → ") >= 0 \
				and str(line["icon"]) == "CROSS_SQUARE":
			ok7 += 1
	_c("T7/8 条掉档文案全部合规", ok7, ths.size())

	# ---------------------------------------------------------------- T8 三层几何 + 配额自检
	var ctx8: Dictionary = _ctx.duplicate()
	ctx8["tier_after"] = rs_a["effective"]["tier"]
	var all_w: Array = nears.duplicate()
	all_w.append(_warning("INFO_LAW_NOT_PRESENT", "info", -1, []))
	var plan8: Dictionary = _prio.plan(all_w)
	var line_map: Dictionary = {}
	for line in _cliff.lines(all_w, ctx8):
		line_map["%s|%d" % [str(line["code"]), int(line["attr"])]] = line
	var elems_map: Dictionary = {}
	for i in range(6):
		elems_map[i] = str(nt.elem_zh[i])
	var view := {
		"bar": plan8["bar"],
		"ring": plan8["ring"],
		"tags": plan8["tags"],
		"infos": plan8["infos"],
		"notes": notes,
		"lines": line_map,
		"attrs": elems_map,
	}
	var bar = BAR.new()
	var packed: Dictionary = bar.build_primitives(view)
	var ck: Dictionary = packed["checks"]
	_c("T8/全局栏 ≤1 行", int(ck["bar_count"]), 1)
	_c("T8/环外缘 ≤2 枚", int(ck["ring_count"]), 2)
	_c("T8/行尾 tag 每属性 ≤1", int(ck["tag_per_attr_max"]), 1)
	_c("T8/条数总量", int(ck["tag_count"]), 6)
	_c("T8/几何违例数", ck["violations"].size(), 0)
	_c("T8/info 不占红黄配额", plan8["infos"].size(), 1)
	_c("T8/红黄池不含 info", plan8["alerts"].size(), 6)
	_c("T8/INFO 不进 bar", str(plan8["bar"][0]["code"]), "WARN_NEAR_UP")
	var prims: Array = packed["prims"]
	var has_info_line := false
	for pr in prims:
		if str(pr.get("kind", "")) == "info_line":
			has_info_line = true
	_c_true("T8/info 走独立细字行", has_info_line)

	# ---------------------------------------------------------------- 报告
	var report := {
		"checker": "m0_warn_g12",
		"g12": {
			"bar_max": 1, "bar_count": int(ck["bar_count"]),
			"ring_max": 2, "ring_count": int(ck["ring_count"]),
			"tag_per_attr_max": 1, "tag_attrs": int(ck["tag_count"]),
			"thresholds_covered": covered.size(),
			"info_not_in_quota": true,
			"climb_not_yellow": up_yellow == 0,
			"violations": ck["violations"],
		},
		"cliff": {
			"threshold_cases": ths.size(),
			"red_example": str(l5[0]["text"]),
			"void_two_paths": {"removed": txt_rm, "sacrificed": txt_sf},
		},
		"checks": _checks,
		"fails": _fails,
		"verdict": "PASS" if _fails.is_empty() else "FAIL",
	}
	var path := "%s/g12_quota.json" % _out_dir
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(report, "  "))
		f.close()
		print("[write] %s" % path)
	else:
		print("[warn] 无法写 %s，仅打印" % path)
		print(JSON.stringify(report, "  "))

	print("")
	print("=== M0-05/06 警告配额与悬崖双态 ===")
	print("checks=%d fails=%d" % [_checks, _fails.size()])
	for msg in _fails:
		print("  FAIL %s" % str(msg))
	print("RESULT: %s" % ("PASS" if _fails.is_empty() else "FAIL"))
	quit(0 if _fails.is_empty() else 1)
