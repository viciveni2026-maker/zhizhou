extends RefCounted
## M0-05 警告配额与优先级（ART-001 §4.2 G12 ⑤ / §5.3「多告警优先级」）
## 纪律：纯 RefCounted，不挂节点；不持档名 / 属性名 / 阈值字面量（全由表与 args 传入）。
## 输入：warn_rules 产出的 warnings（每条形如 {code, level, messageKey, args, attr?}）
## 输出：三层配额（全局栏 ≤1 / 环外缘 ≤2 / 行尾 tag 每属性 ≤1）+ 明细余量 + info 通道 + 自检违例
##
## G12 口径（§4.2 G12 / §5.3 优先级 ①–⑦）：
##   ① 红 > 黄；② 同级 → 掉档幅度大 → 距阈值近；③ 同属性只留最严重 1 条；
##   ④ 全局警告栏 ≤ 1 行、环外缘 ≤ 2 枚、分行行尾 tag 每属性 ≤ 1；⑤ 其余不丢，进判定明细；
##   ⑥ INFO_LAW_NOT_PRESENT 等 info 不是告警 —— 不占红/黄配额、不参与 ①–⑤；
##   ⑦ 升档（改后跨线向上）不是告警 —— 归中性细字（climb_notes），不进 ①–⑤。

const MAX_BAR := 1
const MAX_RING := 2
const MAX_TAG_PER_ATTR := 1

const LEVEL_RANK := {"red": 0, "yellow": 1}
const GAP_NONE := 999999


## —— 工具：args 里的 "48.9" → 489（‰）；非法返回 -1
static func p_permille_of(txt: String) -> int:
	var s: String = txt.strip_edges()
	var dot: int = s.find(".")
	if dot < 0 or dot >= s.length() - 1:
		return -1
	return int(s.substr(0, dot)) * 10 + int(s.substr(dot + 1, 1))


static func tenths_of(txt: String) -> int:
	var s: String = txt.strip_edges()
	var dot: int = s.find(".")
	if dot < 0 or dot >= s.length() - 1:
		return -1
	return int(s.substr(0, dot)) * 10 + int(s.substr(dot + 1, 1))


## —— 排序键：等级 → 掉档幅度（大优先）→ 缺口（小优先）
static func rank_of(w: Dictionary) -> Array:
	var lr: int = int(LEVEL_RANK.get(str(w.get("level", "info")), 9))
	var code: String = str(w.get("code", ""))
	var drop: int = 0
	var gap: int = GAP_NONE
	var args: Array = w.get("args", [])
	match code:
		"WARN_CLIFF_DROP":
			if args.size() >= 4:
				var pb: int = p_permille_of(str(args[2]))
				var pa: int = p_permille_of(str(args[3]))
				if pb >= 0 and pa >= 0:
					drop = pb - pa
		"WARN_NEAR_UP":
			if args.size() >= 3:
				var g1: int = tenths_of(str(args[2]))
				if g1 >= 0:
					gap = g1
		"WARN_NEAR_DOWN":
			if args.size() >= 2:
				var g2: int = tenths_of(str(args[1]))
				if g2 >= 0:
					gap = g2
	return [lr, -drop, gap]


static func _less(a: Array, b: Array) -> bool:
	for i in range(mini(a.size(), b.size())):
		var x: int = int(a[i])
		var y: int = int(b[i])
		if x != y:
			return x < y
	return false


## 稳定插入排序（等键保持输入顺序）
static func sort_alerts(alerts: Array) -> Array:
	var out: Array = []
	for w in alerts:
		var k: Array = rank_of(w)
		var pos: int = out.size()
		for i in range(out.size()):
			if _less(k, rank_of(out[i])):
				pos = i
				break
		out.insert(pos, w)
	return out


## 主入口：分配三层配额
static func plan(warnings: Array) -> Dictionary:
	var alerts: Array = []
	var infos: Array = []
	for w in warnings:
		if str(w.get("level", "info")) == "info":
			infos.append(w)
		else:
			alerts.append(w)

	var ordered: Array = sort_alerts(alerts)

	# ③ 同属性只留最严重 1 条（排序后首次出现的即最严重）
	var seen: Array = []
	var uniq: Array = []
	for w in ordered:
		if w.has("attr"):
			var a: int = int(w["attr"])
			if seen.has(a):
				continue
			seen.append(a)
		uniq.append(w)

	# ④ 三层配额
	var bar: Array = uniq.slice(0, MAX_BAR)
	var ring: Array = uniq.slice(0, MAX_RING)
	var tags: Dictionary = {}
	for w in uniq:
		if not w.has("attr"):
			continue
		var a2: int = int(w["attr"])
		if tags.has(a2):
			continue
		if tags.size() >= 6:
			continue
		tags[a2] = w

	# ⑤ 其余不丢 → 明细（不在 bar / ring 里的都进）
	var detail: Array = []
	for w in uniq:
		if ring.has(w) or bar.has(w):
			continue
		detail.append(w)

	var violations: Array = []
	if bar.size() > MAX_BAR:
		violations.append("全局警告栏 %d > %d" % [bar.size(), MAX_BAR])
	if ring.size() > MAX_RING:
		violations.append("环外缘 %d > %d" % [ring.size(), MAX_RING])
	var tag_count: Dictionary = {}
	for a3 in tags:
		var w3: Dictionary = tags[a3]
		var k: int = int(w3["attr"])
		tag_count[k] = int(tag_count.get(k, 0)) + 1
	for a4 in tag_count:
		if int(tag_count[a4]) > MAX_TAG_PER_ATTR:
			violations.append("属性 %d 的行尾 tag %d > %d" % [a4, int(tag_count[a4]), MAX_TAG_PER_ATTR])
	for w4 in infos:
		if str(w4.get("level", "info")) != "info":
			violations.append("info 通道混入非 info：%s" % str(w4.get("code", "")))

	return {
		"bar": bar,
		"ring": ring,
		"tags": tags,
		"detail": detail,
		"infos": infos,
		"alerts": uniq,
		"violations": violations,
	}


## ⑦ 升档中性细字（不占任何配额；默认可静默，这里只产可选文案）
static func climb_notes(before: Dictionary, after: Dictionary,
		tier_names: PackedStringArray) -> Array:
	var out: Array = []
	if before.is_empty() or after.is_empty():
		return out
	var be: Dictionary = before["effective"]
	var ae: Dictionary = after["effective"]
	for x in range(6):
		var rb: int = int(be["tier"][x])
		var ra: int = int(ae["tier"][x])
		if ra <= rb:
			continue
		out.append({
			"code": "NOTE_TIER_CLIMB",
			"level": "neutral",
			"attr": x,
			"args": [str(tier_names[ra]),
				_fmt_p(int(be["pPermille"][x])), _fmt_p(int(ae["pPermille"][x]))],
		})
	return out


static func _fmt_p(p_permille: int) -> String:
	return "%d.%d" % [p_permille / 10, p_permille % 10]
