# S1 · 基础权重与念费（纯 RefCounted，无副作用）
# 数值全部读 data/config/*.tres；本文件不写任何阈值/系数。
# 口径来源：GDD-S1 §3.6 常量表 / §3.7 势表 / §4.1 E100 / §4.2 冷却与过载 / §5.3 castingOf
class_name S1Weight
extends RefCounted

var _cst


func _init(casting_consts) -> void:
	_cst = casting_consts


## 势：W ≤ cap 取该阶。返回 {"code": "SHU".., "multPpm": 1000..}
func scale_of(w_sum: int) -> Dictionary:
	for i in _cst.scale_caps.size():
		if w_sum <= _cst.scale_caps[i]:
			return {"code": _cst.scale_codes[i], "multPpm": _cst.scale_mults_ppm[i]}
	push_error("S1.scale_of: W=%d 超念费上限 %d" % [w_sum, _cst.cost_cap])
	return {"code": "", "multPpm": 0}


## E100 = w × (SCALE + C)
func e100(w: int, c: int) -> int:
	return w * (_cst.scale + c)


## C = clamp(raw, lo, hi)
func clamp_c(raw: int) -> int:
	return clampi(raw, _cst.c_clamp_lo, _cst.c_clamp_hi)


## castingOf(totalCost)：冷却与过载只认 totalCost（GDD-S1 §5.3）
func casting_of(total_cost: int) -> Dictionary:
	var overloaded: bool = total_cost >= _cst.overload_cost
	return {
		"cooldownMs": total_cost * _cst.cooldown_ms_per_cost,
		"overloaded": overloaded,
		"overloadStunMs": _cst.overload_stun_ms if overloaded else 0,
	}


## 最终冷却（合成权归 S2，公式见 GDD-S2 §4.9）：cd × (100 + charge + 过载修正) div 100
func final_cooldown_ms(cooldown_ms: int, charge_mod_pct: int, overloaded: bool) -> int:
	var mod_pct: int = 100 + charge_mod_pct + (_cst.overload_cooldown_mod_pct if overloaded else 0)
	return cooldown_ms * mod_pct / 100
