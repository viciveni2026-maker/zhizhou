extends RefCounted
## 统一报告器：三条 Spike 与黄金向量测试共用。
## 产物：production/spike_results/<name>.json + 控制台可读摘要。
## 设计约束：只做记录与判定，不参与被测逻辑（避免观察者效应污染预算）。

var name: String
var started_at_ms: int
var checks: Array[Dictionary] = []
var metrics: Dictionary = {}

func _init(report_name: String) -> void:
	name = report_name
	started_at_ms = Time.get_ticks_msec()

func check(group: String, case_name: String, actual, expected, note := "") -> bool:
	var ok := _eq(actual, expected)
	checks.append({
		"group": group, "name": case_name, "actual": actual,
		"expected": expected, "pass": ok, "note": note,
	})
	if not ok:
		printerr("  ✗ [%s] %s: actual=%s expected=%s %s" % [group, case_name, str(actual), str(expected), note])
	return ok

func metric(key: String, value) -> void:
	metrics[key] = value

func _eq(a, b) -> bool:
	if a is Array and b is Array:
		if a.size() != b.size():
			return false
		for i in range(a.size()):
			if not _eq(a[i], b[i]):
				return false
		return true
	return a == b

func passed() -> int:
	var n := 0
	for c in checks:
		if c["pass"]:
			n += 1
	return n

func failed_count() -> int:
	return checks.size() - passed()

func verdict() -> String:
	return "PASS" if failed_count() == 0 else "FAIL"

## 落盘：优先用 CLI 传入的 --out-dir（生产归档目录），失败退回 user://
func save(extra := {}) -> String:
	var payload := {
		"report": name,
		"engine": "%s (build %s)" % [Engine.get_version_info().get("string", "?"),
			Engine.get_version_info().get("hash", "?")],
		"runtime": {
			"build": "release" if not OS.is_debug_build() else "debug/editor",
			"is_debug_build": OS.is_debug_build(),
			"cpu_cores": OS.get_processor_count(),
			"cpu": OS.get_processor_name(),
			"elapsed_ms": Time.get_ticks_msec() - started_at_ms,
			"static_mem_bytes": OS.get_static_memory_usage(),
		},
		"verdict": verdict(),
		"cases_total": checks.size(),
		"cases_passed": passed(),
		"cases_failed": failed_count(),
		"metrics": metrics,
		"extra": extra,
		"checks": checks,
	}
	var text := JSON.stringify(payload, "  ")
	var written := "NONE"

	var out_dir := ""
	var argv := OS.get_cmdline_user_args()
	for i in range(argv.size()):
		if argv[i] == "--out-dir" and i + 1 < argv.size():
			out_dir = argv[i + 1]

	if out_dir != "" and DirAccess.dir_exists_absolute(out_dir):
		var path := out_dir.path_join(name + ".json")
		var f := FileAccess.open(path, FileAccess.WRITE)
		if f != null:
			f.store_string(text)
			f.close()
			written = path
	if written == "NONE":
		var fallback := "user://%s.json" % name
		var f2 := FileAccess.open(fallback, FileAccess.WRITE)
		if f2 != null:
			f2.store_string(text)
			f2.close()
			written = ProjectSettings.globalize_path(fallback)
	printerr("[report] %s → %s" % [name, written])
	return written

## 控制台摘要
func summarize() -> void:
	print("=".repeat(70))
	print("%s   %s" % [name, verdict()])
	print("用例 %d/%d 通过，用时 %d ms" % [passed(), checks.size(), Time.get_ticks_msec() - started_at_ms])
	if metrics.size() > 0:
		print("--- 度量 ---")
		var keys := metrics.keys()
		keys.sort()
		for k in keys:
			print("  %-34s %s" % [k, str(metrics[k])])
	print("=".repeat(70))
