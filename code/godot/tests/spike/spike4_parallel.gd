extends Node
## Spike ④ · S14 分片并行吞吐（ADR-005 的执行侧夹具）
##
## 回答三个问题：
##   ① 把 S14 穷举按 `lineOrdinal` 切成 N 段交给 `WorkerThreadPool`，结果能否与串行逐位一致？
##   ② 换成并行后 1,224,561 条线 × 3 条断言的墙钟能压到多少？46 条外推是否过 60 s 门？
##   ③ **并行效率为什么不是线性的**——是硬件（6 核 12 线程 + 功耗墙）还是 GDScript 每线函数调用开销？
##      → 用三组工作负载做对照，不许把「引擎开销」冒充「硬件上限」。
##
## 三组负载（同一分片/归并/计时框架，只换内环）：
##   `calls`   ：每线调 `Kernel.mix32()` 1 次 + `_tier()` 6 次 → 模拟「直接照 GDD 写」的写法
##   `inline`  ：把 mix32 与九档判定**内联**进内环（零函数调用）→ 模拟「手写内联」的写法
##   `control` ：纯整数运算，完全不碰脚本函数与内核 → **硬件并行上限的对照基线**
##   三者 digest 互不相同（内环不同），所以只做**同类横向比较**：同负载下 N 段 vs 1 段。
##   `calls` 与 `inline` 另做语义等价校验：同 ordinal 上 mix32 与档位结果必须一致。
##
## 与 Spike ③ 的关键差别（必须理解，否则会误读数据）：
##   Spike ③ 的零分配模式用**一条共享 RNG 序列**生成每条线的权重（rng.randi_range ×6）。
##   共享 RNG 是**串行依赖**——分段并行后序列就变了，所以 ③ 从原理上不能并行，它的耗时
##   也不代表真实 S14 的可并行上限。真实 S14 的每条线输入来自**枚举出的 token 串**
##   （不用 RNG、不用浮点），只由 `ordinal` 决定 → 可按 `lineOrdinal` 任意切域，
##   与 S14 §7.4 / B-14 一致。本 Spike 因此用 `Kernel.mix32(ordinal ^ SEED)` 派生每线输入。
##
## 确定性做法（对齐 S14-A01 / A11 / B-14）：
##   逐段算「可组合多项式哈希」：段内 h = (h*131 + v) & 0xFFFFFFFF，mult = 131^len；
##   归并按 `ordinal` 升序拼接：h = (h_prefix * mult_chunk + h_chunk) & 0xFFFFFFFF。
##   该哈希按定义与「串行单段」逐位相等 → 换 worker 数只改切点，不改 digest。
##   **禁止**用 Dictionary 序 / 不稳定排序 / 浮点（会破坏 byte-equal）。
##
## 跑法：<godot 或 spike_runner.exe> --headless [--path <project>] -- --suite spike4 --out-dir <dir>

const Kernel := preload("res://tests/golden/kernel_ref.gd")
const Report := preload("res://tests/common/report.gd")

const ENUM_MVP_11 := 1224561
const ASSERTIONS_MEASURED := 3
const ASSERTIONS_MATRIX := 46
const GATE_SECONDS := 60.0
const MEM_GATE_MB := 512.0
const M32 := 0xFFFFFFFF
const HASH_BASE := 131
const SEED := 20261226
const WORKER_COUNTS := [1, 2, 4, 8]
const WORKLOADS := ["control", "calls", "inline"]
const EQUIV_SAMPLES := 4096

var _slots: Array = []
var _mode := "calls"


