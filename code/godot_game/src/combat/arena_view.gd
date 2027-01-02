extends Node2D
## M0-08 灰盒战斗表现层（`scenes/m0/arena_120.tscn` 的脚本）
## 职责：驱动 CombatWorld.tick 并按 ART 口径画出来（**只为 M0 证据，不是正式美术**）。
## ART 口径：玩家弹 Z6 可高饱和；**敌弹无彩 + 硬边 + 尖形**（T-2）、100% 不透明（G2）、核心 ≥ 角色高 1/10（G6）；
##          敌意图「形码 + 文本」双编码（T-2 / A11Y），**灰度下靠形状与亮度差可辨**。
## 性能：弹幕用**预生成小纹理 + draw_texture_rect**（每帧不构造数组），避免 120+128 次 polygon 调用。

const C = preload("res://src/combat/combat_consts.gd")
const CombatWorld = preload("res://src/combat/combat_world.gd")

const PAPER := Color(0.93, 0.90, 0.84, 1.0)
const INK := Color(0.055, 0.045, 0.090, 1.0)
const ENEMY_FILL := Color(0.24, 0.24, 0.26, 1.0)
const BULLET_FILL := Color(0.30, 0.30, 0.34, 1.0)
const BULLET_EDGE := Color(0.82, 0.82, 0.86, 1.0)
const CONE_FILL := Color(0.36, 0.36, 0.40, 1.0)
const ELEM_COLS := [
	Color(0.55, 0.90, 0.45),  # 木
	Color(0.95, 0.35, 0.25),  # 火
	Color(0.95, 0.80, 0.25),  # 土
	Color(0.90, 0.90, 0.95),  # 金
	Color(0.30, 0.75, 0.95),  # 水
	Color(0.75, 0.45, 0.95),  # 虚
]

var world: CombatWorld
var frames := 0
var run := true
var collect_perf := false
var perf_ticks_us: Array = []
var perf_draw_us: Array = []

var _tex_orb: ImageTexture
var _tex_dart: ImageTexture
var _tex_cone: ImageTexture
var _tex_sq: ImageTexture
var _font: Font


func _ready() -> void:
	world = CombatWorld.new()
	world.setup(20270102, C.MAX_ENEMIES_ALIVE, C.SHOT_POOL_CAP, C.ENEMY_BULLET_CAP)
	_font = ThemeDB.fallback_font
	_tex_orb = _make_orb(24, 2)
	_tex_dart = _make_dart(24, 40)
	_tex_cone = _make_cone(36, 30)
	_tex_sq = _make_square(24)
	set_process(true)


func _process(_delta: float) -> void:
	if not run:
		return
	var t0: int = Time.get_ticks_usec()
	world.tick(C.SIM_STEP_MS)
	var t1: int = Time.get_ticks_usec()
	world.ring.clear()
	frames += 1
	if collect_perf:
		perf_ticks_us.append(t1 - t0)
	queue_redraw()


func _draw() -> void:
	var _d0: int = Time.get_ticks_usec()
	draw_rect(Rect2(0, 0, C.WORLD_W, C.WORLD_H), INK)
	# 敌：无彩硬边方块 + 意图形码（三角 + 「蓄」字）
	for i in range(C.ENEMY_POOL_CAP):
		if world.e_alive[i] == 0:
			continue
		var p := Vector2(world.e_x[i], world.e_y[i])
		draw_texture_rect(_tex_sq, Rect2(p.x - C.ENEMY_RADIUS_PX, p.y - C.ENEMY_RADIUS_PX,
			C.ENEMY_RADIUS_PX * 2.0, C.ENEMY_RADIUS_PX * 2.0), false, Color(1, 1, 1, 1))
		if world.e_intent[i] == 1:
			draw_texture_rect(_tex_cone, Rect2(p.x - 18.0, p.y - 62.0, 36.0, 30.0), false, Color(1, 1, 1, 1))
	# 敌弹：无彩 + 硬边 + 尖形（菱形纹理），100% 不透明
	var dart := Vector2(24.0, 40.0)
	var dart_half := dart * 0.5
	for i in range(C.ENEMY_BULLET_CAP):
		if world.b_alive[i] == 0:
			continue
		draw_texture_rect(_tex_dart, Rect2(Vector2(world.b_x[i], world.b_y[i]) - dart_half, dart),
			false, Color(1, 1, 1, 1))
	# 意图图例（文本编码一次，避免每个意图各画一次字把帧预算吃掉）
	draw_texture_rect(_tex_cone, Rect2(16.0, 16.0, 36.0, 30.0), false, Color(1, 1, 1, 1))
	draw_string(_font, Vector2(60.0, 40.0), "= 敌弹前摇（蓄）", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, PAPER)
	# 玩家弹：六属性色（A 层可高饱和）
	var orb := Vector2(24.0, 24.0)
	var orb_half := orb * 0.5
	for i in range(C.SHOT_POOL_CAP):
		if world.s_alive[i] == 0:
			continue
		draw_texture_rect(_tex_orb, Rect2(Vector2(world.s_x[i], world.s_y[i]) - orb_half, orb),
			false, ELEM_COLS[world.s_elem[i] % 6])
	if collect_perf:
		perf_draw_us.append(Time.get_ticks_usec() - _d0)


# ——— 预生成纹理（占位观感：填充 + 纸白描边；只在 _ready 建一次）———
func _make_square(size: int) -> ImageTexture:
	var img := Image.create(size, size, false, Image.FORMAT_RGBA8)
	img.fill(ENEMY_FILL)
	for x in range(size):
		img.set_pixel(x, 0, PAPER)
		img.set_pixel(x, size - 1, PAPER)
	for y in range(size):
		img.set_pixel(0, y, PAPER)
		img.set_pixel(size - 1, y, PAPER)
	return ImageTexture.create_from_image(img)


func _make_orb(size: int, edge: int) -> ImageTexture:
	var img := Image.create(size, size, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var c := Vector2(size * 0.5, size * 0.5)
	var r: float = size * 0.5 - 1.0
	for y in range(size):
		for x in range(size):
			var d: float = Vector2(x + 0.5, y + 0.5).distance_to(c)
			if d <= r - float(edge):
				img.set_pixel(x, y, Color(1, 1, 1, 1))
			elif d <= r:
				img.set_pixel(x, y, Color(0.93, 0.90, 0.84, 1.0))
	return ImageTexture.create_from_image(img)


func _make_dart(w: int, h: int) -> ImageTexture:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var cx: float = float(w) * 0.5
	for y in range(h):
		var t: float = absf(float(y) - float(h) * 0.5) / (float(h) * 0.5)   # 0 中 → 1 端
		var half: float = cx * t
		for x in range(w):
			var dx: float = absf(float(x) + 0.5 - cx)
			if dx <= maxf(half - 1.5, 0.0):
				img.set_pixel(x, y, BULLET_FILL)
			elif dx <= half:
				img.set_pixel(x, y, BULLET_EDGE)
	return ImageTexture.create_from_image(img)


func _make_cone(w: int, h: int) -> ImageTexture:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var cx: float = float(w) * 0.5
	for y in range(h):
		var t: float = float(y) / float(h - 1)          # 0 顶 → 1 底
		var half: float = cx * t
		for x in range(w):
			var dx: float = absf(float(x) + 0.5 - cx)
			if dx <= maxf(half - 1.5, 0.0):
				img.set_pixel(x, y, CONE_FILL)
			elif dx <= half:
				img.set_pixel(x, y, Color(0.93, 0.90, 0.84, 1.0))
	return ImageTexture.create_from_image(img)
