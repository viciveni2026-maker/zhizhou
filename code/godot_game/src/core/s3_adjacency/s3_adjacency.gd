# S3 · 相邻关系与有效权重修正（纯 RefCounted）
# 口径来源：GDD-S3 §3.1 关系表 / §3.2 贡献表与夹紧 / §5.1 一句话职责
# 纪律：关系判定 → 贡献分 → C 合成夹紧 → E100，一次记账；不改念费。
class_name S3Adjacency
extends RefCounted

const VOID := 5

var _contrib
var _s1
var _rel_idx: Dictionary = {}     # "STACK" -> 代码枚举下标


func _init(contrib, s1) -> void:
	_contrib = contrib
	_s1 = s1
	for i in _contrib.relation_ids.size():
		_rel_idx[_contrib.relation_ids[i]] = i


## GDD-S3 §3.1：任一方为虚 → 乱；否则 d = (b − a) mod 5 分派
## d=0 叠 / 1 生 / 2 激 / 3 役 / 4 承
func relation_index(a: int, b: int) -> int:
	if a == VOID or b == VOID:
		return _rel_idx["CHAOS"]
	var d: int = ((b - a) % 5 + 5) % 5
	match d:
		0:
			return _rel_idx["STACK"]
		1:
			return _rel_idx["GENERATE"]
		2:
			return _rel_idx["CLASH"]
		3:
			return _rel_idx["OPPRESS"]
		_:
			return _rel_idx["RECEIVE"]


func relation_name(idx: int) -> String:
	return _contrib.relation_names[idx]


## segments: [{attr:int, w:int}, ...]（线序 = 施放顺序）
## 返回 {"boundaries": [...], "runes": [...], "eAttrSum": [6], "eTotal": int}
func evaluate(segments: Array) -> Dictionary:
	var runes: Array = []
	for i in segments.size():
		runes.append({"elemIdx": i, "attr": int(segments[i]["attr"]),
			"w": int(segments[i]["w"]), "cLeft": 0, "cRight": 0})
	var bounds: Array = []
	for i in segments.size() - 1:
		var a: int = int(segments[i]["attr"])
		var b: int = int(segments[i + 1]["attr"])
		var rel: int = relation_index(a, b)
		var cp: int = _contrib.c_prev[rel]
		var cn: int = _contrib.c_next[rel]
		bounds.append({"boundaryIdx": i, "prevAttr": a, "nextAttr": b,
			"relation": rel, "relationName": _contrib.relation_names[rel],
			"cPrev": cp, "cNext": cn})
		runes[i]["cRight"] = cp
		runes[i + 1]["cLeft"] = cn
	var a_attr: Array = [0, 0, 0, 0, 0, 0]
	var t: int = 0
	for r in runes:
		var raw: int = int(r["cLeft"]) + int(r["cRight"])
		var c: int = _s1.clamp_c(raw)
		r["cRaw"] = raw
		r["c"] = c
		r["e100"] = _s1.e100(int(r["w"]), c)
		a_attr[int(r["attr"])] += int(r["e100"])
		t += int(r["e100"])
	return {"boundaries": bounds, "runes": runes, "eAttrSum": a_attr, "eTotal": t}
