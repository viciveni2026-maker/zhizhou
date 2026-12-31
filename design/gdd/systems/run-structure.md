# 《织咒》GDD-S10 局结构与层推进（Run Structure）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S10** |
| 系统编号 | **S10**（照 CN-002 §16.1） |
| 版本 | **v0.1**（波 2「对手与容器」第 2 份 · 首版；**S10 是「一局长什么样」的唯一规格**——拥有 **① 层 / 房 / Boss 图谱（读法 A）**、**② 房间序列与层间过渡**、**③ 节奏目标（6.0 min/层、≈18 min/局）**、**④ 种子派生（房间 / 掉落 / 整理）**、**⑤ 清房 / 层起对 S8·S9 的调用序**、**⑥ 掉落排布与拾取 / 保底交接**、**⑦ 失败 / 重开 / 局末 `Settlement`**、**⑧ 与 S11（图鉴与元进度）/ S12（篆码）/ S14（节奏指标）的接口**；`S10_KEY_SET` 12 键（附录 D）） |
| 变更记录 | 见 **附录 A**（v0.1 首版） |
| 上游 | **CN-002 v2.5**（§3.2 单局循环 15–20 min / 3 层 / **读法 A：3 层 ×（4 房 + 独立 Boss 房）、层 6.0 min、整局 ≈ 18 min** / §3.3 局外循环 / §4.4 泄熵边界（Boss 房也 −12、`RUN_END` 后无 `LAYER_START`）、玩家回复与熵泄分开 / §4.6 抗性与每层词条 / §8.1 G4 / §8.2 量锚 / §9.4 秘传解锁 / §9.5 篆码与种子 / §13.1 MVP（1 层 4 房 + 1 Boss）/ §13.3 1.0（3 层、8 敌 + 3 Boss）/ §16.1 **S10 行**（局结构与层推进｜层/房/Boss、掉落（爻符/修饰）、15–20 分钟节奏、结算｜P0｜依赖 S7, S9｜下游 S11））；**GDD-S9 v0.1**（§1.4 与 S10 的分工边界 / §3.2 `EnemyDirectorState` / §3.5 `WaveTemplate`·`waveBudget` / §3.6 `DropTable`·`DropResult`·`rollDrop` / §4.9.2 节奏两读法 / §5.1 生命周期 `beginRun`·`beginLayer`·`beginRoom` / §5.7 `rollDrop` 保底 / §7.2 输出给 S10 / §7.3 I1–I12）；**GDD-S8 v0.2**（§3.1 `RunState` / §4.3 泄熵 `ENTROPY_ROOM_CLEAR 12` / `ENTROPY_LAYER_START 20` / §4.9 状态机 `RunPhase` / §5.7 `onRoomClear`·`onLayerStart` / §7.1 输入「S10 / 工程：`onRoomClear()` / `onLayerStart(layer)` / `onRunEnd()`」/ §7.2 输出）；**GDD-S7 v0.2**（`CastResult` / `ENTROPY_ADD`·`OVERLOAD_EVENT` / `CombatWorld` 12 方法 / §7.5 双向接口）；**GDD-S6 v0.2**（整理期的编辑器 `EditorState` / `CastRequest` / 预览 8 块，只读消费 S2–S5）；**GDD-S5 v0.3**（47 条 `FormEntry` 与 `iconKey`，S11 图鉴消费）；**GDD-S4 v0.3**（修饰目录 → `eligible.MODIFIER`）；**GDD-S1 v0.3**（爻符目录 → `eligible.RUNE`）；**GDD-S2 v0.5**（`ResolvedSpell`，S10 不重算）；**GDD-S14 v0.2**（`anchorsVersionHash` / 量锚 / `Simulation` 节奏指标 / `--release` 门）；**本索引 v1.3**（§2 S10 行「待写」、§4.2 波 2、§7 局结构读法 A 行、§9.4 S9 C-3 / C-9·C-10 归 S10）；**ART-001 v0.9**（§5.5 Boss 血条 / §8.1 R-21 图标预算 47 张〔交 S11〕，只读） |
| 依赖 | **S9**（敌人 / 词条 / 波次 / 掉落纯函数与 `EnemyDirectorState`·`PlayerState`）、**S8**（`RunState` 与 `onRoomClear` / `onLayerStart` / `onRunEnd`）、**S7**（`CastResult` 与熵事件，只经 S8 落地）、**S6**（整理期编辑器，只调不拥有）、**S1 / S4 / S5 / S11**（`eligible` 目录只读）、**S14**（`anchorsVersionHash` 只读） |
| 被依赖 | **S11**（`Settlement.codexPayloads[]` / 初现登记 / 图鉴 / 铭刻 / 秘传解锁）、**S12**（`runSeed` / `roomSeed` / `Settlement.shareCode` 编码输入）、**S13**（存档快照 = `RunStructureState` 可序列化字段清单）、**S14**（`runElapsedMs` / `layerElapsedMs` / `roomsCleared` 节奏指标）、**工程**（局容器、过场与 HUD、输入状态机） |
| 作者 / 日期 | 文策渊（design-strategist）/ 2026-12-24（主理人代笔落盘，见附录 A 注） |
| 状态 | 首版 **v0.1**（读法 A 已由用户 2026-12-24 裁定；规则 / 契约 / 断言 / 用例齐备），待 engineering-lead 可实现性评审（AR-003 后续波次）、用户审阅 |
| 数值约定 | 本文所有具体数字（房间数、时长、种子盐、% 回复、抽数）均为**概念期占位值**，用于说明「节奏与量级、调用可判定」，不是最终平衡值；涉及数值处尽量以 `[占位]` 标注（表格内集中出现时以本节声明为准）。**规则本身（谁调用谁、何时调用、边界怎么处理）是定稿内容** |
| 主题口径 | **「织法」**：咒线 = 丝线 / 经纬、五行 = 五色丝、虚 = 断线、法相 = 织纹、势 = 织幅等第；**建筑 / 地点专名（墨夜经阁 / 织机楼阁 等）不得进任何键、`roomId`、`templateId`、断言名、报告字段**（照 GDD-S5 §2.4 `BANNED_TERMS`）；层 / 房只用序号与类型命名 |
| 语言 | **中英双语**（`textKey` + zh + en，en 为工作译文）；zh ≤16 字 / en ≤40 字符，英文宽度预留 ×1.35、2 行、12/24/40 字符（ART-001 v0.9 §3.6 / §4.9） |
| 可访问性 | **Standard 起步**（照 `design/accessibility-requirements.md`）：色盲形码 + 双编码、字号 100/125/150%、动效减弱、不依赖悬停；层 / 房进度用「第 N 间」**文字 + 序号**，不只靠色块；整理期可跳过且有键鼠 + 手柄全流程可达 |
| 最低规格 | **Steam Deck 1280×800**（`LINE_WRAP_VIEWPORT`）；过场 / 结算不引入新的字号下限（沿用 ART-001 v0.9 §5.1：20/16/14 px） |

> **怎么读这份 GDD**：S1–S8 说「规则是什么」，S9 说「敌人与压力侧是什么」，**S10 说「这些东西按什么顺序、在多长时间里被串成一局」**。S10 **不做判定**（配比 / 档位 / 命名是 S2 的；一次施放怎么打是 S7 的；熵怎么累是 S8 的；敌人怎么打、掉什么、抽哪张模板是 S9 的），**只做编排**：持有 run 容器、按读法 A 排出 15 个房间、在正确的时刻调 S9 的 `beginLayer` / `beginRoom` / `rollDrop` 与 S8 的 `onRoomClear` / `onLayerStart` / `onRunEnd`、接住 `ROOM_CLEARED` / `PLAYER_DIED` 事件，最后产出 `Settlement` 交 S11。**S10 不写上游状态**（除持有 S8 `RunState` 与 S9 `EnemyDirectorState`·`PlayerState` 并作为调用参数传入）；发现上游口径问题只登记（附录 C），不擅改。

---

## 1. 职责边界

### 1.1 S10 拥有什么

| # | 拥有 | 一句话 |
|---|---|---|
| 1 | `RunStructureState` | 一局的唯一容器：层 / 房游标、相位、计时、种子、掉落日志、结算草稿 |
| 2 | 房间图谱 | **读法 A**：3 层 ×（4 普通房 + 1 独立 Boss 房）= 15 间；`RoomNode[]` 与层→Boss 映射 |
| 3 | 调用序 | 清房 / 层起 / 局末 对 S8·S9 的调用顺序（**唯一权威**，§4.2 / §5.1） |
| 4 | 节奏目标 | `ROOM_TARGET_MS` / `BOSS_TARGET_MS` / `INTERLUDE_TARGET_MS` → 层 6.0 min / 局 ≈18 min（§4.3） |
| 5 | 种子派生 | `roomSeed` / `dropSeed` / `interludeSeed`（`mix32` 只读 S8 §5.3；§4.4） |
| 6 | 掉落排布 | 何时调 `rollDrop`、每房展示几枚、拾取流程、`eligible` 由谁给（§4.5） |
| 7 | 整理（层间） | 30–60 s 可跳过，编辑器 S6 在此期打开（§4.6） |
| 8 | 失败 / 重开 / 结算 | `PLAYER_DIED` → `RUN_END(DEFEAT)`；`beginRun` 全新重置；`Settlement` 交 S11（§4.7 / §3.7） |
| 9 | `S10_KEY_SET` | 12 键自持玩家文本（附录 D） |

### 1.2 S10 不拥有什么（只读 / 只调）

| 不拥有 | 归谁 | 依据 |
|---|---|---|
| 爻符 / 修饰目录内容 | S1 §3.3 / S4 §3.3 | `eligible` 只读传入 `rollDrop`（S9 §5.7：S9 不硬编码 id） |
| 敌人数值 / 抗性 / 词条抽取 / 波次模板 | S9 | S9 §1.4「S9 给素材与规则，S10 给排布与节奏」 |
| 一次施放怎么结算 | S7 | S7 §1.4 零副作用 / §4.11 熵事件 |
| 熵怎么加 / 泄 / 失真抽哪类 | S8 | S8 §7.1 输入表把 `onRoomClear` 等列为「S10 / 工程」回调 |
| 档位 / 席位 / 法相名 / 冷却 | S2 | 索引 §5.1–§5.4 唯一口径 |
| 法相效果数值 | S5 `params` / S14 标定 | S5 §3.1.1 / S14 v0.2 |
| 图鉴逻辑 / 初现登记 / 铭刻 / 秘传解锁 | S11 | CN-002 §16.1 S11 行；S9 §7.2 只给 `DropResult` |
| 篆码编码格式 / 复现 | S12 | S8 §7.2「`voidSeed` / `virtualSeedFor` 给 S12」；S10 只给 `runSeed` 与结算摘要 |
| 存档格式 / 成就 / Steam | S13 | S10 只给可序列化字段清单 |
| 平衡数值 / `--release` 门 | S14 | S14 v0.2 §4.7 |

### 1.3 入参三对（R1–R3，只读不重算）

