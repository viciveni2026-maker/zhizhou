# 档位系数表（只读）· 数值真源 = design/gdd/systems/ratio-resolver.md §3.4
class_name TierCoeffTable
extends Resource

@export var affinity_coeff: PackedInt32Array = PackedInt32Array()  # 次一/次二/次三/次四（‰）
@export var trace_coeff: PackedInt32Array = PackedInt32Array()     # 痕一/痕二（‰）
@export var stain_coeff: int = 0                                   # 微相（‰）
@export var pan_half_pct: int = 0                                  # 泛相减半乘数（%）
@export var pan_balance_ppm: int = 0                               # 泛相/纯泛/圆满 全段均衡（‰）
@export var conc_step_ppm: int = 0                                 # 主 每 +5% 超 40% 的加浓（‰）
