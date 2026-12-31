# 《织咒》全局常量唯一入口（M0-01 骨架）
#
# 纪律（M0-PLAN-001 §5.3）：阈值 / 系数 / 常量只许出现在
#   ① data/config/*.tres（数值表，只读）
#   ② 本文件（结构性常量：索引映射、枚举值、键名）
# src/ui/** 与 src/combat/** 禁裸字面量。
#
# 本文件为 RefCounted 纯函数/常量容器，**不得** extends Node。
class_name ZhizhouConst
extends RefCounted

# ---------- 属性索引（S1 §3.1；与 SPIKE-ENUM-001 的 digest 口径一致） ----------
# 木0 火1 土2 金3 水4 虚5
const ATTR_COUNT := 6
const ATTR_WOOD := 0
const ATTR_FIRE := 1
const ATTR_EARTH := 2
const ATTR_METAL := 3
const ATTR_WATER := 4
const ATTR_VOID := 5

const ATTR_NAMES_ZH := ["木", "火", "土", "金", "水", "虚"]
const ATTR_NAMES_EN := ["wood", "fire", "earth", "metal", "water", "void"]

# ---------- 相邻关系（S3 §3.1；6 值中文名，S2 trace.correction.args[1] 取此名） ----------
const RELATION_STACK := 0      # 叠
const RELATION_GENERATE := 1   # 生
const RELATION_RECEIVE := 2    # 承
const RELATION_SERVE := 3      # 役
const RELATION_CLASH := 4      # 激
const RELATION_CHAOS := 5      # 乱

const RELATION_NAMES_ZH := ["叠", "生", "承", "役", "激", "乱"]

# ---------- 数据结构性常量（非规则数值，规则数值见 data/config/*.tres） ----------
const STACK_ORDER_LEN := 5        # 五行栈序长度（S8 LAW_STACK_ORDER 的条数）
const ENTRY_STACK_ORDER := [ATTR_WOOD, ATTR_FIRE, ATTR_EARTH, ATTR_METAL, ATTR_WATER]


static func attr_name_zh(idx: int) -> String:
	if idx < 0 or idx >= ATTR_COUNT:
		return "?"
	return ATTR_NAMES_ZH[idx]


static func relation_name_zh(idx: int) -> String:
	if idx < 0 or idx >= RELATION_NAMES_ZH.size():
		return "?"
	return RELATION_NAMES_ZH[idx]


static func self_check() -> Array[String]:
	# M0-01 骨架自检：常量表自身一致性（不涉及规则数值）
	var errs: Array[String] = []
	if ATTR_NAMES_ZH.size() != ATTR_COUNT:
		errs.append("ATTR_NAMES_ZH.size() != ATTR_COUNT")
	if ATTR_NAMES_EN.size() != ATTR_COUNT:
		errs.append("ATTR_NAMES_EN.size() != ATTR_COUNT")
	if RELATION_NAMES_ZH.size() != 6:
		errs.append("RELATION_NAMES_ZH.size() != 6")
	if ENTRY_STACK_ORDER.size() != STACK_ORDER_LEN:
		errs.append("ENTRY_STACK_ORDER.size() != STACK_ORDER_LEN")
	if ATTR_VOID == STACK_ORDER_LEN - 1 + 0:
		pass
	if ATTR_VOID != 5:
		errs.append("ATTR_VOID != 5（须与 S1 §3.1 一致）")
	return errs
