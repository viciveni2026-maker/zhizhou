# 相邻关系贡献表（只读）· 数值真源 = design/gdd/systems/adjacency-effective-weight.md §3.1
# 纪律：本表是 S3 `CONTRIB[relation] = {cPrev, cNext}` 的唯一实现载体。
class_name ContribTable
extends Resource

@export var relation_ids: PackedStringArray = PackedStringArray()   # 代码枚举名（STACK/GENERATE/...）
@export var relation_names: PackedStringArray = PackedStringArray() # 中文名（叠/生/承/役/激/乱）
@export var c_prev: PackedInt32Array = PackedInt32Array()           # 给前爻的修正分
@export var c_next: PackedInt32Array = PackedInt32Array()           # 给后爻的修正分
