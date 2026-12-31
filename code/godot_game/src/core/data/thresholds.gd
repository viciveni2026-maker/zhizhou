# 九档阈值表（只读）· 数值真源 = design/gdd/systems/ratio-resolver.md §3.1 / §3.4
# 生成：code/godot_game/tools/gen_config_tres.py（勿手改；改值请回 GDD）
class_name ThresholdTable
extends Resource

@export var thresholds: PackedInt32Array = PackedInt32Array()      # 8 个阈值（%）
@export var tier_names: PackedStringArray = PackedStringArray()    # 9 档中文，index 0 = 未成
@export var tier_ranks: PackedInt32Array = PackedInt32Array()      # 9 档 rank
@export var seat_kinds: PackedStringArray = PackedStringArray()    # 9 档 seatKind
@export var seat_caps: PackedInt32Array = PackedInt32Array()       # 9 档席位容量
@export var void_visible_pct: int = 0                              # 虚显阈值（%）
@export var void_law_step_pct: int = 0                             # 逆法条数步长（%）
@export var yellow_margin_tenths: int = 0                          # 悬崖「黄」边距（0.1 个百分点单位）
