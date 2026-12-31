# 施法常量表（只读）· 数值真源 = S1 §3.6/§3.7/§4.2/§5.3 + S3 §3.2 + S2 §3.4
class_name CastingConstTable
extends Resource

@export var scale: int = 0                     # E100 = w × (scale + C) 的基准
@export var cooldown_ms_per_cost: int = 0      # 冷却（ms / 念）
@export var overload_cost: int = 0             # 过载阈值（totalCost ≥ X）
@export var overload_stun_ms: int = 0          # 过载硬直
@export var cost_cap: int = 0                  # 单线念费上限
@export var c_clamp_lo: int = 0                # C 夹紧下界
@export var c_clamp_hi: int = 0                # C 夹紧上界
@export var void_charge_mod_pct: int = 0       # 虚显 充能修正（%）
@export var overload_cooldown_mod_pct: int = 0 # 过载 冷却修正（%）
@export var entropy_k: int = 0                 # entropyDelta = ceil(p虚 × K)
@export var scale_caps: PackedInt32Array = PackedInt32Array()    # 势上限（W ≤ cap），4 阶
@export var scale_codes: PackedStringArray = PackedStringArray() # SHU/FA/ZONG/JIN
@export var scale_mults_ppm: PackedInt32Array = PackedInt32Array() # 1000/1250/1500/1800
