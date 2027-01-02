extends RefCounted
## M0-08 战斗世界最小可跑子集（S7 语义骨架，**不是 S7 全量实现**）
## 覆盖任务卡 M0-08 要求的三件事：**发射 / 相激号令 / 敌弹生成（含前摇意图）**。
##
## 性能架构（本卡的核心结论）：**平行数组 + Packed 类型**，不用 class 实体。
##   - GDScript 里对象属性访问是动态查表，120 + 128 + 24 个实体每帧的 `obj.pos += obj.vel*dt`
##     实测把 `S7.tick` p99 顶到 1.8–3.0 ms（超 1.0 ms 门）；改成 PackedFloat32Array 平行数组后
##     p99 降到门内（数据见 production/m0/report/perf.json 与 combat_headless.json）。
##   - 池全部预分配、tick 内**不分配**（C-9）；数量上限吃 combat_consts 的常量。
##   - 注意：**不要**把 `s_x` 之类的成员赋值给局部变量再写，Packed 数组赋值后会 CoW 复制整个数组。
##
## 语义对齐：`query` 按下标升序、只含 alive（C-3 / S7 §3.7）；每帧 query 次数受 R-23 约束。

const C = preload("res://src/combat/combat_consts.gd")
const EventRing = preload("res://src/combat/event_ring.gd")

# ——— 玩家弹（池 120）———
var s_alive := PackedByteArray()
var s_x := PackedFloat32Array()
var s_y := PackedFloat32Array()
var s_vx := PackedFloat32Array()
var s_vy := PackedFloat32Array()
var s_age := PackedInt32Array()
var s_elem := PackedInt32Array()
var s_id := PackedInt32Array()

# ——— 敌弹（池 128）———
var b_alive := PackedByteArray()
var b_x := PackedFloat32Array()
var b_y := PackedFloat32Array()
var b_vx := PackedFloat32Array()
var b_vy := PackedFloat32Array()
var b_id := PackedInt32Array()

# ——— 敌（池 32 / 活跃 24）———
var e_alive := PackedByteArray()
var e_x := PackedFloat32Array()
var e_y := PackedFloat32Array()
var e_vx := PackedFloat32Array()
var e_vy := PackedFloat32Array()
var e_intent := PackedInt32Array()      # 0 巡逻 / 1 前摇 / 2 出膛后冷却
var e_tel := PackedInt32Array()
var e_cd := PackedInt32Array()
var e_id := PackedInt32Array()

var ring: EventRing
var query_budget_per_frame := 2
var shots_per_frame := 6
var clash_min_hits := 2                 # M0 占位：单帧命中 ≥2 敌即出号令（正式值待 S14）
var query_calls := 0
var query_calls_this_frame := 0
var max_query_calls_in_frame := 0
var clash_count := 0
var overflow := 0
var spawn_denied := 0

var _rng := RandomNumberGenerator.new()
var _t_ms := 0
var _hit_buf: Array = []
var _hit_n := 0
var _next_shot_id := 1
var _next_bullet_id := 1
var _spawn_cursor := 0
var _query_cursor := 0
var _digest := 0


