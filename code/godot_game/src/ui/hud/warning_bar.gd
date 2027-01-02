extends Control
## M0-05/06 警告 HUD 三层承载：① 全局警告栏（同时 ≤ 1 行）② 96px 环外缘（≤ 2 枚）
##                  ③ 分行行尾 tag（每属性 ≤ 1）+ 中性 info 细字（不占红/黄配额）
## 规格来源：ART-001 §4.2 G12 ② / §5.3 悬崖警告位 / A11Y-REQ-001 §4（1280×800、字号档）
## 纪律：Control + _draw，**不建子节点**；几何全部在 build_primitives() 产出纯数据原语，
##       这样 headless 单测能直接断言「栏 ≤1 行 / 环外 ≤2 枚 / tag 每属性 ≤1」。

const SCREEN := Vector2(1280, 800)      # A11Y §4 冻结最低规格
const SAFE_W_RATIO := 0.05
const SAFE_H_RATIO := 0.04

const BAR_H := 26.0
const BAR_MAX_W_RATIO := 0.60
const BAR_BOTTOM := 64.0
const ICON_SIZE := 16.0
const ICON_GAP := 6.0
const TAG_H := 20.0
const TAG_W := 260.0
const TAG_GAP_X := 6.0
const INFO_FONT := 14.0
const NOTE_FONT := 13.0
const BAR_FONT := 16.0
const TAG_FONT := 14.0

const RING_CENTER := Vector2(96.0, 96.0)   # 96px 环的环心（占位；真接环时由环控件给）
const RING_R := 40.0
const RING_MARK_PAD := 10.0
const RING_ATTRS := ["JIN", "WOOD", "WATER", "FIRE", "EARTH", "VOID"]

const MAX_BAR := 1
const MAX_RING := 2
const MAX_TAG_PER_ATTR := 1

const PAPER := Color(0.93, 0.90, 0.84)
const INK := Color(0.10, 0.10, 0.12)
const WARN_YELLOW := Color(0.86, 0.72, 0.26)
const WARN_RED := Color(0.72, 0.16, 0.16)
const PAPER_60 := Color(0.93, 0.90, 0.84, 0.60)
const INK_60 := Color(0.10, 0.10, 0.12, 0.60)

var _view: Dictionary = {}



static func _lk(w: Dictionary) -> String:
	## 行键：code + attr（同码多条文案各不相同，不能只按 code 取）
	return "%s|%d" % [str(w.get("code", "")), int(w.get("attr", -1))]



## 行尾 tag 文案：去掉与左侧 glyph 重复的属性名前缀
static func _tag_body(full_text: String, glyph: String) -> String:
	if glyph.is_empty():
		return full_text
	var body: String = full_text
	if body.begins_with(glyph):
		body = body.substr(glyph.length()).strip_edges()
	return body


