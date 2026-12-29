extends Node
## Spike 测试调度器（主场景）—— 编辑器构建与导出 release 构建共用的唯一入口。
##
## 为什么需要它：Godot 4.7.2 的**导出模板会忽略 `--script` 且不报错**（实测：只打印版本横幅，
## 脚本不执行、不落盘报告，进程空转）。因此 release 复测必须走「主场景 + 参数分派」。
##
## 跑法：
##   编辑器构建： & <godot_console.exe> --headless --path <project> -- --suite spike1 --out-dir <dir>
##   release 构建：& <spike_runner.exe> --headless -- --suite spike1 --out-dir <dir>
##
## 退出码：套件返回码（0 = PASS，1 = FAIL，2 = 环境/前置缺失），并原样作为进程退出码。

const SUITES := {
	"golden": "res://tests/golden/test_golden.gd",
	"spike1": "res://tests/spike/spike1_pool.gd",
	"spike2": "res://tests/spike/spike2_query.gd",
	"spike3": "res://tests/spike/spike3_balance.gd",
	"spike4": "res://tests/spike/spike4_parallel.gd",
	"spike5": "res://tests/spike/spike5_enumerator.gd",
	"spike6": "res://tests/spike/spike6_judge.gd",
	"spike7": "res://tests/spike/spike7_probe.gd",
}


func _ready() -> void:
	var suite := ""
	var argv := OS.get_cmdline_user_args()
	for i in range(argv.size()):
		if argv[i] == "--suite" and i + 1 < argv.size():
			suite = argv[i + 1]

	var build := "release" if not OS.is_debug_build() else "debug"
	print("[harness] build=%s engine=%s suite=%s" % [
		build, Engine.get_version_info().get("string", "?"), suite])
	print("[harness] cores=%d cpu=%s" % [OS.get_processor_count(), OS.get_processor_name()])

	if not SUITES.has(suite):
		printerr("[harness] 未知或缺失 --suite（可选：%s）" % str(SUITES.keys()))
		get_tree().quit(2)
		return

	var script = load(SUITES[suite])
	# 防御：脚本解析失败时 load() 仍返回一个 GDScript 资源（不可实例化），
	# 若不拦，后面 script.new() 会静默失败并让进程**永远不退出**（已踩过一次）。
	if script == null or not (script is GDScript) or not script.can_instantiate():
		printerr("[harness] 套件脚本无法实例化（多半是解析错误）：%s" % SUITES[suite])
		get_tree().quit(2)
		return

	var node = script.new()
	if node == null or not node.has_method("run"):
		printerr("[harness] 套件缺少 run() 入口：%s" % SUITES[suite])
		get_tree().quit(2)
		return
	add_child(node)
	# 套件内部是同步重活（几秒到几十秒），直接在当前线程跑完再退，避免帧调度污染计时。
	var code: int = node.run()
	node.queue_free()
	get_tree().quit(code)
