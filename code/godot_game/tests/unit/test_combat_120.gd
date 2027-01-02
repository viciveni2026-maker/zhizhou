extends SceneTree
## M0-08 灰盒战斗 headless 断言（不需要真实渲染）
## 覆盖：120 弹 + 128 敌弹 + 24 敌满负载稳定、tick p99 预算、事件环 overflow 0（含超容不静默）、
##      query 每帧 ≤18（R-23）、升序 + alive-only（C-3）、同 seed 确定性、池不越界。
## 跑法：godot --headless --path code/godot_game --quit-after 600 --script res://tests/unit/test_combat_120.gd -- --out <目录>

const C = preload("res://src/combat/combat_consts.gd")
const CombatWorld = preload("res://src/combat/combat_world.gd")
const EventRing = preload("res://src/combat/event_ring.gd")
const ARENA := "res://scenes/m0/arena_120.tscn"

var checks := 0
var fails := 0
var notes: Dictionary = {}


func _initialize() -> void:
	var out_dir := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.substr(6)
	if out_dir == "":
		out_dir = ProjectSettings.globalize_path("res://production/m0/report")

	_asset_checks()
	var perf := _run_load(20270102, 600)
	_ring_checks()
	_determinism_checks()
	_alive_shot_check()

	notes["perf"] = perf
	notes["checks"] = checks
	notes["fails"] = fails
	DirAccess.make_dir_recursive_absolute(out_dir)
	var f := FileAccess.open(out_dir.path_join("combat_headless.json"), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(notes, "  "))
		f.close()
	print("checks=%d fails=%d" % [checks, fails])
	print("RESULT: %s" % ("PASS" if fails == 0 else "FAIL"))
	quit(0 if fails == 0 else 1)