## view = {bar:[...], ring:[...], tags:{attr: w}, infos:[...], notes:[...],
##         lines:{code→{text,icon,level}}, attrs:{attr→glyph}}
func build_primitives(view: Dictionary) -> Dictionary:
	var vp: Vector2 = SCREEN
	var safe_w: float = vp.x * SAFE_W_RATIO
	var safe_h: float = vp.y * SAFE_H_RATIO
	var elems: Dictionary = view.get("attrs", {})
	var texts: Dictionary = view.get("lines", {})

	var bar_list: Array = view.get("bar", [])
	var ring_list: Array = view.get("ring", [])
	var tag_map: Dictionary = view.get("tags", {})
	var infos: Array = view.get("infos", [])
	var notes: Array = view.get("notes", [])

	var prims: Array = []
	var checks: Dictionary = {}

	# —— ① 全局警告栏（≤1 行；宽度 ≤ 屏 60%，且不出安全边距）——
	var bar_w: float = min(vp.x * BAR_MAX_W_RATIO, vp.x - 2.0 * safe_w)
	var bar_x: float = (vp.x - bar_w) * 0.5
	var bar_y: float = vp.y - safe_h - BAR_BOTTOM - BAR_H
	checks["bar_count"] = bar_list.size()
	checks["bar_ok"] = bar_list.size() <= MAX_BAR
	if bar_list.size() >= 1:
		var w0: Dictionary = bar_list[0]
		var lv0: String = str(w0.get("level", "info"))
		var t0: Dictionary = texts.get(_lk(w0), {})
		var col0: Color = _level_color(lv0)
		prims.append({"kind": "bar_bg", "rect": Rect2(bar_x, bar_y, bar_w, BAR_H),
			"color": Color(INK.r, INK.g, INK.b, 0.55)})
		prims.append({"kind": "bar_icon", "icon": str(t0.get("icon", "NONE")),
			"rect": Rect2(bar_x + 8.0, bar_y + (BAR_H - ICON_SIZE) * 0.5, ICON_SIZE, ICON_SIZE),
			"color": col0})
		prims.append({"kind": "bar_text", "text": str(t0.get("text", "")),
			"at": Vector2(bar_x + 8.0 + ICON_SIZE + ICON_GAP, bar_y + BAR_H * 0.5 + BAR_FONT * 0.35),
			"font": BAR_FONT, "color": PAPER})

	# —— ② 96px 环外缘（≤2 枚；红优先、按属性角度落位）——
	checks["ring_count"] = ring_list.size()
	checks["ring_ok"] = ring_list.size() <= MAX_RING
	var i_ring: int = 0
	for w in ring_list:
		var attr: int = int(w.get("attr", -1))
		var t1: Dictionary = texts.get(_lk(w), {})
		var lv1: String = str(w.get("level", "info"))
		var deg: float = -90.0 + 60.0 * float(attr if attr >= 0 else 0)   # 6 属性均分 360°
		var pos: Vector2 = RING_CENTER + Vector2(cos(deg_to_rad(deg)), sin(deg_to_rad(deg))) * (RING_R + RING_MARK_PAD)
		prims.append({"kind": "ring_mark", "icon": str(t1.get("icon", "NONE")),
			"pos": pos, "color": _level_color(lv1), "order": i_ring})
		i_ring += 1

	# —— ③ 分行行尾 tag（每属性 ≤ 1）——
	var tag_bad: int = 0
	var row: int = 0
	for attr2 in tag_map:
		var w2: Dictionary = tag_map[attr2]
		var t2: Dictionary = texts.get(_lk(w2), {})
		var lv2: String = str(w2.get("level", "info"))
		var y2: float = 320.0 + float(row) * (TAG_H + 4.0)
		var x2: float = vp.x - safe_w - TAG_W
		prims.append({"kind": "row_tag", "rect": Rect2(x2, y2, TAG_W, TAG_H),
			"icon": str(t2.get("icon", "NONE")), "color": _level_color(lv2),
			"attr": int(attr2), "glyph": str(elems.get(int(attr2), "")),
			"text": _tag_body(str(t2.get("text", "")), str(elems.get(int(attr2), "")))})
		row += 1
		tag_bad = maxi(tag_bad, 1 if int(attr2) >= 0 else 0)
	checks["tag_count"] = tag_map.size()
	checks["tag_ok"] = tag_map.size() <= 6 and tag_bad <= MAX_TAG_PER_ATTR
	checks["tag_per_attr_max"] = MAX_TAG_PER_ATTR

	# —— 中性 info 细字（纸白 60%、空心小环；不占红/黄配额）——
	var info_y: float = bar_y - 8.0 - INFO_FONT
	for w3 in infos:
		var t3: Dictionary = texts.get(_lk(w3), {})
		prims.append({"kind": "info_line", "text": str(t3.get("text", "")),
			"at": Vector2((vp.x - bar_w) * 0.5, info_y), "font": INFO_FONT,
			"color": INK_60, "icon": str(t3.get("icon", "HOLLOW_RING"))})
		info_y -= INFO_FONT + 4.0

	# —— 升档中性细字（无图标、不占配额）——
	var note_y: float = 288.0
	for w4 in notes:
		var t4: Dictionary = texts.get(_lk(w4), {})
		prims.append({"kind": "note_line", "text": str(t4.get("text", "")),
			"at": Vector2((vp.x - bar_w) * 0.5, note_y), "font": NOTE_FONT, "color": INK_60})
		note_y -= NOTE_FONT + 4.0

	# —— 自检汇总 ——
	var violations: Array = []
	if not bool(checks["bar_ok"]):
		violations.append("全局警告栏 %d > %d" % [bar_list.size(), MAX_BAR])
	if not bool(checks["ring_ok"]):
		violations.append("环外缘 %d > %d" % [ring_list.size(), MAX_RING])
	var seen_attr: Array = []
	for w5 in tag_map:
		if seen_attr.has(int(w5)):
			violations.append("属性 %d 的 tag 重复" % int(w5))
		seen_attr.append(int(w5))
	checks["violations"] = violations

	return {"prims": prims, "checks": checks}


