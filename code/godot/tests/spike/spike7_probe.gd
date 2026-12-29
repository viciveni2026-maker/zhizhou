extends Node
## Spike ⑦ · 热态探针（不是功能夹具，是**标尺校准件**）
##
## 用途：跑批前先量"这台机器现在有多快"，与冷机基线比，判定 COLD / WARM / HOT。
## 为什么需要：2026-12-26 实测连续跑批后整机慢 1.84×，spike2 热态 0/3（p99 124→3489 µs）、
##            spike3 假 FAIL（1.07×）。机器不是不能测，是**没有热态判别就不能把比值当门**。
##
## 为什么在 GDScript 里测：我们真正要门住的是 **GDScript 的 ALU 吞吐**
##   （枚举 / 断言内环都是它）。用 PowerShell 或外部工具量到的是另一条路径的热状态。
##   第一版曾用 PowerShell 循环，样本 2931/2470/1314 ms（预热主导，2.2× 抖动）→ 废弃。
##
## 判定：本夹具只**记录**，判定由 tools/heat_probe.ps1 对比基线做（避免夹具持有历史状态）。

const REPS := 5
const ITERS := 10000000          # 每 rep 的整数迭代数（实测 ~100-260 ns/iter → 约 1–2.6 s/rep）
# 为什么不用 2M：2M（~0.2–0.4 s/rep）时**轮间**波动可达 1.44×（连续两次相隔 6 s：138.76 → 96.69 ns/iter），
# 短窗口压不住笔记本的提频抖动。10M × 5 rep + 取 min，才把轮间波动压到可用范围。

## 固定 workload：线性同余 + 位混合，纯 ALU，无内存/浮点，抗优化用 checksum 兜底
func _one_rep(seed_value: int) -> Dictionary:
	var h := seed_value
	var acc := 0
	var t0 := Time.get_ticks_usec()
	for i in range(ITERS):
		h = (h * 1103515245 + 12345) & 0x7FFFFFFF
		if (i & 1023) == 0:
			acc += h & 0xFF
	var us := Time.get_ticks_usec() - t0
	return {"us": us, "checksum": (h ^ acc) & 0x7FFFFFFF}

func run() -> int:
	var rep := preload("res://tests/common/report.gd").new("spike7_probe")
	print("[spike7] 热态探针：%d 次迭代 × %d rep（+1 热身）" % [ITERS, REPS])

	# 热身：首轮吃解释器缓存/页错误/JIT，直接计入会把样本拉开 1.5× 以上（已实测）→ 丢弃
	var warm := _one_rep(0xd00d)
	rep.metric("warmup_us", int(warm["us"]))

	var reps: Array = []
	var checksums: Array = []
	for i in range(REPS):
		var r := _one_rep(i + 1)
		reps.append(int(r["us"]))
		checksums.append(int(r["checksum"]))
		rep.metric("rep%d_us" % i, int(r["us"]))

	var sorted := reps.duplicate()
	sorted.sort()
	var median_us: int = int(sorted[int(sorted.size() / 2)])
	var best_us: int = int(sorted[0])
	var worst_us: int = int(sorted[sorted.size() - 1])

	rep.metric("iters", ITERS)
	rep.metric("reps", REPS)
	rep.metric("median_us", median_us)
	# 主指标用 **min**：调度干扰只会让耗时变长，降频会抬地板 → min 对干扰鲁棒、对降频敏感
	rep.metric("best_us", best_us)
	rep.metric("worst_us", worst_us)
	rep.metric("best_ns_per_iter", snappedf(float(best_us) * 1000.0 / float(ITERS), 0.01))
	rep.metric("median_ns_per_iter", snappedf(float(median_us) * 1000.0 / float(ITERS), 0.01))
	# 自稳性：本轮内 max/min。注意 10M×5 rep 下这一项天然偏大（1.3–1.7，长 rep 会攒到干扰），
	# 主指标已改用 **min**（对干扰鲁棒），所以此项只作**灾难性干扰**的兜底（> 2.0 才算不可用）。
	rep.metric("intra_spread", snappedf(float(worst_us) / maxf(float(best_us), 1.0), 0.001))
	rep.metric("build", "release" if not OS.is_debug_build() else "editor")

	# 探针永不 FAIL（它不判定项目质量）
	rep.check("probe", "5 rep 均完成", reps.size(), 5)
	rep.check("probe", "checksum 非零（workload 未被优化掉）",
		not (int(checksums[0]) == 0 and int(checksums[1]) == 0 and int(checksums[2]) == 0), true)
	var stable := float(worst_us) / maxf(float(best_us), 1.0) <= 2.0
	rep.check("probe", "本轮内无灾难性干扰（max/min ≤ 2.5）", stable, true)

	print("[spike7] best %d µs（%.2f ns/iter）、median %d µs，自稳 %.3f" % [
		best_us, float(best_us) * 1000.0 / float(ITERS), median_us,
		float(worst_us) / maxf(float(best_us), 1.0)])
	rep.summarize()
	rep.save()
	return 0


