# 名字/文案表（只读）· 真源 = design/gdd/systems/spell-form-registry.md §4.6 名字表（`name.*` 30 条）
#                          + S1 §3.1 术式名/附性名 + S2 §3.5 逆法名 + S2 §4.10 警告码八条
# 纪律：命名与文案 key 只读本表，不在代码里另立字面量（m0_check_tables 的 I6 会扫）。
class_name NameTables
extends Resource

@export var name_keys: PackedStringArray = PackedStringArray()      # 30 条 name.* key
@export var name_zh: PackedStringArray = PackedStringArray()        # 与 name_keys 同序
@export var name_en: PackedStringArray = PackedStringArray()        # 与 name_keys 同序
@export var elem_zh: PackedStringArray = PackedStringArray()        # 属性中文字：木火土金水虚（6）
@export var elem_code: PackedStringArray = PackedStringArray()      # 属性枚举码：WOOD…VOID（6）
@export var technique_zh: PackedStringArray = PackedStringArray()   # 术式名（当主/代主）：6
@export var technique_en: PackedStringArray = PackedStringArray()   # 术式名 en：6
@export var affinity_zh: PackedStringArray = PackedStringArray()    # 附性名（当次）：5
@export var law_codes: PackedStringArray = PackedStringArray()      # 逆法码（5 + 全逆）：6
@export var law_zh: PackedStringArray = PackedStringArray()         # 逆法名 zh：6
@export var law_en: PackedStringArray = PackedStringArray()         # 逆法名 en：6
@export var warn_codes: PackedStringArray = PackedStringArray()     # 警告码八条（S2 §4.10）
@export var warn_arglen: PackedInt32Array = PackedInt32Array()      # 对应 args 个数
@export var seat_kind_codes: PackedStringArray = PackedStringArray() # MAIN/NEXT/TRACE/STAIN
@export var seat_kind_zh: PackedStringArray = PackedStringArray()    # 主/次/痕/染
@export var sep: String = ""