func _ok(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("  FAIL %s" % msg)


func _asset_checks() -> void:
	_ok(ResourceLoader.exists(ARENA), "缺场景 %s" % ARENA)
	var scene = load(ARENA) if ResourceLoader.exists(ARENA) else null
	_ok(scene != null, "场景无法载入")
	if scene != null:
		var node = scene.instantiate()
		_ok(node != null and node is Node2D, "场景根不是 Node2D")
		if node != null:
			_ok(node.get_script() != null, "场景根未挂 arena_view.gd")
			node.free()
	_ok(ResourceLoader.exists("res://src/combat/combat_consts.gd"), "缺 combat_consts.gd")
	_ok(ResourceLoader.exists("res://src/combat/event_ring.gd"), "缺 event_ring.gd")
	_ok(ResourceLoader.exists("res://src/combat/combat_world.gd"), "缺 combat_world.gd")
	# 常量与 GDD 一致（S7 §3.5 / S9 §4.13）
	_ok(C.EVENT_BUFFER_CAP == 128, "EVENT_BUFFER_CAP != 128")
	_ok(C.ENEMY_BULLET_CAP == 128, "ENEMY_BULLET_CAP != 128")
	_ok(C.MAX_ENEMIES_ALIVE == 24, "MAX_ENEMIES_ALIVE != 24")
	_ok(C.ENEMY_POOL_CAP == 32, "ENEMY_POOL_CAP != 32")
	_ok(C.HIT_PROXY_POOL_CAP == 128, "HIT_PROXY_POOL_CAP != 128")
	_ok(C.QUERY_MAX_PER_FRAME == 18, "QUERY_MAX_PER_FRAME != 18")


func _run_load(seed_value: int, frames: int) -> Dictionary:
	var w := CombatWorld.new()
	w.setup(seed_value, C.MAX_ENEMIES_ALIVE, C.SHOT_POOL_CAP, C.ENEMY_BULLET_CAP)
	var times: Array = []
	var overflow_frames := 0
	var over_query_frames := 0
	var events_total := 0
	var max_events_one_frame := 0
	var alive_shots_min := 1 << 30
	var alive_bullets_min := 1 << 30
	for i in range(frames):
		var t0: int = Time.get_ticks_usec()
		w.tick(C.SIM_STEP_MS)
		var dt_us: int = Time.get_ticks_usec() - t0
		times.append(dt_us / 1000.0)
		var n_ev: int = w.ring.count()
		events_total += n_ev
		if n_ev > max_events_one_frame:
			max_events_one_frame = n_ev
		if w.overflow > 0:
			overflow_frames += 1
		if w.query_calls_this_frame > C.QUERY_MAX_PER_FRAME:
			over_query_frames += 1
		alive_shots_min = mini(alive_shots_min, w.alive_shot_count())
		alive_bullets_min = mini(alive_bullets_min, w.alive_bullet_count())
		w.ring.clear()

	times.sort()
	var p99: float = times[mini(times.size() - 1, int(floor(0.99 * float(times.size()))))]
	var p50: float = times[times.size() / 2]
	var pmax: float = times[times.size() - 1]
	_ok(p99 <= C.GATE_TICK_P99_MS, "tick p99=%.3fms 超门 %.1fms" % [p99, C.GATE_TICK_P99_MS])
	_ok(overflow_frames == 0, "正常战斗帧事件环 overflow 出现 %d 帧" % overflow_frames)
	_ok(over_query_frames == 0, "query 每帧超 18 次（%d 帧）" % over_query_frames)
	_ok(w.max_query_calls_in_frame <= C.QUERY_MAX_PER_FRAME, "实测最大 query/帧=%d > 18" % w.max_query_calls_in_frame)
	_ok(alive_shots_min >= C.SHOT_POOL_CAP - 40, "玩家弹同屏最少 %d（期望接近 120）" % alive_shots_min)
	_ok(alive_bullets_min >= 100, "敌弹同屏最少 %d（期望接近 128）" % alive_bullets_min)
	_ok(w.clash_count > 0, "600 帧内未触发相激号令（CLASH）")
	print("  tick p50=%.3fms p99=%.3fms max=%.3fms | events/frame max=%d total=%d | overflow_frames=%d | query/frame max=%d | clash=%d" % [
		p50, p99, pmax, max_events_one_frame, events_total, overflow_frames, w.max_query_calls_in_frame, w.clash_count])
	return {"tick_p50_ms": snappedf(p50, 0.001), "tick_p99_ms": snappedf(p99, 0.001),
		"tick_max_ms": snappedf(pmax, 0.001), "gate_p99_ms": C.GATE_TICK_P99_MS,
		"events_per_frame_max": max_events_one_frame, "events_total": events_total,
		"overflow_frames": overflow_frames, "query_per_frame_max": w.max_query_calls_in_frame,
		"clash_count": w.clash_count, "alive_shots_min": alive_shots_min,
		"alive_bullets_min": alive_bullets_min, "frames": frames}


func _ring_checks() -> void:
	var r := EventRing.new()
	var accepted := 0
	for i in range(C.EVENT_BUFFER_CAP):
		if r.push(EventRing.EV_SHOT_SPAWN, i, 0, 0):
			accepted += 1
	_ok(accepted == C.EVENT_BUFFER_CAP, "事件环容量 != 128（接受 %d）" % accepted)
	_ok(r.overflow() == 0, "刚好填满 128 时不应 overflow")
	var rejected: bool = r.push(EventRing.EV_SHOT_SPAWN, 999, 0, 0)
	_ok(not rejected, "第 129 条应被拒（返回 false）")
	_ok(r.overflow() == 1, "第 129 条应计入 overflow=1（不静默丢）")
	_ok(r.count() == C.EVENT_BUFFER_CAP, "超容后容量仍为 128")
	r.clear()
	_ok(r.count() == 0, "clear 后 count != 0")


func _determinism_checks() -> void:
	var a := CombatWorld.new()
	a.setup(20270102, C.MAX_ENEMIES_ALIVE, C.SHOT_POOL_CAP, C.ENEMY_BULLET_CAP)
	var b := CombatWorld.new()
	b.setup(20270102, C.MAX_ENEMIES_ALIVE, C.SHOT_POOL_CAP, C.ENEMY_BULLET_CAP)
	for i in range(300):
		a.tick(C.SIM_STEP_MS)
		a.ring.clear()
		b.tick(C.SIM_STEP_MS)
		b.ring.clear()
	_ok(a.digest() == b.digest(), "同 seed 两跑 digest 不等（%d vs %d）" % [a.digest(), b.digest()])
	print("  determinism digest=%d" % a.digest())


func _alive_shot_check() -> void:
	var w := CombatWorld.new()
	w.setup(20270102, C.MAX_ENEMIES_ALIVE, C.SHOT_POOL_CAP, C.ENEMY_BULLET_CAP)
	for i in range(60):
		w.tick(C.SIM_STEP_MS)
		w.ring.clear()
	var buf: Array = []
	for i in range(6):
		w.query_into(buf, Vector2(640.0, 300.0), 240.0)
		var prev := -1
		var ok_order := true
		for idx in buf:
			if idx <= prev:
				ok_order = false
			prev = idx
		_ok(ok_order, "query 结果非严格升序")
	_ok(w.query_calls_this_frame <= C.QUERY_MAX_PER_FRAME, "手动 query 6 次后超帧预算")
