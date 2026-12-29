extends Node
## Spike ⑤ · S14 **真实枚举器**口径（ADR-005 V4 的兑现夹具）
##
## 与 spike3/spike4 的区别（这两者都是"代理"）：
##   spike3 = 1.2M 行 × 3 条合成断言，不含 canonicalBytes 与排序成本
##   spike4 = 分片并行吞吐，负载是合成的每线哈希
##   spike5 = **真枚举**（§5.1 的符号序列 + Σw≤12 剪枝 + (len,ordinal) 全序）
##            + **真序列化**（§5.2 的 canonicalBytes：u16 attrIdx / u8 weight / u8 modCount / 0xFF）
##            + **真摘要**（sha256，与 Python 参考实现逐字节相等）
##
## 回答的问题：
##   ① 4 套枚举集规模能否**精确复现** GDD §4.2 表（11/121/1331/14641/137926/1070531 等）？
##   ② GDScript 的 canonicalBytes 字节流能否与 Python 参考实现 **sha256 完全一致**？
##   ③ 按 `lineOrdinal` 连续分片并行后，digest 是否与串行逐位一致（含"遍历起点反序"）？
##   ④ 真实口径下 ENUM_MVP_11 的枚举+序列化+哈希要多久？门（60 s）还剩多少给 46 条断言？
##
## 跑法（editor）：
##   Godot_v4.7.2-stable_win64_console.exe --headless --path code\godot -- --suite spike5 --out-dir production\spike_results
## 跑法（release）：pwsh -File code\godot\tools\run_spikes_release.ps1 -Only spike5

const CAP := 12                # totalCost ≤ 12
const MAX_LEN := 6
const M32 := 0xFFFFFFFF

## Python 参考实现（code/rule_kernel/enum_ref.py）算出的基准值，GDScript 侧必须完全一致
const PY_DIGEST := "e3ee3ffea3c7d660bf4558e2358f8db9aade45ee1a85f65a166aa32ed3768766"
const PY_BYTES := 29927065

## GDD §4.2 表（字面）+ 符号集定义
## 属性序：火0 金1 木2 土3 水4 虚5（S14 只定字节布局，未定 attrIdx 编号来源 → 已登记口径缺口）
const GDD_MVP_11 := [11, 121, 1331, 14641, 137926, 1070531]
const GDD_5ATTR_15 := [15, 225, 3375, 50625, 693750, 6796875]
const GDD_V1W2_16 := [16, 256, 4096, 65536, 966076, 10066686]
const GDD_6ATTR_18 := [18, 324, 5832, 104976, 1726272, 20295360]

const ATTRS5 := [0, 1, 2, 3, 4]   # 火金木土水
const ATTR_VOID := 5

var _rep: RefCounted = null

## 并行分片：每片 = 一个 (长度 L, 首符 f) 的 chunk；chunk 内 ordinal 连续
var _chunks: Array = []          # [{L, first, count, bytes, off}]
var _slots: Array = []           # 并行时每 worker 一个 {chunk_idx: PackedByteArray}
var _assign: Array = []          # 每 worker 分到的 chunk 下标列表（按字节贪心均衡）

# ---------------------------------------------------------------- 符号集
func _symbols(set_id: String) -> Array:
	var s: Array = []
	match set_id:
		"ENUM_MVP_11":
			for a in ATTRS5:
				s.append(Vector2i(a, 1))
				s.append(Vector2i(a, 3))
			s.append(Vector2i(ATTR_VOID, 2))
		"ENUM_5ATTR_15":
			for a in ATTRS5:
				for w in [1, 2, 3]:
					s.append(Vector2i(a, w))
		"ENUM_V1W2_16":
			for a in ATTRS5:
				for w in [1, 2, 3]:
					s.append(Vector2i(a, w))
			s.append(Vector2i(ATTR_VOID, 2))
		"ENUM_6ATTR_18":
			for a in [0, 1, 2, 3, 4, 5]:
				for w in [1, 2, 3]:
					s.append(Vector2i(a, w))
	# §5.1：符号表按 (attrIdx 升序, weight 升序)
	s.sort_custom(func(x: Vector2i, y: Vector2i) -> bool:
		if x.x != y.x:
			return x.x < y.x
		return x.y < y.y)
	return s

# ---------------------------------------------------------------- 计数（DP，精确）
## suf[rem][cost] = 还能放 rem 个位置、当前已花 cost 时的可行补全数
func _suf_table(syms: Array) -> Array:
	var suf: Array = []
	for r in range(MAX_LEN + 1):
		var row := PackedInt64Array()
		row.resize(CAP + 1)
		suf.append(row)
	for c in range(CAP + 1):
		suf[0][c] = 1
	for r in range(1, MAX_LEN + 1):
		for c in range(CAP + 1):
			var acc := 0
			for s in syms:
				var nc: int = c + int(s.y)
				if nc <= CAP:
					acc += int(suf[r - 1][nc])
			suf[r][c] = acc
	return suf