| # | 对子 | 口径 |
|---|---|---|
| **R1** | `runSeed` 与 S8 `RunState.runSeed` | 必须**同值**；`runSeed == 0` = 夹具模式（S8 §1.3 / S9 §5.1）；差异 → `SEED_MISMATCH` 事件并 `BEGIN_RUN_REJECTED`（不静默继续） |
| **R2** | `scope` 与 S9 `EnemyDirectorState.scope` / S8 `RunState.scope` | 三者同值（`MVP` / `V1`）；S10 不自行推断 scope |
| **R3** | `now` 与 `CombatWorld.now()` | 所有 S10 计时只用工程传入的单调 `now` / `dtMs`（不读墙钟、不读 `rand`）；同帧内先收事件再推进相位（§5.1 第 0 步） |

> **红线**：S10 不得自己实现第二份 `mix32`、第二份 `waveBudget`、第二份 `onRoomClear` 泄熵、第二份 `drawLayerModifiers`。**派生与判定一律调上游纯函数**（`mix32` 借 S8 §5.3）。

### 1.4 与 S9 / S8 / S11 的分工（三句钉死）

1. **S9 → S10**：给 `beginRun / beginLayer / beginRoom / tickEnemies / rollDrop / waveBudget / checkTemplate` 与 `S9Evt` 流；**S9 不调 S10**（S9 §5 注）。
2. **S10 → S8**：只在清房 / 层起 / 局末三个时刻调 `onRoomClear()` / `onLayerStart(layer)` / `onRunEnd()`；**S8 不调 S10**（S8 §7.1 把三者列为回调）。
3. **S10 → S11**：只交 `Settlement.codexPayloads[]`（`kind + payloadId + roomSeq + firstSeen`）；**S10 不定义初现 / 图鉴 / 铭刻语义**（CN-002 §16.1 S11 行）。

---

## 2. 目标与体验映射

### 2.1 设计支柱对照（CN-002 §2 的 P1–P6）

| 支柱 | S10 怎么承担 | 验证 |
|---|---|---|
| **P1 比例即法** | 整理期把新爻符 / 修饰接进 S6 编辑器；掉落只给「料」，不替玩家改比例 | S10-A08（`eligible` 只读）、A11（不写 S2） |
| **P2 顺序不是装饰** | 房间与层**有序**：`roomIdx` 影响 `waveBudget`（S9 §4.9.1 `+10%/房`），层倍率 ×1.0/1.25/1.5 | S10-A09（预算非降） |
| **P3 深度来自规则交互** | 层起词条重抽（S9 `beginLayer`）→ 上一层的解被否定 → 整理期必须重构线 | S10-A03（层起恰 3 次）、A15（词条揭示） |
| **P4 强必有代价** | 清房 `+5%` / 层起 `+20%` 回复 与 熵泄 `−12` / `−20` **两套独立通道**；无无敌帧、无药 | S10-A06 |
| **P5 探索即内容** | `Settlement` 的初现清单交 S11 入册；篆码可分享（S12，1.0） | S10-A12 |
| **P6 每次按键都能看到** | 房间进度、词条揭示、掉落拾取、结算四段都有文字 + 形码（不依赖悬停） | S10-A13（键集 / 双编码） |

### 2.2 目标（G1–G8）

| # | 目标 | 可测 |
|---|---|---|
| **G1** | **一局 15–20 分钟**，读法 A 精确落到 ≈18 min | A02 |
| **G2** | **房间数固定、层→Boss 固定**：15 间 = 12 普通 + 3 Boss | A01 |
| **G3** | **调用序唯一**：清房 / 层起 / 局末各调一次，无重复、无遗漏 | A03 / A04 / A05 |
| **G4** | **可复现**：同 `(runSeed, scope, dtMs 序列)` → 房间序列、掉落、结算 byte-level 相等 | A07 / A14 |
| **G5** | **掉落有保底**：连续 3 房无 `MODIFIER` → 下一房必出（S9 实现，S10 保证每次清房都调 `rollDrop`） | A08 |
| **G6** | **代价可读**：清房回血 / 熵泄分流、Boss 房也泄熵、`RUN_END` 冻结 | A04 / A05 / A06 |
| **G7** | **失败 / 重开干净**：死亡恰一次终结、重开全量重置、无跨局残留 | A10 |
| **G8** | **整理可跳过**：30–60 s 整理不阻塞硬核玩家，也不取消编辑器可达性 | A03 / A13 |

### 2.3 MVP / 1.0 / 愿景分层（照 CN-002 §13）

| 范围 | 层数 / 房数 | 敌人 / Boss | 词条 | 掉落 | 结算 |
|---|---|---|---|---|---|
| **MVP** | **1 层 ×（4 房 + 1 Boss 房）** = 5 间，层 6.0 min（≈6 min 一局） | S9 `POOL_MVP` 4 敌 + `boss.warden`（1 阶段） | `POOL_MVP` 4 条，每层 1–3 条 | `DT_TRASH_A/B` + `DT_BOSS`，1–3 抽、保底 3 房 | 初现记录（S11 MVP 最小）+ 篆码占位 |
| **1.0** | **3 层 ×（4 房 + 1 Boss 房）** = 15 间，≈18 min | 8 敌 + 3 Boss def / 2 原型、抗性轮换 | `POOL_V1` 12 条，跨层去重 | 加 `SECRET_FRAGMENT` / `CODEX`（V1） | 完整 `Settlement` + 元进度入册 + 可分享篆码 |
| 愿景 | 层型变体 / 分支房 | — | — | — | S14 模拟器跑节奏分布 |

> **scope 门**：`scope == MVP` 时 `LAYER_COUNT = 1`、`ROOMS_PER_LAYER = 5`（4 普通 + 1 Boss）；`scope == V1` 时 `LAYER_COUNT = 3`。**读法 A 的 5 间/层结构在两种 scope 下相同**，只差层数（CN-002 §13.1 / §13.3）。**本文默认按 `V1` 写**（用户裁定的整局 ≈18 min 对应 3 层）；MVP 用同一套逻辑、`layerIdx` 只到 0。

### 2.4 口径与禁用词

- 层用 `layerIdx`（0 基）、房用 `roomIdx`（0 基，层内）与 `roomSeq`（全局 0 基）；**Boss 房是独立第 5 间**（`roomIdx == 4`），不是「第 4 房的 Boss 阶段」。
- 「整理」= 层间 / 房间的编辑器窗口（CN-002 §3.2「整理（层间，30–60 秒，可跳过）」），S10 记为 `INTERLUDE` 相位；**不叫「休息房 / 商店 / 营地」**（避免引入新系统）。
- 禁用词表照 GDD-S5 §2.4 `BANNED_TERMS`：建筑 / 地点专名不进 `roomId` / `templateId` / 键 / 断言名 / 报告字段。
- 玩家文本一律 `textKey` + zh + en；**不在串内写数字字面量**（数字走 `args` / `{0}`，照 S8 附录 D / S9 附录 D 的 lint 口径）。

---

## 3. 数据契约

> 全部结构为**纯数据**（`Resource` / `RefCounted`，不 `extends Node`）；S10 的长驻状态只有一份 `RunStructureState`。S10 **不写** `ResolvedSpell`（S2）/ `CastRuntime`（S7）/ `FormEntry`（S5）/ `AnchorTable`（S14）。

### 3.1 `RunStructureState`（局容器，S10 唯一持有）

```
RunStructureState {
  runId: String,                     # 工程生成（UUID / 序号串）；不进篆码
  runSeed: int,                      # int32；来自 S12 / 工程；0 = 夹具模式（R1）
  scope: enum {MVP, V1},             # R2；与 S8 RunState / S9 EnemyDirectorState 同值
  phase: RunStructurePhase,          # §3.2
  layerIdx: int,                     # 0..LAYER_COUNT-1
  roomIdx: int,                      # 0..4（层内）
  roomSeq: int,                      # 0..(LAYER_COUNT×5)-1；全局单调
  nodes: RoomNode[],                 # §3.3；长度 = LAYER_COUNT × 5，索引 = roomSeq
  currentRoom: RoomNode | null,
  roomStartedAtMs: int,              # 绝对时刻（CombatWorld.now()）
  layerStartedAtMs: int,
  runStartedAtMs: int,
  roomElapsedMs: int,                # 本房累计（只计 IN_ROOM）
  layerElapsedMs: int,               # 本层累计（只计 IN_ROOM + INTERLUDE）
  runElapsedMs: int,                 # 整局累计（不含 RUN_END 后的停留）
  roomsCleared: int,
  layersCleared: int,
  entropy: RunState,                 # S8 v0.2 §3.1（S10 持有，按参数传给 S8 回调）
  director: EnemyDirectorState,      # S9 v0.1 §3.2（S10 持有）
  player: PlayerState,               # S9 v0.1 §3.7（S10 持有；工程写 pos/facing）
  dropLog: DropRecord[],             # §3.6
  discoveredFormIds: String[],       # 本局初现（只收集 formId，不定义图鉴语义 → S11）
  firstSeen: FirstSeenRow[],         # §3.6 → S11
  distortCount: int,                 # 只读抄自 S8 DistortState（结算用）
  overloadCount: int,                # 只读抄自 S8（OVERLOAD_EVENT 不加熵，C-4）
  events: S10Evt[],                  # §3.5；环形上限 RUN_EVENT_CAP 256
  settlement: Settlement | null,     # §3.7；RUN_END 时一次性构造
  anchorsVersionHash: String,        # S14 v0.2 §3.5 只读，入 Settlement
  pendingDrop: DropResult | null,    # 清房后等待拾取（INTERLUDE 期内消费）
  interludeSkipped: bool
}
```

### 3.2 枚举与相位

| 枚举 | 值 | 说明 |
|---|---|---|
| `RunStructurePhase` | `IDLE` / `IN_ROOM` / `ROOM_CLEAR` / `INTERLUDE` / `LAYER_START` / `RUN_END` | 与 S8 `RunPhase` **不共用枚举**（S8 是 `IDLE/IN_ROOM/ROOM_CLEAR/LAYER_START/RUN_END`）；S10 多一个 `INTERLUDE`，**不写 S8 的 `phase` 字段**（只调回调） |
| `RunOutcome` | `VICTORY` / `DEFEAT` / `ABORT` | 层 3 Boss 清空 = `VICTORY`；`PLAYER_DIED` = `DEFEAT`；工程主动退出 = `ABORT` |
| `RoomKind` | `NORMAL` / `BOSS` | `roomIdx == 4 ⇔ BOSS` |
| `DropKind` | `RUNE` / `MODIFIER` / `SECRET_FRAGMENT` / `CODEX` | 照 S9 §3.6；后两类 `V1` |
| `S10Evt` | 见 §3.5 | 12 类 |

**相位迁移**（非法迁移 = no-op + `S10_NOTE ILLEGAL_TRANSITION` 一行，不崩、不抛）：

```
IDLE ──beginRun──► LAYER_START ──beginLayer/揭示──► IN_ROOM
IN_ROOM ──ROOM_CLEARED──► ROOM_CLEAR ──onRoomClear/rollDrop──► INTERLUDE
INTERLUDE ──拾取完成 or 跳过──► IN_ROOM（下一房，roomIdx<4）
INTERLUDE ──本层 5 间已清──► LAYER_START（下一层） or RUN_END（层 3 Boss 后）
任意相位 ──PLAYER_DIED / ABORT──► RUN_END（冻结）
```