func run() -> int:
	var rep = Report.new("spike4_parallel")
	print("[spike4] engine %s, cores %d" % [
		Engine.get_version_info().get("string", "?"), OS.get_processor_count()])

	rep.metric("lines", ENUM_MVP_11)
	rep.metric("assertions_measured", ASSERTIONS_MEASURED)
	rep.metric("assertions_matrix", ASSERTIONS_MATRIX)
	rep.metric("cpu_cores", OS.get_processor_count())
	rep.metric("mem_start_mb", snappedf(float(OS.get_static_memory_usage()) / 1048576.0, 0.01))

	# 内联 mix32 与内核 mix32 的语义等价（抽样）
	var mix_mismatch := 0
	for i in range(EQUIV_SAMPLES):
		var probe := i * 137 + 7
		if _mix32_inline(probe) != Kernel.mix32(probe):
			mix_mismatch += 1
	rep.check("equivalence", "内联 mix32 与 Kernel.mix32 一致（%d 抽样）" % EQUIV_SAMPLES,
		mix_mismatch, 0)

	# 九档判定：闭式 min(8,(e*20)/total) 与直写阈值链的等价（抽样）
	var tier_mismatch := 0
	for i in range(EQUIV_SAMPLES):
		var e := (i * 37) % 1501
		var total := 100 + ((i * 53) % 1400)
		if mini(8, (e * 20) / total) != _tier(e, total):
			tier_mismatch += 1
	rep.check("equivalence", "九档闭式与阈值链一致（%d 抽样）" % EQUIV_SAMPLES, tier_mismatch, 0)

	# ---------------- 三组负载 × 四档 worker ----------------
	var digests := {}      # workload -> {n -> digest}
	var times := {}        # workload -> {n -> us}
	var base_us := {}      # workload -> 1 worker us

	for mode in WORKLOADS:
		_mode = mode
		digests[mode] = {}
		times[mode] = {}
		for n in WORKER_COUNTS:
			var r := _run_parallel(n)
			var us: int = r["elapsed_us"]
			times[mode][n] = us
			digests[mode][n] = int(r["digest"])
			rep.metric("%s_workers_%d_s" % [mode, n], snappedf(float(us) / 1000000.0, 0.001))
			if n == 1:
				base_us[mode] = us
				rep.metric("%s_serial_s" % mode, snappedf(float(us) / 1000000.0, 0.001))
				rep.metric("%s_per_line_us" % mode,
					snappedf(float(us) / float(ENUM_MVP_11), 0.001))
			else:
				rep.metric("%s_workers_%d_speedup" % [mode, n],
					snappedf(float(base_us[mode]) / float(maxi(us, 1)), 0.01))
				rep.metric("%s_workers_%d_efficiency" % [mode, n],
					snappedf((float(base_us[mode]) / float(maxi(us, 1))) / float(n), 0.01))
			# 确定性：同一负载下换 worker 数，digest / 违规 / 覆盖线数都必须与 1 段一致
			rep.check("determinism", "%s worker=%d digest 与 1 段逐位一致" % [mode, n],
				int(r["digest"]), digests[mode][1])
			rep.check("determinism", "%s worker=%d 覆盖线数 == %d" % [mode, n, ENUM_MVP_11],
				int(r["lines"]), ENUM_MVP_11)
			rep.check("determinism", "%s worker=%d 归并段数 == %d" % [mode, n, n],
				int(r["chunks_merged"]), n)
			print("[spike4] %s worker=%d  %.3f s" % [mode, n, float(us) / 1000000.0])

	# calls 与 inline 的语义等价（最硬的一条）：全量 1,224,561 行的 digest 逐位相同
	# 两者内环不同（函数调用 vs 内联闭式），cap 档位值一致 ⇒ 逐行 v 一致 ⇒ digest 必然相等
	rep.check("equivalence", "calls 与 inline 全量 digest 逐位一致（%d 行）" % ENUM_MVP_11,
		digests["inline"][1], digests["calls"][1])
	var viol_calls: int = int(_last_viol.get("calls", -1))
	var viol_inline: int = int(_last_viol.get("inline", -2))
	rep.check("equivalence", "calls 与 inline 的违规计数一致（同 ordinal 语义）", viol_inline, viol_calls)

	# ---------------- 门限（取三组负载里最快的一档） ----------------
	var best_mode := "calls"
	var best_n := 1
	var best_us: int = int(base_us["calls"])
	for mode in WORKLOADS:
		if mode == "control":
			continue   # control 不是 S14 的真实负载，只作硬件上限对照，不参与判定
		for n in WORKER_COUNTS:
			if times[mode][n] < best_us:
				best_us = times[mode][n]
				best_mode = mode
				best_n = n

	var best_s := float(best_us) / 1000000.0
	var extrapolated := best_s * float(ASSERTIONS_MATRIX) / float(ASSERTIONS_MEASURED)
	rep.metric("best_mode", best_mode)
	rep.metric("best_workers", best_n)
	rep.metric("best_elapsed_s", snappedf(best_s, 0.001))
	rep.metric("speedup_vs_serial_calls",
		snappedf(float(base_us["calls"]) / float(maxi(best_us, 1)), 0.01))
	rep.metric("extrapolated_46_s", snappedf(extrapolated, 0.001))
	rep.metric("gate_seconds", GATE_SECONDS)
	rep.metric("gate_headroom_x", snappedf(GATE_SECONDS / maxf(extrapolated, 0.001), 0.01))
	rep.metric("control_workers_8_speedup",
		snappedf(float(base_us["control"]) / float(maxi(times["control"][8], 1)), 0.01))

	var mem_end_mb := float(OS.get_static_memory_usage()) / 1048576.0
	var mem_delta_mb := mem_end_mb - float(rep.metrics["mem_start_mb"])
	rep.metric("mem_delta_mb", snappedf(mem_delta_mb, 0.01))

	rep.check("gate", "46 断言外推 ≤ %.0f s（最佳：%s / %d worker）" % [GATE_SECONDS, best_mode, best_n],
		extrapolated <= GATE_SECONDS, true,
		"实测 %.3f s → 外推 %.3f s（%.2f× 门）" % [best_s, extrapolated, extrapolated / GATE_SECONDS])
	rep.check("gate", "并行确有收益（相对 calls 单线程 speedup > 1）",
		float(base_us["calls"]) / float(maxi(best_us, 1)) > 1.0, true,
		"speedup %.2f×" % (float(base_us["calls"]) / float(maxi(best_us, 1))))
	rep.check("gate", "峰值内存增量 ≤ %.0f MB" % MEM_GATE_MB, mem_delta_mb <= MEM_GATE_MB, true,
		"实测 %.2f MB" % mem_delta_mb)

	rep.summarize()
	rep.save({
		"note": "3 条断言实测 + 46 条线性外推；每线输入由 ordinal 派生（非共享 RNG）故可切域；不含 canonicalBytes 枚举/排序成本",
		"gate_seconds": GATE_SECONDS,
		"harness": "main_scene",
		"determinism_ref": "S14-A01 / S14-A11 / B-14",
		"adr": "ADR-005",
		"workloads": {
			"calls": "每线 Kernel.mix32 ×1 + _tier ×6",
			"inline": "同语义但内联，零函数调用",
			"control": "纯整数运算，仅作硬件并行上限对照，不参与 S14 判定",
		},
	})
	return 0 if rep.verdict() == "PASS" else 1