func _counts_by_len(syms: Array) -> Array:
	var suf := _suf_table(syms)
	var out: Array = []
	for L in range(1, MAX_LEN + 1):
		var n := 0
		for s in syms:
			n += int(suf[L - 1][int(s.y)])
		out.append(n)
	return out

# ---------------------------------------------------------------- 序列化（§5.2）
class ChunkBuilder:
	var buf: PackedByteArray
	var o: int = 0
	var lines: int = 0
	var L: int = 0
	var ns: int = 0
	var wa: PackedInt32Array
	var ww: PackedInt32Array
	var idx: PackedInt32Array
	var cap: int = 12

	func setup(p_L: int, syms: Array, p_cap: int) -> void:
		L = p_L
		cap = p_cap
		ns = syms.size()
		wa = PackedInt32Array()
		ww = PackedInt32Array()
		wa.resize(ns)
		ww.resize(ns)
		for i in range(ns):
			wa[i] = int(syms[i].x)
			ww[i] = int(syms[i].y)
		idx.resize(L)
		buf = PackedByteArray()

	func build(first: int, nbytes: int) -> int:
		if buf.size() != nbytes:
			buf.resize(nbytes)
		o = 0
		lines = 0
		idx[0] = first
		_dfs(1, ww[first])
		return lines

	func _dfs(pos: int, cost: int) -> void:
		if pos == L:
			# 一条线的字节流：每爻 u16 attrIdx + u8 weight + u8 modCount(0)，线末 0xFF
			var p := o
			for k in range(L):
				var i := idx[k]
				buf.encode_u16(p, wa[i])
				buf.encode_u8(p + 2, ww[i])
				buf.encode_u8(p + 3, 0)
				p += 4
			buf.encode_u8(p, 0xFF)
			o = p + 1
			lines += 1
			return
		for i in range(ns):
			var nc := cost + ww[i]
			if nc <= cap:
				idx[pos] = i
				_dfs(pos + 1, nc)

# ---------------------------------------------------------------- chunk 规划
func _plan_chunks(syms: Array) -> void:
	_chunks = []
	var suf := _suf_table(syms)
	var off := 0
	for L in range(1, MAX_LEN + 1):
		for f in range(syms.size()):
			var cnt := int(suf[L - 1][int(syms[f].y)])
			if cnt <= 0:
				continue
			var nbytes := cnt * (4 * L + 1)
			_chunks.append({
				"L": L, "first": f, "count": cnt, "bytes": nbytes, "off": off,
			})
			off += nbytes

func _chunk_total_bytes() -> int:
	var t := 0
	for c in _chunks:
		t += int(c["bytes"])
	return t

func _chunk_total_lines() -> int:
	var t := 0
	for c in _chunks:
		t += int(c["count"])
	return t

## 按字节贪心均衡（LPT）：大 chunk 先分给当前负载最小的 worker。
## 分片**不要求连续**——归并靠主线程按 chunk 下标（即 ordinal 序）重排，故不影响正确性。
func _balance(w: int) -> void:
	_assign = []
	for i in range(w):
		_assign.append([])
	var load := PackedInt64Array()
	load.resize(w)
	var order: Array = []
	for i in range(_chunks.size()):
		order.append(i)
	order.sort_custom(func(a: int, b: int) -> bool:
		return int(_chunks[a]["bytes"]) > int(_chunks[b]["bytes"]))
	for ci in order:
		var best := 0
		for k in range(1, w):
			if load[k] < load[best]:
				best = k
		_assign[best].append(ci)
		load[best] += int(_chunks[ci]["bytes"])

# ---------------------------------------------------------------- 三种构建方式
## 串行：单线程按 ordinal 序一路 append 进同一条大缓冲（append_array 是 C++ memcpy，不逐字节循环）
func _build_serial(syms: Array) -> Dictionary:
	var big := PackedByteArray()
	big.resize(0)
	var b := ChunkBuilder.new()
	var sw := Time.get_ticks_usec()
	for c in _chunks:
		b.setup(int(c["L"]), syms, CAP)
		var n := b.build(int(c["first"]), int(c["bytes"]))
		if n != int(c["count"]):
			return {"err": "chunk count mismatch: got %d want %d" % [n, int(c["count"])]}
		big.append_array(b.buf)
	var enum_us := Time.get_ticks_usec() - sw
	return {"big": big, "enum_us": enum_us}

