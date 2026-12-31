# M0 启动场景脚本（M0-01 骨架）
#
# 职责：只做启动自检 + 打印工程信息。M0 后续卡（M0-04..M0-08）在此挂 HUD / 灰盒战斗。
# 纪律：本脚本属 L4 节点层，允许 extends Node2D；**core/ 层不得 extends Node**。
extends Node2D

const Const := preload("res://src/core/const.gd")

var _exit_code := 0


func _ready() -> void:
	print("[boot] 织咒 M0 启动")
	print("[boot] engine=", Engine.get_version_info().get("string", "?"))
	print("[boot] renderer=", ProjectSettings.get_setting("rendering/renderer/rendering_method", "?"))
	print("[boot] main_scene=", get_tree().current_scene.scene_file_path if get_tree().current_scene else "?")

	var errs := Const.self_check()
	if errs.is_empty():
		print("[boot] Const.self_check: OK（attr 6 / relation 6 / stack 5）")
	else:
		for e in errs:
			print("[boot] Const.self_check FAIL: ", e)
		_exit_code = 1

	# 打印属性与关系表，便于人工核对（M0 期望：木 火 土 金 水 虚 / 叠 生 承 役 激 乱）
	var attrs := ""
	for i in range(Const.ATTR_COUNT):
		attrs += Const.attr_name_zh(i) + ("" if i == Const.ATTR_COUNT - 1 else " ")
	var rels := ""
	for i in range(Const.RELATION_NAMES_ZH.size()):
		rels += Const.relation_name_zh(i) + ("" if i == Const.RELATION_NAMES_ZH.size() - 1 else " ")
	print("[boot] attrs=", attrs, "  relations=", rels)

	# 命令行 --boot-check 时自检后立即退出（供 CI / 本地验证用）
	if "--boot-check" in OS.get_cmdline_user_args():
		print("[boot] --boot-check → quit(", _exit_code, ")")
		get_tree().quit(_exit_code)
