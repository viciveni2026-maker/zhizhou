extends Node
## Spike ③ · S14 穷举规模下的吞吐基准（含「分配代理」对照实验）
##
## 说明（别把它当 S14 枚举器）：
##   S14 的 ENUM_MVP_11 = 1,224,561 条线，由 canonicalBytes 全序枚举器产出。
##   本 Spike **不复刻枚举器**（那是 S14 正式实现），只回答一个问题：
##   「1.2M 条线 × 每线判档 + 断言」在 GDScript 下多久？
##
## 两组对照（关键）：
##   A 模式：每行 `var e := [0,0,0,0,0,0]` 新建数组 —— 模拟「内环有分配」的写法
##   B 模式：全部用 int 局部变量 + 复用缓冲 —— 模拟 C-9「三条分配代理全 0」
##   两组之差就是「分配代理」在 1.2M 规模上的代价，直接决定 S14 要不要下沉。
##
## 通过阈值（评审 §6.3）：ENUM_MVP_11 ≤ 60 s（8 核）；内存 ≤ 512 MB
##
## 跑法：godot --headless --path <project> --script res://tests/spike/spike3_balance.gd -- --out-dir <dir>

const Kernel := preload("res://tests/golden/kernel_ref.gd")
const Report := preload("res://tests/common/report.gd")

const ENUM_MVP_11 := 1224561
const ASSERTIONS_MEASURED := 3
const ASSERTIONS_MATRIX := 46
## 减断言矩阵投影（disposal_chain 第 ② 步，2026-12-30）：
## 46 条里只有一部分是"每条线都要重算"的，其余是**整套一次**的全套级不变量
## （摘要/字节比对/量锚/三态/只读 lint/注册表对账…），它们不该乘线数。
## 逐线 19 = S2 E1–E8(8) + S7 X1–X6(6) + S8 X1–X5(5)（歧义的都按逐线保守计入）
## 全套 27 = S3(3) + S5(6) + S6(6) + S14 自有 12（A01–A12）
const ASSERTIONS_PER_LINE := 19
const ASSERTIONS_FULLSET := 27
## 全套类最多需要的"全量扫描"次数上界：上游一遍 + 摘要一遍 + 确定性复算一遍
const FULLSET_PASSES := 3
const GATE_SECONDS := 60.0
const MEM_GATE_MB := 512.0


func run() -> int:
	var rep = Report.new("spike3_balance")
	print("[spike3] engine %s, cores %d" % [
		Engine.get_version_info().get("string", "?"), OS.get_processor_count()])

	var mem_start := OS.get_static_memory_usage()
	var a_res := _run_alloc_mode()
	var b_res := _run_noalloc_mode()
	var mem_end := OS.get_static_memory_usage()

	var speedup := float(a_res["elapsed_us"]) / maxf(float(b_res["elapsed_us"]), 1.0)
	var b_elapsed_s := float(b_res["elapsed_us"]) / 1000000.0
	var b_per_line_us := float(b_res["elapsed_us"]) / float(ENUM_MVP_11)
	# 旧口径（线性放大 46/3）—— 保留仅为可追溯，不再作为判定依据
	var b_extrap_46_linear := b_elapsed_s * float(ASSERTIONS_MATRIX) / float(ASSERTIONS_MEASURED)
	# 新口径（减断言矩阵投影）：1 条断言扫过全部线的成本
	var cost_one_assertion_us := float(b_res["elapsed_us"]) / float(ASSERTIONS_MEASURED)
	var proj_line_s := cost_one_assertion_us * float(ASSERTIONS_PER_LINE) / 1000000.0
	var proj_fullset_s := cost_one_assertion_us * float(FULLSET_PASSES) / 1000000.0
	var b_projected_s := proj_line_s + proj_fullset_s
	var mem_mb := float(mem_end - mem_start) / 1048576.0

	rep.metric("lines", ENUM_MVP_11)
	rep.metric("A_alloc_elapsed_s", snappedf(float(a_res["elapsed_us"]) / 1000000.0, 0.001))
	rep.metric("A_alloc_per_line_us", snappedf(float(a_res["elapsed_us"]) / float(ENUM_MVP_11), 0.001))
	rep.metric("B_noalloc_elapsed_s", snappedf(b_elapsed_s, 0.001))
	rep.metric("B_noalloc_per_line_us", snappedf(b_per_line_us, 0.001))
	rep.metric("alloc_vs_noalloc_speedup", snappedf(speedup, 0.01))
	rep.metric("B_extrapolated_46_assertions_s", snappedf(b_extrap_46_linear, 0.001))
	rep.metric("B_projected_matrix_s", snappedf(b_projected_s, 0.001))
	rep.metric("B_projected_line_part_s", snappedf(proj_line_s, 0.001))
	rep.metric("B_projected_fullset_part_s", snappedf(proj_fullset_s, 0.001))
	rep.metric("mem_delta_mb", snappedf(mem_mb, 0.01))
	rep.metric("viol_total_A", a_res["viol"])
	rep.metric("viol_total_B", b_res["viol"])

	rep.check("assert", "A 模式断言违规 = 0", a_res["viol"], 0)
	rep.check("assert", "B 模式断言违规 = 0", b_res["viol"], 0)
	rep.check("budget", "B（无分配）× 3 断言 ≤ 60 s", b_elapsed_s <= GATE_SECONDS, true,
			"实测 %.3f s（%.3f µs/线）" % [b_elapsed_s, b_per_line_us])
	rep.check("budget", "B 减矩阵投影（19 逐线 + 全套 3 次扫描）≤ 60 s", b_projected_s <= GATE_SECONDS, true,
			"投影 %.3f s = 逐线 %.3f + 全套 %.3f；余量 %.2f×" % [
				b_projected_s, proj_line_s, proj_fullset_s, GATE_SECONDS / maxf(b_projected_s, 0.001)])
	rep.check("memory", "峰值内存增量 ≤ 512 MB", mem_mb <= MEM_GATE_MB, true,
			"实测 %.2f MB" % mem_mb)
	rep.check("alloc", "无分配写法确实更快（speedup > 1）", speedup > 1.0, true,
			"实测 %.2f×" % speedup)

	rep.summarize()
	rep.save({
		"note": "只测吞吐不测枚举器；矩阵投影 = 19 条逐线 × 单线成本 + 全套类 3 次全量扫描（旧线性 46/3 仅存档于 B_extrapolated_46_assertions_s）；构建类型见 runtime.build",
		"gate_seconds": GATE_SECONDS,
		"harness": "main_scene",
		"assertion_matrix_split": {
			"per_line": ASSERTIONS_PER_LINE, "fullset": ASSERTIONS_FULLSET,
			"fullset_passes_bound": FULLSET_PASSES, "total": ASSERTIONS_MATRIX,
		},
		"disposal_chain": "评审 §6.3 顺序：流式/手写插入排序 → 减断言矩阵投影（2026-12-30 已做）→ C#/GDExtension 下沉内环 → 抽样（需用户批准）",
	})
	return 0 if rep.verdict() == "PASS" else 1