> `RUN_END` 冻结：不再接 `ROOM_CLEARED`、不再 `LAYER_START`、不再 `beginRoom`；`settlement` 只构造一次（A05 / A10）。

### 3.3 `RoomNode`（房间图谱，读法 A）

```
RoomNode {
  roomSeq: int,                 # 全局 0 基；= layerIdx × 5 + roomIdx
  layerIdx: int, roomIdx: int,  # 0..2 / 0..4
  kind: RoomKind,               # roomIdx == 4 → BOSS
  templateId: String,           # S9 WAVE_TEMPLATES 的键（S10 选，§4.1）
  dropTableId: String,          # S9 DROP_TABLES 的键（§4.5）
  bounds: RectTenths,           # 房界（格×10），S10 经 beginRoom 传给 S9
  targetMs: int,                # NORMAL → ROOM_TARGET_MS(60000)；BOSS → BOSS_TARGET_MS(90000)
  roomSeed: int,                # §4.4 派生
  dropSeed: int,                # §4.4 派生
  cleared: bool, clearedAtMs: int
}
```

**图谱构造（纯函数，无随机）**：

```
buildNodes(scope) → RoomNode[]:
  L = (scope == MVP) ? 1 : LAYER_COUNT(3)
  for layerIdx in 0..L-1:
    for roomIdx in 0..4:
      seq  = layerIdx × 5 + roomIdx
      node = RoomNode{roomSeq: seq, layerIdx, roomIdx,
                      kind: (roomIdx == 4) ? BOSS : NORMAL,
                      templateId: pickTemplate(layerIdx, roomIdx, scope),
                      dropTableId: pickDropTable(roomIdx, scope),
                      bounds: DEFAULT_ROOM_BOUNDS,
                      targetMs: (roomIdx == 4) ? BOSS_TARGET_MS : ROOM_TARGET_MS,
                      roomSeed: roomSeedFor(runSeed, seq),
                      dropSeed: dropSeedFor(runSeed, seq), cleared: false, clearedAtMs: -1}
  return nodes                                   # 长度 = L × 5；索引 = roomSeq
```

- **`pickTemplate`**（§4.1）：只从 S9 `WAVE_TEMPLATES` 选，**S10 不定义敌人 / 组 / delay**。
- **`pickDropTable`**：普通房按 `roomSeq` 奇偶选 `DT_TRASH_A` / `DT_TRASH_B`；Boss 房恒 `DT_BOSS`（S9 §3.6）。
- `DEFAULT_ROOM_BOUNDS` 为 `[占位]`（工程给；0 尺寸 → S9 不判出界，§5.1 注）。

### 3.4 常量表（**规则常量 vs `[占位·待 S14 标定]`**）

| 常量 | 值 | 性质 | 来源 |
|---|---|---|---|
| `LAYER_COUNT` | 3（V1）/ 1（MVP） | 规则 | CN-002 §3.2 / §13.1 / §13.3；用户裁定读法 A |
| `ROOMS_PER_LAYER` | **5** = 4 普通 + 1 Boss | 规则 | CN-002 v2.5 §3.2 / §16.1 |
| `BOSS_ROOM_IDX` | 4 | 规则 | 读法 A |
| `ROOM_TARGET_MS` | 60,000 | **节奏目标**（`[占位]`） | S9 §4.9.2 |
| `BOSS_TARGET_MS` | 90,000 | 节奏目标（`[占位]`） | S9 §4.9.2 |
| `INTERLUDE_TARGET_MS` | 30,000 | 节奏目标（`[占位]`） | S9 §4.9.2；CN-002 §3.2「30–60 秒，可跳过」 |
| `LAYER_TARGET_MS` | `4×60000 + 90000 + 30000 = 360,000`（6.0 min） | 导出 | S9 §4.9.2 读法 A |
| `RUN_TARGET_MIN_MS` / `MAX` | 900,000 / 1,200,000（15 / 20 min） | 规则窗 | CN-002 §3.2；S9 §4.9.2 |
| `HEAL_ROOM_CLEAR_PCT` / `HEAL_LAYER_START_PCT` | 5 / 20 | 规则 | S9 §3.10 / §4.5；CN-002 v2.5 §4.4 |
| `ENTROPY_ROOM_CLEAR` / `ENTROPY_LAYER_START` | 12 / 20 | 规则（S8 独占） | S8 v0.2 §4.3 |
| `DROP_PITY_ROOMS` | 3 | 规则（S9 实现） | S9 §3.6 / §5.7 |
| `ROOM_SEED_SALT` | `0x524F4F4D`（"ROOM"） | 工程确定性常量 | §4.4 |
| `DROP_SEED_SALT` | `0x44524F50`（"DROP"，同 S9 `DROP_SALT`） | 工程确定性常量 | S9 §3.9 |
| `INTERLUDE_SEED_SALT` | `0x494E544C`（"INTL"） | 工程确定性常量 | §4.4 |
| `ROOM_SEED_MUL` / `DROP_SEED_MUL` | `0x9E3779B1` / `0x85EBCA6B` | 工程确定性常量（同 S8 §4.6 的乘数族） | S8 §4.6.2 |
| `RUN_EVENT_CAP` | 256 | 工程上限 | §3.5 |
| `SETTLEMENT_FIELD_CAP` | 24 | 工程上限 | §3.7 |
| `ANCHORS_VERSION_HASH` | 只读串 | S14 独占 | S14 v0.2 §3.5 |

> **口径注（与 CN-002 v2.5 §3.2 的措辞差）**：上游写「4 房 × 约 70 s + Boss 约 80 s ≈ 360 s」，S9 §4.9.2 写「4×60 s + Boss 90 s + 整理 30 s = 360 s」。**两者层目标同为 360 s**，但内部构成不同（上游是「约」的示意、把整理折进房时；S9 把整理单列 30 s）。**S10 采用 S9 的三个目标常量作为可测预算**（S9 是节奏目标的唯一出处，§4.9.2），并把上游 70/80 记为示意 → **附录 C-1 登记，不改上游**。

### 3.5 `S10Evt`（12 类，工程消费）

| 事件 | 载荷 | 何时 |
|---|---|---|
| `RUN_STARTED` | `{runId, runSeed, scope, nodeCount}` | `beginRun` 成功 |
| `LAYER_ENTERED` | `{layerIdx, layerTargetMs}` | `LAYER_START` 相位开始 |
| `LAYER_MODS_REVEALED` | `{layerIdx, ids[]}` | S9 `beginLayer` 发 `LAYER_MODS_DRAWN` 后（S10 只转发展示时机） |
| `ROOM_ENTERED` | `{roomSeq, layerIdx, roomIdx, kind, templateId}` | `beginRoom` 成功 |
| `ROOM_CLEARED` | `{roomSeq, elapsedMs, targetMs}` | 接 S9 `ROOM_CLEARED` |
| `ENTROPY_VENTED` | `{roomSeq, src, delta}` | 调 S8 `onRoomClear` / `onLayerStart` 后（S8 自己发 `ENTROPY_VENT`，此处为 S10 的编排记账） |
| `HEAL_APPLIED` | `{src, pct, hpBefore, hpAfter}` | 清房 / 层起回复后（S9 `healPlayer` 的结果） |
| `DROP_ROLLED` | `{roomSeq, draws[], pityTriggered}` | `rollDrop` 返回（与 S9 同名事件不冲突：S10 的是「已入本局日志」） |
| `DROP_TAKEN` | `{roomSeq, kind, payloadId, pity}` | 玩家拾取 / 自动入袋 |
| `INTERLUDE_ENTERED` / `INTERLUDE_LEFT` | `{roomSeq, skipped}` | 整理期进 / 出 |
| `RUN_ENDED` | `{outcome, runElapsedMs, roomsCleared}` | `RUN_END` 一次性 |
| `S10_NOTE` | `{code, detail}` | 非法迁移 / 种子不一致 / 模板被拒 / 超窗等（**不崩**） |
| `SEED_MISMATCH` | `{expected, actual}` | R1 不成立 |

> `events` 环形上限 `RUN_EVENT_CAP 256`，溢出丢最旧（同 S8 `SEEN_CAST_CAP` 口径）；**不进篆码**（S12 只编码 `runSeed` + 结算摘要）。
> **同名事件隔离（AR-003 R-04）**：`S10Evt` 的 `ROOM_CLEARED` / `DROP_ROLLED` / `ENTROPY_VENTED` 与 S9 `ROOM_CLEARED{roomSeq}` / `DROP_ROLLED`、S8 `ENTROPY_VENT{src, delta}` **同名但载荷不同**。实现层一律用 **`S10_` 前缀枚举**（`S10_ROOM_CLEARED` / `S10_DROP_ROLLED` / `S10_ENTROPY_VENTED`）或独立事件通道，避免单一总线按名分发时重复消费；本文表格保留短名只为可读性，§4.2 伪代码已按前缀写。

### 3.6 `DropRecord` / `FirstSeenRow`

```
DropRecord { roomSeq, layerIdx, roomIdx, tableId, draws[], pityTriggered, taken[] }
FirstSeenRow { kind, payloadId, roomSeq, layerIdx, firstSeen: bool }
```

- `DropRecord` 只记 **S9 返回的 `DropResult`** + 拾取结果；**S10 不解释 `payloadId` 语义**（爻符 → S1 / 修饰 → S4 / 秘传碎片与图鉴 → S11）。
- `FirstSeenRow.firstSeen` 由 **S11** 回填（S10 只置 `false` 占位并传 `roomSeq`）；**S10 不查图鉴、不判初现**（§1.4 第 3 句）。
- `discoveredFormIds[]` 只收集本局施放中出现过的 `formId`（从 S5 `FormView.entries[]` 只读抄），**不判「是否新发现」**（S11 的事）。

### 3.7 `Settlement`（S10 唯一产出物，交 S11 / S12 / S13 / S14）

```
Settlement {
  runId, runSeed, scope, outcome: RunOutcome,
  anchorsVersionHash: String,                 # S14 v0.2 只读
  layersCleared, roomsCleared, roomSeqEnd,
  runElapsedMs, layerElapsedMs[], roomElapsedMs[],
  discoveredFormIds: String[],
  codexPayloads: FirstSeenRow[],              # → S11（初现 / 图鉴 / 铭刻 / 秘传解锁）
  dropLog: DropRecord[],
  entropyEnd: int, distortCount, overloadCount,
  damageDealtMilliSU, damageTakenMilliSU,     # 只读抄自 S7 CastResult / S9 PlayerState 记账
  shareCode: String | null,                   # V1；编码格式归 S12，S10 只留槽位
  endedAtMs: int
}
```

| 消费者 | 读什么 | 不读什么 |
|---|---|---|
| **S11** | `codexPayloads[]` / `discoveredFormIds[]` / `outcome` / `roomsCleared` | 不读 `entropyEnd` / `damage*` |
| **S12** | `runSeed` / `scope` / `roomSeqEnd` / `shareCode` 槽位 | 不定义编码 |
| **S13** | 全字段（存档快照） | 不定义存档格式 |
| **S14** | `runElapsedMs` / `layerElapsedMs[]` / `roomElapsedMs[]` / `roomsCleared` | 不改结构，只作 `Simulation` 节奏指标 |
| **工程** | `outcome` / `layersCleared` / `roomsCleared` / `runElapsedMs`（结算面板） | — |