var _last_viol := {}


# ---------------- 分片与并行 ----------------

func _bounds(n: int, i: int) -> Array:
	return [int(ENUM_MVP_11) * i / n, int(ENUM_MVP_11) * (i + 1) / n]


func _run_parallel(n: int) -> Dictionary:
	_slots = []
	_slots.resize(n)
	var sw := Time.get_ticks_usec()
	var ids: Array = []
	for i in range(n):
		var b := _bounds(n, i)
		ids.append(WorkerThreadPool.add_task(_job.bind(i, b[0], b[1]), false, "spike4_%d" % i))
	for id in ids:
		WorkerThreadPool.wait_for_task_completion(id)
	var elapsed := Time.get_ticks_usec() - sw

	# 按 ordinal 升序归并（B-14：禁止 Dictionary 序）
	var h := 0
	var mult := 1
	var viol := 0
	var lines := 0
	for i in range(n):
		var r = _slots[i]
		h = (h * int(r[2]) + int(r[1])) & M32
		mult = (mult * int(r[2])) & M32
		viol += int(r[0])
		lines += int(r[3])
	_last_viol[_mode] = viol
	return {"elapsed_us": elapsed, "digest": h, "viol": viol, "lines": lines, "chunks_merged": n}


func _job(slot: int, lo: int, hi: int) -> void:
	match _mode:
		"calls":
			_slots[slot] = _work_calls(lo, hi)
		"inline":
			_slots[slot] = _work_inline(lo, hi)
		_:
			_slots[slot] = _work_control(lo, hi)


## 负载 `calls`：照 GDD 直写（每线 1 次内核调用 + 6 次判档调用）
@warning_ignore("integer_division")
func _work_calls(lo: int, hi: int) -> Array:
	var h := 0
	var mult := 1
	var viol := 0
	var line := lo
	while line < hi:
		var x: int = Kernel.mix32(line ^ SEED)
		var sum_w := x & 3
		var w1 := clampi((x >> 2) & 3, 0, 12 - sum_w)
		sum_w += w1
		var w2 := clampi((x >> 4) & 3, 0, 12 - sum_w)
		sum_w += w2
		var w3 := clampi((x >> 6) & 3, 0, 12 - sum_w)
		sum_w += w3
		var w4 := clampi((x >> 8) & 3, 0, 12 - sum_w)
		sum_w += w4
		var w5 := clampi((x >> 10) & 3, 0, 12 - sum_w)
		sum_w += w5

		var e0 := (x & 3) * 100
		var e1 := w1 * 100
		var e2 := w2 * 100
		var e3 := w3 * 100
		var e4 := w4 * 100
		var e5 := w5 * 100
		var total := e0 + e1 + e2 + e3 + e4 + e5
		if total <= 0:
			total = 1

		var t_sum := _tier(e0, total) + _tier(e1, total) + _tier(e2, total)
		t_sum += _tier(e3, total) + _tier(e4, total) + _tier(e5, total)
		if total > 1200:
			viol += 1

		var v := ((t_sum * 7) ^ line) & 0xFF
		h = (h * HASH_BASE + v) & M32
		mult = (mult * HASH_BASE) & M32
		line += 1
	return [viol, h, mult, hi - lo]


