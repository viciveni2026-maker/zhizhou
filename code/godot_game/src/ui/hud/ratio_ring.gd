extends Control
## M0-04 比例环（Ratio Ring）
## 规格来源：ART-001 §5.3（8 刻 / 9 档标 / 染点 / ⚠✕ 双态）+ A11Y-REQ-001 §4（96/48/24 冻结）
## 纪律：本控件是 Control + _draw，**不建子节点**；档名 / 阈值一律从 thresholds.tres 读，
##       源码内不出现档名与阈值字面量（m0_check_tables 的 I6 会扫注释）。
## 结构：几何计算全部在 build_primitives() 里产出「绘制原语」纯数据，_draw() 只负责把原语画出来。
##       这样 headless 单测可以直接断言几何（不需要真实渲染）。

const THRESHOLDS_PATH = "res://data/config/thresholds.tres"

# ——— 观感常量（视觉参数，不是规则数值）———
const SIZES = [96, 48, 24]
const RADIUS = {96: 40.0, 48: 19.0, 24: 9.0}
const THICK_MAX = {96: 9.0, 48: 4.5, 24: 2.5}
const TICK_STEP_DEG = 18.0          # 5% 一档 → 18°
const TICK_PER_SEG_FULL = 8          # 96px：每段 8 枚（淡刻 7 + 高亮 1）
const TICK_PER_SEG_MED = 3           # 48px：12 点起点刻 + 下档刻 + 顶档刻
const TICK_PER_SEG_SMALL = 0         # 24px：无刻
const TICK_HI_W = 1.5
const TICK_LO_W = 1.0
const TICK_LO_LEN = 3.0
const TICK_HI_LEN = 5.0
const OUT_DOT_R = {96: 4.0, 48: 2.0, 24: 1.5}
const MAX_CLIFF_MARKS = 2            # 环外缘同时 ≤ 2 枚（G12④）
const START_DEG = -90.0              # 12 点起点，顺时针为正

const RING_ATTRS = ["JIN", "WOOD", "WATER", "FIRE", "EARTH", "VOID"]
const ATTR_GLYPH = {
	"JIN": "金", "WOOD": "木", "WATER": "水", "FIRE": "火", "EARTH": "土", "VOID": "虚",
}
const ATTR_COLOR = {
	"JIN": Color(0.83, 0.68, 0.22),
	"WOOD": Color(0.30, 0.55, 0.30),
	"WATER": Color(0.24, 0.45, 0.62),
	"FIRE": Color(0.78, 0.30, 0.20),
	"EARTH": Color(0.60, 0.44, 0.26),
	"VOID": Color(0.42, 0.42, 0.46),
}
const PAPER = Color(0.93, 0.90, 0.84)
const INK = Color(0.10, 0.10, 0.12)
const WARN_YELLOW = Color(0.86, 0.72, 0.26)
const WARN_RED = Color(0.72, 0.16, 0.16)

# ——— 席位 → 段宽阶梯（ART §5.3「不新增色相」，靠弧宽 + 描边 + 虚影表达）———
const SEAT_WIDTH_PCT = {"MAIN": 100, "NEXT": 80, "TRACE": 60, "STAIN": 0, "NONE": 0}

var _th = null            # ThresholdTable（只读）
var _view: Dictionary = {}
var _ready_ok := false

func _ready() -> void:
	_load_tables()
	set_process(false)

func _load_tables() -> void:
	if _th != null:
		_ready_ok = true
		return
	var res = load(THRESHOLDS_PATH)
	if res == null:
		push_error("ratio_ring: 缺 %s" % THRESHOLDS_PATH)
		return
	_th = res
	_ready_ok = true

## 外部注入：{size_px, segments:[{attr,p_permille,tier_rank,seat,is_void}], main_state, center_glyph,
##            casting_points, cliff:[{attr,mark,deg_pct}], void_lost:bool}
func configure(view: Dictionary) -> void:
	_load_tables()
	_view = view.duplicate(true)
	var s = int(_view.get("size_px", SIZES[0]))
	if not SIZES.has(s):
		push_error("ratio_ring: size_px 必须是 %s" % str(SIZES))
	custom_minimum_size = Vector2(s, s)
	size = Vector2(s, s)
	queue_redraw()

func tier_name_of(p_permille: int) -> String:
	## 档位名 = thresholds.tres 的 tier_names[tier_rank]（不从源码字面量取）
	if _th == null:
		return ""
	var ths: PackedInt32Array = _th.thresholds
	var rank := 0
	for i in range(ths.size()):
		if p_permille >= ths[i] * 10:
			rank = i + 1
	return str(_th.tier_names[rank])

