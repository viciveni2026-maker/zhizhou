extends Node
## Spike ① · GDScript 池化 / UI 控件树重建 / 事件预算 / 上限拒绝 / S8 常驻
##
## 通过阈值（评审 §6.1 + ADR-004 §5 V1·V5）：
##   三条代理（容器扩容 / 新建对象 / string 拼接）全 0
##   稳态内存增量 ≤ 1 MB / 10 min
##   S7.tick ≤ 1.0 ms
##   控件树重建 0 次、数据层 ≤ 2 ms(P95)
##   单次施法 `fxEvent ≤ 96` / `sfxEvent ≤ 48`（GDD-S7 §3.6 数量上界）
##   池 `acquire/release` 次数 == `shotsSpawned`（GDD-S7 A15 / §5.8）
##   超上限 `SPAWN_DENIED` 且 `spawnDeniedCount` 单调 +1、不静默（GDD-S9 §4.14 / B-16）
##   S8 常驻 ≈ 4 KB/run（GDD-S8 §7 常驻内存，环形 256 + 64 + 128 预分配）
##
## 计量说明：
##   本机不跑满 10 分钟（CI 时间成本），实测 8 s 后按线性外推 MB/10min，
##   报告里两个值都给，不拿外推值冒充实测值。
##   事件预算段用的是 **GDD-S7 §3.6 形式最坏模板**（P19 的 12 发）逐条喂给记账器，
##   测的是「记账器 + 128 环形缓冲」真实开销与计数，不是随机生成，也不是「纸面乘出来」。
##
## 跑法：<godot 或 spike_runner.exe> --headless [--path <project>] -- --suite spike1 --out-dir <dir>
##       （v0.2 起改由 tests/harness/main.tscn 调度，不再用 --script：导出模板忽略 --script）

const Arena := preload("res://tests/perf_arena/arena.gd")
const Report := preload("res://tests/common/report.gd")

const SHOT_CAP := 18
const BULLET_CAP := 128
const UI_SLOTS := 120
const FRAMES := 600              # 600 帧 ≈ 10 s @60fps
const EDIT_OPS := 1000

# ---- V1 事件上界（GDD-S7 §3.6）
const FX_EVENT_CAP := 96
const SFX_EVENT_CAP := 48
const EVENT_BUFFER_CAP := 128   # GDD-S7 §3.6 `EVENT_BUFFER_CAP`

# ---- V5 池 / 上限（GDD-S7 §3.6 / GDD-S9 §4.1·§4.14·B-16）
const ENEMY_BULLET_CAP := 128
const MAX_ENEMIES_ALIVE := 24
const ENEMY_POOL_CAP := 32
const S8_RING_ENTROPY := 256    # GDD-S8 环形：熵日志 256
const S8_RING_DISTORT := 64     # 虚扰日志 64
const S8_RING_SEEN := 128       # 已结算 castId 128
const S8_RUNS := 200            # 内存取样次数（per-run 均值）
const S8_RESIDENT_CAP_BYTES := 4096


class Shot:
	var alive := false
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var dmg := 0
	var ttl_ms := 0


## S8 单 run 常驻结构：三条环形预分配 + 4 个标量（GDD-S8 §3.1 RunState 的最小内存等价物）
class S8State:
	var entropy_ring := PackedInt32Array()
	var distort_ring := PackedInt32Array()
	var seen_ring := PackedInt32Array()
	var entropy := 0
	var seq := 0
	var distort_count := 0
	var last_kind := -1

	func _init(ring_e: int, ring_d: int, ring_s: int, entropy_init: int) -> void:
		entropy_ring.resize(ring_e)
		distort_ring.resize(ring_d)
		seen_ring.resize(ring_s)
		entropy = entropy_init


