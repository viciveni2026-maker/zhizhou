extends SceneTree
## M0-07 C 层水墨低保真 · headless 断言（不依赖渲染）
## 覆盖：贴片灰阶/亮度上限（G11）、tscn Z 序封顶（§7.4.3-2）、shader 参数冻结、脚点对比 3:1（§7.4.3-1）
## 跑法：godot --headless --path code/godot_game --quit-after 180 --script res://tests/unit/test_c_layer.gd

const ROOT := "res://"
const SHADER_PATH := "res://assets/shaders/shd_c_layer_grade.gdshader"
const SCENES := ["res://scenes/c_layer/room_a.tscn", "res://scenes/c_layer/room_boss.tscn"]
const TILES := [
	"res://assets/c_layer/bg_room_a_floor.png",
	"res://assets/c_layer/bg_room_a_wall.png",
	"res://assets/c_layer/bg_room_boss_floor.png",
	"res://assets/c_layer/bg_overlay_ink_01.png",
	"res://assets/c_layer/bg_curtain_01.png",
]

# G11：纸白 luma 与 60% 上限
const PAPER_LUMA := 0.906
const CAP_RATIO := 0.60
const CAP_LUMA := PAPER_LUMA * CAP_RATIO        # 0.5436
const TILE_MAX_ALLOWED := 0.50                   # 贴片素材留余量（≤ cap）
const Z_MAX := 1                                 # Z0–Z1，永不过 Z3

var checks := 0
var fails := 0
var notes: Array = []


func _initialize() -> void:
	_tiles()
	_scenes()
	_shader()
	_contrast()
	var res := {"checks": checks, "fails": fails, "cap_luma": CAP_LUMA,
		"paper_luma": PAPER_LUMA, "cap_ratio": CAP_RATIO, "notes": notes}
	var out_dir := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.substr(6)
	if out_dir == "":
		out_dir = ProjectSettings.globalize_path("res://production/m0/report")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var p := out_dir.path_join("c_layer.json")
	var f := FileAccess.open(p, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(res, "  "))
		f.close()
	print("checks=%d fails=%d" % [checks, fails])
	print("RESULT: %s" % ("PASS" if fails == 0 else "FAIL"))
	quit(0 if fails == 0 else 1)