func tick_count_for(size_px: int, seg_count: int) -> int:
	## 每段刻数 × 可画弧的段数（低于虚显阈值的段不画弧 → 也不画刻）
	match size_px:
		96: return TICK_PER_SEG_FULL * seg_count
		48: return TICK_PER_SEG_MED * seg_count
		_: return TICK_PER_SEG_SMALL * seg_count

## ——— 纯几何：产出绘制原语（单测直接断言这里）———
func build_primitives(size_px: int) -> Array:
	var out: Array = []
	if _th == null:
		return out
	var r: float = RADIUS.get(size_px, 40.0)
	var th_max: float = THICK_MAX.get(size_px, 9.0)
	var center := Vector2(size_px * 0.5, size_px * 0.5)
	out.append({"kind": "base_ring", "r": r, "w": 1.0, "color": INK})

	var segs: Array = _view.get("segments", [])
	# 按 RING_ATTRS 固定序排序（顺序 = ART §5.3：金木水火土虚，顺时针共 12 点起点）
	var ordered: Array = []
	for a in RING_ATTRS:
		for s in segs:
			if str(s.get("attr", "")) == a:
				ordered.append(s)
	# 段起点用整数千分比累加，避免浮点漂移
	var cum_pm := 0
	for s in ordered:
		var attr := str(s.get("attr", ""))
		var p_pm := int(s.get("p_permille", 0))
		var seat := str(s.get("seat", "NONE"))
		var is_void := bool(s.get("is_void", attr == "VOID"))
		var a0 := START_DEG + float(cum_pm) * 0.001 * 360.0
		var a1 := START_DEG + float(cum_pm + p_pm) * 0.001 * 360.0
		cum_pm += p_pm

		var w_pct := int(SEAT_WIDTH_PCT.get(seat, 0))
		var hollow: bool = seat == "STAIN"
		# 显隐只由「有效占比 ≥ 虚显阈值(5%)」决定：最低可画档(5–10%)本就 ≥5%，更低(<5%)一律不画弧
		var drawable: bool = p_pm >= int(_th.void_visible_pct) * 10

		if drawable and size_px >= 48:
			# 虚段优先走断线弧（无彩、不发光）：「虚在场即显」= 有虚爻 且 ≥5%
			if is_void:
				out.append({"kind": "arc_dashed", "attr": attr, "from": a0, "to": a1,
					"r": r, "w": maxf(1.5, th_max * 0.5), "color": _attr_color(attr, 0.75)})
			elif hollow:
				# 染（5–10%）：空心描边弧，不填实、不发光
				out.append({"kind": "arc_hollow", "attr": attr, "from": a0, "to": a1,
					"r": r, "w": 1.5 if size_px >= 96 else 1.0, "color": _attr_color(attr, 0.5)})
			else:
				var w := th_max * float(w_pct) / 100.0
				var col := _attr_color(attr, 0.35 if seat == "TRACE" else 1.0)
				out.append({"kind": "arc", "attr": attr, "from": a0, "to": a1,
					"r": r, "w": w, "color": col})
				if seat == "MAIN":
					out.append({"kind": "edge", "attr": attr, "from": a0, "to": a1,
						"r": r + th_max * 0.5, "w": 1.0, "color": PAPER})
		elif drawable and size_px < 48:
			# 24px：只画主 / 次（≥20%）段；痕改外缘痕点、染改外缘染点
			if p_pm >= next_min_pct() * 10 and not hollow:
				out.append({"kind": "arc", "attr": attr, "from": a0, "to": a1,
					"r": r, "w": float(THICK_MAX.get(size_px, 2.5)) * float(w_pct) / 100.0, "color": _attr_color(attr, 1.0)})
			else:
				out.append({"kind": "outside_dot", "attr": attr, "deg": (a0 + a1) * 0.5,
					"r": OUT_DOT_R.get(size_px, 1.5), "hollow": hollow, "color": _attr_color(attr, 0.6)})

		# 段内阈值刻度
		if p_pm > 0 and seat != "NONE":
			out.append_array(_segment_ticks(size_px, attr, a0, p_pm, r, th_max))

	# 环心：glyph + 有效占比（ART：环上不写念点，念点属爻符侧）
	var glyph := str(_view.get("center_glyph", ""))
	var main_pm := int(_view.get("main_p_permille", -1))
	if glyph != "":
		out.append({"kind": "center_glyph", "text": glyph, "center": center})
	if main_pm >= 0 and size_px >= 48:
		out.append({"kind": "center_text", "text": fmt_pct(main_pm), "center": center,
			"below": float(size_px) * 0.30})

	# 档位标（9 档各 1 个文字 tag 的取值：这里只产「主成分档位名」供环外右下显示）
	var main_attr := str(_view.get("main_attr", ""))
	if main_attr != "" and main_pm >= 0 and size_px >= 48:
		out.append({"kind": "tier_tag", "text": tier_name_of(main_pm), "attr": main_attr,
			"at": center + Vector2(float(size_px) * 0.28, -float(size_px) * 0.34)})

	# 悬崖双态：环外缘 ≤ 2 枚（红 > 黄 → 距阈值近）
	var cliff: Array = _view.get("cliff", [])
	cliff.sort_custom(_cliff_order)
	var n := 0
	for c in cliff:
		if n >= MAX_CLIFF_MARKS:
			break
		var deg := START_DEG + float(int(c.get("deg_pct", 0))) * 0.01 * 360.0
		out.append({"kind": "cliff", "attr": str(c.get("attr", "")), "mark": str(c.get("mark", "tri")),
			"deg": deg, "r": r + th_max * 0.5 + 3.0,
			"color": WARN_RED if str(c.get("mark", "")) == "cross" else WARN_YELLOW})
		n += 1

	# 虚显失效：不画虚段 + 环外灰「舍」刻（由 void_lost 表达，虚段已不 drawable）
	if bool(_view.get("void_lost", false)):
		out.append({"kind": "void_lost_mark", "text": "舍", "color": Color(0.5, 0.5, 0.5, 1.0)})

	# 念点记号：环**外**独立字段（ART：环上不写念点）
	if _view.has("casting_points"):
		out.append({"kind": "casting_outside", "text": "念 %d" % int(_view.get("casting_points", 0)),
			"color": PAPER})
	return out