## 遍历起点反序：chunk 顺序倒着跑（每片独立缓冲），但**归并仍按 ordinal 序** → 结果必须 byte-equal
## 这是 A01「遍历起点 [0..5] vs [5..0]」在枚举器上的等价检验：生成序无关，归并序有定
func _build_reversed(syms: Array) -> Dictionary:
	var parts: Array = []
	parts.resize(_chunks.size())
	var b := ChunkBuilder.new()
	var sw := Time.get_ticks_usec()
	for k in range(_chunks.size() - 1, -1, -1):
		var c = _chunks[k]
		b.setup(int(c["L"]), syms, CAP)
		b.build(int(c["first"]), int(c["bytes"]))
		parts[k] = b.buf.duplicate()
	var big := PackedByteArray()
	big.resize(0)
	for k in range(_chunks.size()):
		big.append_array(parts[k])
	var us := Time.get_ticks_usec() - sw
	return {"big": big, "enum_us": us}

## 并行：按字节均衡分片；每 worker 只写自己的 slot（互不重叠），主线程按 ordinal 序归并
func _build_parallel(syms: Array, w: int) -> Dictionary:
	_balance(w)
	_slots = []
	_slots.resize(w)
	for i in range(w):
		_slots[i] = {}
	var sw := Time.get_ticks_usec()
	var ids: Array = []
	for k in range(w):
		ids.append(WorkerThreadPool.add_task(_job.bind(k, syms), false, "spike5_w%d" % k))
	for id in ids:
		WorkerThreadPool.wait_for_task_completion(id)
	var enum_us := Time.get_ticks_usec() - sw

	# 归并：严格按 chunk 下标（= ordinal 全序）拼接，禁止依赖 worker 完成序
	var big := PackedByteArray()
	big.resize(0)
	var owner := PackedInt32Array()
	owner.resize(_chunks.size())
	for k in range(w):
		for ci in _assign[k]:
			owner[ci] = k
	var ok := true
	for ci in range(_chunks.size()):
		var m = _slots[owner[ci]]
		if not m.has(ci):
			ok = false
			continue
		var part: PackedByteArray = m[ci]
		big.append_array(part)
	return {"big": big, "enum_us": enum_us, "complete": ok}

func _job(k: int, syms: Array) -> void:
	var m: Dictionary = {}
	var b := ChunkBuilder.new()
	for ci in _assign[k]:
		var c = _chunks[ci]
		b.setup(int(c["L"]), syms, CAP)
		b.build(int(c["first"]), int(c["bytes"]))
		var part := PackedByteArray()
		part.resize(int(c["bytes"]))
		part = b.buf.duplicate()
		m[ci] = part
	_slots[k] = m

# ---------------------------------------------------------------- 摘要
func _sha256_hex(data: PackedByteArray) -> String:
	var ctx := HashingContext.new()
	var err := ctx.start(HashingContext.HASH_SHA256)
	if err != OK:
		return "ERR_START"
	ctx.update(data)
	var d := ctx.finish()
	return d.hex_encode()

