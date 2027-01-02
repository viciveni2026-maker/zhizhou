extends RefCounted
## M0-08 单帧事件环（S7 §3.5 `EVENT_BUFFER_CAP = 128`）
## 语义：每帧 push，帧末由表现层消费后 clear。超容**不静默丢**：`overflow` 计数 +1 并返回 false
##        （S9-A09「超限有声不静默」同款纪律；任务卡 M0-08 要求正常战斗帧 overflow 0）。
## 实现：底层 `PackedInt32Array` **预分配 128×4**，用 `_n` 计数，push 只写下标不 append
##        （避免每帧扩容抖动 → 直接服务 tick p99 预算）。
## 事件编码：扁平四元组 [code, a, b, c]，code 见 `EV_*`。

const C = preload("res://src/combat/combat_consts.gd")

# ——— 事件码（对照 GDD-S7 §3.6 的 fxEvent / sfxEvent 子集）———
const EV_SHOT_SPAWN := 1      # fx.shot.spawn.<ELEM>，a = ELEM(0..5)，b = shotId
const EV_SHOT_HIT := 2        # fx.shot.hit.<ELEM>，a = ELEM，b = targetId
const EV_ENEMY_FIRE := 3      # fx.enemy.bullet.fire，a = enemyId
const EV_TELEGRAPH := 4       # 敌意图前摇开始，a = enemyId
const EV_AREA_TICK := 5       # fx.area.tick，a = areaId
const EV_CLASH := 6           # fx.command.clash，a = formId

var _buf := PackedInt32Array()
var _n := 0
var _overflow := 0
var _pushed := 0


func _init() -> void:
	_buf.resize(C.EVENT_BUFFER_CAP * 4)


func push(code: int, a: int = 0, b: int = 0, c: int = 0) -> bool:
	if _n >= C.EVENT_BUFFER_CAP:
		_overflow += 1
		return false
	var i: int = _n * 4
	_buf[i] = code
	_buf[i + 1] = a
	_buf[i + 2] = b
	_buf[i + 3] = c
	_n += 1
	_pushed += 1
	return true


func count() -> int:
	return _n


## 只前 `count() * 4` 个元素有效（预分配区尾部是上次的残留）
func raw() -> PackedInt32Array:
	return _buf


func clear() -> void:
	_n = 0


func overflow() -> int:
	return _overflow


func pushed_total() -> int:
	return _pushed


func reset_counters() -> void:
	_overflow = 0
	_pushed = 0