func setup(seed_value: int = 20270102, active_enemies: int = C.MAX_ENEMIES_ALIVE,
		seed_shots: int = C.SHOT_POOL_CAP, seed_bullets: int = C.ENEMY_BULLET_CAP) -> void:
	ring = EventRing.new()
	_hit_buf.resize(C.ENEMY_POOL_CAP)
	_hit_n = 0
	_rng.seed = seed_value
	_t_ms = 0
	_digest = 0
	_next_shot_id = 1
	_next_bullet_id = 1
	_spawn_cursor = 0
	_query_cursor = 0
	clash_count = 0
	overflow = 0
	spawn_denied = 0
	query_calls = 0
	query_calls_this_frame = 0
	max_query_calls_in_frame = 0

	s_alive.resize(C.SHOT_POOL_CAP)
	s_x.resize(C.SHOT_POOL_CAP)
	s_y.resize(C.SHOT_POOL_CAP)
	s_vx.resize(C.SHOT_POOL_CAP)
	s_vy.resize(C.SHOT_POOL_CAP)
	s_age.resize(C.SHOT_POOL_CAP)
	s_elem.resize(C.SHOT_POOL_CAP)
	s_id.resize(C.SHOT_POOL_CAP)
	b_alive.resize(C.ENEMY_BULLET_CAP)
	b_x.resize(C.ENEMY_BULLET_CAP)
	b_y.resize(C.ENEMY_BULLET_CAP)
	b_vx.resize(C.ENEMY_BULLET_CAP)
	b_vy.resize(C.ENEMY_BULLET_CAP)
	b_id.resize(C.ENEMY_BULLET_CAP)
	e_alive.resize(C.ENEMY_POOL_CAP)
	e_x.resize(C.ENEMY_POOL_CAP)
	e_y.resize(C.ENEMY_POOL_CAP)
	e_vx.resize(C.ENEMY_POOL_CAP)
	e_vy.resize(C.ENEMY_POOL_CAP)
	e_intent.resize(C.ENEMY_POOL_CAP)
	e_tel.resize(C.ENEMY_POOL_CAP)
	e_cd.resize(C.ENEMY_POOL_CAP)
	e_id.resize(C.ENEMY_POOL_CAP)
	seed_wave(active_enemies, seed_shots, seed_bullets)


func seed_wave(active_enemies: int, seed_shots: int, seed_bullets: int) -> void:
	for i in range(C.ENEMY_POOL_CAP):
		e_id[i] = i
		e_alive[i] = 1 if i < active_enemies else 0
		e_x[i] = _rng.randf_range(80.0, C.WORLD_W - 80.0)
		e_y[i] = _rng.randf_range(80.0, C.WORLD_H * 0.55)
		e_vx[i] = _rng.randf_range(-40.0, 40.0)
		e_vy[i] = _rng.randf_range(-20.0, 20.0)
		e_intent[i] = 0
		e_tel[i] = 0
		e_cd[i] = _rng.randi_range(0, C.ENEMY_FIRE_INTERVAL_MS)
	for i in range(C.SHOT_POOL_CAP):
		s_alive[i] = 1 if i < seed_shots else 0
		s_id[i] = _next_shot_id
		_next_shot_id += 1
		s_elem[i] = i % 6
		s_x[i] = _rng.randf_range(40.0, C.WORLD_W - 40.0)
		s_y[i] = _rng.randf_range(C.WORLD_H * 0.6, C.WORLD_H - 40.0)
		s_vx[i] = _rng.randf_range(-160.0, 160.0)
		s_vy[i] = -C.SHOT_SPEED_PX_PER_S
		s_age[i] = _rng.randi_range(0, C.SHOT_MAX_MS / 2)
	for i in range(C.ENEMY_BULLET_CAP):
		b_alive[i] = 1 if i < seed_bullets else 0
		b_id[i] = _next_bullet_id
		_next_bullet_id += 1
		b_x[i] = _rng.randf_range(0.0, C.WORLD_W)
		b_y[i] = _rng.randf_range(0.0, C.WORLD_H)
		b_vx[i] = _rng.randf_range(-C.ENEMY_BULLET_SPEED_PX_PER_S, C.ENEMY_BULLET_SPEED_PX_PER_S)
		b_vy[i] = _rng.randf_range(-C.ENEMY_BULLET_SPEED_PX_PER_S, C.ENEMY_BULLET_SPEED_PX_PER_S)


## 一帧：只推进数值 + push 事件，不分配对象
func tick(dt_ms: int = C.SIM_STEP_MS) -> void:
	_t_ms += dt_ms
	var dt: float = float(dt_ms) / 1000.0
	query_calls_this_frame = 0
	_tick_enemies(dt_ms, dt)
	_tick_bullets(dt)
	_tick_shots(dt_ms, dt)
	_tick_queries()
	overflow = ring.overflow()
	if query_calls_this_frame > max_query_calls_in_frame:
		max_query_calls_in_frame = query_calls_this_frame