> `Settlement` **只构造一次**（`RUN_END` 进入时），之后只读；`ABORT` 也要构造（字段按当前值，`outcome = ABORT`）。
> **`damageDealtMilliSU` / `damageTakenMilliSU` 是结算记账槽位（AR-003 R-09）**：S7 `CastResult` 只给单次施放、S9 `PlayerState` 无累计字段，故由**工程**在 `finishCast` / `damagePlayer` 处累加后回填；**S10 不自算，S7 / S9 不为此改结构**。

---

## 4. 规则

### 4.1 房间图谱与模板选择（读法 A）

| 层 | 房序（`roomIdx`） | `kind` | `templateId`（S9 键） | `dropTableId` | `targetMs` |
|---|---|---|---|---|---|
| 0 | 0 | NORMAL | `WAVE_MVP_TRASH` | `DT_TRASH_A` | 60,000 |
| 0 | 1 | NORMAL | `WAVE_MVP_ELITE_MIX` | `DT_TRASH_B` | 60,000 |
| 0 | 2 | NORMAL | `WAVE_MVP_TRASH` | `DT_TRASH_A` | 60,000 |
| 0 | 3 | NORMAL | `WAVE_MVP_ELITE_MIX` | `DT_TRASH_B` | 60,000 |
| 0 | 4 | **BOSS** | `WAVE_MVP_BOSS` | `DT_BOSS` | 90,000 |
| 1 | 0–3 | NORMAL | 同层 0 的 4 张（S9 层倍率 ×1.25 自动生效） | A/B 交替 | 60,000 ×4 |
| 1 | 4 | **BOSS** | `WAVE_V1_BOSS_WEAVER` | `DT_BOSS` | 90,000 |
| 2 | 0–3 | NORMAL | 同层 0 的 4 张（×1.5） | A/B 交替 | 60,000 ×4 |
| 2 | 4 | **BOSS** | `WAVE_V1_BOSS_FINAL` | `DT_BOSS` | 90,000 |

- **层 → Boss 映射归 S10**（S9 §3.1 注 / 附录 C-10）：`boss.warden` → 层 0、`boss.weaver` → 层 1、`boss.warden_final` → 层 2；S10 只选 `templateId`，**不写 `EnemyDef`**。
- `pickTemplate` 必须先过 S9 `checkTemplate(state, templateId, roomIdx, isBoss)`（§5.6）；`ok == false` → 按 `S10_NOTE TEMPLATE_REJECTED` 记一行并**降级到同层普通房可用模板**（`WAVE_MVP_TRASH`），**不静默超发**（A09）。
- `roomIdx` 传 S9 `beginRoom` 时**用层内 0..4**（S9 `waveBudget(layerIdx, roomIdx, isBoss)` 的 `roomIdx` 即层内房序，§4.9.1 `+10%/房`）；`roomSeq` 是 S10 的全局编号，**不传给 `waveBudget`**（A09）。
- **Boss 房预算口径（AR-003 R-03，登记不阻塞）**：Boss 房 `roomIdx = 4` → `waveBudget(layerIdx, 4, true)` = `900,000 × LAYER_HP_MULT_PPM × 1.4` → 层 0/1/2 = **1,260,000 / 1,575,000 / 1,890,000**；而 S9 §4.9.1 的模板约束例按 `(layerIdx, 0, true)` = **900,000 / 1,125,000 / 1,350,000**。两者差 ×1.4、模板均不超预算（`checkTemplate.ok` 恒 true），但 Boss 房压力低于 S9 标定意图 → **附录 C-9 登记，交 S14 v0.2 标定；不改 S9、不新增规则**。
- **`EnemyDef.depthMin/depthMax` 交叉（AR-003 R-10）**：S10 只选 `templateId` 与层→Boss 映射，敌人 `depthRange` 由 S9 §3.1 校；若读法 A 的层序与 `depthRange` 冲突 → 记 S10 附录 C，**不改 S9**。

### 4.2 调用序（**唯一权威**）

```
beginRun(state, runSeed, scope, now):                       # S10 入口
 0  R1/R2/R3 三查；不成立 → SEED_MISMATCH / BEGIN_RUN_REJECTED，return false
 1  state.nodes = buildNodes(scope)                         # §3.3（15 间 / 5 间）
 2  S9.beginRun(state.director, runSeed, scope, DEFAULT_ROOM_BOUNDS)   # 建 PlayerState 满血
 3  S8.beginRun(state.entropy, runSeed, scope, [A,B])      # 虚性种子每线一支（S8 唯一派生）
 4  记时清零；phase = LAYER_START；evt RUN_STARTED
 5  enterLayer(state, 0, now)                              # §5.1

enterLayer(state, layerIdx, now):
 0  if phase == RUN_END: return                             # A05
 1  phase = LAYER_START; layerIdx/roomIdx 复位; layerStartedAtMs = now
 2  S8.onLayerStart(state.entropy, layerIdx)                # −20（S8 独占；C-7 边界）
 3  S9.beginLayer(state.director, layerIdx)                 # 抽 1–3 条词条 + 层首 +20% 回复
 4  evt LAYER_ENTERED / LAYER_MODS_REVEALED / HEAL_APPLIED
 5  enterRoom(state, nodes[layerIdx×5], now)

enterRoom(state, node, now):
 0  phase = IN_ROOM; currentRoom = node; roomStartedAtMs = now
 1  ok = S9.beginRoom(state.director, node.roomIdx, node.templateId,
                      node.kind == BOSS, node.bounds)
 2  if !ok: S10_NOTE TEMPLATE_REJECTED → 降级模板重试一次（§4.1）
 3  evt ROOM_ENTERED

onS9Event(state, evt, now):                                # 每帧先收事件，再推进（R3）
 ROOM_CLEARED:
 0  if phase != IN_ROOM: S10_NOTE ILLEGAL_TRANSITION; return
 1  phase = ROOM_CLEAR; node.cleared = true; clearedAtMs = now; roomsCleared += 1
 2  S8.onRoomClear(state.entropy)                           # −12（**Boss 房也调**，C-7）
 3  # 清房 +5% 已由 S9 tickEnemies 第 6 步同刻自动执行（S9 §5.2 / §4.5）
    #   S10 不再调 healPlayer（AR-003 R-01：否则双份回复）；只读结果记 HEAL_APPLIED
 4  dr = S9.rollDrop(node.dropTableId, node.dropSeed, node.roomIdx, scope,
                     eligible(state))        # §4.5；roomSeq 形参 = 层内房序（AR-003 R-02）
 5  dropLog += DropRecord(...); pendingDrop = dr
    evt S10_ENTROPY_VENTED / HEAL_APPLIED / S10_DROP_ROLLED
 6  enterInterlude(state, now)
 PLAYER_DIED:
 0  endRun(state, DEFEAT, now)                             # 恰一次（A10）
 LAYER_MODS_DRAWN / DROP_ROLLED / SPAWN_DENIED / S9_NOTE: 转发 / 记 S10_NOTE，不改相位

enterInterlude(state, now):
 0  phase = INTERLUDE; evt INTERLUDE_ENTERED
 1  打开 S6 编辑器（只调 `previewFor`，不拥有 EditorState 的判定权）；展示 pendingDrop 的 1–3 枚
 2  玩家拾取 / 跳过 → 记 DROP_TAKEN（或 `interludeSkipped = true`）→ pendingDrop = null
 3  evt INTERLUDE_LEFT → advance(state, now)

advance(state, now):
 0  seq = state.roomSeq + 1
 1  if seq % 5 != 0: enterRoom(state, nodes[seq], now)     # 下一间房（同层）
 2  elif seq < nodes.length: layersCleared += 1; enterLayer(state, seq div 5, now)  # 下一层
 3  else: endRun(state, VICTORY, now)                       # 层 3 Boss 后（读法 A）
```

**三条硬序**（A03 锁）：
1. `S9.beginLayer` 与 `S8.onLayerStart` **同刻、先 S8 后 S9**（层首先泄熵再抽词条 / 回血）。
2. `ROOM_CLEARED` 后**先 S8 `onRoomClear`，再 `rollDrop`**；**清房 `+5%` 回复由 S9 在发 `ROOM_CLEARED` 的同刻自动执行**（S9 §5.2 第 6 步），S10 **不重复调** `healPlayer`（AR-003 R-01），只记 `HEAL_APPLIED`；熵泄 / 回复 / 掉落三条互不缠绕。
3. **`RUN_END` 后不再 `LAYER_START`**（S8 C-7 已关闭；A05）。

### 4.3 节奏目标（读法 A，只给目标不设硬钟）

```
layerTargetMs = 4×ROOM_TARGET_MS(60,000) + BOSS_TARGET_MS(90,000) + INTERLUDE_TARGET_MS(30,000)
              = 360,000 ms = 6.0 min
runTargetMs   = LAYER_COUNT(3) × 360,000 = 1,080,000 ms = 18.0 min   ∈ [900,000, 1,200,000]
MVP(1 层)     = 360,000 ms = 6.0 min
```

| 项 | 值 | 性质 |
|---|---|---|
| 普通房目标 | 60 s | 目标，**不是计时失败条件** |
| Boss 房目标 | 90 s | 目标 |
| 层间整理 | 30 s（CN-002 允许 30–60 s，可跳过） | 目标 |
| 单房内部构成 | 接敌 + 前摇 ~15 s / 输出窗口 ~25 s / 清场拾取 ~15 s / 过场 ~5 s | S9 §4.9.2 建议 `[占位]` |
| 超窗 | `runElapsedMs > RUN_TARGET_MAX_MS` → `S10_NOTE RUN_OVER_WINDOW`（**只记不打断**） | 交 S14 `Simulation` 校节奏 |

> **不做**：倒计时强制清房、超时扣血、房内跳过战斗。**目标只用于 S14 的健康度软门与试玩标定**。

### 4.4 种子派生（可复现，只读 S8 `mix32`）

```
roomSeedFor(runSeed, roomSeq)     = mix32(runSeed ^ ((roomSeq + 1) × ROOM_SEED_MUL) ^ ROOM_SEED_SALT)
dropSeedFor(runSeed, roomSeq)     = mix32(runSeed ^ ((roomSeq + 1) × DROP_SEED_MUL) ^ DROP_SEED_SALT)
interludeSeedFor(runSeed, seq)    = mix32(runSeed ^ ((seq + 1) × ROOM_SEED_MUL) ^ INTERLUDE_SEED_SALT)
```