## 供外部（测试）复用：把一屏数据反过来喂给控件再取原语
func set_view(view: Dictionary) -> void:
	_view = view
	queue_redraw()


func _level_color(level: String) -> Color:
	match level:
		"red":
			return WARN_RED
		"yellow":
			return WARN_YELLOW
	return PAPER_60


# ——— 绘制：只消费原语 ———
func _draw() -> void:
	if _view.is_empty():
		return
	var packed: Dictionary = build_primitives(_view)
	for p in packed["prims"]:
		match str(p.get("kind", "")):
			"bar_bg":
				draw_rect(p["rect"], p["color"], true)
			"bar_icon":
				_draw_icon(p["rect"].position + Vector2(ICON_SIZE, ICON_SIZE) * 0.5,
					str(p["icon"]), p["color"])
			"bar_text":
				_draw_text(str(p["text"]), p["at"], int(p["font"]), p["color"],
					HORIZONTAL_ALIGNMENT_LEFT)
			"ring_mark":
				_draw_icon(p["pos"], str(p["icon"]), p["color"])
			"row_tag":
				var r: Rect2 = p["rect"]
				draw_rect(r, Color(INK.r, INK.g, INK.b, 0.55), true)
				_draw_icon(r.position + Vector2(9.0, r.size.y * 0.5), str(p["icon"]), p["color"])
				_draw_text(str(p["glyph"]), r.position + Vector2(20.0, r.size.y * 0.5 + 5.0),
					TAG_FONT, PAPER, HORIZONTAL_ALIGNMENT_LEFT)
				_draw_text(str(p["text"]), r.position + Vector2(38.0, r.size.y * 0.5 + 5.0),
					TAG_FONT, PAPER, HORIZONTAL_ALIGNMENT_LEFT)
			"info_line":
				draw_arc(p["at"] + Vector2(-8.0, -4.0), 3.0, 0.0, TAU, 10, INK_60, 1.0, true)
				_draw_text(str(p["text"]), p["at"], int(p["font"]), p["color"],
					HORIZONTAL_ALIGNMENT_LEFT)
			"note_line":
				_draw_text(str(p["text"]), p["at"], int(p["font"]), p["color"],
					HORIZONTAL_ALIGNMENT_LEFT)
			_:
				pass


func _draw_icon(center: Vector2, icon: String, col: Color) -> void:
	var h: float = ICON_SIZE * 0.5
	match icon:
		"WARN_TRIANGLE":
			draw_colored_polygon(PackedVector2Array([
				center + Vector2(0.0, -h), center + Vector2(-h * 0.9, h * 0.7),
				center + Vector2(h * 0.9, h * 0.7)]), col)
		"CROSS_SQUARE":
			draw_line(center + Vector2(-h * 0.7, -h * 0.7), center + Vector2(h * 0.7, h * 0.7), col, 1.6, true)
			draw_line(center + Vector2(-h * 0.7, h * 0.7), center + Vector2(h * 0.7, -h * 0.7), col, 1.6, true)
		"HOLLOW_RING":
			draw_arc(center, h * 0.6, 0.0, TAU, 12, col, 1.0, true)
		_:
			pass


func _draw_text(txt: String, pos: Vector2, fs: int, col: Color, align: int) -> void:
	var f := ThemeDB.fallback_font
	if f == null:
		return
	draw_string(f, pos, txt, align, -1, fs, col)