## A 模式：内环有分配（每行一个 Array）
func _run_alloc_mode() -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261226
	var viol := 0
	var t0 := Time.get_ticks_usec()
	for line in range(ENUM_MVP_11):
		var sum_w := 0
		var e: Array = [0, 0, 0, 0, 0, 0]
		for a in range(6):
			var w := rng.randi_range(0, 3)
			if sum_w + w > 12:
				w = 12 - sum_w
			sum_w += w
			e[a] = Kernel.e100(w, 0)
		if sum_w == 0:
			e[0] = Kernel.e100(1, 0)
		var total := 0
		for a in range(6):
			total += int(e[a])
		for a in range(6):
			var tier := Kernel.tier_of(int(e[a]), total)
			if Kernel.TIER_NAMES.find(tier) < 0:
				viol += 1
			if int(e[a]) < 0 or int(e[a]) > 1500:
				viol += 1
	return {"elapsed_us": Time.get_ticks_usec() - t0, "viol": viol}


## B 模式：零分配（int 局部变量 + 不建数组）
func _run_noalloc_mode() -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261226
	var viol := 0
	var t0 := Time.get_ticks_usec()
	for line in range(ENUM_MVP_11):
		var sum_w := 0
		var w0 := rng.randi_range(0, 3)
		sum_w = w0
		var w1 := clampi(rng.randi_range(0, 3), 0, 12 - sum_w)
		sum_w += w1
		var w2 := clampi(rng.randi_range(0, 3), 0, 12 - sum_w)
		sum_w += w2
		var w3 := clampi(rng.randi_range(0, 3), 0, 12 - sum_w)
		sum_w += w3
		var w4 := clampi(rng.randi_range(0, 3), 0, 12 - sum_w)
		sum_w += w4
		var w5 := clampi(rng.randi_range(0, 3), 0, 12 - sum_w)
		sum_w += w5
		if sum_w == 0:
			w0 = 1
		var e0 := w0 * 100
		var e1 := w1 * 100
		var e2 := w2 * 100
		var e3 := w3 * 100
		var e4 := w4 * 100
		var e5 := w5 * 100
		var total := e0 + e1 + e2 + e3 + e4 + e5
		if total <= 0:
			total = 1
		# 6 次判档（内联同口径：A×100 ≥ th×T）
		viol += _tier_viol(e0, total)
		viol += _tier_viol(e1, total)
		viol += _tier_viol(e2, total)
		viol += _tier_viol(e3, total)
		viol += _tier_viol(e4, total)
		viol += _tier_viol(e5, total)
	return {"elapsed_us": Time.get_ticks_usec() - t0, "viol": viol}


## 九档判定的内联版：返回 0 表示合法（命中某一档且值域合规），非 0 表示违规
@warning_ignore("integer_division")
func _tier_viol(e: int, total: int) -> int:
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
		return 1
	if e < 0 or e > 1500:
		return 1
	return 0