| 规则 | 说明 |
|---|---|
| 唯一混洗 | `mix32` **借用 S8 §5.3 原文**（不实现第二份）；`DROP_SEED_SALT` 与 S9 `DROP_SALT` 同值，保证 S9 `rollDrop` 内部再混一次仍可复现 |
| `roomSeed` 用途 | 只作 S10 的房间级标识 / 1.0 房型变体输入；**MVP 不掷房型** |
| `dropSeed` 用途 | 直接作为 `S9.rollDrop(table, rollSeed=dropSeed, roomSeq, scope, eligible)` 的 `rollSeed` |
| 非 0 保证 | `v == 0 → 1`（同 S8 §4.6.1 的 `virtualSeedFor` 口径）；**`runSeed == 0` 夹具模式**下三支种子仍按上式派生、恒等可复现 |
| 不派生什么 | **虚性种子**（`virtualSeedFor` / `voidSeed{A,B}`）**只由 S8 派生**（S8 §7.2 / 索引 §7）；S10 不碰；S12 只编码 |
| 确定性 | 同 `(runSeed, scope)` → `nodes[]`、`roomSeed`、`dropSeed` 逐值相等（A07） |

### 4.5 掉落排布与拾取

| 步 | 谁 | 做什么 |
|---|---|---|
| 1 | S10 | 清房后调 `S9.rollDrop(tableId, dropSeed, node.roomIdx, scope, eligible)`（§4.2 第 4 步）；**`roomSeq` 形参收层内房序 0..4**（S9 §3.2 / §7.6；AR-003 R-02） |
| 2 | S9 | 出 `DropResult{roomSeq, draws[{kind, payloadId, count, guaranteed, pity}], pityTriggered}`；**保底 `DROP_PITY_ROOMS 3`** 在 S9 内更新 `roomsSinceModifier` |
| 3 | S10 | `eligible = {RUNE: S1 目录, MODIFIER: S4 目录, SECRET_FRAGMENT: S11 目录(V1), CODEX: S11 目录(V1)}` **只读传入**；**S10 源码不出现任何爻符 / 修饰 id 字面量**（A08） |
| 4 | S10 | 在 `INTERLUDE` 展示 1–3 枚（照 `DropTable.drawMin/drawMax`）；玩家拾取或跳过 |
| 5 | S10 | 记 `DropRecord` + `DROP_TAKEN`；`payloadId` 原样进 `FirstSeenRow`（**语义归 S11**） |
| 6 | S11 | 后续初现登记 / 图鉴 / 铭刻 / 秘传解锁（S10 不参与） |

- **Boss 房**恒用 `DT_BOSS`（1 抽 + 必出 `RUNE 2–3` + `MODIFIER 1` + `CODEX 1`〔V1〕，S9 §3.6）。
- **拾取不阻断节奏**：`INTERLUDE` 可跳过（`interludeSkipped = true`），未拾取的 `draws` 记在 `DropRecord.taken[]` 的空位；**不做「过期消失」**（避免引入新钟）。
- **S10 不改 S9 的保底计数**（`roomsSinceModifier` 属 `EnemyDirectorState.drop`）；只保证**每间清房恰调一次 `rollDrop`**（A08）。
- **`roomSeq` 双编号口径（AR-003 R-02）**：传给 S9 的 `rollDrop` / `beginRoom` 一律用 **`node.roomIdx`（层内 0..4）**；S10 自有的 `RoomNode.roomSeq` / `RunStructureState.roomSeq` / `DropRecord.roomSeq` / `FirstSeenRow.roomSeq` / `Settlement.roomSeqEnd` 用**全局 0..14**。两者不相混：`DropResult.roomSeq`（S9 产出）恒等于 `node.roomIdx`。

### 4.6 整理期（层间 / 房间的编辑器窗口）

| 项 | 口径 |
|---|---|
| 进入 | `ROOM_CLEAR` 三步完成后立即进 `INTERLUDE`（房后整理）；层首 `LAYER_START` **不另开整理**（CN-002 §3.2 的「整理（层间）」由房后整理承担，避免两处窗口） |
| 时长目标 | `INTERLUDE_TARGET_MS 30,000`（30–60 s 可跳过）；**可跳过**且跳过不取消 S6 编辑器可达性（下次房后仍可进） |
| 编辑器 | 调 S6 `previewFor(state)` / `CastRequest`；**只读消费 S2–S5，不做判定**（S6 §1.4） |
| 输入 | 键鼠 + 手柄全流程可重绑（S6 `ActionId` 15 个）；整理期不新增 `ActionId` |
| 词条揭示 | 层首 `LAYER_MODS_REVEALED` 用 S9 `template.layer.banner` + 12 条 `template.layer.*`（**S9 的键，S10 不复写**）；info 不占红黄配额（ART-001 v0.9 §4.2 G12） |
| 双编码 | 「第 N 间」= 文字 + 序号；层进度 = 层数 + 5 格刻度（不只靠色） |

### 4.7 失败 / 重开 / 局末

| 情形 | 处理 |
|---|---|
| `PLAYER_DIED`（S9 §4.5） | `endRun(DEFEAT)`：构造 `Settlement` 一次、`RUN_END` 冻结；**不再 `LAYER_START` / `beginRoom`**；已 in-flight 的 `CastRuntime` 照常跑完（S7 B-24 的 S9 侧口径，S10 不打断） |
| 层 3 Boss 清空 | `endRun(VICTORY)`：`roomsCleared == nodes.length`、`layersCleared == LAYER_COUNT` |
| 工程主动退出 | `endRun(ABORT)`；`Settlement` 仍构造（`outcome = ABORT`） |
| `RUN_END` 后收到 `ROOM_CLEARED` / `ENTROPY_ADD` | no-op + `S10_NOTE ILLEGAL_TRANSITION`（S8 侧对 `ENTROPY_ADD` 记 `MISMATCH`）；不改熵、不改结算 |
| 重开 | 全新 `beginRun`（新 `runId`，`runSeed` 由 S12 / 工程给）：`S9.beginRun` 清池、`S8.beginRun` 重建 `RunState`、`Settlement = null`、`dropLog = []`；**无跨局残留**（A10） |
| 元进度 | 只通过 `Settlement.codexPayloads[]` 交 S11；**S10 不写存档、不写成就**（S13） |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

> 全部函数 pure（除显式传 `state` 的写者）；无浮点、无 `rand`；`div` 一律 floor（照索引 §9.2 的 `fdiv` 助手口径，不写裸 `/`）。`now` 由 `CombatWorld.now()` 单调供（R3）。

### 5.1 主循环 `tickRun(state, dtMs, now)`

```
tickRun(state, dtMs, now):
 0  if state.phase == RUN_END or IDLE: return                    # 冻结
 1  evts = drainS9Events(state.director)                         # S9Evt 流（先收事件，R3）
 2  for e in evts: onS9Event(state, e, now)                      # §4.2
 3  if state.phase == IN_ROOM:
       state.roomElapsedMs  += dtMs
       state.layerElapsedMs += dtMs
       state.runElapsedMs   += dtMs
       S9.tickEnemies(state.director, dtMs, now)                 # 工程每帧调（S9 §5.2）
 4  elif state.phase == INTERLUDE:
       state.layerElapsedMs += dtMs; state.runElapsedMs += dtMs  # 整理计入节奏（§4.3）
 5  if state.runElapsedMs > RUN_TARGET_MAX_MS && !state.overWindowNoted:
       S10_NOTE RUN_OVER_WINDOW; state.overWindowNoted = true     # 只记不打断
 6  trimEvents(state)                                            # 环形上限 RUN_EVENT_CAP
```

- **S10 不调 `tickEnemies` 之外的逐帧战斗函数**；`S7.beginCast` / `finishCast` 由工程输入层驱动（S10 不持有输入）。
- `dtMs` 序列确定 → 计时与事件序确定（A14）。

### 5.2 `endRun(state, outcome, now)`

```
endRun(state, outcome, now):
 0  if state.phase == RUN_END: return                            # 恰一次
 1  state.phase = RUN_END
 2  S8.onRunEnd(state.entropy)                                   # RUN_END 冻结（S8 §4.9）
 3  state.settlement = Settlement{ ... §3.7 全字段,
       entropyEnd: state.entropy.entropy,
       distortCount: state.entropy.distortCount,
       overloadCount: 只读抄 S8,
       anchorsVersionHash: state.anchorsVersionHash,
       endedAtMs: now }
 4  evt RUN_ENDED{outcome, runElapsedMs, roomsCleared}
 5  return state.settlement                                      # 交 S11 / S12 / S13 / S14 / 工程
```

### 5.3 `eligible(state)`（只读装配）

```
eligible(state) → {RUNE: [], MODIFIER: [], SECRET_FRAGMENT: [], CODEX: []}:
 0  RUNE     = S1.RUNE_CATALOG.ids (scope 过滤：MVP 11 爻符 / V1 18)
 1  MODIFIER = S4.MVP_MODIFIERS ∪ (scope == V1 ? S4.V1_MODIFIERS : ∅)
 2  SECRET_FRAGMENT / CODEX = (scope == V1) ? S11.catalogIds(kind) : []
 3  return                                                       # S10 不硬编码任何 id
```

### 5.4 `checkRunInvariants(state)`（CI 用，纯只读）

```
checkRunInvariants(state) → violations[]:
 0  nodes.length == LAYER_COUNT(scope) × 5                       # A01
 1  for i, n in nodes: n.roomSeq == i && n.layerIdx == i div 5 && n.roomIdx == i mod 5
                       && (n.roomIdx == 4) == (n.kind == BOSS)
 2  LAYER_TARGET_MS == 360000 && LAYER_COUNT × LAYER_TARGET_MS ∈ [900000, 1200000]   # A02
 3  onRoomClearCount == roomsCleared && onLayerStartCount == LAYER_COUNT   # A03
 4  R1/R2 三值同值；events 长度 ≤ RUN_EVENT_CAP                   # A11 / A14
 5  settlement == null ⇔ phase != RUN_END                        # A10 / A12
```

### 5.5 文件落点建议（**只建议，不强制**）

| 项 | 建议路径 |
|---|---|
| 房间图谱 / 模板映射 | `res://data/run/room_graph.tres`（`RoomNode[]` 模板，seed 运行时派生） |
| 实现 | `res://src/run/run_structure_s10.gd`（`RunStructureState` + `tickRun` / `enterLayer` / `enterRoom` / `onS9Event` / `endRun`）、`res://src/run/room_seed_s10.gd`、`res://src/run/settlement_s10.gd` |
| 结算面板 | 工程 UI 层读 `Settlement`（`template.run.*` 12 键） |

---

## 6. 边界与不变量（B-01..B-22）

