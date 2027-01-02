extends SceneTree
## M0-07 C 层对比实测（真实渲染，**不加 --headless**）
## 产出 production/m0/report/{c_layer_60.png, c_layer_120.png, c_layer_gray.png, contrast.json}
## 判据（任务卡 M0-07 / ART §4.2 G11）：
##   ① C 层灰度最亮像素 ≤ A 层纸白描边 luma × 0.60
##   ② C 层无高饱和色相（HSV 饱和 ≈ 0）
##   ③ 无自发光（shader 无 EMISSION + modulate ≤ 1）
##   ④ 60 / 120 弹两档下 C 层不压前景（墨幕联动 density_darken 20–30%）
## 跑法：godot --path code/godot_game --script res://tests/tools/render_c_layer.gd -- --out <绝对目录>

const PAPER := Color(0.93, 0.90, 0.84, 1.0)
const SCREEN := Vector2i(1280, 800)
const SHADER_PATH := "res://assets/shaders/shd_c_layer_grade.gdshader"
const ROOM_A := "res://scenes/c_layer/room_a.tscn"


class Foreground extends Node2D:
	var bullets: int = 0
	var seed_val: int = 7
	var paper: Color = Color(0.93, 0.90, 0.84, 1.0)

	func _draw() -> void:
		# A 层主体占位：纸白描边圆环（§7.4.3-1 的描边）
		draw_arc(Vector2(640, 560), 34.0, 0.0, TAU, 64, paper, 2.0, true)
		draw_arc(Vector2(640, 560), 26.0, 0.0, TAU, 48, Color(0.10, 0.09, 0.12, 1.0), 1.0, true)
		# A 层弹幕占位（五色高饱和是允许的，仅 A 层）
		var rng := RandomNumberGenerator.new()
		rng.seed = seed_val
		var cols: Array = [Color(0.95, 0.35, 0.25), Color(0.30, 0.75, 0.95),
			Color(0.95, 0.80, 0.25), Color(0.55, 0.90, 0.45), Color(0.75, 0.45, 0.95)]
		for i in range(bullets):
			var pos := Vector2(rng.randf_range(60.0, 1220.0), rng.randf_range(60.0, 460.0))
			var r: float = rng.randf_range(3.0, 6.0)
			var c: Color = cols[rng.randi_range(0, cols.size() - 1)]
			draw_circle(pos, r, c)
			draw_arc(pos, r + 1.0, 0.0, TAU, 24, paper, 1.0, true)

var out_dir := ""
var results := {}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.substr(6)
	if out_dir == "":
		out_dir = ProjectSettings.globalize_path("res://production/m0/report")
	DirAccess.make_dir_recursive_absolute(out_dir)
	get_root().size = SCREEN
	_run()


