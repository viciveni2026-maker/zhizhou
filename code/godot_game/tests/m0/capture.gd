extends SceneTree
## M0-09 G10 固定可读性场景 · 12 张截图导出（ART-001 §4.2 G10 + A11Y-REQ-001 §2 A2）
##
## 6 视觉模式 × 2 缩放 = 12 张，命名 `g10_{mode}_{scale}.png`：
##   normal / deuteranopia / protanopia / tritanopia / grayscale / preview
##   scale = 100（1280×800）/ 50（640×400，A2「缩 50% 看可读性」）
##
## 场景内容（G10 要求齐）：C 层水墨底 + 五色玩家弹 120 + 敌弹 120 + 敌意图前摇 + 相激号令
##                        + 比例环 96（8 阈值刻 / 染点 / 念点 vs 有效占比 双记号）+ 警告栏（红 / info / 升档细字）
## preview 模式另出「预览态」：纸白底 + 96/48/24 三档环 + 9 档档位标 + 8 阈值悬崖文案 + 双记号。
##
## 确定性：同 seed 重复跑 → PNG **byte-equal**（色盲矩阵与缩放在像素域内做，无随机）。
## 跑法（**不能加 --headless**）：godot --path code/godot_game --script res://tests/m0/capture.gd -- --out <绝对目录>

const C = preload("res://src/combat/combat_consts.gd")
const RING_SCRIPT = preload("res://src/ui/hud/ratio_ring.gd")
const BAR_SCRIPT = preload("res://src/ui/hud/warning_bar.gd")
const PRIO_SCRIPT = preload("res://src/ui/hud/warn_priority.gd")
const CLIFF_SCRIPT = preload("res://src/ui/hud/cliff_warn.gd")
const FACADE_SCRIPT = preload("res://src/core/resolve_facade.gd")
const ARENA := "res://scenes/m0/arena_120.tscn"
const ROOM_A := "res://scenes/c_layer/room_a.tscn"

const SCREEN := Vector2i(1280, 800)
const PAPER := Color(0.93, 0.90, 0.84)
const MODES := ["normal", "deuteranopia", "protanopia", "tritanopia", "grayscale", "preview"]
const SCALES := [["100", 1280, 800], ["50", 640, 400]]

# —— 色盲模拟矩阵（Viénot 1999 简化，RGB 域；应用于已渲染像素 = 模拟玩家所见）——
const M_DEUTER := [[0.625, 0.375, 0.0], [0.700, 0.300, 0.0], [0.0, 0.300, 0.700]]
const M_PROT := [[0.567, 0.433, 0.0], [0.558, 0.442, 0.0], [0.0, 0.242, 0.758]]
const M_TRIT := [[0.950, 0.050, 0.0], [0.0, 0.433, 0.567], [0.0, 0.475, 0.525]]

var out_dir := ""
var manifest: Array = []


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.substr(6)
	if out_dir == "":
		out_dir = ProjectSettings.globalize_path("res://production/m0/screens")
	DirAccess.make_dir_recursive_absolute(out_dir)
	root.size = SCREEN
	RenderingServer.set_default_clear_color(Color(0.03, 0.025, 0.06))
	_run()


