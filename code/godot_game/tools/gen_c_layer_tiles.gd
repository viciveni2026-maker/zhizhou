extends SceneTree
## M0-07 C 层灰墨贴片程序化生成（占位资产，**非正式产能**）
## 规格来源：ART-001 §7.4.2（宣纸纹理 / 湿墨晕边 / 飞白断口 / 浓淡墨阶 4–5 阶 / 哑光不发光 / 低饱和）
##          + §7.4.3-6（只用墨 / 纸色阶）+ §4.2 G11（亮部上限 ≤ 纸白 60%）
## 纪律：本脚本产出**全灰阶**（R == G == B，sat = 0）贴片，最亮像素 luma ≤ 0.48 < 纸白 60%（0.544）。
## 跑法：godot --headless --path code/godot_game --script res://tools/gen_c_layer_tiles.gd

const OUT_DIR := "res://assets/c_layer"

# ——— 墨 / 纸色阶（§7.4.3-6：只吃这两族；全灰阶）———
const L_INK_DEEP := 0.030      # #08060F 一族
const L_INK := 0.060           # #100D1C
const L_INK_MID := 0.100       # #1C1730
const L_INK_SOFT := 0.150      # #2A2340
const L_STEP1 := 0.180         # 灰墨阶 1
const L_STEP2 := 0.240         # 灰墨阶 2
const L_STEP3 := 0.300         # 灰墨阶 3
const L_STEP4 := 0.360         # 灰墨阶 4
const L_PAPER_ECHO := 0.480     # 露白上限（< 纸白 60% = 0.544）

var _rng := RandomNumberGenerator.new()


func _initialize() -> void:
	_rng.seed = 20270102
	var ok := 0
	ok += _save("bg_room_a_floor.png", _tile_floor(128, false))
	ok += _save("bg_room_a_wall.png", _tile_wall(128))
	ok += _save("bg_room_boss_floor.png", _tile_floor(128, true))
	ok += _save("bg_overlay_ink_01.png", _overlay_ink(256))
	ok += _save("bg_curtain_01.png", _curtain(128, 256))
	print("[gen_c_layer] 写出 %d/5 张灰墨贴片 → %s" % [ok, OUT_DIR])
	quit(0 if ok == 5 else 1)


func _save(name: String, img: Image) -> int:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var path := "%s/%s" % [OUT_DIR, name]
	var err := img.save_png(ProjectSettings.globalize_path(path))
	print("  %s  %dx%d  err=%d" % [name, img.get_width(), img.get_height(), err])
	return 1 if err == OK else 0


func _gray(l: float, a: float = 1.0) -> Color:
	var v: float = clampf(l, 0.0, L_PAPER_ECHO)
	return Color(v, v, v, a)


# ——— 地面图块：墨阶分面 + 飞白断口 + 湿墨晕边 ———
func _tile_floor(sz: int, boss: bool) -> Image:
	var img := Image.create(sz, sz, false, Image.FORMAT_RGBA8)
	img.fill(_gray(L_INK_DEEP if boss else L_INK))
	# 4–5 阶分面：横向墨带（模拟地砖 / 梁影）
	var levels: Array = [L_INK_SOFT, L_STEP1, L_STEP2, L_STEP3] if not boss \
		else [L_INK_MID, L_INK_SOFT, L_STEP1, L_STEP2]
	var band: int = sz / (levels.size() + 1)
	for i in range(levels.size()):
		var y0: int = band * (i + 1) - band / 3
		var y1: int = y0 + band / 2 + _rng.randi_range(0, 8)
		img.fill_rect(Rect2i(0, y0, sz, maxi(1, y1 - y0)), _gray(float(levels[i])))
	# 飞白断口：随机短线（露白，不超上限）
	var strokes: int = 26 if not boss else 18
	for i in range(strokes):
		var x0: int = _rng.randi_range(0, sz - 8)
		var y0b: int = _rng.randi_range(0, sz - 4)
		var len: int = _rng.randi_range(3, maxi(4, sz / 6))
		var th: int = _rng.randi_range(1, 2)
		img.fill_rect(Rect2i(x0, y0b, len, th), _gray(_rng.randf_range(0.55, 1.0) * L_PAPER_ECHO))
	# 湿墨晕边：四边压暗
	_edge_darken(img, 6)
	return img


func _tile_wall(sz: int) -> Image:
	var img := Image.create(sz, sz, false, Image.FORMAT_RGBA8)
	img.fill(_gray(L_INK_MID))
	# 竖向梁影（3 阶）
	for i in range(3):
		var x0: int = sz / 6 + i * (sz / 4)
		img.fill_rect(Rect2i(x0, 0, maxi(3, sz / 24), sz), _gray(L_STEP1 if i % 2 == 0 else L_STEP2))
	# 纸纹：细颗粒（确定性）
	for i in range(sz * sz / 18):
		var x: int = _rng.randi_range(0, sz - 1)
		var y: int = _rng.randi_range(0, sz - 1)
		var base: float = L_INK_MID
		var d: float = _rng.randf_range(-0.02, 0.03)
		img.set_pixel(x, y, _gray(base + d))
	# 飞白竖笔
	for i in range(10):
		var x1: int = _rng.randi_range(0, sz - 1)
		var y1: int = _rng.randi_range(0, sz - 16)
		img.fill_rect(Rect2i(x1, y1, 1, _rng.randi_range(6, 20)), _gray(L_PAPER_ECHO * 0.6))
	_edge_darken(img, 5)
	return img


# ——— overlay 墨迹贴片（透明底，供 Z1 叠加）———
func _overlay_ink(sz: int) -> Image:
	var img := Image.create(sz, sz, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	# 一团墨迹：中心浓、边缘晕开（alpha 渐隐，颜色恒灰）
	var c := Vector2(sz * 0.5, sz * 0.5)
	for y in range(sz):
		for x in range(sz):
			var d: float = Vector2(x, y).distance_to(c) / (sz * 0.5)
			if d > 1.0:
				continue
			var a: float = pow(1.0 - d, 1.8) * 0.85
			if a < 0.02:
				continue
			img.set_pixel(x, y, _gray(L_INK_DEEP + 0.05, a))
	return img


# ——— 幕布（Z1，竖向褶皱 + 底缘更深）———
func _curtain(w: int, h: int) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(_gray(L_INK))
	var folds: int = 7
	for f in range(folds):
		var x0: int = int(float(w) * float(f) / float(folds))
		var wf: int = maxi(2, w / (folds * 2))
		img.fill_rect(Rect2i(x0, 0, wf, h), _gray(L_INK_MID if f % 2 == 0 else L_STEP1))
	# 底缘深墨
	img.fill_rect(Rect2i(0, h - h / 8, w, h / 8), _gray(L_INK_DEEP))
	# 上缘露白细边（≤ 上限）
	img.fill_rect(Rect2i(0, 0, w, 2), _gray(L_PAPER_ECHO * 0.5))
	_edge_darken(img, 4)
	return img


func _edge_darken(img: Image, band: int) -> void:
	var w: int = img.get_width()
	var h: int = img.get_height()
	for y in range(h):
		for x in range(w):
			var d: int = mini(mini(x, w - 1 - x), mini(y, h - 1 - y))
			if d >= band:
				continue
			var c: Color = img.get_pixel(x, y)
			var k: float = 0.55 + 0.45 * float(d) / float(band)
			img.set_pixel(x, y, Color(c.r * k, c.g * k, c.b * k, c.a))