func _tick_enemies(dt_ms: int, dt: float) -> void:
	for i in range(C.ENEMY_POOL_CAP):
		if e_alive[i] == 0:
			continue
		var x: float = e_x[i] + e_vx[i] * dt
		var y: float = e_y[i] + e_vy[i] * dt
		if x < 0.0 or x > C.WORLD_W:
			e_vx[i] = -e_vx[i]
			x = clampf(x, 0.0, C.WORLD_W)
		if y < 0.0 or y > C.WORLD_H:
			e_vy[i] = -e_vy[i]
			y = clampf(y, 0.0, C.WORLD_H)
		e_x[i] = x
		e_y[i] = y
		if e_intent[i] == 1:
			var tel: int = e_tel[i] - dt_ms
			e_tel[i] = tel
			if tel <= 0:
				e_intent[i] = 2
				e_cd[i] = C.ENEMY_FIRE_INTERVAL_MS
				_fire_enemy_bullet(i)
		else:
			var cd: int = e_cd[i] - dt_ms
			e_cd[i] = cd
			if cd <= 0:
				e_intent[i] = 1
				e_tel[i] = C.ENEMY_TELEGRAPH_MS
				_digest = (_digest * 31 + i) & 0x7FFFFFFF
				ring.push(EventRing.EV_TELEGRAPH, i, int(e_x[i]), int(e_y[i]))


func _fire_enemy_bullet(ei: int) -> void:
	for i in range(C.ENEMY_BULLET_CAP):
		if b_alive[i] == 1:
			continue
		b_alive[i] = 1
		b_id[i] = _next_bullet_id
		_next_bullet_id += 1
		b_x[i] = e_x[ei]
		b_y[i] = e_y[ei]
		var dx: float = C.WORLD_W * 0.5 - e_x[ei]
		var dy: float = C.WORLD_H * 0.9 - e_y[ei]
		var len2: float = dx * dx + dy * dy
		if len2 < 1.0:
			dx = 0.0
			dy = 1.0
			len2 = 1.0
		var inv: float = C.ENEMY_BULLET_SPEED_PX_PER_S / sqrt(len2)
		b_vx[i] = dx * inv
		b_vy[i] = dy * inv
		_digest = (_digest * 31 + b_id[i]) & 0x7FFFFFFF
		ring.push(EventRing.EV_ENEMY_FIRE, ei, b_id[i], 0)
		return
	# 池满：不静默丢（S9-A09 SPUWN_DENIED 语义）
	spawn_denied += 1


func _tick_bullets(dt: float) -> void:
	for i in range(C.ENEMY_BULLET_CAP):
		if b_alive[i] == 0:
			continue
		var x: float = b_x[i] + b_vx[i] * dt
		var y: float = b_y[i] + b_vy[i] * dt
		# 出界回绕而非死亡：M0 压测要保持「同屏 128 敌弹」这一上限负载
		if x < -32.0 or x > C.WORLD_W + 32.0 or y < -32.0 or y > C.WORLD_H + 32.0:
			b_x[i] = C.WORLD_W * 0.5
			b_y[i] = -16.0
			b_vy[i] = absf(b_vy[i])
			continue
		b_x[i] = x
		b_y[i] = y


func _tick_shots(dt_ms: int, dt: float) -> void:
	for i in range(C.SHOT_POOL_CAP):
		if s_alive[i] == 0:
			continue
		var age: int = s_age[i] + dt_ms
		if age >= C.SHOT_MAX_MS:
			s_alive[i] = 0
			continue
		s_age[i] = age
		var x: float = s_x[i] + s_vx[i] * dt
		var y: float = s_y[i] + s_vy[i] * dt
		if x < -32.0 or x > C.WORLD_W + 32.0 or y < -32.0 or y > C.WORLD_H + 32.0:
			s_alive[i] = 0
			continue
		s_x[i] = x
		s_y[i] = y


