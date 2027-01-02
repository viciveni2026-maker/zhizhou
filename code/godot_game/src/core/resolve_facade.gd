# 判定唯一入口（GDD-S2 §5 / 架构 §5）：外部只许调 resolve_ratio，不许各自拼 S1/S3/S2。
# 本文件只做装配与表加载，不含任何规则数值。
class_name ResolveFacade
extends RefCounted

const S1_SCRIPT := preload("res://src/core/s1_weight/s1_weight.gd")
const S3_SCRIPT := preload("res://src/core/s3_adjacency/s3_adjacency.gd")
const S2_SCRIPT := preload("res://src/core/s2_ratio/s2_ratio.gd")
const NAME_SCRIPT := preload("res://src/core/s5_form/name_builder.gd")
const WARN_SCRIPT := preload("res://src/core/s2_ratio/warn_rules.gd")
const TRACE_SCRIPT := preload("res://src/core/s2_ratio/trace_builder.gd")

const TABLE_PATHS := {
	"thresholds": "res://data/config/thresholds.tres",
	"tier_coeffs": "res://data/config/tier_coeffs.tres",
	"casting_consts": "res://data/config/casting_consts.tres",
	"contrib_table": "res://data/config/contrib_table.tres",
	"char_tables": "res://data/config/char_tables.tres",
	"name_tables": "res://data/config/name_tables.tres",
}

var thresholds
var tier_coeffs
var casting_consts
var contrib_table
var char_tables
var name_tables

var s1
var s3
var s2
var names
var warns
var traces


## 从 6 张只读表装配内核；任一表缺失即 push_error 并返回 null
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
	f.name_tables = tabs["name_tables"]
	f.s1 = S1_SCRIPT.new(f.casting_consts)
	f.s3 = S3_SCRIPT.new(f.contrib_table, f.s1)
	f.s2 = S2_SCRIPT.new(f.thresholds, f.tier_coeffs, f.casting_consts, f.s1, f.s3)
	f.names = NAME_SCRIPT.new(f.name_tables)
	f.s2.set_name_builder(f.names, f.name_tables)
	f.warns = WARN_SCRIPT.new(f.s2, f.name_tables, f.thresholds)
	f.traces = TRACE_SCRIPT.new(f.s2, f.name_tables, f.thresholds)
	f.traces.set_relation_table(f.contrib_table)
	return f


## segments 接受 [[attr, w], ...] 或 [{attr, w}, ...]；
## before（可选）= 改动前的 resolve 结果，用于产出「当前 → 改后」差分警告
## 返回 ResolvedSpell 子集：数值 + spellName/spellNameEn/nameSlots + warnings + verdictTrace
func resolve_ratio(segments: Array, modifier_cost: int = 0,
		available_laws: Array = ["LAW_FIRE"], before: Dictionary = {}) -> Dictionary:
	var segs: Array = []
	for s in segments:
		if typeof(s) == TYPE_ARRAY:
			segs.append({"attr": int(s[0]), "w": int(s[1])})
		else:
			segs.append({"attr": int(s["attr"]), "w": int(s["w"])})
	var rs: Dictionary = s2.resolve_numeric(segs, modifier_cost, available_laws)

	# 命名（§4.8）：七态 + 虚后缀
	var nm: Dictionary = names.build_name(str(rs["scale"]["code"]), str(rs["mainState"]),
		rs["effective"]["seats"], bool(rs["visVoid"]))
	rs["spellName"] = str(nm["zh"])
	rs["spellNameEn"] = str(nm["en"])
	rs["form"]["nameSlots"] = nm["slots"]

	# 警告（§4.10）：静态 + 差分
	var wl: Array = warns.static_warnings(str(rs["mainState"]), rs["effective"]["dropped"],
		rs["casting"], rs["form"], bool(rs["visVoid"]), rs["effective"]["pPermille"],
		int(rs["base"]["totalCost"]))
	if not before.is_empty():
		wl.append_array(warns.diff_warnings(before, rs))
	rs["warnings"] = wl

	# 判定明细（§4.11）
	rs["verdictTrace"] = traces.build_trace(rs)
	return rs
