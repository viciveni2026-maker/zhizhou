extends RefCounted
## M0-06 悬崖双态（⚠ 黄 可挽回 / ✕ 红 已失档）+「当前 → 改后」文案
## 规格来源：ART-001 §2.4 C-4c / §5.3 悬崖警告表 / §5.3「规则」段（CN-002 v2.5）
## 纪律：纯 RefCounted；文案只由「表给的档名 / 属性名」+ args 数值拼出，
##       源码内不出现档名 / 阈值字面量（check_layout L9/L10 会扫）。
## 关键口径：
##   · 黄 ⚠ 只用于「未越线但已逼近」= 距上档 / 距掉出本档 的缺口；
##   · 红 ✕ = 已失档（跨线掉档）或 虚显失效；
##   · 红不可被黄覆盖（同属性同时命中 → 只红）；
##   · 虚显失效两条路径文案不同（移除虚爻 / 虚被舍）；
##   · 「逆法未现」= 中性 info（空心小环，无 ⚠/✕、不占红黄配额）。

const ICON_WARN := "WARN_TRIANGLE"
const ICON_CROSS := "CROSS_SQUARE"
const ICON_RING := "HOLLOW_RING"
const ICON_NONE := "NONE"

const PATH_REMOVED := "REMOVED"
const PATH_SACRIFICED := "SACRIFICED"


static func icon_of(level: String) -> String:
	match level:
		"red":
			return ICON_CROSS
		"yellow":
			return ICON_WARN
		"info":
			return ICON_RING
		"neutral":
			return ICON_NONE
	return ICON_NONE


## 阈值（%）→ 档位下标（1..8）。表里没有该阈值 → 返回 -1
static func tier_index_of(threshold_pct: int, thresholds: PackedInt32Array) -> int:
	for i in range(thresholds.size()):
		if int(thresholds[i]) == threshold_pct:
			return i + 1
	return -1


static func tier_label(tier_names: PackedStringArray, idx: int) -> String:
	if idx < 0 or idx >= tier_names.size():
		return ""
	return "%s档" % str(tier_names[idx])


## 虚显失效的两条路径：改后已无虚爻（A[虚] == 0）= 移除虚爻；否则 = 虚被舍
static func void_path(before: Dictionary, after: Dictionary) -> String:
	if after.is_empty():
		return PATH_REMOVED
	var ae: Dictionary = after["effective"]
	var a_void: int = int(ae["A_attr"][5])
	return PATH_REMOVED if a_void <= 0 else PATH_SACRIFICED


## 单条警告 → 文案（ctx 需含：elem_zh、tier_names、thresholds、tier_after、void_path 可选）
static func text_of(w: Dictionary, ctx: Dictionary) -> String:
	var code: String = str(w.get("code", ""))
	var args: Array = w.get("args", [])
	var tnames: PackedStringArray = ctx["tier_names"]
	var ths: PackedInt32Array = ctx["thresholds"]
	match code:
		"WARN_CLIFF_DROP":
			var ti: int = tier_index_of(int(str(args[1])), ths)
			return "%s 失去%s（%s%% → %s%%）" % [str(args[0]), tier_label(tnames, ti), str(args[2]), str(args[3])]
		"WARN_NEAR_UP":
			var ti2: int = tier_index_of(int(str(args[1])), ths)
			return "%s 距%s还差 %s%%" % [str(args[0]), tier_label(tnames, ti2), str(args[2])]
		"WARN_NEAR_DOWN":
			var t_after: Array = ctx.get("tier_after", [])
			var ti3: int = int(t_after[int(w.get("attr", 0))]) if t_after.size() > int(w.get("attr", 0)) else -1
			return "%s 距掉出%s还差 %s%%" % [str(args[0]), tier_label(tnames, ti3), str(args[1])]
		"WARN_VOID_LOST":
			var path: String = str(ctx.get("void_path", PATH_REMOVED))
			if path == PATH_SACRIFICED:
				return "虚被舍 → 虚显失效、逆法全失"
			return "移除虚爻 → 虚显失效、逆法全失"
		"WARN_SEAT_FULL":
			return "%s席已满（%s/%s）：%s 被舍" % [str(args[0]), str(args[1]), str(args[1]), str(args[2])]
		"WARN_OVERLOAD":
			return "总念费 %s：施法后硬直 %sms" % [str(args[0]), str(args[1])]
		"WARN_PURE_PAN":
			return "无%s：无术式（纯泛）" % tier_label(tnames, tnames.size() - 1)
		"INFO_LAW_NOT_PRESENT":
			var elems: PackedStringArray = ctx["elem_zh"]
			return "逆法未现（需 %s+%s 同显）" % [str(elems[5]), str(elems[1])]
		"NOTE_TIER_CLIMB":
			var a_idx: int = int(w.get("attr", 0))
			var elems2: PackedStringArray = ctx["elem_zh"]
			return "%s 将升入%s档（%s%% → %s%%）" % [str(elems2[a_idx]), str(args[0]),
				str(args[1]), str(args[2])]
	return ""


## 一批警告 → 渲染行（含 icon / text / level / attr），并保证「红压黄」
static func lines(warnings: Array, ctx: Dictionary) -> Array:
	var out: Array = []
	var red_attrs: Array = []
	for w in warnings:
		if str(w.get("level", "")) == "red" and w.has("attr"):
			red_attrs.append(int(w["attr"]))
	for w in warnings:
		var lv: String = str(w.get("level", "info"))
		if lv == "yellow" and w.has("attr") and red_attrs.has(int(w["attr"])):
			continue
		out.append({
			"code": str(w.get("code", "")),
			"level": lv,
			"icon": icon_of(lv),
			"text": text_of(w, ctx),
			"attr": int(w.get("attr", -1)),
			"quota": lv == "red" or lv == "yellow",
		})
	return out