func _segment_ticks(size_px: int, attr: String, a0: float, p_pm: int, r: float, arc_thick: float) -> Array:
	var out: Array = []
	if size_px == 96:
		var hi_idx := _next_tier_index(p_pm)     # 1..8，0 表示已顶档
		for k in range(1, TICK_PER_SEG_FULL + 1):
			out.append({"kind": "tick", "attr": attr, "deg": a0 + TICK_STEP_DEG * float(k),
				"hi": k == hi_idx, "len": TICK_HI_LEN if k == hi_idx else TICK_LO_LEN,
				"r": r + arc_thick * 0.5, "w": TICK_HI_W if k == hi_idx else TICK_LO_W,
				"color": Color(PAPER.r, PAPER.g, PAPER.b, 0.8) if k == hi_idx else Color(INK.r, INK.g, INK.b, 0.4)})
	elif size_px == 48:
		# 12 点起点刻 + 下档刻 + 顶档刻（去重：顶档 = 第 8 枚）
		var marks: Array = [0]
		var hi_idx := _next_tier_index(p_pm)
		if hi_idx > 0:
			marks.append(hi_idx)
		if not marks.has(TICK_PER_SEG_FULL):
			marks.append(TICK_PER_SEG_FULL)
		for k in marks:
			out.append({"kind": "tick", "attr": attr, "deg": a0 + TICK_STEP_DEG * float(k),
				"hi": k == hi_idx and k != 0, "len": TICK_HI_LEN if k == hi_idx and k != 0 else TICK_LO_LEN,
				"r": r + arc_thick * 0.5, "w": TICK_HI_W if k == hi_idx and k != 0 else TICK_LO_W,
				"color": Color(PAPER.r, PAPER.g, PAPER.b, 0.8) if k == hi_idx and k != 0 else Color(INK.r, INK.g, INK.b, 0.4)})
	return out

## 下一档刻的下标（1..8）；已顶档返回 0
func _next_tier_index(p_pm: int) -> int:
	var ths: PackedInt32Array = _th.thresholds
	for i in range(ths.size()):
		if p_pm < ths[i] * 10:
			return i + 1
	return 0

func th_max_pct() -> int:
	## 顶档阈值，从表读，不写字面量
	var ths: PackedInt32Array = _th.thresholds
	return ths[ths.size() - 1]

func next_min_pct() -> int:
	## 「次」档下界：seat_kinds 里第一个 NEXT 档对应阈值的下界，全部从 .tres 读
	var kinds: PackedStringArray = _th.seat_kinds
	for i in range(kinds.size()):
		if kinds[i] == "NEXT" and i >= 1:
			return int(_th.thresholds[i - 1])
	return th_max_pct()

func fmt_pct(p_permille: int) -> String:
	return "%.1f%%" % (float(p_permille) / 10.0)

func _attr_color(attr: String, alpha: float) -> Color:
	var c: Color = ATTR_COLOR.get(attr, INK)
	return Color(c.r, c.g, c.b, alpha)

