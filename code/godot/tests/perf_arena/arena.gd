extends RefCounted
## perf_arena · 战斗世界最小替身（Spike ①② 共用）
##
## 目的：在**没有正式实现**的前提下，提供与被测预算同量级的负载：
##   24 活跃敌 + 128 敌弹 + 18 投射物槽，5 种查询形状。
##
## 设计选择（重要，别改回网格）：
##   活跃敌上限 24（GDD S9 §3.5 `ACTIVE_ENEMY_MAX = 24`）。24 个目标下，
##   「按下标顺序暴力过滤」比「均匀网格 + 分桶遍历」更快且**天然满足升序要求**；
##   网格方案在首轮实测里违反 C-3 升序（grid 遍历序 ≠ 敌下标序），
##   已被本版替换。若将来活跃敌上限上调到 >64，再引入网格做宽相。
##
## 纪律：本文件属 tests/，不是 res://src/ 运行资产（不进 Phase 4 前的正式实现）。

const WORLD_W := 1280.0
const WORLD_H := 800.0
const MAX_ENEMY := 32
const ACTIVE_ENEMY := 24
const MAX_ENEMY_BULLET := 128
const SHOT_CAP := 18

enum Shape { RAY, RECT, CIRCLE, CELLS, GROUND_RING }

class Enemy:
	var id := 0
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var hp := 0
	var alive := false
	var radius := 8.0

class Bullet:
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var alive := false

var enemies: Array = []
var bullets: Array = []

var _rng := RandomNumberGenerator.new()
var _query_calls := 0
var _order_violations := 0
var _dead_leaks := 0


func setup(seed_value := 20261226) -> void:
	_rng.seed = seed_value
	enemies.clear()
	for i in range(MAX_ENEMY):
		var e := Enemy.new()
		e.id = i
		enemies.append(e)
	bullets.clear()
	for i in range(MAX_ENEMY_BULLET):
		bullets.append(Bullet.new())
	seed_wave(ACTIVE_ENEMY)


func seed_wave(n_enemies := ACTIVE_ENEMY) -> void:
	for i in range(enemies.size()):
		var e: Enemy = enemies[i]
		e.alive = i < n_enemies
		e.pos = Vector2(_rng.randf_range(40.0, WORLD_W - 40.0),
				_rng.randf_range(40.0, WORLD_H - 40.0))
		e.vel = Vector2(_rng.randf_range(-60.0, 60.0), _rng.randf_range(-60.0, 60.0))
		e.hp = 12000
	for i in range(bullets.size()):
		var b: Bullet = bullets[i]
		b.alive = true
		b.pos = Vector2(_rng.randf_range(0.0, WORLD_W), _rng.randf_range(0.0, WORLD_H))
		b.vel = Vector2(_rng.randf_range(-120.0, 120.0), _rng.randf_range(-120.0, 120.0))


## 步进一帧：只改数值，不分配对象（Spike ① 的「三条代理全 0」前提）
func tick(dt: float) -> void:
	for i in range(enemies.size()):
		var e: Enemy = enemies[i]
		if not e.alive:
			continue
		e.pos += e.vel * dt
		if e.pos.x < 0.0 or e.pos.x > WORLD_W:
			e.vel.x = -e.vel.x
		if e.pos.y < 0.0 or e.pos.y > WORLD_H:
			e.vel.y = -e.vel.y
		e.pos.x = clampf(e.pos.x, 0.0, WORLD_W)
		e.pos.y = clampf(e.pos.y, 0.0, WORLD_H)
	for i in range(bullets.size()):
		var b: Bullet = bullets[i]
		if not b.alive:
			continue
		b.pos += b.vel * dt
		if b.pos.x < -32.0 or b.pos.x > WORLD_W + 32.0 \
				or b.pos.y < -32.0 or b.pos.y > WORLD_H + 32.0:
			b.pos = Vector2(WORLD_W * 0.5, -16.0)


## 唯一查询入口：按下标顺序过滤 → 严格升序 + 只含 alive（C-3）
func query(shape: int, a: Vector2, b := Vector2.ZERO, c := 0.0) -> Array:
	_query_calls += 1
	var out: Array = []
	_fill(out, shape, a, b, c)
	return out


## 无分配版本：结果写进调用方预分配的 buffer（C-9 要求的「三条分配代理全 0」）
## clear() 只清元素不复用不了内存，但避免每次 new Array —— 实测差值见 Spike ② 报告。
func query_into(buf: Array, shape: int, a: Vector2, b := Vector2.ZERO, c := 0.0) -> Array:
	_query_calls += 1
	buf.clear()
	_fill(buf, shape, a, b, c)
	return buf


func _fill(out: Array, shape: int, a: Vector2, b: Vector2, c: float) -> void:
	var n := enemies.size()
	for i in range(n):
		var e: Enemy = enemies[i]
		if not e.alive:
			continue
		var hit := false
		match shape:
			Shape.RECT, Shape.CELLS:
				hit = e.pos.x >= minf(a.x, b.x) and e.pos.x <= maxf(a.x, b.x) \
						and e.pos.y >= minf(a.y, b.y) and e.pos.y <= maxf(a.y, b.y)
			Shape.CIRCLE:
				hit = e.pos.distance_squared_to(a) <= c * c
			Shape.RAY:
				var closest := Geometry2D.get_closest_point_to_segment(e.pos, a, b)
				hit = e.pos.distance_squared_to(closest) <= e.radius * e.radius
			Shape.GROUND_RING:
				var d2 := e.pos.distance_squared_to(a)
				var inner := c * 0.78
				hit = d2 >= inner * inner and d2 <= c * c
		if hit:
			out.append(i)


## 自检用：独立再跑一遍，确认升序 + alive-only（不参与计时）
func audit_invariants(iterations := 200) -> Dictionary:
	var order_bad := 0
	var dead_bad := 0
	for it in range(iterations):
		var out := query(Shape.CIRCLE, Vector2(640, 400), Vector2.ZERO, 260.0)
		var prev := -1
		for idx in out:
			if idx <= prev:
				order_bad += 1
			prev = idx
			if not enemies[idx].alive:
				dead_bad += 1
	_order_violations = order_bad
	_dead_leaks = dead_bad
	return {"order_violations": order_bad, "dead_leaks": dead_bad}


func query_calls() -> int:
	return _query_calls


func violations() -> Dictionary:
	return {"order_violations": _order_violations, "dead_leaks": _dead_leaks}