| # | 边界 | 期望 |
|---|---|---|
| **B-01** | `runSeed` 与 S8 / S9 不一致 | `SEED_MISMATCH` + `BEGIN_RUN_REJECTED`，不进 `LAYER_START` |
| **B-02** | `scope` 三者不一致 | 同 B-01（`SCOPE_MISMATCH`） |
| **B-03** | `scope = MVP` | 5 间、1 层、6.0 min；`boss.warden` 在 `roomIdx 4` |
| **B-04** | `scope = V1` | 15 间、3 层、18.0 min；Boss 在 seq 4 / 9 / 14 |
| **B-05** | Boss 房清空 | 同普通房调 `S8.onRoomClear`（−12）+ `rollDrop(DT_BOSS)` → **C-7 已关闭** |
| **B-06** | 层 3 Boss 后 | `endRun(VICTORY)`；**不再 `enterLayer`**（A05） |
| **B-07** | `RUN_END` 后收 `ROOM_CLEARED` | no-op + `S10_NOTE ILLEGAL_TRANSITION`，结算不变 |
| **B-08** | `PLAYER_DIED` 恰一次 | `endRun(DEFEAT)` 恰一次；第二次 `PLAYER_DIED` no-op |
| **B-09** | 重开 | 全量重置（池 / `RunState` / `dropLog` / `Settlement`），无跨局残留 |
| **B-10** | 清房同帧又收 `ENTROPY_ADD` | 先收事件再推进（R3）；`onRoomClear` 的 −12 与 `ENTROPY_ADD` 的 +delta 按 S8 §4.3.1 的 `onEntropyAdd` 序，S10 不重排 |
| **B-11** | `checkTemplate.ok == false` | 降级模板 + `S10_NOTE TEMPLATE_REJECTED`；不静默超发 |
| **B-12** | `MODF_REINFORCE` 本层生效 | 由 S9 `beginRoom` 第 4 步追加 1 组；**S10 不再另加**（S9 附录 C-10 关闭） |
| **B-13** | `roomBounds` 缺省 0 | S9 不判出界（§5.1 注）；S10 记一行 `S10_NOTE`，不崩 |
| **B-14** | 连续 3 房无 `MODIFIER` | 第 4 房 `pityTriggered`；`S10` 每房恰调一次 `rollDrop` |
| **B-15** | 玩家跳过整理 | `interludeSkipped = true`；未拾取项记录但不消失 |
| **B-16** | 整理期打开编辑器 | 只读 S2–S5；`ResolvedSpell` 前后 byte-equal |
| **B-17** | `runElapsedMs > 1,200,000` | `RUN_OVER_WINDOW` 只记一次，不打断、不扣血 |
| **B-18** | `runSeed == 0` 夹具 | 房间序列 / 种子 / 掉落恒等可复现（与 S8 / S9 夹具一致） |
| **B-19** | `events` 超 256 | 环形丢最旧；不影响相位 / 结算 |
| **B-20** | 层首同时泄熵 / 回血 / 抽词条 | 先 S8 `−20` → 再 S9 `+20%` + 抽签（§4.2 硬序 1） |
| **B-21** | 清房同时泄熵 / 回血 / 掉落 | 先 S8 `−12` → 再 S9 `+5%` → 再 `rollDrop`（硬序 2） |
| **B-22** | 词条形码与文本 | 用 S9 的 19 键，S10 不复写；`S10_KEY_SET` 与全部上游键集不相交 |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 不成立时 |
|---|---|---|
| **S9 v0.1** | `beginRun` / `beginLayer` / `beginRoom` / `tickEnemies` / `rollDrop` / `waveBudget` / `checkTemplate` / `healPlayer`；`EnemyDirectorState` / `PlayerState`；`S9Evt` | 模板被拒 → 降级（B-11）；`S9_NOTE` → 转发记 `S10_NOTE` |
| **S8 v0.2** | `RunState`；`onRoomClear` / `onLayerStart` / `onRunEnd`；`mix32`；`virtualSeedFor`（**只读，不派生**）；`distortInRuns`（S6 用） | `MISMATCH` 由 S8 记；S10 只转发 |
| **S7 v0.2** | `CastResult` / `ENTROPY_ADD` / `OVERLOAD_EVENT`（经 S8 落地）；`CombatWorld.now()` | S10 不重算、不拦截 |
| **S6 v0.2** | `previewFor` / `CastRequest` / `EditorState` | 整理期只调，不拥有 |
| **S1 v0.3 / S4 v0.3 / S5 v0.3 / S11** | `eligible` 目录（只读） | 缺 id → S9 `DROP_PAYLOAD_UNKNOWN` / `SKIPPED` |
| **S14 v0.2** | `anchorsVersionHash` / 节奏指标 | 只读入 `Settlement` |
| **S12 / 工程** | `runSeed` / `runId` / `now` / `dtMs` | R1–R3 三查 |

### 7.2 输出（给谁）

| 给谁 | 给什么 | 形式 |
|---|---|---|
| **S9** | 调用参数（`roomIdx` / `templateId` / `isBoss` / `bounds` / `dropTableId` / `dropSeed` / `eligible`） | 纯函数调用 |
| **S8** | 三个回调（`onRoomClear` / `onLayerStart` / `onRunEnd`） | 回调（S8 §7.1 列为「S10 / 工程」） |
| **S11** | `Settlement.codexPayloads[]` / `discoveredFormIds[]` / `outcome` | 只读引用；**不定义图鉴语义** |
| **S12** | `runSeed` / `scope` / `roomSeqEnd` / `shareCode` 槽位 | 字段；编码格式归 S12 |
| **S13** | `RunStructureState` 可序列化字段清单（§3.1 全字段；`events` 不序列化、`pendingDrop` 序列化 `DropResult`） | 字段清单 |
| **S14** | `runElapsedMs` / `layerElapsedMs[]` / `roomElapsedMs[]` / `roomsCleared` | 节奏指标（不改结构） |
| **工程** | `S10Evt` 流（12 类）/ 相位 / `Settlement` / `template.run.*` 12 键 | 事件队列 + 结构 |

### 7.3 不变量（I1–I12）

| # | 不变量 | 可测 |
|---|---|---|
| **I1** | **只读上游**：S10 不写 S1–S8 / S14 的任何状态；运行前后其 `.tres` 与源码 `sha256` 不变 | A11 |
| **I2** | **全整数 / 无浮点 / 无 `rand`**：`mix32` 借 S8 §5.3；同输入两次跑逐值相等 | A14 |
| **I3** | **调用序唯一**：层起 `S8 → S9`；清房 `S8 → S9.heal → S9.rollDrop`；`RUN_END` 后无层起 | A03 / A05 |
| **I4** | **房图固定**：15 间（V1）/ 5 间（MVP），`roomIdx 4 ⇔ BOSS`，`roomSeq` 与索引恒等 | A01 |
| **I5** | **节奏目标**：层 360,000 ms、局 1,080,000 ms ∈ [900,000, 1,200,000]；超窗只记不打断 | A02 |
| **I6** | **种子派生**：`roomSeed` / `dropSeed` 只由 `(runSeed, roomSeq)` 定；非 0；`0` 只表中性 | A07 |
| **I7** | **保底交付**：每间清房恰调一次 `rollDrop`；`eligible` 只读、S10 源码无 id 字面量 | A08 |
| **I8** | **预算非降**：模板必先过 `checkTemplate`；`roomIdx` 用层内 0..4（不传全局 `roomSeq`） | A09 |
| **I9** | **回复与熵泄分流**：`+5%` / `+20%` 与 `−12` / `−20` 分属 S9 / S8，S10 不合并、不抵消 | A06 |
| **I10** | **结算一次**：`Settlement` 恰构造一次；`RUN_END` 冻结；重开全量重置 | A10 / A12 |
| **I11** | **文本自持**：`S10_KEY_SET` 12 键、与上游键集不相交、串内无数字字面量、zh ≤16 / en ≤40 | A13 |
| **I12** | **S11 边界**：`codexPayloads[]` 只给 `kind + payloadId + roomSeq`，`firstSeen` 由 S11 回填 | A12 |

### 7.4 性能 / 确定性

| 项 | 规则 |
|---|---|
| 帧预算 | `tickRun`（不含 `tickEnemies`）≤ `RUN_TICK_BUDGET_US`（提案 50 µs/帧，`[占位·待工程实测]`）；`buildNodes` ≤ 15 次构造，开局一次 |
| 确定性输入 | 只依赖 `(state 内容, dtMs, now, S9Evt 序)`；**不读墙钟、不读随机数** |
| 顺序 | `nodes` 按 `roomSeq` 升序；`events` 按入列序；`S9Evt` 按 S9 发出序（先收再推进） |
| 整数安全 | 全部 `int32` 以内：`runElapsedMs` 上限 ~1,200,000；`layerIdx×5 + roomIdx` ≤ 14；`mix32` 全 `uint32` |
| 帧率无关 | 计时按 `dtMs` 累加（不按帧数）；不同 `dtMs` 序列下同一时刻累计相等（A14 锁 `dtMs = 16` 固定序列） |

---

## 8. 验收

### 8.1 断言（S10-A01..A15）

| # | 断言 | 类型 | 期望 |
|---|---|---|---|
| **S10-A01** | **房图读法 A**：`scope=V1 → nodes.length == 15`、`layerIdx == seq div 5`、`roomIdx == seq mod 5`、`(roomIdx==4) ⇔ BOSS`；`scope=MVP → 5` | CI 穷举 | 15 / 5，Boss seq = 4 / 9 / 14（V1）、4（MVP） |
| **S10-A02** | **节奏目标**：`LAYER_TARGET_MS == 360000`、`LAYER_COUNT×LAYER_TARGET_MS == 1080000 ∈ [900000,1200000]`；`runElapsedMs > 1200000` 只出 1 条 `RUN_OVER_WINDOW` | 运行期 | 18.0 min，不打断 |
| **S10-A03** | **调用序**：整局 `onLayerStart` 恰 3 次、`beginLayer` 恰 3 次、`onRoomClear` 恰 15 次、`beginRoom` 恰 15 次、`rollDrop` 恰 15 次、`onRunEnd` 恰 1 次；层起先 S8 后 S9；**清房序 = `healPlayer` 与 `S8.onRoomClear` 同刻发起 → 再 `rollDrop`**（照 §4.2 硬序；**v0.2 修 N-3**：原措辞「先 S8 后 heal 后 roll」与实际时序矛盾） | 运行期（事件计数 + 序） | 计数与序全等 |
| **S10-A04** | **Boss 房也泄熵**：seq 4 / 9 / 14 的 `ROOM_CLEARED` 均触发 `S8.onRoomClear`（−12）；`Settlement.entropyEnd` 与逐步模拟相等 | 运行期 | 15 次 −12（含 3 次 Boss） |
| **S10-A05** | **`RUN_END` 冻结**：`VICTORY` / `DEFEAT` 后无 `LAYER_START` / `beginRoom` / `beginLayer`；后续 `ROOM_CLEARED` no-op + `ILLEGAL_TRANSITION` | 运行期 | 0 次 |
| **S10-A06** | **回复/熵泄分流**：清房 `healPlayer(5%)` 与 `onRoomClear(−12)` 各自独立；层起 `healPlayer(20%)` 与 `onLayerStart(−20)` 各自独立；`hp` 与 `entropy` 不互相抵消 | 运行期 | 两通道逐值 |
| **S10-A07** | **种子派生**：`roomSeedFor` / `dropSeedFor` / `interludeSeedFor` 对 `(0,0..14)` 与 3 个非零 `runSeed` 逐值固定；`v==0 → 1`；`runSeed==0` 夹具两次跑 byte-equal | 夹具 | 45 + 45 值 |
| **S10-A08** | **掉落交接**：`eligible` 只读装配（S1 11/18 爻符、S4 MVP 3 / V1 7 修饰）；S10 源码无 id 字面量；`rollDrop` 的 `roomSeq` 形参收 **`node.roomIdx`**（层内，与 S9 `state.roomSeq` 同源，R-02）；连续 3 房无 `MODIFIER` → 第 4 房 `pityTriggered == true`；每房恰 1 次 `rollDrop` | lint + 运行期 | 保底命中 |
| **S10-A09** | **预算非降 / 模板门**：`waveBudget(layerIdx, roomIdx, isBoss)` 对 `layerIdx↑` 与 `roomIdx↑` 不减；`checkTemplate.ok == false → beginRoom` 不调该模板；`roomIdx` 用层内 0..4 | 运行期 | 15 行预算表逐值 |
| **S10-A10** | **失败 / 重开**：`PLAYER_DIED` → `endRun(DEFEAT)` 恰 1 次、结算非 null；`beginRun` 后 `dropLog.length == 0` / `Settlement == null` / `entropy.entropy == 0` / `roomsCleared == 0` | 运行期 | 干净重置 |
| **S10-A11** | **只读上游**：对 S1–S8 / S14 / ART-001 的 `.tres` 与源码 `sha256` 前后相等；`ResolvedSpell` 在整理期前后 byte-equal | CI（哈希） | 0 变更 |
| **S10-A12** | **`Settlement` 完整**：24 字段以内全填；`codexPayloads[]` 每项恰 `{kind, payloadId, roomSeq, layerIdx, firstSeen:false}`；`shareCode == null`（MVP）/ 槽位在（V1） | 运行期 | 一次构造 |
| **S10-A13** | **文本 lint**：`S10_KEY_SET` 12 键、与 `S5` 22 / `S6` 14 / `S7` 8 / `S8` 4 / `S9` 19 / `S14` ∅ 键集不相交；串内无 0–9 字面量；zh ≤16 字 / en ≤40 字符；秒数经 `{0}` + `formatSec7` | CI lint | 0 告警 |
| **S10-A14** | **确定性**：同 `(runSeed=0, scope=V1, dtMs=16 固定序列)` 跑两次 → `nodes[]` / `events[]` / `Settlement` byte-level 相等；无浮点、无 `rand` | 夹具（重放） | 相等 |
| **S10-A15** | **词条揭示 / 层→Boss 映射**：`LAYER_MODS_REVEALED` 恰 3 次（用 S9 键，不复写）；Boss `templateId` 依次 `WAVE_MVP_BOSS` / `WAVE_V1_BOSS_WEAVER` / `WAVE_V1_BOSS_FINAL` | 运行期 | 3 次 |

