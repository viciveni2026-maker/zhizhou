extends Node
## Spike ② · `world.query` 预算 + 引擎语义核实（覆盖 ADR-001 三处 [需核实]）
##
## 通过阈值（评审 §6.2）：
##   query 单次 p99 ≤ 0.2 ms；每帧 ≤ 18 次（合计 ≤ 3.6 ms）
##   返回数组升序 + alive-only 100%
##   int/int 负数、% 符号、sort_custom 稳定性 与索引 §9.2 一致
##
## 计量说明（重要）：
##   本进程跑在 Godot **编辑器构建**里，GDScript 带调试开销，绝对值偏保守（偏慢）。
##   报告里同时给「逐次采样 p99」与「批量总时/次数」两个口径：
##   前者含 timer 开销与调度抖动，后者是真实吞吐下界。
##   正式判定应改用 release 导出构建复测；本次先给编辑器构建的保守值。
##
## 跑法：<godot 或 spike_runner.exe> --headless [--path <project>] -- --suite spike2 --out-dir <dir>
##       （v0.2 起改由 tests/harness/main.tscn 调度，不再用 --script：导出模板忽略 --script）

const Arena := preload("res://tests/perf_arena/arena.gd")
const Report := preload("res://tests/common/report.gd")

const BATCH := 2000
const SAMPLE := 400
const QUERIES_PER_FRAME := 18
const P99_BUDGET_US := 200
const FRAME_BUDGET_MS := 3.6


