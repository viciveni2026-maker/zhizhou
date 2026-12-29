extends Node
## 黄金向量对照测试：把 Python 参考内核产出的 94 条「函数名 + 参数 + 期望值」
## 逐条喂给 GDScript 实现，任何一条不一致都红。
##
## 跑法（编辑器构建与导出 release 构建同一条入口）：
##   <godot 或 spike_runner.exe> --headless [--path <project>] -- --suite golden --out-dir <dir>
## 入口约定（v0.2）：主场景 res://tests/harness/main.tscn 的 runner 实例化本脚本，
## 调用 run()，以返回码决定进程退出码。之所以不再用 `--script`：
## 导出模板会忽略 --script 且不报错，release 复测必须走主场景。
## 依赖：tests/golden/golden_vectors.json（由 code/rule_kernel/run_golden.py 产出并拷贝）

const Kernel := preload("res://tests/golden/kernel_ref.gd")
const Report := preload("res://tests/common/report.gd")

const VECTORS_PATH := "res://tests/golden/golden_vectors.json"


func run() -> int:
	var rep: RefCounted = Report.new("golden_vectors_gd")
	print("[golden] engine %s" % Engine.get_version_info().get("string", "?"))

	if not FileAccess.file_exists(VECTORS_PATH):
		printerr("[golden] 缺少向量文件：%s（先跑 code/rule_kernel/run_golden.py 并拷贝）" % VECTORS_PATH)
		return 2

	var text := FileAccess.get_file_as_string(VECTORS_PATH)
	var parsed = JSON.parse_string(text)
	if parsed == null or not parsed is Dictionary or not parsed.has("calls"):
		printerr("[golden] 向量文件解析失败或缺 calls 段")
		return 2

	var calls: Array = parsed["calls"]
	rep.metric("vector_source_version", parsed.get("meta", {}).get("version", "?"))
	rep.metric("vector_calls", calls.size())

	var groups_seen := {}
	for call in calls:
		var fn: String = call["fn"]
		var args: Array = call["args"]
		var expected = call["expected"]
		var actual = _dispatch(fn, args)
		groups_seen[fn] = int(groups_seen.get(fn, 0)) + 1
		rep.check(fn, "%s(%s)" % [fn, _sig(args)], actual, expected)

	var keys := groups_seen.keys()
	keys.sort()
	for k in keys:
		rep.metric("cases_" + str(k), groups_seen[k])

	rep.summarize()
	rep.save({"vectors_path": VECTORS_PATH, "harness": "main_scene"})
	return 0 if rep.verdict() == "PASS" else 1


func _sig(args: Array) -> String:
	var parts: Array = []
	for a in args:
		parts.append(str(a))
	var s := ",".join(parts)
	if s.length() > 46:
		s = s.substr(0, 43) + "..."
	return s


func _dispatch(fn: String, args: Array):
	match fn:
		"virtual_seed_for":
			return Kernel.virtual_seed_for(int(args[0]), str(args[1]))
		"virtual_factor_ppm":
			return Kernel.virtual_factor_ppm(int(args[0]), int(args[1]))
		"wave_budget":
			return Kernel.wave_budget(int(args[0]), int(args[1]), bool(args[2]))
		"e100":
			return Kernel.e100(int(args[0]), int(args[1]))
		"clamp_c":
			return Kernel.clamp_c(int(args[0]))
		"casting_cooldown":
			return Kernel.casting_of(int(args[0]))["cooldownMs"]
		"casting_overloaded":
			return Kernel.casting_of(int(args[0]))["overloaded"]
		"final_cooldown_ms":
			return Kernel.final_cooldown_ms(int(args[0]), int(args[1]), bool(args[2]))
		"tier_of":
			return Kernel.tier_of(int(args[0]), int(args[1]))
		"pack_bits":
			return Kernel.pack_bits(args)
		"base32":
			return Kernel.base32(args)
		"checksum32":
			return Kernel.checksum32(args)
		"code_len_for_bits":
			return Kernel.code_len_for_bits(int(args[0]))
		_:
			printerr("[golden] 未实现的函数：%s" % fn)
			return null