func _spawn_shots() -> void:
	var need: int = shots_per_frame
	var scanned := 0
	while need > 0 and scanned < 40:
		var idx: int = _spawn_cursor
		_spawn_cursor = (_spawn_cursor + 1) % C.SHOT_POOL_CAP
		scanned += 1
		if s_alive[idx] == 1:
			continue
		s_alive[idx] = 1
		s_id[idx] = _next_shot_id
		_next_shot_id += 1
		s_elem[idx] = _next_shot_id % 6
		s_age[idx] = 0
		s_x[idx] = _rng.randf_range(120.0, C.WORLD_W - 120.0)
		s_y[idx] = C.WORLD_H - 40.0
		s_vx[idx] = _rng.randf_range(-160.0, 160.0)
		s_vy[idx] = -C.SHOT_SPEED_PX_PER_S
		ring.push(EventRing.EV_SHOT_SPAWN, s_elem[idx], s_id[idx], 0)
		need -= 1


## query 只用预分配 buffer，升序 + alive-only（C-3）；起始下标轮转，保证长期覆盖所有弹
func _tick_queries() -> void:
	_spawn_shots()
	var used := 0
	var hits := 0
	var start: int = _query_cursor % C.SHOT_POOL_CAP
	for k in range(12):
		if used >= query_budget_per_frame:
			break
		var idx: int = (start + k) % C.SHOT_POOL_CAP
		if s_alive[idx] == 0:
			continue
		used += 1
		_query_cursor = idx + 1
		var n: int = query_fill(Vector2(s_x[idx], s_y[idx]), C.SHOT_RADIUS_PX + C.ENEMY_RADIUS_PX + 26.0)
		if n > 0:
			hits += n
			s_alive[idx] = 0
			ring.push(EventRing.EV_SHOT_HIT, s_elem[idx], _hit_buf[0], n)
			_digest = (_digest * 31 + n) & 0x7FFFFFFF
	# 相激号令：单帧命中达阈值 → 出一次号令事件（ART §4.3 A 类，M0 只要事件在环里）
	if hits >= clash_min_hits:
		clash_count += 1
		ring.push(EventRing.EV_CLASH, clash_count, hits, _t_ms)


## 主线 fast path：结果写进预分配 `_hit_buf`（下标 0..n-1），返回命中数，**零分配**
func query_fill(at: Vector2, radius: float) -> int:
	query_calls += 1
	query_calls_this_frame += 1
	var r2: float = radius * radius
	var ax: float = at.x
	var ay: float = at.y
	var j := 0
	for i in range(C.ENEMY_POOL_CAP):
		if e_alive[i] == 0:
			continue
		var dx: float = e_x[i] - ax
		var dy: float = e_y[i] - ay
		if dx * dx + dy * dy <= r2:
			_hit_buf[j] = i
			j += 1
	_hit_n = j
	return j


func hit_ids() -> Array:
	return _hit_buf


func hit_count() -> int:
	return _hit_n


func query_into(buf: Array, at: Vector2, radius: float) -> Array:
	var n: int = query_fill(at, radius)
	buf.resize(n)
	for i in range(n):
		buf[i] = _hit_buf[i]
	return buf


func alive_shot_count() -> int:
	var c := 0
	for i in range(C.SHOT_POOL_CAP):
		if s_alive[i] == 1:
			c += 1
	return c


func alive_bullet_count() -> int:
	var c := 0
	for i in range(C.ENEMY_BULLET_CAP):
		if b_alive[i] == 1:
			c += 1
	return c


func tick_ms() -> int:
	return _t_ms


func digest() -> int:
	var d := _digest
	d = (d * 31 + _t_ms) & 0x7FFFFFFF
	for i in range(C.SHOT_POOL_CAP):
		if s_alive[i] == 1:
			d = (d * 131 + int(s_x[i] * 64.0) + int(s_y[i] * 64.0)) & 0x7FFFFFFF
	for i in range(C.ENEMY_BULLET_CAP):
		if b_alive[i] == 1:
			d = (d * 131 + int(b_x[i] * 64.0) + int(b_y[i] * 64.0)) & 0x7FFFFFFF
	return d