func _run() -> void:
	# ——— ① 战斗 + C 层 + HUD 合成场景 ———
	var room = load(ROOM_A).instantiate()
	root.add_child(room)
	var arena = load(ARENA).instantiate()
	root.add_child(arena)
	# HUD 安全区底板（ART：HUD 属 A 层，需自带底板；否则环与警告栏的墨色文字在 C 层深底上不可读）
	var plate_ring := _plate(Vector2(SCREEN.x - 116, 12), Vector2(116, 116), 0.96)
	root.add_child(plate_ring)
	var plate_bar := _plate(Vector2(0, 630), Vector2(SCREEN.x, 170), 0.94)
	root.add_child(plate_bar)
	# 升档细字 / info 细字行板（warn_ui 固定布局里这两行在屏中部，深底不可读）
	var plate_note := _plate(Vector2(240, 256), Vector2(300, 54), 0.90)
	root.add_child(plate_note)
	var ring = RING_SCRIPT.new()
	ring.configure(_ring_view(96))
	root.add_child(ring)
	ring.z_index = 10
	ring.position = Vector2(SCREEN.x - 112, 16)
	var bar = BAR_SCRIPT.new()
	bar.set_view(_bar_view())
	bar.z_index = 10
	root.add_child(bar)
	for i in range(60):
		await process_frame
	await RenderingServer.frame_post_draw
	var base: Image = root.get_texture().get_image()
	for n in [room, arena, ring, bar, plate_ring, plate_bar, plate_note]:
		n.queue_free()
	await process_frame

	# ——— ② 预览态（纸白底 + 三档环 + 警告栏）———
	var bg := ColorRect.new()
	bg.color = PAPER
	bg.size = Vector2(SCREEN)
	root.add_child(bg)
	RenderingServer.set_default_clear_color(PAPER)
	var rings: Array = []
	var xs := [56, 200, 320]
	var sizes := [96, 48, 24]
	for i in range(3):
		var r = RING_SCRIPT.new()
		r.configure(_ring_view(int(sizes[i])))
		root.add_child(r)
		r.position = Vector2(float(xs[i]), 56.0)
		rings.append(r)
	# 预览态的第二块环行（48 / 24）与 9 档档名列由环本体与警告栏承担
	var bar2 = BAR_SCRIPT.new()
	bar2.set_view(_bar_view())
	root.add_child(bar2)
	for i in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var preview: Image = root.get_texture().get_image()
	for i in range(3):
		rings[i].queue_free()
	bar2.queue_free()
	bg.queue_free()
	await process_frame

	# ——— ③ 派生 6 模式 × 2 缩放 ———
	var out: Dictionary = {}
	out["normal"] = base
	out["deuteranopia"] = _apply_matrix(base, M_DEUTER)
	out["protanopia"] = _apply_matrix(base, M_PROT)
	out["tritanopia"] = _apply_matrix(base, M_TRIT)
	out["grayscale"] = _grayscale(base)
	out["preview"] = preview

	var written := 0
	for mode in MODES:
		var img: Image = out[mode]
		for s in SCALES:
			var scale_name: String = str(s[0])
			var w: int = int(s[1])
			var h: int = int(s[2])
			var img2: Image = img.duplicate()
			if w != img2.get_width() or h != img2.get_height():
				img2.resize(w, h, Image.INTERPOLATE_BILINEAR)
			var fname := "g10_%s_%s.png" % [mode, scale_name]
			var path := out_dir.path_join(fname)
			var err := img2.save_png(path)
			var sha := FileAccess.get_sha256(path) if err == OK else ""
			manifest.append({"file": fname, "mode": mode, "scale": scale_name,
				"size": [w, h], "sha256": sha, "err": err})
			if err == OK:
				written += 1
				print("[png] %s %dx%d sha=%s" % [fname, w, h, sha.substr(0, 12)])
	print("[capture] 写出 %d/12 张" % written)
	var f := FileAccess.open(out_dir.path_join("capture_manifest.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify({"seed": 20270102, "modes": MODES,
		"scales": ["100", "50"], "files": manifest}, "  "))
	f.close()
	print("RESULT: %s" % ("PASS" if written == 12 else "FAIL"))
	quit(0 if written == 12 else 1)


## 纸白底板：用 Sprite2D（Node2D 体系，z_index 可控），避免 Control 在 Window 根的布局不确定性
func _plate(pos: Vector2, size: Vector2, alpha: float) -> Sprite2D:
	var img := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.93, 0.90, 0.84, alpha))
	var s := Sprite2D.new()
	s.texture = ImageTexture.create_from_image(img)
	s.centered = false
	s.position = pos
	s.scale = Vector2(size.x / 4.0, size.y / 4.0)
	s.z_index = 5
	return s


