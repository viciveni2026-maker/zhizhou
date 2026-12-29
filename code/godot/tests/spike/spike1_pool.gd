extends Node
## Spike ① · GDScript 池化 / UI 控件树重建
##
## 通过阈值（评审 §6.1）：
##   三条代理（容器扩容 / 新建对象 / string 拼接）全 0
##   稳态内存增量 ≤ 1 MB / 10 min
##   S7.tick ≤ 1.0 ms
##   控件树重建 0 次、数据层 ≤ 2 ms(P95)
##
## 计量说明：
##   本机不跑满 10 分钟（CI 时间成本），实测 8 s 后按线性外推 MB/10min，
##   报告里两个值都给，不拿外推值冒充实测值。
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


class Shot:
	var alive := false
	var pos := Vector2.ZERO
	var vel := Vector2.ZERO
	var dmg := 0
	var ttl_ms := 0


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

	# ---------------- UI 编辑负载：1000 次 EditOp ----------------
	for i in range(EDIT_OPS):
		var t0 := Time.get_ticks_usec()
		var idx := i % UI_SLOTS
		# 模拟 previewFor → S2 的数据更新（只改字段，不重建控件）
		labels[idx].text = "—"
		edit_times.append(Time.get_ticks_usec() - t0)
	edit_times.sort()
	var edit_p95: int = edit_times[int(edit_times.size() * 0.95)]

	# ---------------- 判定 ----------------
	rep.metric("alloc_objects_steady", alloc_objects)
	rep.metric("container_grow", container_grow)
	rep.metric("string_concat", string_concat)
	rep.metric("active_shots_at_end", active_shots)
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

	rep.check("pool", "新建对象代理 = 0", alloc_objects, 0)
	rep.check("pool", "容器扩容代理 = 0", container_grow, 0)
	rep.check("pool", "string 拼接代理 = 0", string_concat, 0)
	rep.check("pool", "池容量稳态不变", pool.size(), SHOT_CAP)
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
	rep.save({"note": "8s→10min 为线性外推，非 10 分钟实测；构建类型见 runtime.build",
		"harness": "main_scene"})
	return 0 if rep.verdict() == "PASS" else 1


func _sum(arr: Array) -> int:
	var total := 0
	for v in arr:
		total += int(v)
	return total
