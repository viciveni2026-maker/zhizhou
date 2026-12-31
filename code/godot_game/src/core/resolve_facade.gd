# 判定唯一入口（GDD-S2 §5 / 架构 §5）：外部只许调 resolve_ratio，不许各自拼 S1/S3/S2。
# 本文件只做装配与表加载，不含任何规则数值。
class_name ResolveFacade
extends RefCounted

const S1_SCRIPT := preload("res://src/core/s1_weight/s1_weight.gd")
const S3_SCRIPT := preload("res://src/core/s3_adjacency/s3_adjacency.gd")
const S2_SCRIPT := preload("res://src/core/s2_ratio/s2_ratio.gd")

const TABLE_PATHS := {
	"thresholds": "res://data/config/thresholds.tres",
	"tier_coeffs": "res://data/config/tier_coeffs.tres",
	"casting_consts": "res://data/config/casting_consts.tres",
	"contrib_table": "res://data/config/contrib_table.tres",
	"char_tables": "res://data/config/char_tables.tres",
}

var thresholds
var tier_coeffs
var casting_consts
var contrib_table
var char_tables

var s1
var s3
var s2


## 从 5 张只读表装配内核；任一表缺失即 push_error 并返回 null
static func create() -> RefCounted:
	var f = load("res://src/core/resolve_facade.gd").new()
	var tabs := {}
	for k in TABLE_PATHS:
		var r = load(TABLE_PATHS[k])
		if r == null:
			push_error("ResolveFacade: 缺表 %s" % TABLE_PATHS[k])
			return null
		tabs[k] = r
	f.thresholds = tabs["thresholds"]
	f.tier_coeffs = tabs["tier_coeffs"]
	f.casting_consts = tabs["casting_consts"]
	f.contrib_table = tabs["contrib_table"]
	f.char_tables = tabs["char_tables"]
	f.s1 = S1_SCRIPT.new(f.casting_consts)
	f.s3 = S3_SCRIPT.new(f.contrib_table, f.s1)
	f.s2 = S2_SCRIPT.new(f.thresholds, f.tier_coeffs, f.casting_consts, f.s1, f.s3)
	return f


## segments 接受 [[attr, w], ...] 或 [{attr, w}, ...]；返回 ResolvedSpell 数值子集
func resolve_ratio(segments: Array, modifier_cost: int = 0,
		available_laws: Array = ["LAW_FIRE"]) -> Dictionary:
	var segs: Array = []
	for s in segments:
		if typeof(s) == TYPE_ARRAY:
			segs.append({"attr": int(s[0]), "w": int(s[1])})
		else:
			segs.append({"attr": int(s["attr"]), "w": int(s["w"])})
	return s2.resolve_numeric(segs, modifier_cost, available_laws)
