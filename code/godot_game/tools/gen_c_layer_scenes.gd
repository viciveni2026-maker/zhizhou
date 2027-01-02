extends SceneTree
## M0-07 C 层场景装配（占位）：用 GDScript 建节点树再 pack 成 tscn，避免手写场景格式出错。
## 产出：scenes/c_layer/room_a.tscn、scenes/c_layer/room_boss.tscn
## 纪律：所有 C 层节点 z_index ∈ {0, 1}（Z0 房间底图 / Z1 墨迹与幕布）；**永不越过 Z3**（ART §7.4.3-2 / T-6）。
## 跑法：godot --headless --path code/godot_game --script res://tools/gen_c_layer_scenes.gd

const SHADER_PATH := "res://assets/shaders/shd_c_layer_grade.gdshader"
const OUT_A := "res://scenes/c_layer/room_a.tscn"
const OUT_BOSS := "res://scenes/c_layer/room_boss.tscn"

const Z_BASE := 0
const Z_OVERLAY := 1


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/c_layer"))
	var ok := 0
	ok += _build("CLayerRoomA", "res://assets/c_layer/bg_room_a_floor.png",
		"res://assets/c_layer/bg_room_a_wall.png", 0.0, OUT_A)
	ok += _build("CLayerRoomBoss", "res://assets/c_layer/bg_room_boss_floor.png",
		"res://assets/c_layer/bg_room_a_wall.png", 0.22, OUT_BOSS)
	print("[gen_c_layer_scenes] 写出 %d/2 个 C 层场景" % ok)
	quit(0 if ok == 2 else 1)


func _mat(density_darken: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(SHADER_PATH)
	m.set_shader_parameter("brightness_cap", 0.60)
	m.set_shader_parameter("paper_luma", 0.906)
	m.set_shader_parameter("sat_cap", 0.02)
	m.set_shader_parameter("ink_levels", 5.0)
	m.set_shader_parameter("density_darken", density_darken)
	m.set_shader_parameter("vignette", 0.12)
	return m


func _sprite(node_name: String, tex_path: String, z: int, scale: Vector2,
		modulate: Color, material: Material) -> Sprite2D:
	var s := Sprite2D.new()
	s.name = node_name
	s.texture = load(tex_path)
	s.centered = false
	s.scale = scale
	s.z_index = z
	s.modulate = modulate
	if material != null:
		s.material = material
	return s


func _build(root_name: String, floor_tex: String, wall_tex: String,
		density_darken: float, out_path: String) -> int:
	var root := Node2D.new()
	root.name = root_name

	var mat := _mat(density_darken)
	var floor := _sprite("Floor", floor_tex, Z_BASE, Vector2(10.0, 6.25), Color(1, 1, 1, 1), mat)
	var wall := _sprite("Wall", wall_tex, Z_BASE, Vector2(10.0, 2.0), Color(1, 1, 1, 0.55), mat)
	wall.position = Vector2(0.0, 0.0)
	var ink := _sprite("OverlayInk", "res://assets/c_layer/bg_overlay_ink_01.png",
		Z_OVERLAY, Vector2(3.0, 2.0), Color(1, 1, 1, 0.85), mat)
	ink.position = Vector2(128.0, 96.0)
	var curtain := _sprite("Curtain", "res://assets/c_layer/bg_curtain_01.png",
		Z_OVERLAY, Vector2(1.0, 3.2), Color(1, 1, 1, 1), mat)
	curtain.position = Vector2(1152.0, 0.0)

	for n in [floor, wall, ink, curtain]:
		root.add_child(n)
		n.owner = root

	var ps := PackedScene.new()
	var err := ps.pack(root)
	if err != OK:
		print("  pack 失败 %s err=%d" % [out_path, err])
		return 0
	var err2 := ResourceSaver.save(ps, out_path)
	print("  %s  err=%d" % [out_path, err2])
	return 1 if err2 == OK else 0