## 负载 `inline`：同语义，mix32 与九档判定全部内联，零函数调用
@warning_ignore("integer_division")
func _work_inline(lo: int, hi: int) -> Array:
	var h := 0
	var mult := 1
	var viol := 0
	var line := lo
	while line < hi:
		var x: int = _mix32_inline(line ^ SEED)
		var sum_w := x & 3
		var w1 := (x >> 2) & 3
		if sum_w + w1 > 12:
			w1 = 12 - sum_w
		sum_w += w1
		var w2 := (x >> 4) & 3
		if sum_w + w2 > 12:
			w2 = 12 - sum_w
		sum_w += w2
		var w3 := (x >> 6) & 3
		if sum_w + w3 > 12:
			w3 = 12 - sum_w
		sum_w += w3
		var w4 := (x >> 8) & 3
		if sum_w + w4 > 12:
			w4 = 12 - sum_w
		sum_w += w4
		var w5 := (x >> 10) & 3
		if sum_w + w5 > 12:
			w5 = 12 - sum_w
		sum_w += w5

		var e0 := (x & 3) * 100
		var e1 := w1 * 100
		var e2 := w2 * 100
		var e3 := w3 * 100
		var e4 := w4 * 100
		var e5 := w5 * 100
		var total := e0 + e1 + e2 + e3 + e4 + e5
		if total <= 0:
			total = 1

		var t0 := mini(8, (e0 * 20) / total)
		var t1 := mini(8, (e1 * 20) / total)
		var t2 := mini(8, (e2 * 20) / total)
		var t3 := mini(8, (e3 * 20) / total)
		var t4 := mini(8, (e4 * 20) / total)
		var t5 := mini(8, (e5 * 20) / total)
		if total > 1200:
			viol += 1

		var v := (((t0 + t1 + t2 + t3 + t4 + t5) * 7) ^ line) & 0xFF
		h = (h * HASH_BASE + v) & M32
		mult = (mult * HASH_BASE) & M32
		line += 1
	return [viol, h, mult, hi - lo]


## 负载 `control`：纯整数，用于测「硬件并行上限」。
## **重要**：这里刻意**不带跨行状态**（每行 v 只由 line 派生）。
##   首版曾用「段内累加器 acc += ...」，实测 worker≥2 时 digest 与串行不一致（1319543651 vs 3756987520 等）——
##   因为累加器跨行携带状态，切点一变值就变。这不是归并算法的 bug，是**负载不可切域**。
##   ADR-005 因此把「内环禁止跨线累积状态」列为 S14 的硬约束（见 S14 B-14 的同源要求）。
@warning_ignore("integer_division")
func _work_control(lo: int, hi: int) -> Array:
	var h := 0
	var mult := 1
	var line := lo
	while line < hi:
		var y := (line * 40503 + 12345) & M32
		# 内层 8 步纯整数搅拌：把单行成本拉到与 calls/inline 同量级，
		# 否则串行只有 0.26 s，线程启动开销会掩盖真实并行上限（首版就踩了）
		var k := 0
		while k < 8:
			y = ((y ^ (y >> 13)) * 40503 + k) & M32
			k += 1
		var v := (y >> 8) & 0x7F
		h = (h * HASH_BASE + v) & M32
		mult = (mult * HASH_BASE) & M32
		line += 1
	return [0, h, mult, hi - lo]


# ---------------- 内联基础件 ----------------

## 与 Kernel.mix32 **逐位等价**的副本（常量/移位必须一模一样；run() 里做抽样等价校验）
## 注：x*0x7FEB352D 在 int64 下会溢出，但 Godot 的 int 溢出是二补数环绕，
##     再 & 0xFFFFFFFF 后与 Python 侧「无限精度再取模 2^32」结果相同（黄金向量已证）。
func _mix32_inline(x: int) -> int:
	x = x & M32
	x = ((x ^ (x >> 16)) * 0x7FEB352D) & M32
	x = ((x ^ (x >> 15)) * 0x846CA68B) & M32
	x = (x ^ (x >> 16)) & M32
	return x


## 九档判定（int-only，语义同 S2 §3.1：A×100 ≥ 阈值×T；末尾值域校验）
## 注：阈值等距为 5（5,10,…,40），故等价闭式为 `min(8, (e*20)/total)` —— 内联版用它
##     （零函数调用），本函数作为「直写版」参照，run() 里做两者抽样等价校验。
func _tier(e: int, total: int) -> int:
	var hi := 0
	if e * 100 >= 5 * total:
		hi = 1
	if e * 100 >= 10 * total:
		hi = 2
	if e * 100 >= 15 * total:
		hi = 3
	if e * 100 >= 20 * total:
		hi = 4
	if e * 100 >= 25 * total:
		hi = 5
	if e * 100 >= 30 * total:
		hi = 6
	if e * 100 >= 35 * total:
		hi = 7
	if e * 100 >= 40 * total:
		hi = 8
	if hi < 0 or hi > 8:
		return -1
	if e < 0 or e > 1500:
		return -1
	return hi

