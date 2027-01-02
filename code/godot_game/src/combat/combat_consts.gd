extends RefCounted
## M0-08 战斗工程常量（**唯一允许写工程阈值字面量的文件**）
## 口径来源：GDD-S7 §3.5 常量表（工程阈值）/ GDD-S9 §4.13（池与上限）/ GDD-S7 §7.4 R-23（query 预算）
## 纪律：src/combat 下其它文件一律 `preload` 本文件取常量，不得再写阈值字面量（L12 校验）。
## 数值状态：除已定项的 128 / 24 / 32 外，速度与时长均为 `[占位·待 S14 标定]`。

# ——— 池与上限（S7 §3.5 / S9 §4.13，已定）———
const EVENT_BUFFER_CAP := 128      # 单帧事件缓冲
const HIT_PROXY_POOL_CAP := 128    # 命中代理池
const ENEMY_BULLET_CAP := 128      # 敌弹上限
const ENEMY_POOL_CAP := 32         # 敌人池
const MAX_ENEMIES_ALIVE := 24      # 同屏活跃敌上限
const SHOT_POOL_CAP := 120         # M0 压测用的同屏玩家弹上限（任务卡 M0-08「120 弹」）

# ——— 时钟 ———
const TICK_GRID_MS := 100          # 全局 tick 粒度（S7 §3.5）
const SIM_STEP_MS := 16            # 定步模拟步长（≈60 Hz；tick 内整数累加）

# ——— query 预算（S7 §7.4 R-23）———
const QUERY_MAX_PER_FRAME := 18
const QUERY_BUDGET_MS := 0.2

# ——— 战斗节奏（[占位·待 S14 标定]）———
const SHOT_SPEED_PX_PER_S := 720.0
const SHOT_MAX_MS := 1200
const SHOT_RADIUS_PX := 5.0
const ENEMY_BULLET_SPEED_PX_PER_S := 240.0
const ENEMY_BULLET_RADIUS_PX := 8.0     # ART G6：核心直径 ≥ 角色高 1/10（角色高 66–73px）
const ENEMY_TELEGRAPH_MS := 600         # 敌意图前摇（ART T-2 意图必须形码 + 文本）
const ENEMY_FIRE_INTERVAL_MS := 900
const ENEMY_RADIUS_PX := 10.0
const WORLD_W := 1280.0
const WORLD_H := 800.0

# ——— 性能验收门（任务卡 M0-08）———
const GATE_TICK_P99_MS := 1.0
const GATE_FRAME_P99_MS := 16.67
