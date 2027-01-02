extends SceneTree
## M0-08 生成纯场景（避免手写 tscn 格式出错）：scenes/m0/arena_120.tscn
## 跑法：godot --headless --path code/godot_game --script res://tools/gen_m0_arena.gd

const OUT := "res://scenes/m0/arena_120.tscn"
const SCRIPT_PATH := "res://src/combat/arena_view.gd"


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/m0"))
	var root := Node2D.new()
	root.name = "Arena120"
	root.set_script(load(SCRIPT_PATH))
	var ps := PackedScene.new()
	var err := ps.pack(root)
	if err != OK:
		print("[gen_m0_arena] pack 失败 err=%d" % err)
		quit(1)
		return
	var err2 := ResourceSaver.save(ps, OUT)
	print("[gen_m0_arena] %s err=%d" % [OUT, err2])
	quit(0 if err2 == OK else 1)