func _ok(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("  FAIL %s" % msg)


func _luma(c: Color) -> float:
	return 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b


func _sat(c: Color) -> float:
	var mx: float = maxf(maxf(c.r, c.g), c.b)
	var mn: float = minf(minf(c.r, c.g), c.b)
	if mx <= 0.0001:
		return 0.0
	return (mx - mn) / mx


func _tiles() -> void:
	for path in TILES:
		var exists: bool = ResourceLoader.exists(path)
		_ok(exists, "贴片缺失 %s" % path)
		if not exists:
			continue
		var tex = load(path)
		_ok(tex != null, "贴片无法载入 %s" % path)
		var img: Image = tex.get_image()
		if img == null:
			_ok(false, "贴片无图像 %s" % path)
			continue
		var w: int = img.get_width()
		var h: int = img.get_height()
		# 128 网格（§8.1）
		_ok(w % 128 == 0 and h % 128 == 0, "贴片非 128 网格 %s (%dx%d)" % [path, w, h])
		var max_l := 0.0
		var max_s := 0.0
		var sum_l := 0.0
		var sum_a := 0.0
		var n := 0
		for y in range(h):
			for x in range(w):
				var c: Color = img.get_pixel(x, y)
				if c.a < 0.5:
					continue
				var l: float = _luma(c)
				max_l = maxf(max_l, l)
				max_s = maxf(max_s, _sat(c))
				sum_l += l
				sum_a += c.a
				n += 1
		_ok(n > 0, "贴片全透明 %s" % path)
		if n == 0:
			continue
		var mean_l: float = sum_l / float(n)
		# G11：素材最亮 ≤ 0.50（< cap 0.5436）
		_ok(max_l <= TILE_MAX_ALLOWED, "贴片最亮 luma=%.3f 超限 %.2f %s" % [max_l, TILE_MAX_ALLOWED, path])
		# 低饱和：sat ≈ 0（全灰阶）
		_ok(max_s <= 0.02, "贴片有饱和色相 sat=%.3f %s" % [max_s, path])
		notes.append({"tile": path.get_file(), "size": [w, h], "max_luma": snappedf(max_l, 0.001),
			"mean_luma": snappedf(mean_l, 0.001), "max_sat": snappedf(max_s, 0.001)})
		print("  %-26s %dx%d max_luma=%.3f mean_luma=%.3f max_sat=%.3f" % [path.get_file(), w, h, max_l, mean_l, max_s])


func _scenes() -> void:
	for path in SCENES:
		_ok(ResourceLoader.exists(path), "场景缺失 %s" % path)
		var ps = load(path)
		if ps == null:
			_ok(false, "场景无法载入 %s" % path)
			continue
		var root = ps.instantiate()
		_ok(root != null, "场景无法实例化 %s" % path)
		if root == null:
			continue
		var cnt := 0
		var stack: Array = [root]
		while not stack.is_empty():
			var n = stack.pop_back()
			for c in n.get_children():
				stack.append(c)
			if n is CanvasItem:
				cnt += 1
				# §7.4.3-2：C 层封在 Z0–Z1，永不过 Z3
				_ok(int(n.z_index) <= Z_MAX, "节点 %s z_index=%d 越过 Z%d" % [n.name, n.z_index, Z_MAX])
				if n is Sprite2D:
					_ok(n.texture != null, "Sprite %s 无纹理" % n.name)
					# 哑光不发光：材质必须是 ShaderMaterial 且 shader 路径正确
					_ok(n.material is ShaderMaterial, "Sprite %s 非 ShaderMaterial" % n.name)
					if n.material is ShaderMaterial:
						var sm: ShaderMaterial = n.material
						_ok(sm.shader != null and sm.shader.resource_path == SHADER_PATH,
							"Sprite %s shader 非 shd_c_layer_grade" % n.name)
						_ok(absf(float(sm.get_shader_parameter("brightness_cap")) - CAP_RATIO) < 0.001,
							"Sprite %s brightness_cap != 0.60" % n.name)
						_ok(absf(float(sm.get_shader_parameter("sat_cap"))) <= 0.02,
							"Sprite %s sat_cap 超 0.02" % n.name)
					# 无自发光：modulate 不得放大（>1）
					_ok(n.modulate.r <= 1.001 and n.modulate.g <= 1.001 and n.modulate.b <= 1.001,
						"Sprite %s modulate 放大（疑似自发光）" % n.name)
		_ok(cnt >= 4, "场景 CanvasItem 数=%d 少于 4" % cnt)
		notes.append({"scene": path.get_file(), "canvas_items": cnt})
		print("  %-22s canvas_items=%d" % [path.get_file(), cnt])
		root.free()


func _shader() -> void:
	var sh = load(SHADER_PATH)
	_ok(sh != null, "shader 无法载入")
	var src: String = sh.code if sh != null else ""
	_ok(src.contains("brightness_cap"), "shader 缺 brightness_cap")
	_ok(src.contains("sat_cap"), "shader 缺 sat_cap")
	_ok(src.contains("ink_levels"), "shader 缺 ink_levels")
	_ok(src.contains("density_darken"), "shader 缺 density_darken（G5 墨幕联动）")
	_ok(not src.contains("EMISSION"), "shader 不得含 EMISSION（自发光）")
	_ok(src.contains("COLOR = vec4(c, tex.a)"), "shader 输出不符合预期")


func _contrast() -> void:
	# §7.4.3-1：A 主体与脚下 C 地面对比 ≥ 3:1（WCAG 1.4.11 相对亮度比）
	# 取 room_a 地面贴片平均 luma 作为 C 地面代表值
	var img: Image = (load(TILES[0]) as Texture2D).get_image()
	var sum := 0.0
	var n := 0
	for y in range(img.get_height()):
		for x in range(img.get_width()):
			var c: Color = img.get_pixel(x, y)
			if c.a < 0.5:
				continue
			sum += _luma(c)
			n += 1
	var mean_floor: float = sum / float(maxi(n, 1))
	var rel_paper: float = PAPER_LUMA + 0.05
	var rel_floor: float = mean_floor + 0.05
	var ratio: float = rel_paper / rel_floor
	_ok(ratio >= 3.0, "纸白描边 vs C 地面 对比=%.2f:1 < 3:1" % ratio)
	print("  contrast paper/C-floor = %.2f:1 (floor mean luma=%.3f)" % [ratio, mean_floor])
	notes.append({"foot_contrast": snappedf(ratio, 0.01), "floor_mean_luma": snappedf(mean_floor, 0.001)})
