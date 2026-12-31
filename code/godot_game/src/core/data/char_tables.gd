# 字表（只读）· 数值真源 = design/gdd/systems/ratio-resolver.md §3.4「字表」+ S1 §3.1 属性名
# 纪律：命名只读本表，不在代码里另立字面量。
class_name CharTable
extends Resource

@export var main_chars: PackedStringArray = PackedStringArray()      # 主字/次字：木火土金水虚（6）
@export var combine_keys: PackedStringArray = PackedStringArray()    # 合体字键（无序对，10）
@export var combine_chars: PackedStringArray = PackedStringArray()   # 合体字（10）
@export var trace_chars: PackedStringArray = PackedStringArray()     # 痕字：木火土金水（5）
@export var pan_prefix: String = ""
@export var perfect_name: String = ""
@export var void_only_name: String = ""
@export var void_suffix: String = ""
