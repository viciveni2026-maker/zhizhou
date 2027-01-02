extends SceneTree
## M0-04 视觉证据：把 96 / 48 / 24 三档比例环真实渲染成 PNG
## 跑法（需真实渲染，不能加 --headless）：
##   godot --path code/godot_game --script res://tests/tools/render_ratio_ring.gd -- --out production/m0/report
## 用途：给 M0-04 验收留「看得见的」证据，避免只靠几何断言。

const RING_SCRIPT = preload("res://src/ui/hud/ratio_ring.gd")

const VIEW_96 := {
	"size_px": 96,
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

func _initialize() -> void:
	var out_dir := "user://m0"
	var args := OS.get_cmdline_user_args()
	if args.size() >= 2 and args[0] == "--out":
		out_dir = args[1]
	var sizes := [96, 48, 24]
	var saved: Array = []
	var bg := ColorRect.new()
	bg.color = Color(0.93, 0.90, 0.84)
	bg.size = Vector2(180, 180)
	root.add_child(bg)
	root.size = Vector2i(180, 180)
	RenderingServer.set_default_clear_color(Color(0.93, 0.90, 0.84))
	await process_frame
	for sz in sizes:
		var v := VIEW_96.duplicate(true)
		v["size_px"] = sz
		var ring = RING_SCRIPT.new()
		ring.configure(v)
		root.add_child(ring)
		ring.position = Vector2(42, 42)
		await process_frame
		await process_frame
		await process_frame
		var img: Image = root.get_texture().get_image().get_region(Rect2i(0, 0, 180, 180))
		var path := "%s/ratio_ring_%d.png" % [out_dir, sz]
		var err := img.save_png(path)
		saved.append("%s err=%d" % [path, err])
		ring.queue_free()
		await process_frame
	# 追加一张「虚显失效」示例（移除虚爻 → 不画段 + 灰「舍」刻）
	var lost := VIEW_96.duplicate(true)
	lost["segments"] = [{"attr": "FIRE", "p_permille": 681, "seat": "MAIN"},
		{"attr": "EARTH", "p_permille": 213, "seat": "NEXT"},
		{"attr": "JIN", "p_permille": 57, "seat": "STAIN"}]
	lost["void_lost"] = true
	var ring2 = RING_SCRIPT.new()
	ring2.configure(lost)
	root.add_child(ring2)
	ring2.position = Vector2(42, 42)
	await process_frame
	await process_frame
	await process_frame
	var img2: Image = root.get_texture().get_image().get_region(Rect2i(0, 0, 180, 180))
	var path2 := "%s/ratio_ring_96_void_lost.png" % out_dir
	saved.append("%s err=%d" % [path2, img2.save_png(path2)])
	ring2.queue_free()
	for s in saved:
		print("[png] ", s)
	quit(0)