### 8.2 用例（P01–P16）

| # | 场景 | 关键值 / 期望 |
|---|---|---|
| **P01** | `scope=V1` 开局 `buildNodes` | 15 间；`nodes[4]=(0,4,BOSS,WAVE_MVP_BOSS,DT_BOSS,90000)`；`nodes[9]` 层 1 Boss；`nodes[14]` 层 2 Boss |
| **P02** | `scope=MVP` 开局 | 5 间、1 层；`runTargetMs 360000`（6.0 min）；只有 `boss.warden` |
| **P03** | 节奏核算 | `4×60000 + 90000 + 30000 = 360000`；`3×360000 = 1080000`（18.0 min）∈ [15,20] min |
| **P04** | 层起（层 0） | `S8.onLayerStart(0)` → `−20`（熵 0 → 无 log）；`S9.beginLayer(0)` → 抽 1–3 条 + `+20%` 回复（满血不溢出）；`LAYER_MODS_REVEALED` 1 次 |
| **P05** | 普通房 seq 0 | `beginRoom(roomIdx=0, WAVE_MVP_TRASH, false, bounds)`；`waveBudget(0,0,false)=600000` ≥ 模板 435000 ✓ |
| **P06** | 普通房 seq 3 | `waveBudget(0,3,false)=780000`；`WAVE_MVP_ELITE_MIX 288000` ✓；`roomIdx` 传 3（非全局 3） |
| **P07** | Boss 房 seq 4 | `beginRoom(4, WAVE_MVP_BOSS, true, bounds)`；`waveBudget(0,4,true)=1260000` ≥ 900000 ✓；清空后**仍调 `onRoomClear`**（−12） |
| **P08** | 清房三步 | 熵 30 → `onRoomClear` → 18；`healPlayer(5%)`：hp 80000 → 85000；`rollDrop(DT_TRASH_A, dropSeed, node.roomIdx, ...)` → 1–2 抽（**v0.2 修 N-4**：第三参是层内 `node.roomIdx`（0..4），**不是全局 `seq`**；本例 seq 4 的 `roomIdx` 恰也是 4，故数值不变、语义纠正） |
| **P09** | 保底 | 连续 seq 0/1/2 无 `MODIFIER`（`roomsSinceModifier=3`）→ seq 3 `pityTriggered == true`、`pity == true`、归 0 |
| **P10** | 层切换 | seq 4 清完 → `seq=5`，`5 % 5 == 0` 且 `5 < 15` → `layersCleared=1`、`enterLayer(1)`；`S8.onLayerStart(1)` 第 2 次 |
| **P11** | 层 2 Boss 后 | seq 14 清完 → `seq=15 == nodes.length` → `endRun(VICTORY)`；`layersCleared=3`、`roomsCleared=15`；**无第 4 次 `onLayerStart`** |
| **P12** | 死亡 | `PLAYER_DIED` → `endRun(DEFEAT)` 恰 1 次；`Settlement.outcome=DEFEAT`、`roomsCleared` 为当前值；`RUN_END` 冻结 |
| **P13** | 重开 | `beginRun` 新 `runSeed`：`dropLog=[]`、`Settlement=null`、`entropy.entropy=0`、`nodes[].cleared=false`；S9 池清零（`beginRun` 第 5 步） |
| **P14** | 种子夹具 | `runSeed=0`：`roomSeedFor(0,4)` / `dropSeedFor(0,4)` 两次跑相等；`v==0 → 1` 生效；`dropSeed` 传给 `rollDrop` 后 S9 内部 `mix32(dropSeed ^ DROP_SALT)` 仍可复现 |
| **P15** | 模板被拒 | 人为把 `waveBudget` 调到小于模板 `need` → `checkTemplate.ok=false` → 降级 `WAVE_MVP_TRASH` + `S10_NOTE TEMPLATE_REJECTED`；无静默超发 |
| **P16** | 超窗 / 跳过整理 | `runElapsedMs=1,200,001` → `RUN_OVER_WINDOW` 恰 1 条、不打断；`INTERLUDE` 跳过 → `interludeSkipped=true`、未拾取项留 `DropRecord.taken[]` 空位，`advance` 照常 |

### 8.3 占位清单（交 S14 锚点表）

| # | 占位 | 值 | 归属 |
|---|---|---|---|
| 1 | `ROOM_TARGET_MS` | 60,000 | S9 §4.9.2 → S14 节奏指标 |
| 2 | `BOSS_TARGET_MS` | 90,000 | 同上 |
| 3 | `INTERLUDE_TARGET_MS` | 30,000 | 同上（CN-002 允许 30–60 s） |
| 4 | `DEFAULT_ROOM_BOUNDS` | `[占位]` | 工程 |
| 5 | `RUN_TICK_BUDGET_US` | 50 µs（`[占位·待工程实测]`） | 工程 |
| 6 | 单房内部构成（15/25/15/5 s） | `[占位]` | S9 §4.9.2 建议 |
| 7 | `pickTemplate` 的层内轮换策略 | `[占位·待试玩标定]` | S10 / S14 |
| 8 | `SETTLEMENT_FIELD_CAP` | 24 | 工程 |

### 8.4 覆盖自查

① 八节（§1–§8）+ 附录 A–D 齐全；② 头部信息表含 GDD-S10 / 系统编号 / 版本 / 上游（CN-002 v2.5 + S8 v0.2 / S9 v0.1 / S14 v0.2 / 索引 v1.3 / ART-001 v0.9）/ 依赖·被依赖 / 题材口径「织法」/ 双语 / Standard / Steam Deck 1280×800；③ **15 断言 + 16 用例 + 22 边界 + 12 不变量**；④ 读法 A 三层十五房逐值可算（P01–P03）；⑤ **未改上游**：CN-002 v2.5 / S1–S9 / S14 v0.2 / ART-001 v0.9 未动（8 条缺口只登记 → 附录 C）；⑥ **只读**：S10 不写 S2 / S5 / S7 / S8 判定 / S14 结构，写句柄只 `RunStructureState`；⑦ `S10_KEY_SET` 12 键自持、与上游键集不相交；⑧ 全整数 / 无 `rand` / `mix32` 借 S8 §5.3；⑨ **S11 / S12 / S13 边界**：只交 `codexPayloads` / `runSeed` / 字段清单，不定义图鉴 / 篆码 / 存档语义。

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.2** | 2026-12-31 | **D4① 授权回修 · N-3 / N-4 / D1① 落纸（不动规则数值 / 断言编号 / 用例期望值）**：① **N-3**：§8.1 **S10-A03** 清房序措辞由「先 S8 后 heal 后 roll」改为「**`healPlayer` 与 `S8.onRoomClear` 同刻发起 → 再 `rollDrop`**」（照 §4.2 硬序），加「v0.2 修 N-3」标；② **N-4**：§8.2 **P08** 第三参由字面 `4` 改为 **`node.roomIdx`** 并注明「本例 seq 4 的 `roomIdx` 恰也是 4，故数值不变、语义纠正」；③ **D1①**：Boss 房预算口径由用户拍板定 `roomIdx=4 → ×1.4` 沿用现状（P07 `waveBudget(0,4,true)=1260000` 不变），B-3 → `CLOSED`；④ 15 条断言 / 16 用例 / 12 不变量 / `S10_KEY_SET` 均不变 |
| **v0.1** | 2026-12-24 | **首版（T30）**：§1 职责边界（拥有 9 项 / 不拥有 10 项 / 入参 R1–R3 / 三句分工）· §2 目标与体验（P1–P6 / G1–G8 / MVP·1.0·愿景 / 口径与禁用词）· §3 数据契约（`RunStructureState` / 相位与枚举 / `RoomNode` / 常量表 / `S10Evt` 12 类 / `DropRecord`·`FirstSeenRow` / **`Settlement`**）· §4 规则（房间图谱与模板选择 / **调用序唯一权威** / 节奏目标读法 A / 种子派生 / 掉落排布与拾取 / 整理期 / 失败·重开·局末）· §5 算法（`tickRun` / `endRun` / `eligible` / `checkRunInvariants` / 文件落点）· §6 边界 B-01..B-22 · §7 接口（输入 / 输出 / I1–I12 / 性能与确定性）· §8 验收（**15 断言 S10-A01..A15 + 16 用例 P01–P16 + 8 占位 + 覆盖自查**）· 附录 B（CN-002 对照 + 决策 D-1..D-10）· 附录 C 缺口 C-1..C-8 · 附录 D `S10_KEY_SET` 12 键。**落版注**：T30 原派 design-strategist，执行中该成员遇 429 频率限制失败；**本文件由主理人按既定任务卡与上游落盘版本代笔完成**，未虚构成员评审结论。**AR-003 回修（同回合）**：R-01 删清房重复 `healPlayer`、R-02 `rollDrop` 改传 `node.roomIdx`、R-03 Boss 预算登记（C-9）、R-04 事件 `S10_` 前缀注、R-09 结算伤害槽位注、R-10 depthRange 登记（C-10）；**规则 / 断言编号 / 用例期望值未改** |

---