func _ring_view(size_px: int) -> Dictionary:
	return {
		"size_px": size_px,
		"segments": [
			{"attr": "FIRE", "p_permille": 681, "seat": "MAIN"},
			{"attr": "EARTH", "p_permille": 213, "seat": "NEXT"},
			{"attr": "JIN", "p_permille": 57, "seat": "STAIN"},
			{"attr": "VOID", "p_permille": 71, "seat": "STAIN", "is_void": true},
		],
		"main_attr": "FIRE", "main_p_permille": 681, "center_glyph": "火",
		"casting_points": 6,
		"cliff": [{"attr": "EARTH", "mark": "tri", "deg_pct": 36, "gap_tenths": 9},
			{"attr": "JIN", "mark": "cross", "deg_pct": 55, "gap_tenths": 11}],
	}


func _bar_view() -> Dictionary:
	var facade = FACADE_SCRIPT.create()
	var nt = facade.name_tables
	var th = facade.thresholds
	var ctx: Dictionary = {
		"elem_zh": nt.elem_zh, "tier_names": th.tier_names,
		"thresholds": th.thresholds, "tier_after": [0, 8, 0, 0, 0, 0], "void_path": "REMOVED",
	}
	var red := {"code": "WARN_CLIFF_DROP", "level": "red", "attr": 1,
		"messageKey": "template.warn.WARN_CLIFF_DROP",
		"args": [str(nt.elem_zh[1]), str(th.thresholds[7]), "48.9", "39.0"]}
	var yel_up := {"code": "WARN_NEAR_UP", "level": "yellow", "attr": 2,
		"messageKey": "template.warn.WARN_NEAR_UP",
		"args": [str(nt.elem_zh[2]), str(th.thresholds[3]), "0.8"]}
	var yel_dn := {"code": "WARN_NEAR_DOWN", "level": "yellow", "attr": 4,
		"messageKey": "template.warn.WARN_NEAR_DOWN", "args": [str(nt.elem_zh[4]), "1.1"]}
	var info := {"code": "INFO_LAW_NOT_PRESENT", "level": "info", "attr": -1,
		"messageKey": "template.warn.INFO_LAW_NOT_PRESENT", "args": []}
	var note := {"code": "NOTE_TIER_CLIMB", "level": "neutral", "attr": 3,
		"args": [str(th.tier_names[6]), "29.4", "30.6"]}
	var prio = PRIO_SCRIPT.new()
	var cliff = CLIFF_SCRIPT.new()
	var pool: Array = [red, yel_up, yel_dn, info]
	var plan: Dictionary = prio.plan(pool)
	var line_map: Dictionary = {}
	for line in cliff.lines(pool + [note], ctx):
		line_map["%s|%d" % [str(line["code"]), int(line["attr"])]] = line
	var elems: Dictionary = {}
	for i in range(6):
		elems[i] = str(nt.elem_zh[i])
	return {"bar": plan["bar"], "ring": plan["ring"], "tags": plan["tags"],
		"infos": plan["infos"], "notes": [note], "lines": line_map, "attrs": elems}


func _apply_matrix(src: Image, m: Array) -> Image:
	var img: Image = src.duplicate()
	img.convert(Image.FORMAT_RGBA8)
	var w: int = img.get_width()
	var h: int = img.get_height()
	for y in range(h):
		for x in range(w):
			var c: Color = img.get_pixel(x, y)
			var r: float = c.r * float(m[0][0]) + c.g * float(m[0][1]) + c.b * float(m[0][2])
			var g: float = c.r * float(m[1][0]) + c.g * float(m[1][1]) + c.b * float(m[1][2])
			var b: float = c.r * float(m[2][0]) + c.g * float(m[2][1]) + c.b * float(m[2][2])
			img.set_pixel(x, y, Color(clampf(r, 0.0, 1.0), clampf(g, 0.0, 1.0), clampf(b, 0.0, 1.0), c.a))
	return img


func _grayscale(src: Image) -> Image:
	var img: Image = src.duplicate()
	img.convert(Image.FORMAT_RGBA8)
	var w: int = img.get_width()
	var h: int = img.get_height()
	for y in range(h):
		for x in range(w):
			var c: Color = img.get_pixel(x, y)
			var l: float = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b
			img.set_pixel(x, y, Color(l, l, l, c.a))
	return img