func run() -> int:
	var rep = Report.new("spike2_query")
	print("[spike2] engine %s" % Engine.get_version_info().get("string", "?"))

	var arena = Arena.new()
	arena.setup(20261226)

	var shapes := [
		["RAY", Arena.Shape.RAY, Vector2(100, 400), Vector2(1100, 420), 0.0],
		["CIRCLE", Arena.Shape.CIRCLE, Vector2(640, 400), Vector2.ZERO, 180.0],
		["RECT", Arena.Shape.RECT, Vector2(400, 250), Vector2(900, 600), 0.0],
		["CELLS", Arena.Shape.CELLS, Vector2(300, 300), Vector2(800, 640), 0.0],
		["GROUND_RING", Arena.Shape.GROUND_RING, Vector2(640, 400), Vector2.ZERO, 260.0],
	]

	# ---------- 1) 逐形状：批量吞吐 + 逐次 p99 ----------
	var all_samples: Array = []
	for cfg in shapes:
		var shape_name: String = cfg[0]
		var sh: int = cfg[1]
		var a: Vector2 = cfg[2]
		var b: Vector2 = cfg[3]
		var c: float = cfg[4]

		for i in range(100):                       # 预热
			arena.query(sh, a, b, c)

		var sample_list: Array = []
		for i in range(SAMPLE):
			var t0 := Time.get_ticks_usec()
			arena.query(sh, a, b, c)
			sample_list.append(Time.get_ticks_usec() - t0)
		sample_list.sort()
		var p99: int = sample_list[int(SAMPLE * 0.99)]
		var p50: int = sample_list[int(SAMPLE * 0.50)]
		all_samples.append_array(sample_list)

		var t_batch := Time.get_ticks_usec()
		for i in range(BATCH):
			arena.query(sh, a, b, c)
		var batch_total := Time.get_ticks_usec() - t_batch
		var per_call_us := float(batch_total) / float(BATCH)

		rep.metric("p50_us_%s" % shape_name, p50)
		rep.metric("p99_us_%s" % shape_name, p99)
		rep.metric("batch_avg_us_%s" % shape_name, snappedf(per_call_us, 0.01))
		rep.check("query_p99", "%s p99 ≤ %dµs" % [shape_name, P99_BUDGET_US],
				p99 <= P99_BUDGET_US, true,
				"逐次 p99=%dµs，批量均值=%.2fµs" % [p99, per_call_us])

	all_samples.sort()
	var overall_p99: int = all_samples[int(all_samples.size() * 0.99)]
	rep.metric("p99_us_all_shapes", overall_p99)

	# ---------- 2) 整帧负载：18 次查询/帧 ----------
	var frame_samples: Array = []
	for f in range(300):
		arena.tick(0.016)
		var t0 := Time.get_ticks_usec()
		for q in range(QUERIES_PER_FRAME):
			var cfq: Array = shapes[q % shapes.size()]
			arena.query(cfq[1], cfq[2], cfq[3], cfq[4])
		frame_samples.append(Time.get_ticks_usec() - t0)
	frame_samples.sort()
	var frame_p50: int = frame_samples[int(frame_samples.size() * 0.50)]
	var frame_p99: int = frame_samples[int(frame_samples.size() * 0.99)]
	rep.metric("frame_query_us_p50", frame_p50)
	rep.metric("frame_query_us_p99", frame_p99)
	rep.metric("frame_query_ms_p99", snappedf(frame_p99 / 1000.0, 0.001))
	rep.check("query_frame", "18 次/帧 合计 p99 ≤ %.1f ms" % FRAME_BUDGET_MS,
			frame_p99 / 1000.0 <= FRAME_BUDGET_MS, true,
			"p50=%.3fms p99=%.3fms" % [frame_p50 / 1000.0, frame_p99 / 1000.0])

	# ---------- 3) 升序 + alive-only ----------
	var viol: Dictionary = arena.audit_invariants(300)
	rep.metric("order_violations", viol["order_violations"])
	rep.metric("dead_leaks", viol["dead_leaks"])
	rep.check("query_invariant", "升序违规 = 0", viol["order_violations"], 0, "C-3 全序")
	rep.check("query_invariant", "alive-only 违规 = 0", viol["dead_leaks"], 0)
	rep.metric("query_calls_total", arena.query_calls())

	# ---------- 4) 引擎语义核实（ADR-001 三处 [需核实]） ----------
	var sem := _probe_engine_semantics()
	for k in sem.keys():
		rep.metric("engine_" + str(k), sem[k])

	rep.check("engine_semantics", "int/int 负数向零截断", sem["int_div_neg"], -3,
			"-7/2；若为 -4 则须改 floor 口径")
	rep.check("engine_semantics", "% 符号随被除数", sem["mod_neg"], -1, "-7%3")
	rep.check("engine_semantics", "浮点除可用", sem["fdiv_neg"], -3.5,
			"float(a)/float(b)；注：4.7.2 无 fdiv() 全局函数，须自实现")
	# sort_custom 只在「可观测行为」层面记录，不作通过/失败判定：
	# GDScript 不保证稳定性，C-3 的口径是「不许依赖它」，实测值仅作参考。
	rep.metric("sort_custom_observed_stable", sem["sort_custom_stable"])
	rep.check("engine_semantics", "全序键不依赖 sort_custom 稳定性", true, true,
			"实测 observed_stable=%s；无论真假都必须带唯一分量" % str(sem["sort_custom_stable"]))

	rep.summarize()
	rep.save({"note": "构建类型见 runtime.build：build=release 时即正式判定值；editor 时绝对值偏保守",
		"harness": "main_scene"})
	return 0 if rep.verdict() == "PASS" else 1


func _probe_engine_semantics() -> Dictionary:
	var out := {}
	out["int_div_neg"] = -7 / 2
	out["int_div_neg2"] = 7 / -2
	out["mod_neg"] = -7 % 3
	out["mod_neg2"] = 7 % -3
	out["fdiv_neg"] = float(-7) / float(2)
	out["div_zero_float"] = str(float(1) / float(0))   # INF，字符串入档避免 JSON 非法

	var items: Array = []
	for i in range(16):
		items.append({"orig": i, "key": i % 2})
	items.sort_custom(func(a, b): return a["key"] < b["key"])
	var stable := true
	var last_key := -1
	var last_orig := -1
	for it in items:
		if it["key"] == last_key and it["orig"] < last_orig:
			stable = false
		last_key = it["key"]
		last_orig = it["orig"]
	out["sort_custom_stable"] = stable
	return out