# ---------------------------------------------------------------- 入口
func run() -> int:
	var rep := preload("res://tests/common/report.gd").new("spike5_enumerator")
	_rep = rep
	print("[spike5] S14 真实枚举器口径")

	# ① 4 套规模：精确复现 GDD §4.2
	var sets := ["ENUM_MVP_11", "ENUM_5ATTR_15", "ENUM_V1W2_16", "ENUM_6ATTR_18"]
	var gdd := [GDD_MVP_11, GDD_5ATTR_15, GDD_V1W2_16, GDD_6ATTR_18]
	for i in range(sets.size()):
		var syms := _symbols(sets[i])
		var per := _counts_by_len(syms)
		var total := 0
		for v in per:
			total += int(v)
		var g: Array = gdd[i]
		var g_total := 0
		for v in g:
			g_total += int(v)
		rep.check("set_scale", "%s 逐线长计数 == GDD §4.2" % sets[i], per, g)
		rep.check("set_scale", "%s 合计 == GDD" % sets[i], total, g_total)
		rep.metric("%s_per_len" % sets[i], per)
		rep.metric("%s_total" % sets[i], total)

	# ② ENUM_MVP_11 真枚举 + 序列化
	var syms_mvp := _symbols("ENUM_MVP_11")
	_plan_chunks(syms_mvp)
	rep.check("chunk", "chunk 数 == Σ 长度档 × 符号数（无空档剔除后）", _chunks.size(), 66)
	rep.check("chunk", "chunk 覆盖线数 == 1,224,561", _chunk_total_lines(), int(GDD_MVP_11[5]) + int(GDD_MVP_11[4]) + int(GDD_MVP_11[3]) + int(GDD_MVP_11[2]) + int(GDD_MVP_11[1]) + int(GDD_MVP_11[0]))
	rep.check("chunk", "chunk 总字节 == Python 基准 %d" % PY_BYTES, _chunk_total_bytes(), PY_BYTES)

	var mem0 := OS.get_static_memory_usage()

	# 串行
	var ser := _build_serial(syms_mvp)
	if ser.has("err"):
		rep.check("serial", "串行构建完成", str(ser["err"]), "ok")
		rep.summarize()
		rep.save()
		return 1
	var big: PackedByteArray = ser["big"]
	var t_hash := Time.get_ticks_usec()
	var d_serial := _sha256_hex(big)
	var hash_us := Time.get_ticks_usec() - t_hash
	var enum_us := int(ser["enum_us"])

	rep.check("serial", "字节流长度 == 29,927,065", big.size(), PY_BYTES)
	rep.check("digest", "串行 digest == Python 参考实现", d_serial, PY_DIGEST)

	# 逐字节抽查（与 enum_ref.py 输出对照）
	var samples := [
		{"ord": 0, "hex": "00000100ff"},
		{"ord": 1, "hex": "00000300ff"},
		{"ord": 2, "hex": "01000100ff"},
	]
	for s in samples:
		var off := int(s["ord"]) * 5
		var got := big.slice(off, off + 5).hex_encode()
		rep.check("bytes", "ordinal=%d 字节 == Python" % int(s["ord"]), got, str(s["hex"]))
	var tail_hex := big.slice(big.size() - 25, big.size()).hex_encode()
	rep.check("bytes", "末条（ordinal=1,224,560）字节 == Python", tail_hex,
		"050002000500020005000200050002000500020005000200ff")

	# 遍历起点反序
	var rev := _build_reversed(syms_mvp)
	var d_rev := _sha256_hex(rev["big"])
	rep.check("determinism", "遍历起点反序（chunk 倒序）digest == 串行", d_rev, d_serial)

	# 并行 1/2/4/8
	var wctx := [1, 2, 4, 8]
	var results: Array = []
	for w in wctx:
		var pr := _build_parallel(syms_mvp, int(w))
		var d := _sha256_hex(pr["big"])
		rep.check("parallel", "worker=%d digest == 串行（byte-equal）" % int(w), d, d_serial)
		rep.check("parallel", "worker=%d 分片覆盖完整" % int(w), bool(pr.get("complete", false)), true)
		rep.metric("enum_w%d_s" % int(w), snappedf(float(int(pr["enum_us"])) / 1000000.0, 0.001))
		results.append({"w": int(w), "us": int(pr["enum_us"]), "digest": d})
		pr["big"] = PackedByteArray()   # 及时释放，避免 4 轮 ×28.5MB 叠在峰值

	var mem1 := OS.get_static_memory_usage()
	var mem_mb := float(mem1 - mem0) / 1048576.0

	# ③ 度量
	var enum_s := float(enum_us) / 1000000.0
	var total_s := float(enum_us + hash_us) / 1000000.0
	rep.metric("lines", int(GDD_MVP_11[5]) + int(GDD_MVP_11[4]) + int(GDD_MVP_11[3]) + int(GDD_MVP_11[2]) + int(GDD_MVP_11[1]) + int(GDD_MVP_11[0]))
	rep.metric("bytes_total", big.size())
	rep.metric("enum_serial_s", snappedf(enum_s, 0.001))
	rep.metric("hash_serial_s", snappedf(float(hash_us) / 1000000.0, 0.001))
	rep.metric("serial_total_s", snappedf(total_s, 0.001))
	rep.metric("per_line_us_serial", snappedf(enum_s * 1000000.0 / float(rep.metrics["lines"]), 0.001))
	rep.metric("digest_serial", d_serial)
	rep.metric("mem_delta_mb", snappedf(mem_mb, 0.01))
	rep.metric("gate_seconds", 60)

	# 最佳并行档
	var best: Dictionary = results[0]
	for r in results:
		if int(r["us"]) < int(best["us"]):
			best = r
	var par_s := float(int(best["us"])) / 1000000.0
	rep.metric("best_workers", int(best["w"]))
	rep.metric("best_enum_s", snappedf(par_s, 0.001))
	rep.metric("best_total_s", snappedf(par_s + float(hash_us) / 1000000.0, 0.001))
	rep.metric("speedup_vs_serial_enum", snappedf(enum_s / maxf(par_s, 0.000001), 0.01))

	rep.check("budget", "峰值内存增量 ≤ 512 MB", snappedf(mem_mb, 0.1) <= 512.0, true)

	print("[spike5] 串行枚举 %.3f s、哈希 %.3f s、并行最佳 %d worker %.3f s" % [enum_s, float(hash_us) / 1000000.0, int(best["w"]), par_s])
	rep.summarize()
	rep.save()
	return 0 if rep.verdict() == "PASS" else 1