func _run() -> void:
	# —— 两档密度，先测 C 层单独渲染（G11 上限）——
	var c60: Image = await _shot_c_only(0.0, "c_layer_60_only.png")
	var c120: Image = await _shot_c_only(0.25, "c_layer_120_only.png")
	# —— 再测合成（C 层 + A 层前景）——
	var comp60: Image = await _shot_composite(0.0, 60, "c_layer_60.png")
	var comp120: Image = await _shot_composite(0.25, 120, "c_layer_120.png")
	# 灰度证据图
	var gray: Image = comp120.duplicate()
	gray.convert(Image.FORMAT_RGBA8)
	for y in range(gray.get_height()):
		for x in range(gray.get_width()):
			var c: Color = gray.get_pixel(x, y)
			var l: float = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b
			gray.set_pixel(x, y, Color(l, l, l, c.a))
	gray.save_png(out_dir.path_join("c_layer_gray.png"))

	var paper_luma := 0.2126 * PAPER.r + 0.7152 * PAPER.g + 0.0722 * PAPER.b
	results["paper_luma"] = snappedf(paper_luma, 0.0001)
	results["cap_ratio"] = 0.60
	results["cap_luma"] = snappedf(paper_luma * 0.60, 0.0001)
	results["formula"] = "C层最亮 luma <= paper_luma * 0.60"

	var m60 := _measure(c60)
	var m120 := _measure(c120)
	results["c_only_60"] = m60
	results["c_only_120"] = m120
	var p60 := _measure(comp60)
	var p120 := _measure(comp120)
	results["composite_60"] = p60
	results["composite_120"] = p120

	var fails: Array = []
	if m60["max_luma"] > results["cap_luma"]:
		fails.append("60弹 C 层最亮 %.4f > cap %.4f" % [m60["max_luma"], results["cap_luma"]])
	if m120["max_luma"] > results["cap_luma"]:
		fails.append("120弹 C 层最亮 %.4f > cap %.4f" % [m120["max_luma"], results["cap_luma"]])
	if m60["max_sat"] > 0.02:
		fails.append("60弹 C 层饱和 max=%.3f" % m60["max_sat"])
	if m120["max_sat"] > 0.02:
		fails.append("120弹 C 层饱和 max=%.3f" % m120["max_sat"])
	# 墨幕联动：120 弹的 C 层均值应低于 60 弹（压暗 20–30%）
	var dark_ratio: float = m120["mean_luma"] / maxf(m60["mean_luma"], 0.0001)
	results["density_darken_ratio"] = snappedf(dark_ratio, 0.001)
	if not (dark_ratio >= 0.70 and dark_ratio <= 0.82):
		fails.append("120弹墨幕压暗比 %.3f 不在 0.70–0.82（约 20–30%%）" % dark_ratio)
	results["violations"] = fails
	results["verdict"] = "PASS" if fails.is_empty() else "FAIL"

	var f := FileAccess.open(out_dir.path_join("contrast.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(results, "  "))
	f.close()
	print("max_luma_60=%.4f max_luma_120=%.4f cap=%.4f darken=%.3f" % [
		m60["max_luma"], m120["max_luma"], results["cap_luma"], dark_ratio])
	print("violations=%d %s" % [fails.size(), str(fails)])
	print("RESULT: %s" % results["verdict"])
	quit(0 if fails.is_empty() else 1)


func _build_c_layer(density_darken: float) -> Node2D:
	var scene = load(ROOM_A)
	var room: Node2D = scene.instantiate()
	var stack: Array = [room]
	while not stack.is_empty():
		var n = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is Sprite2D and n.material is ShaderMaterial:
			var sm: ShaderMaterial = n.material.duplicate()
			sm.set_shader_parameter("density_darken", density_darken)
			n.material = sm
	return room


func _shot_c_only(density_darken: float, file_name: String) -> Image:
	var room := _build_c_layer(density_darken)
	get_root().add_child(room)
	await RenderingServer.frame_post_draw
	var tex := get_root().get_texture()
	var img: Image = tex.get_image()
	img.save_png(out_dir.path_join(file_name))
	room.queue_free()
	await process_frame
	return img


func _shot_composite(density_darken: float, bullets: int, file_name: String) -> Image:
	var room := _build_c_layer(density_darken)
	get_root().add_child(room)
	var fg := Foreground.new()
	fg.bullets = bullets
	fg.seed_val = 7
	fg.paper = PAPER
	fg.z_index = 2
	get_root().add_child(fg)
	fg.queue_redraw()
	await RenderingServer.frame_post_draw
	var img: Image = get_root().get_texture().get_image()
	img.save_png(out_dir.path_join(file_name))
	fg.queue_free()
	room.queue_free()
	await process_frame
	return img


func _measure(img: Image) -> Dictionary:
	var max_l := 0.0
	var max_s := 0.0
	var sum_l := 0.0
	var n := 0
	for y in range(img.get_height()):
		for x in range(img.get_width()):
			var c: Color = img.get_pixel(x, y)
			var l: float = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b
			max_l = maxf(max_l, l)
			var mx: float = maxf(maxf(c.r, c.g), c.b)
			var mn: float = minf(minf(c.r, c.g), c.b)
			if mx > 0.0001:
				max_s = maxf(max_s, (mx - mn) / mx)
			sum_l += l
			n += 1
	return {"max_luma": snappedf(max_l, 0.0001), "mean_luma": snappedf(sum_l / float(maxi(n, 1)), 0.0001),
		"max_sat": snappedf(max_s, 0.001), "pixels": n}
