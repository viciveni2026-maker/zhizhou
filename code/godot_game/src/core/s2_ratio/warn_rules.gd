# S2 §4.10 警告八码（M0-03b）· 静态警告 + 「当前 → 改后」差分警告
# 纪律：码 / args 个数 / 席位中文 / 属性中文全部取自 name_tables.tres；阈值取 thresholds.tres。
# 判定仍用整数交叉相乘（永不因显示舍入变档）；args 全按 §4.12 顺序为字符串。
extends RefCounted

var _s2
var _nt
var _th


func _init(s2_ratio, name_tables, thresholds) -> void:
	_s2 = s2_ratio
	_nt = name_tables
	_th = thresholds


func elem_zh(a: int) -> String:
	return str(_nt.elem_zh[a])


func fmt_p(p_permille: int) -> String:
	return "%d.%d" % [p_permille / 10, p_permille % 10]


func fmt_tenths(x: int) -> String:
	return "%d.%d" % [x / 10, x % 10]


func _arglen(code: String) -> int:
	for i in range(_nt.warn_codes.size()):
		if str(_nt.warn_codes[i]) == code:
			return int(_nt.warn_arglen[i])
	push_error("warn_rules: 未知警告码 %s" % code)
	return -1


func _warn(code: String, args: Array, level: String, extra: Dictionary = {}) -> Dictionary:
	if args.size() != _arglen(code):
		push_error("warn_rules: %s args 个数 %d 应为 %d" % [code, args.size(), _arglen(code)])
	var w := {"code": code, "level": level, "messageKey": "template.warn." + code, "args": args}
	for k in extra:
		w[k] = extra[k]
	return w


## 上档缺口（分子差）：第一个使 th*T > 100*A 的阈值
func num_up(a_attr: int, t: int) -> int:
	var ths: PackedInt32Array = _th.thresholds
	for th in ths:
		if th * t > 100 * a_attr:
			return th * t - 100 * a_attr
	return -1


## 静态警告（当前态自身可报的）：席位满 / 过载 / 纯泛 / 逆法未现
func static_warnings(state: String, dropped: Array, casting: Dictionary,
		form: Dictionary, vv: bool, p_permille: Array, total_cost: int) -> Array:
	var out: Array = []
	for d in dropped:
		if str(d["reason"]) != "SEAT_FULL":
			continue
		var kind: String = _s2.seat_kind(int(d["tier"]))
		var cap: int = _s2.seat_cap_of_kind(kind)
		out.append(_warn("WARN_SEAT_FULL",
			[_nt.seat_kind_zh[_nt.seat_kind_codes.find(kind)], str(cap),
				elem_zh(int(d["attr"])), fmt_p(int(p_permille[int(d["attr"])]))], "info"))
	if bool(casting["overloaded"]):
		out.append(_warn("WARN_OVERLOAD",
			[str(total_cost), str(int(casting["overloadStunMs"]))], "info"))
	if state == "PURE_PAN":
		out.append(_warn("WARN_PURE_PAN", [], "info"))
	if vv and form["inverseLaws"].size() == 0:
		out.append(_warn("INFO_LAW_NOT_PRESENT", [], "info"))
	return out


## 差分警告（改前 → 改后）：掉档（红）/ 逼近上下档（黄）/ 虚显失效（红）
## before / after 均为 resolve 结果（需 effective.{A_attr,T,pPermille,tier}）
func diff_warnings(before: Dictionary, after: Dictionary) -> Array:
	var out: Array = []
	var be: Dictionary = before["effective"]
	var ae: Dictionary = after["effective"]
	var yellow: int = int(_th.yellow_margin_tenths)
	for x in range(6):
		var rb: int = int(be["tier"][x])
		var ra: int = int(ae["tier"][x])
		var t_b: int = int(be["T"])
		var t_a: int = int(ae["T"])
		if ra < rb:
			out.append(_warn("WARN_CLIFF_DROP",
				[elem_zh(x), str(_s2.tier_lb(rb)),
					fmt_p(int(be["pPermille"][x])), fmt_p(int(ae["pPermille"][x]))], "red",
				{"attr": x, "thresholdPct": _s2.tier_lb(rb)}))
			continue
		if ra == rb:
			var nu_b: int = num_up(int(be["A_attr"][x]), t_b)
			var nu_a: int = num_up(int(ae["A_attr"][x]), t_a)
			if nu_b >= 0 and nu_a >= 0 and 10 * nu_a <= yellow * t_a and nu_a * t_b < nu_b * t_a:
				var g: Dictionary = _s2.next_tier_gap(int(ae["A_attr"][x]), t_a)
				var gap: int = (20 * nu_a + t_a) / (2 * t_a)
				out.append(_warn("WARN_NEAR_UP",
					[elem_zh(x), str(int(g["upThresholdPct"])), fmt_tenths(gap)], "yellow",
					{"attr": x}))
			if ra >= 1:
				var nd_a: int = _s2.num_dn(int(ae["A_attr"][x]), t_a, ra)
				var nd_b: int = _s2.num_dn(int(be["A_attr"][x]), t_b, rb)
				if 10 * nd_a <= yellow * t_a and nd_a * t_b < nd_b * t_a:
					var gap2: int = (20 * nd_a + t_a) / (2 * t_a)
					out.append(_warn("WARN_NEAR_DOWN",
						[elem_zh(x), fmt_tenths(gap2)], "yellow", {"attr": x}))
	if _s2.vis_void(be["A_attr"], be["T"]) and not _s2.vis_void(ae["A_attr"], ae["T"]):
		out.append(_warn("WARN_VOID_LOST", [elem_zh(5)], "red", {"attr": 5}))
	return out
