# S5 §4.8 命名文法（M0-03b）· 产出 spellName / spellNameEn / nameSlots
# 纪律：所有字符取自 name_tables.tres；本文件不含任何档名/阈值/中文字面量（I6 会扫注释与代码）。
# 结构：纯 RefCounted，不碰节点树；由 ResolveFacade 装配后统一调用。
extends RefCounted

const VOID := 5

var _nt
var _idx: Dictionary = {}          # name key -> 下标
var _sep: String = ""


func _init(name_tables) -> void:
	_nt = name_tables
	for i in range(_nt.name_keys.size()):
		_idx[str(_nt.name_keys[i])] = i
	_sep = str(_nt.sep)


func _zh(key: String) -> String:
	return str(_nt.name_zh[_idx[key]])


func _en(key: String) -> String:
	return str(_nt.name_en[_idx[key]])


func _code(a: int) -> String:
	return str(_nt.elem_code[a])


## 主字（含虚行，虚作代主字时用）
func main_zh(a: int) -> String:
	return _zh("name.char.main." + _code(a))


func main_en(a: int) -> String:
	return _en("name.char.main." + _code(a))


## 痕字（五行；虚不参与）
func trace_zh(a: int) -> String:
	return _zh("name.char.trace." + _code(a))


func trace_en(a: int) -> String:
	return _en("name.char.trace." + _code(a))


## 合体字（并主）：键 = 较小属性码 _ 较大属性码
func combine_zh(x: int, y: int) -> String:
	var lo: int = min(x, y)
	var hi: int = max(x, y)
	return _zh("name.char.combine." + _code(lo) + "_" + _code(hi))


func combine_en(x: int, y: int) -> String:
	var lo: int = min(x, y)
	var hi: int = max(x, y)
	return _en("name.char.combine." + _code(lo) + "_" + _code(hi))


func scale_zh(code: String) -> String:
	return _zh("name.scale." + code)


func scale_en(code: String) -> String:
	return _en("name.scale." + code)


## 术式名（当主 / 代主；S1 §3.1）
func technique_zh(a: int) -> String:
	return str(_nt.technique_zh[a])


func technique_en(a: int) -> String:
	return str(_nt.technique_en[a])


## 附性名（当次；不进名）
func affinity_zh(a: int) -> String:
	return str(_nt.affinity_zh[a])


## 逆法名
func law_zh_by_code(code: String) -> String:
	for i in range(_nt.law_codes.size()):
		if str(_nt.law_codes[i]) == code:
			return str(_nt.law_zh[i])
	return ""


## 席位中文（主/次/痕/染）
func seat_kind_zh(kind: String) -> String:
	for i in range(_nt.seat_kind_codes.size()):
		if str(_nt.seat_kind_codes[i]) == kind:
			return str(_nt.seat_kind_zh[i])
	return ""


## §4.8 文法：scale · body (+ ·妄 / ·Unmade)
## seats = {main:[], next:[], trace:[], stain:[]}；vis = 虚显（有效占比 ≥ 阈值）
func build_name(scale_code: String, state: String, seats: Dictionary, vis: bool) -> Dictionary:
	var nx: int = int(seats["next"][0]) if seats["next"].size() > 0 else -1
	var tx: int = int(seats["trace"][0]) if seats["trace"].size() > 0 else -1
	var next_zh: String = "" if (nx < 0 or nx == VOID) else main_zh(nx)
	var next_en: String = "" if (nx < 0 or nx == VOID) else main_en(nx)
	var trace_zh_s: String = "" if (tx < 0 or tx == VOID) else trace_zh(tx)
	var trace_en_s: String = "" if (tx < 0 or tx == VOID) else trace_en(tx)

	var core_zh := ""
	var core_en := ""
	match state:
		"SINGLE_MAIN":
			var m: int = int(seats["main"][0])
			core_zh = main_zh(m)
			core_en = main_en(m)
		"DUAL_MAIN":
			core_zh = combine_zh(int(seats["main"][0]), int(seats["main"][1]))
			core_en = combine_en(int(seats["main"][0]), int(seats["main"][1]))
		"VOID_MAIN":
			var vzh: String = _zh("name.core.VOID_MAIN")
			var ven: String = _en("name.core.VOID_MAIN")
			return {"zh": scale_zh(scale_code) + _sep + vzh,
				"en": scale_en(scale_code) + _sep + ven,
				"slots": {"mainSlot": vzh, "nextSlot": "", "traceSlot": "",
					"voidSuffix": false}, "core": vzh}
		"PAN":
			var lz: String = _zh("name.core.PAN") + main_zh(int(seats["main"][0]))
			var le: String = _en("name.core.PAN") + main_en(int(seats["main"][0]))
			core_zh = lz
			core_en = le
		"PURE_PAN":
			core_zh = _zh("name.core.PAN")
			core_en = _en("name.core.PAN")
		"PERFECT":
			core_zh = _zh("name.core.PERFECT")
			core_en = _en("name.core.PERFECT")
		_:
			core_zh = _zh("name.core.VOID_ONLY")
			core_en = _en("name.core.VOID_ONLY")

	var body_zh: String = core_zh
	var body_en: String = core_en
	if state == "SINGLE_MAIN" or state == "DUAL_MAIN":
		# §4.8：泛相 / 纯泛 / 圆满 / 虚主 / 全虚 永不拼次字与痕字
		body_zh += next_zh
		body_en += next_en
		if trace_zh_s != "":
			var sep2: String = _sep if next_zh != "" else ""
			body_zh += sep2 + trace_zh_s
			body_en += sep2 + trace_en_s
	else:
		next_zh = ""
		next_en = ""
		trace_zh_s = ""
		trace_en_s = ""

	var suffix: bool = vis and state != "VOID_MAIN"
	var zh: String = scale_zh(scale_code) + _sep + body_zh
	var en: String = scale_en(scale_code) + _sep + body_en
	if suffix:
		zh += _zh("name.suffix.VOID")
		en += _en("name.suffix.VOID")
	return {"zh": zh, "en": en,
		"slots": {"mainSlot": core_zh, "nextSlot": next_zh, "traceSlot": trace_zh_s,
			"voidSuffix": suffix}, "core": core_zh}