## 附录 B · 上游对照与 GDD 内决策

### B.1 CN-002 v2.5 对照（15 行）

| CN-002 | S10 落点 |
|---|---|
| §3.2 单局循环（15–20 min / 3 层 / 4 房 + 独立 Boss 房） | §3.3 房图 / §4.3 节奏 |
| §3.2 清房 → 掉落 1–3 枚爻符 / 修饰 | §4.5 掉落排布 |
| §3.2 整理（层间 30–60 s，可跳过） | §4.6 整理期 |
| §3.2 层间过渡（生命 +20% · 熵 −20 · 词条重抽） | §4.2 `enterLayer` 三步 |
| §3.2 层 3 Boss → 结算 · 初现入册 · 篆码可分享 | §3.7 `Settlement` / §4.7 |
| §3.3 局外循环（元进度） | §1.4 交 S11（S10 不拥有） |
| §4.4 Boss 房清空也 −12 / `RUN_END` 后无 `LAYER_START` | §4.2 硬序 3 / B-05 / B-06 |
| §4.4 回复与熵泄分开写 | §4.2 硬序 1·2 / A06 / I9 |
| §4.6 抗性与每层词条 | §4.6 词条揭示（S9 键，不复写） |
| §8.2 量锚 / `--release` 门 | §3.1 `anchorsVersionHash` 只读 |
| §9.4 秘传解锁由 S14 锚点 / S11 承接 | §4.5 `SECRET_FRAGMENT` 交 S11 |
| §9.5 篆码与种子 | §4.4 `runSeed` / §3.7 `shareCode` 槽位（格式归 S12） |
| §13.1 MVP（1 层 4 房 + 1 Boss） | §2.3 `scope=MVP` 5 间 |
| §13.3 1.0（3 层 / 8 敌 + 3 Boss） | §2.3 `scope=V1` 15 间 |
| §16.1 S10 行（P0 / 依赖 S7,S9 / 下游 S11） | 头部 / §1.2 / §7.2 |

### B.2 GDD 内决策（D-1..D-10，**不动上游**）

| # | 决策 | 理由 |
|---|---|---|
| **D-1** | **Boss 房 = 独立第 5 间**（`roomIdx 4`），不是第 4 房的 Boss 阶段 | 用户 2026-12-24 选读法 A；S9 §4.9.2 读法 A 的 `roomCount=4` 指普通房 |
| **D-2** | **层首不另开整理**，整理只在房后 `INTERLUDE` | CN-002「整理（层间）」由房后整理承担，避免两处窗口互相吞并 `INTERLUDE_TARGET_MS` |
| **D-3** | **层起先 S8 后 S9**、**清房先 S8 后 heal 后 rollDrop** | 熵泄 / 回复 / 掉落三条通道不缠绕（A06 / I9） |
| **D-4** | `roomIdx`（层内 0..4）传给 `waveBudget` / `beginRoom`；`roomSeq` 只作全局编号 | S9 §4.9.1 的 `+10%/房` 是层内口径（A09） |
| **D-5** | `mix32` **借 S8 §5.3 原文**，三支种子盐为工程确定性常量 | 避免第二份混洗造成篆码与实战不一致（S8 C-8 已关闭） |
| **D-6** | `runSeed == 0` = 夹具模式；派生值 `v==0 → 1` | 与 S8 §4.6.1 / S9 §5.1 一致 |
| **D-7** | 房图 `buildNodes` **纯函数无随机**；MVP 不掷房型变体 | 可复现 + 1.0 才扩层型 |
| **D-8** | 节奏目标**只记不打断**（`RUN_OVER_WINDOW` 一行） | CN-002 的 15–20 min 是体验窗，不是失败条件 |
| **D-9** | `Settlement` **一次构造**、`ABORT` 也构造 | S11 / S13 需要完整入档；避免「无结算」分支 |
| **D-10** | `firstSeen` 由 **S11 回填**，S10 只置 `false` | CN-002 §16.1 S11 行；S9 §7.2 只给 `DropResult` |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 发现 | 位置 | 影响 | S10 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | **层目标内部构成两种写法**：CN-002 v2.5 §3.2「4 房 × 约 70 s + Boss 约 80 s ≈ 360 s」vs S9 §4.9.2「4×60 s + Boss 90 s + 整理 30 s = 360 s」 | CN-002 v2.5 §3.2；GDD-S9 §4.9.2 | 单房计时断言若照上游「约 70 s」会与 S9 的 60 s 目标不符 | **层目标同为 360 s**；S10 采用 S9 的三常量作可测预算，上游 70/80 视为示意（折进房时） | 不改上游；若试玩要改房时 → S14 标定后回写 S9 §4.9.2 |
| **C-2** | **`INTERLUDE_TARGET_MS` 与 CN-002「30–60 秒」** | CN-002 §3.2；S9 §4.9.2 | 30 s 是窗下沿 | S10 取 30 s 作目标、允许玩家停留更久（超窗只记） | S14 节奏标定 |
| **C-3** | **S8 `RunPhase` 与 S10 `RunStructurePhase` 不同名 / 不同值集** | S8 v0.2 §3.2；§3.2 | 若共用枚举，`INTERLUDE` 无处放 | S10 **自持相位**，不写 S8 的 `phase` 字段；只调回调 | 工程（两个状态对象分开） |
| **C-4** | **S10 与 S9 / S8 三对同名事件**：`LAYER_MODS_DRAWN`(S9) ↔ `LAYER_MODS_REVEALED`(S10)、`ROOM_CLEARED` / `DROP_ROLLED`(S9) ↔ 同名(S10)、`ENTROPY_VENT`(S8) ↔ `ENTROPY_VENTED`(S10)；载荷不同 | S9 §3.8；S8 §3.4；§3.5 | 事件计数可能被误当重复 / 载荷字段缺失 | **AR-003 R-04**：实现层用 `S10_` 前缀枚举或独立通道；S10 的 `LAYER_MODS_REVEALED` 是展示时机转发、载荷不改；A15 只数 S10 的 | 工程事件命名 lint |
| **C-5** | **`PlayerState` 的 `pos` / `facing` 由工程写** | S9 §3.7 / §7.2 | S10 不能自己改玩家位置 | S10 只持有并在 `CombatWorld` 实现里透传；`roomBounds` 经 `beginRoom` 传 | 工程 |
| **C-6** | **`shareCode` 编码格式未定** | CN-002 §9.5；S12 未写 | `Settlement.shareCode` 只能是槽位 | S10 留 `String | null`，MVP 恒 `null`；**不定义编码** | **S12**（`share-code-seed.md`） |
| **C-7** | **`codexPayloads` 的 `firstSeen` 判定** | CN-002 §9.4 / §16.1 S11 行 | S10 查图鉴会越界 | S10 置 `false` 占位，交 S11 回填 | **S11**（`codex-meta.md`） |
| **C-8** | **`pickTemplate` 层内轮换策略是 `[占位]`** | §4.1 / §8.3 第 7 项 | 试玩前无法定哪房出精英混编 | 给 5 行固定表（§4.1）作 INITIAL 提案，标 `[占位·待试玩标定]` | **S14 v0.2** 标定顺序后续项 |

| **C-9** | **Boss 房预算 ×1.4**：S10 Boss 房 `roomIdx=4` → `budget(l,4,true)` = 1,260,000 / 1,575,000 / 1,890,000，S9 §4.9.1 模板约束例按 `(l,0,true)` = 900,000 / 1,125,000 / 1,350,000 | S9 §4.9.1；§4.1 | Boss 房压力低于标定意图、S14 节奏指标偏 | 登记；模板仍不超预算（`checkTemplate.ok` 恒 true），不改 S9、不新增规则 | **S14 v0.2** 标定阶段 ③ / 试玩后裁定 |
| **C-10** | **层→Boss 映射与 `EnemyDef.depthMin/depthMax` 未交叉核对** | S9 §3.1 / 附录 C-10；§4.1 | 若层序与 `depthRange` 冲突，Boss 出场深度可能与定义不符 | S10 只选 `templateId`，`depthRange` 由 S9 校；冲突只记本附录 | **S9 / 工程**（只读核对） |

> **不阻塞项**：C-1/C-2/C-8/C-9 由 S14 标定承接；C-10 由 S9 / 工程只读核对；C-3/C-4/C-5 归工程；C-6/C-7 归 S12/S11。**S10 不据此改任何上游文件**。

---

## 附录 D · S10 自持文本键（`S10_KEY_SET`，12 键 × zh / en）

| `textKey` | args | zh | en | 用途 / 何时出现 |
|---|---|---|---|---|
| `template.run.layer` | 0 / 1 `idx`（整数） | `第 {0} 层 · 共 {1} 层` | `Layer {0} of {1}` | `LAYER_ENTERED` |
| `template.run.room` | 0 `idx`（整数） | `第 {0} 间` | `Room {0}` | `ROOM_ENTERED`（层内序号） |
| `template.run.boss` | — | `守关之室` | `Warden's Room` | `kind == BOSS`（Boss 房标记） |
| `template.run.clear` | — | `清理完毕` | `Room Cleared` | `ROOM_CLEARED` |
| `template.run.interlude` | — | `整理 · 可跳过` | `Weaving · Skippable` | `INTERLUDE_ENTERED` |
| `template.run.drop` | 0 `n`（整数） | `拾取 {0} 枚` | `Pick {0} up` | `DROP_ROLLED` 展示 |
| `template.run.pity` | — | `保底 · 必出修饰` | `Pity · Modifier Guaranteed` | `pityTriggered == true` |
| `template.run.victory` | — | `织成` | `Weave Complete` | `outcome == VICTORY` |
| `template.run.defeat` | — | `断线` | `Thread Broken` | `outcome == DEFEAT` |
| `template.run.summary` | 0 `layers` / 1 `rooms`（整数） | `本局 {0} 层 · {1} 间` | `{0} layers · {1} rooms` | 结算面板 |
| `template.run.restart` | — | `再织一局` | `Weave Again` | 结算面板按钮 |
| `template.run.time` | 0 `sec`（秒串） | `用时 {0} s` | `Time {0} s` | 结算面板（`{0}` 经 `formatSec7` 同式：向下取整 0.1 s） |

> 键名文法同 S5/S6/S7/S8/S9（`template.<组>.<码>`）；**`组 = run` 专属 S10**，与 `S5_KEY_SET` 22 / `S6_KEY_SET` 14 / `S7_KEY_SET` 8 / `S8_KEY_SET` 4 / `S9_KEY_SET` 19 / `S14_KEY_SET` ∅ **均不相交**。
> **不重建**：层词条标题与 12 条词条名（S9 `template.layer.*`）、Boss 名（S9 `template.enemy.boss.*`）、意图（S9 `template.enemy.intent.*`）、失真提示（S8 `template.distort.*`）、战斗提示（S7 `template.combat.*`）、编辑器错误（S6 `template.err.*`）。
> 串内**无 0–9 字面量**（数字走 `{0}` / args）；秒串格式化走 **`formatSec7`**（S7 §4.10 / S6 v0.2 `formatSec` 同式）；zh ≤16 字 / en ≤40 字符、英文宽度预留 ×1.35（ART-001 v0.9 §3.6 / §4.9）。