func _cliff_order(a, b) -> bool:
	# 红 > 黄；同级 → 掉档幅度大 → 距阈值近（由 deg_pct 的「缺口」近似，这里用 mark 与 gap 排序）
	var ra := str(a.get("mark", "")) == "cross"
	var rb := str(b.get("mark", "")) == "cross"
	if ra != rb:
		return ra
	var ga := float(a.get("gap_tenths", 0.0))
	var gb := float(b.get("gap_tenths", 0.0))
	return ga < gb

## ——— 绘制：只消费原语 ———
func _draw() -> void:
	for p in build_primitives(int(_view.get("size_px", 96))):
		var c := Vector2(size.x * 0.5, size.y * 0.5)
		match str(p.get("kind", "")):
			"base_ring":
				draw_arc(c, float(p["r"]), 0.0, TAU, 64, p["color"], float(p["w"]), true)
			"arc":
				draw_arc(c, float(p["r"]), deg_to_rad(float(p["from"])), deg_to_rad(float(p["to"])),
					maxi(8, int(abs(float(p["to"]) - float(p["from"])))), p["color"], float(p["w"]), true)
			"arc_hollow", "edge":
				draw_arc(c, float(p["r"]), deg_to_rad(float(p["from"])), deg_to_rad(float(p["to"])),
					maxi(8, int(abs(float(p["to"]) - float(p["from"])))), p["color"], float(p["w"]), true)
			"arc_dashed":
				_draw_dashed(c, float(p["r"]), float(p["from"]), float(p["to"]), float(p["w"]), p["color"])
			"tick":
				var a := deg_to_rad(float(p["deg"]))
				var rr: float = float(p["r"])
				var d := Vector2(cos(a), sin(a))
				draw_line(c + d * rr, c + d * (rr + float(p["len"])), p["color"], float(p["w"]), true)
			"outside_dot":
				var a2 := deg_to_rad(float(p["deg"]))
				var rr2: float = float(p["r"]) + OUT_DOT_R.get(int(_view.get("size_px", 96)), 1.5)
				var pos := c + Vector2(cos(a2), sin(a2)) * rr2
				if bool(p.get("hollow", false)):
					draw_arc(pos, float(p["r"]), 0.0, TAU, 12, p["color"], 1.0, true)
				else:
					draw_circle(pos, float(p["r"]), p["color"])
			"cliff":
				var a3 := deg_to_rad(float(p["deg"]))
				var pos3 := c + Vector2(cos(a3), sin(a3)) * float(p["r"])
				if str(p["mark"]) == "cross":
					draw_line(pos3 + Vector2(-3, -3), pos3 + Vector2(3, 3), p["color"], 1.5, true)
					draw_line(pos3 + Vector2(-3, 3), pos3 + Vector2(3, -3), p["color"], 1.5, true)
				else:
					draw_colored_polygon(PackedVector2Array([pos3 + Vector2(0, -4), pos3 + Vector2(-3.5, 2), pos3 + Vector2(3.5, 2)]), p["color"])
			"center_glyph":
				var sz_g := int(_view.get("size_px", 96))
				var fs_g := 13 if sz_g >= 96 else (10 if sz_g >= 48 else 7)
				_draw_text(str(p["text"]), c - Vector2(0, 5 if sz_g >= 48 else 3), fs_g, INK)
			"center_text":
				_draw_text(str(p["text"]), c + Vector2(0, float(p["below"]) - 2), 9 if int(_view.get("size_px", 96)) >= 96 else 7, INK)
			"tier_tag":
				_draw_text(str(p["text"]), p["at"], 8, INK)
			"void_lost_mark":
				_draw_text(str(p["text"]), c + Vector2(-RADIUS.get(int(_view.get("size_px", 96)), 40.0) - 8.0, 0), 8, p["color"])
			"casting_outside":
				_draw_text(str(p["text"]), c + Vector2(float(RADIUS.get(int(_view.get("size_px", 96)), 40.0)) + 2.0, -float(RADIUS.get(int(_view.get("size_px", 96)), 40.0)) + 6.0), 7, p["color"])
			_:
				pass

func _draw_dashed(c: Vector2, r: float, from_deg: float, to_deg: float, w: float, col: Color) -> void:
	var span := to_deg - from_deg
	var segs := maxi(4, int(abs(span) / 6.0))
	for i in range(segs):
		if i % 2 == 1:
			continue
		var a := deg_to_rad(from_deg + span * float(i) / float(segs))
		var b := deg_to_rad(from_deg + span * float(i + 1) / float(segs))
		draw_arc(c, r, a, b, 6, col, w, true)

func _draw_text(txt: String, pos: Vector2, fs: int, col: Color) -> void:
	var f := ThemeDB.fallback_font
	if f == null:
		return
	draw_string(f, pos, txt, HORIZONTAL_ALIGNMENT_CENTER, -1, fs, col)