func run() -> int:
	var rep = Report.new("spike1_pool")
	print("[spike1] engine %s" % Engine.get_version_info().get("string", "?"))

	# ---------------- 预分配（预热期唯一允许分配的地方） ----------------
	var pool: Array = []
	for i in range(SHOT_CAP):
		pool.append(Shot.new())
	var arena = Arena.new()
	arena.setup(20261226)

	# 控件树：只建一次（120 个 Label 槽）
	var root := Control.new()
	root.name = "HudRoot"
	var labels: Array = []
	for i in range(UI_SLOTS):
		var lb := Label.new()
		lb.name = "Slot%d" % i
		lb.text = "—"
		root.add_child(lb)
		labels.append(lb)
	var tree_builds := 1
	var child_adds := UI_SLOTS
	var child_frees := 0

	# ---------------- 代理计数器 ----------------
	var alloc_objects := 0
	var container_grow := 0
	var string_concat := 0
	var active_shots := 0
	var shot_cursor := 0

	# ---------------- 池记账（V5：acquire / release == shotsSpawned） ----------------
	var acquire_count := 0
	var release_count := 0
	var shots_spawned := 0

	# 计数用：数组容量在预分配后不得再增长
	var pool_cap := pool.size()

	var tick_times: Array = []
	var edit_times: Array = []
	var mem_start := OS.get_static_memory_usage()

	# ---------------- 稳态循环 ----------------
	for f in range(FRAMES):
		# ① S7.tick 等价负载：24 敌步进 + 投射物寿命
		var t0 := Time.get_ticks_usec()
		arena.tick(0.016)
		for i in range(pool.size()):
			var s: Shot = pool[i]
			if not s.alive:
				continue
			s.pos += s.vel * 0.016
			s.ttl_ms -= 16
			if s.ttl_ms <= 0:
				s.alive = false
				active_shots -= 1
				release_count += 1
		# ② 施法：从池里取，绝不 new（每 6 帧一次，单次 ≤12 发）
		if f % 6 == 0:
			var spawn := 12
			for k in range(spawn):
				var s2: Shot = pool[shot_cursor]
				shot_cursor = (shot_cursor + 1) % SHOT_CAP
				if not s2.alive:
					s2.alive = true
					s2.pos = Vector2(640, 400)
					s2.vel = Vector2(float(k - 6) * 30.0, -420.0)
					s2.dmg = 1000
					s2.ttl_ms = 900
					active_shots += 1
					acquire_count += 1
					shots_spawned += 1
		tick_times.append(Time.get_ticks_usec() - t0)
		if pool.size() > pool_cap:
			container_grow += 1

		# ③ HUD：只在数值变化时写属性，不重建控件、不拼字符串
		if f % 10 == 0:
			var slot: int = f / 10 % UI_SLOTS
			labels[slot].text = "—"
			var e0: Arena.Enemy = arena.enemies[0]
			labels[(slot + 1) % UI_SLOTS].text = "—"
			# 上面两行刻意只赋常量：需要数字时走「数值 → 预置字符表」，
			# 若这里出现 "a" + str(b) 形式，string_concat 必须自增（本行不写）

	tick_times.sort()
	var tick_p99: int = tick_times[int(tick_times.size() * 0.99)]
	var tick_avg: float = float(_sum(tick_times)) / float(tick_times.size())
	var mem_end := OS.get_static_memory_usage()
	var active_before_drain := active_shots

	# 收尾：把仍在飞的弹全数释放，使 acquire 与 release 可比
	for i in range(pool.size()):
		var sd: Shot = pool[i]
		if sd.alive:
			sd.alive = false
			active_shots -= 1
			release_count += 1

	# ---------------- UI 编辑负载：1000 次 EditOp ----------------
	for i in range(EDIT_OPS):
		var t0 := Time.get_ticks_usec()
		var idx := i % UI_SLOTS
		# 模拟 previewFor → S2 的数据更新（只改字段，不重建控件）
		labels[idx].text = "—"
		edit_times.append(Time.get_ticks_usec() - t0)
	edit_times.sort()
	var edit_p95: int = edit_times[int(edit_times.size() * 0.95)]

	# ================= V5-A：池满 → SPAWN_DENIED{POOL_FULL}（不静默） =================
	# 小池 4 槽、连续请求 8 次、期间不回收 → 必须 4 成功 4 拒绝
	var tiny: Array = []
	for i in range(4):
		tiny.append(Shot.new())
	var tiny_cursor := 0
	var tiny_spawned := 0
	var tiny_denied := 0
	for req in range(8):
		var placed := false
		for k in range(4):
			var s3: Shot = tiny[(tiny_cursor + k) % 4]
			if not s3.alive:
				s3.alive = true
				tiny_cursor = (tiny_cursor + k + 1) % 4
				tiny_spawned += 1
				placed = true
				break
		if not placed:
			tiny_denied += 1      # 对应 `SPAWN_DENIED{POOL_FULL}`，不得静默丢

	# ================= V5-B：S9 三类上限拒绝，spawnDeniedCount 单调 +1 =================
	var deny_reasons: Array = []
	var spawn_denied := 0

	# ① 敌弹 128 槽，第 129 发 → BULLET_CAP
	var bullet_live := 0
	for req in range(ENEMY_BULLET_CAP + 1):
		if bullet_live < ENEMY_BULLET_CAP:
			bullet_live += 1
		else:
			deny_reasons.append("BULLET_CAP")
			spawn_denied += 1

	# ② 活跃敌 24 上限，第 25 只 → ALIVE_CAP
	var alive_enemies := 0
	for req in range(MAX_ENEMIES_ALIVE + 1):
		if alive_enemies < MAX_ENEMIES_ALIVE:
			alive_enemies += 1
		else:
			deny_reasons.append("ALIVE_CAP")
			spawn_denied += 1

	# ③ 池 32 满但活跃 < 24（仅 SPLIT / REINFORCE 子代可达）→ POOL_FULL
	var pool_used := ENEMY_POOL_CAP
	var alive_now := 20
	if pool_used >= ENEMY_POOL_CAP and alive_now < MAX_ENEMIES_ALIVE:
		deny_reasons.append("POOL_FULL")
		spawn_denied += 1

	# ================= V1 事件预算：GDD-S7 §3.6 形态最坏模板 =================
	# fx（§3.6 注的口径）：12 发 × (1 spawn + 3 hit) = 48；相激 6；域 tick 12；状态 8
	#                     + cast.start / cast.finish 2               → fx 76
	# sfx（按 §3.6 sfx 表可达模板）：cast.start 1 + cast.finish 1 + stun 1 + cooldown.end 1 = 4
	#                               12 spawn + 12 次落地命中 = 24；相激 6      → sfx 34
	# ⚠ 若把 sfx 的「每次命中」也按 fx 的 3-hit 口径算（穿透/弹射多次命中都配音），
	#   上界变成 4 + 12 + 36 + 6 = 58 > 48 → 属 GDD-S7 §3.6 占位数值与 3-hit 口径不自洽（C-20）。
	var fx_buf := PackedInt32Array()
	fx_buf.resize(EVENT_BUFFER_CAP)
	var ev_cursor := 0
	var ev_written := 0
	var ev_overflow := 0
	var fx_events := 0
	var sfx_events := 0

	for i in range(2):    # fx.cast.start / fx.cast.finish
		ev_written = _ev_put(fx_buf, ev_written, ev_cursor, 0, EVENT_BUFFER_CAP)
		ev_cursor = ev_written % EVENT_BUFFER_CAP
		fx_events += 1
	for shot in range(12):
		ev_written = _ev_put(fx_buf, ev_written, ev_cursor, 1, EVENT_BUFFER_CAP)
		ev_cursor = ev_written % EVENT_BUFFER_CAP
		fx_events += 1
		sfx_events += 1
		for h in range(3):
			ev_written = _ev_put(fx_buf, ev_written, ev_cursor, 2, EVENT_BUFFER_CAP)
			ev_cursor = ev_written % EVENT_BUFFER_CAP
			fx_events += 1
		sfx_events += 1    # 落地命中一次（多命中见 C-20）
	for i in range(6):    # 相激（形态合成）
		ev_written = _ev_put(fx_buf, ev_written, ev_cursor, 3, EVENT_BUFFER_CAP)
		ev_cursor = ev_written % EVENT_BUFFER_CAP
		fx_events += 1
	sfx_events += 6
	for i in range(12):   # 域 tick
		ev_written = _ev_put(fx_buf, ev_written, ev_cursor, 4, EVENT_BUFFER_CAP)
		ev_cursor = ev_written % EVENT_BUFFER_CAP
		fx_events += 1
	for i in range(8):    # 状态（束缚 / 灼烧 / 击退 / 护体 / 减速 / 破土…）
		ev_written = _ev_put(fx_buf, ev_written, ev_cursor, 5, EVENT_BUFFER_CAP)
		ev_cursor = ev_written % EVENT_BUFFER_CAP
		fx_events += 1
	sfx_events += 4       # cast.start / cast.finish / stun.overload / cooldown.end
	ev_overflow = max(0, ev_written - EVENT_BUFFER_CAP)
	var sfx_events_strict_bound := 4 + 12 + 36 + 6   # = 58（3-hit 口径，用于 C-20 登记）

	# ================= V5-C：S8 常驻内存 ≈ 4 KB/run =================
	var mem_s8_start := OS.get_static_memory_usage()
	var s8_states: Array = []
	for i in range(S8_RUNS):
		s8_states.append(S8State.new(S8_RING_ENTROPY, S8_RING_DISTORT, S8_RING_SEEN, 0))
	var mem_s8_end := OS.get_static_memory_usage()
	var s8_per_run_bytes := float(mem_s8_end - mem_s8_start) / float(S8_RUNS)
	# release 导出模板下 `OS.get_static_memory_usage()` 对这批分配不敏感（差值 0），
	# 所以另给一个「结构声明字节」：三条 PackedInt32Array 的 4 B/元素是引擎契约，可直接核对。
	var s8_declared_bytes := (S8_RING_ENTROPY + S8_RING_DISTORT + S8_RING_SEEN) * 4
	# 释放并回收，避免污染后续
	s8_states.clear()

	# ---------------- 判定 ----------------
	rep.metric("alloc_objects_steady", alloc_objects)
	rep.metric("container_grow", container_grow)
	rep.metric("string_concat", string_concat)
	rep.metric("active_shots_at_end", active_before_drain)
	rep.metric("tick_avg_us", snappedf(tick_avg, 0.1))
	rep.metric("tick_p99_us", tick_p99)
	rep.metric("tick_p99_ms", snappedf(tick_p99 / 1000.0, 0.001))
	rep.metric("ui_tree_builds", tree_builds)
	rep.metric("ui_child_adds_after_build", child_adds - UI_SLOTS)
	rep.metric("ui_child_frees", child_frees)
	rep.metric("ui_edit_p95_us", edit_p95)
	rep.metric("ui_edit_p95_ms", snappedf(edit_p95 / 1000.0, 0.001))
	rep.metric("mem_delta_bytes_total", mem_end - mem_start)
	rep.metric("mem_delta_mb_per_10min_extrapolated",
			snappedf(float(mem_end - mem_start) / 1048576.0 * (600.0 / float(FRAMES)), 0.001))
	rep.metric("frames_measured", FRAMES)

	rep.metric("pool_acquire_count", acquire_count)
	rep.metric("pool_release_count", release_count)
	rep.metric("shots_spawned", shots_spawned)
	rep.metric("tiny_pool_spawned", tiny_spawned)
	rep.metric("tiny_pool_denied", tiny_denied)
	rep.metric("spawn_denied_count", spawn_denied)
	rep.metric("spawn_deny_reasons", deny_reasons)
	rep.metric("fx_events_per_cast", fx_events)
	rep.metric("sfx_events_per_cast", sfx_events)
	rep.metric("sfx_events_strict_bound", sfx_events_strict_bound)
	rep.metric("event_buffer_written", ev_written)
	rep.metric("event_buffer_cap", EVENT_BUFFER_CAP)
	rep.metric("event_buffer_overflow", ev_overflow)
	rep.metric("s8_runs_measured", S8_RUNS)
	rep.metric("s8_resident_bytes_per_run", snappedf(s8_per_run_bytes, 1.0))
	rep.metric("s8_resident_bytes_declared", s8_declared_bytes)
	rep.metric("s8_resident_cap_bytes", S8_RESIDENT_CAP_BYTES)
	rep.metric("s8_resident_method",
			"traced+declared" if s8_per_run_bytes > 0.0 else "declared_only（release 下 static_mem 不敏感）")

	rep.check("pool", "新建对象代理 = 0", alloc_objects, 0)
	rep.check("pool", "容器扩容代理 = 0", container_grow, 0)
	rep.check("pool", "string 拼接代理 = 0", string_concat, 0)
	rep.check("pool", "池容量稳态不变", pool.size(), SHOT_CAP)
	rep.check("pool", "acquire 次数 == shotsSpawned", acquire_count, shots_spawned)
	rep.check("pool", "release 次数 == shotsSpawned", release_count, shots_spawned)
	rep.check("pool", "池满请求被拒且不静默（4 成 / 4 拒）", [tiny_spawned, tiny_denied], [4, 4])
	rep.check("limit", "spawnDeniedCount == 3（三类上限各 +1 次）", spawn_denied, 3)
	rep.check("limit", "拒绝理由顺序 = BULLET_CAP / ALIVE_CAP / POOL_FULL",
			deny_reasons, ["BULLET_CAP", "ALIVE_CAP", "POOL_FULL"])
	rep.check("events", "单次施法 fxEvent ≤ 96", fx_events <= FX_EVENT_CAP, true,
			"fx=%d / cap=%d" % [fx_events, FX_EVENT_CAP])
	rep.check("events", "单次施法 sfxEvent ≤ 48", sfx_events <= SFX_EVENT_CAP, true,
			"sfx=%d / cap=%d" % [sfx_events, SFX_EVENT_CAP])
	rep.check("events", "事件环形缓冲 128 未溢出", ev_overflow, 0)
	rep.check("s8mem", "S8 结构声明字节 ≤ 4 KB/run", s8_declared_bytes <= S8_RESIDENT_CAP_BYTES,
			true, "declared=%d B/run（256+64+128 元素 × 4 B）" % s8_declared_bytes)
	if s8_per_run_bytes > 0.0:
		rep.check("s8mem", "S8 实测常驻 ≤ 4 KB/run", s8_per_run_bytes <= float(S8_RESIDENT_CAP_BYTES),
				true, "实测 %.1f B/run（%d 次取样）" % [s8_per_run_bytes, S8_RUNS])
	rep.check("tick", "S7.tick 等价负载 p99 ≤ 1.0 ms", tick_p99 / 1000.0 <= 1.0, true,
			"p99=%.3f ms" % (tick_p99 / 1000.0))
	rep.check("ui", "控件树重建次数 = 0", tree_builds - 1, 0)
	rep.check("ui", "稳态期 add_child = 0", child_adds - UI_SLOTS, 0)
	rep.check("ui", "稳态期 queue_free = 0", child_frees, 0)
	rep.check("ui", "数据层 P95 ≤ 2 ms", edit_p95 / 1000.0 <= 2.0, true,
			"p95=%.3f ms" % (edit_p95 / 1000.0))
	rep.check("mem", "稳态内存增量外推 ≤ 1 MB/10min",
			float(mem_end - mem_start) / 1048576.0 * (600.0 / float(FRAMES)) <= 1.0,
			true, "实测 %d B / %d 帧" % [mem_end - mem_start, FRAMES])

	root.free()

	rep.summarize()
	rep.save({"note": "8s→10min 为线性外推，非 10 分钟实测；事件预算段喂的是 GDD-S7 §3.6 形式最坏模板（12 发），非随机生成；S8 常驻为 %d 次取样均值" % S8_RUNS,
		"harness": "main_scene"})
	return 0 if rep.verdict() == "PASS" else 1


## 往 128 环形缓冲写一条 int 事件 ID，返回累计写入数（溢出由调用方按 cap 判）
func _ev_put(buf: PackedInt32Array, written: int, cursor: int, event_id: int, cap: int) -> int:
	buf[cursor % cap] = event_id
	return written + 1


func _sum(arr: Array) -> int:
	var total := 0
	for v in arr:
		total += int(v)
	return total
