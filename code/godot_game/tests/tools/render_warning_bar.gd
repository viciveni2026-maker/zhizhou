extends SceneTree
## M0-05/06 视觉证据：把「全局警告栏 1 行 + 环外缘 2 枚 + 行尾 tag + 中性 info / 升档细字」
## 真实渲染成 1280×800 PNG（A11Y §4 最低规格）。
## 跑法（需真实渲染，不能加 --headless）：
##   godot --path code/godot_game --script res://tests/tools/render_warning_bar.gd -- --out <目录>

const BAR_SCRIPT = preload("res://src/ui/hud/warning_bar.gd")
const PRIORITY_SCRIPT = preload("res://src/ui/hud/warn_priority.gd")
const CLIFF_SCRIPT = preload("res://src/ui/hud/cliff_warn.gd")
const FACADE_SCRIPT = preload("res://src/core/resolve_facade.gd")

const PAPER := Color(0.93, 0.90, 0.84)
const INK := Color(0.10, 0.10, 0.12)


func _initialize() -> void:
	var out_dir := "user://m0"
	var args := OS.get_cmdline_user_args()
	for i in range(args.size()):
		if args[i] == "--out" and i + 1 < args.size():
			out_dir = args[i + 1]

	var facade = FACADE_SCRIPT.create()
	var nt = facade.name_tables
	var th = facade.thresholds
	var ctx: Dictionary = {
		"elem_zh": nt.elem_zh,
		"tier_names": th.tier_names,
		"thresholds": th.thresholds,
		"tier_after": [0, 8, 0, 0, 0, 0],
		"void_path": "REMOVED",
	}

	var red := {"code": "WARN_CLIFF_DROP", "level": "red", "attr": 1,
		"messageKey": "template.warn.WARN_CLIFF_DROP",
		"args": [str(nt.elem_zh[1]), str(th.thresholds[7]), "48.9", "39.0"]}
	var yel_up := {"code": "WARN_NEAR_UP", "level": "yellow", "attr": 2,
		"messageKey": "template.warn.WARN_NEAR_UP",
		"args": [str(nt.elem_zh[2]), str(th.thresholds[3]), "0.8"]}
	var yel_dn := {"code": "WARN_NEAR_DOWN", "level": "yellow", "attr": 4,
		"messageKey": "template.warn.WARN_NEAR_DOWN",
		"args": [str(nt.elem_zh[4]), "1.1"]}
	var yel_up2 := {"code": "WARN_NEAR_UP", "level": "yellow", "attr": 0,
		"messageKey": "template.warn.WARN_NEAR_UP",
		"args": [str(nt.elem_zh[0]), str(th.thresholds[4]), "1.3"]}
	var info := {"code": "INFO_LAW_NOT_PRESENT", "level": "info", "attr": -1,
		"messageKey": "template.warn.INFO_LAW_NOT_PRESENT", "args": []}
	var note := {"code": "NOTE_TIER_CLIMB", "level": "neutral", "attr": 3,
		"args": [str(th.tier_names[6]), "29.4", "30.6"]}

	var prio = PRIORITY_SCRIPT.new()
	var cliff = CLIFF_SCRIPT.new()
	var pool: Array = [red, yel_up, yel_dn, yel_up2, info]
	var plan: Dictionary = prio.plan(pool)
	var line_map: Dictionary = {}
	for line in cliff.lines(pool + [note], ctx):
		line_map["%s|%d" % [str(line["code"]), int(line["attr"])]] = line
	var elems: Dictionary = {}
	for i in range(6):
		elems[i] = str(nt.elem_zh[i])

	var bg := ColorRect.new()
	bg.color = PAPER
	bg.size = Vector2(1280, 800)
	root.add_child(bg)
	RenderingServer.set_default_clear_color(PAPER)

	var bar = BAR_SCRIPT.new()
	bar.set_view({
		"bar": plan["bar"], "ring": plan["ring"], "tags": plan["tags"],
		"infos": plan["infos"], "notes": [note], "lines": line_map, "attrs": elems,
	})
	root.add_child(bar)
	await process_frame
	await process_frame
	await process_frame

	var img: Image = root.get_texture().get_image()
	var path := "%s/warning_bar_1280x800.png" % out_dir
	var err := img.save_png(path)
	print("[save] %s err=%d" % [path, err])
	print("checks=" + str(bar.build_primitives({"bar": plan["bar"], "ring": plan["ring"],
		"tags": plan["tags"], "infos": plan["infos"], "notes": [note],
		"lines": line_map, "attrs": elems})["checks"]))
	quit(0)
