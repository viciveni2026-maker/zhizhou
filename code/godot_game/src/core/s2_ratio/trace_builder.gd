# S2 §4.11 判定明细 verdictTrace（M0-03b）· 九 key，顺序 1→9，args 全字符串
# 纪律：属性中文 / 档位名 / 术式名 / 附性与痕字 / 逆法名 全部来自 name_tables.tres + thresholds.tres；
#       本文件不持任何档名或阈值字面量。
extends RefCounted

var _s2
var _nt
var _th


func _init(s2_ratio, name_tables, thresholds) -> void:
	_s2 = s2_ratio
	_nt = name_tables
	_th = thresholds


func _elem(a: int) -> String:
	return str(_nt.elem_zh[a])


func _tier_zh(idx: int) -> String:
	return str(_th.tier_names[idx])


func _p(pm: int) -> String:
	return "%d.%d" % [pm / 10, pm % 10]


func _rel_zh(rel: String) -> String:
	# 关系中文取自 contrib_table（relation_ids → relation_names），避免本地字面量
	var k: int = _nt_rel_ids.find(rel)
	return str(_nt_rel_names[k]) if k >= 0 else ""


var _nt_rel_ids: PackedStringArray = PackedStringArray()
var _nt_rel_names: PackedStringArray = PackedStringArray()


func set_relation_table(contrib_table) -> void:
	_nt_rel_ids = contrib_table.relation_ids
	_nt_rel_names = contrib_table.relation_names


func _signed(x: int) -> String:
	# §4.11 例证口径：正数带 `+`，0 渲 `0`（不写 `+0`），负数原样
	return ("+%d" % x) if x > 0 else str(x)


## rs = resolve 结果字典（需 scale / base / effective / form / adjacency / mainState / ext）
func build_trace(rs: Dictionary) -> Array:
	var rows: Array = []
	var sc: Dictionary = rs["scale"]
	var base: Dictionary = rs["base"]
	var eff: Dictionary = rs["effective"]
	var form: Dictionary = rs["form"]

	# 1 scale
	rows.append({"key": "trace.scale",
		"args": [_nt_scale_zh(str(sc["code"])), str(int(base["wSum"])),
			str(int(base["totalCost"])), str(int(sc["multPpm"]) / 10)]})

	# 2 tier × 6（属性索引序）
	for x in range(6):
		rows.append({"key": "trace.tier",
			"args": [_tier_zh(int(eff["tier"][x])), _elem(x),
				_p(int(eff["pPermille"][x])), str(_s2.tier_lb(int(eff["tier"][x])))]})

	# 3 affinity（当次）
	for af in form["affinities"]:
		rows.append({"key": "trace.affinity",
			"args": [_elem(int(af["attr"])), str(af["label"]), str(int(af["coeffPpm"]))]})

	# 4 trace（当痕）
	for tr in form["traces"]:
		rows.append({"key": "trace.trace",
			"args": [_elem(int(tr["attr"])), str(tr["label"]), str(int(tr["coeffPpm"]))]})

	# 5 stain（当染）
	if form["stain"] != null:
		var st: Dictionary = form["stain"]
		rows.append({"key": "trace.stain",
			"args": [_elem(int(st["attr"])), str(st["label"]), str(int(st["coeffPpm"]))]})

	# 6 correction（每个相邻边界一行）
	for b in rs["adjacency"]["boundaries"]:
		rows.append({"key": "trace.correction",
			"args": [_elem(int(b["prevAttr"])), str(_nt_rel_names[int(b["relation"])]),
				_signed(int(b["cPrev"])), _signed(int(b["cNext"]))]})

	# 7 mainState
	var ms: String = str(rs["mainState"])
	var tech = form["technique"]
	match ms:
		"SINGLE_MAIN":
			rows.append({"key": "trace.mainState", "args": ["单主", _elem(int(tech["attrs"][0]))]})
		"DUAL_MAIN":
			rows.append({"key": "trace.mainState",
				"args": ["并主", _elem(int(tech["attrs"][0])), _elem(int(tech["attrs"][1])),
					str(tech["label"])]})
		"VOID_MAIN":
			var co: int = int(eff["coMainBase"])
			rows.append({"key": "trace.mainState",
				"args": ["虚主", _elem(5), _elem(co) if co >= 0 else "—"]})
		"PAN":
			rows.append({"key": "trace.mainState", "args": ["泛相", _elem(int(tech["attrs"][0]))]})
		"PURE_PAN":
			rows.append({"key": "trace.mainState", "args": ["纯泛"]})
		"PERFECT":
			rows.append({"key": "trace.mainState", "args": ["五行圆满"]})
		_:
			rows.append({"key": "trace.mainState", "args": ["全虚"]})

	# 8 void（虚显时）
	if bool(rs["visVoid"]):
		var laws: Array = form["inverseLaws"]
		var parts: Array = []
		for l in laws:
			parts.append(str(l["name"]))
		var laws_s: String = "+".join(parts) if parts.size() > 0 else "—"
		var n_s: String = "—" if ms == "VOID_ONLY" else str(int(form["lawN"]))
		rows.append({"key": "trace.void",
			"args": ["虚显", _p(int(eff["pPermille"][5])), n_s, laws_s,
				str(int(rs["ext"]["entropyDelta"]))]})

	# 9 seatFull（席位满被舍）
	for d in eff["dropped"]:
		if str(d["reason"]) != "SEAT_FULL":
			continue
		var kind: String = _s2.seat_kind(int(d["tier"]))
		var cap: int = _s2.seat_cap_of_kind(kind)
		var ki: int = _nt.seat_kind_codes.find(kind)
		rows.append({"key": "trace.seatFull",
			"args": [str(_nt.seat_kind_zh[ki]), str(cap), _elem(int(d["attr"])),
				_p(int(eff["pPermille"][int(d["attr"])]))]})
	return rows


func _nt_scale_zh(code: String) -> String:
	for i in range(_nt.name_keys.size()):
		if str(_nt.name_keys[i]) == "name.scale." + code:
			return str(_nt.name_zh[i])
	return ""
