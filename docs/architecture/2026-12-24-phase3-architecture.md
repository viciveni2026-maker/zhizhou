# Phase 3 主架构（Godot 4.x 可实施映射）· v0.1

| 字段 | 内容 |
|---|---|
| 文档编号 | **ARCH-001**（Phase 3 主架构） |
| 版本 | **v0.1**（首版；Phase 4 预制作门控依据） |
| 日期 | 2026-12-24 |
| 作者 | 程基岩（engineering-lead） |
| 状态 | **CONCERNS**（可开工，但有 6 项待拍板 / 待验证；详见 `2026-12-24-phase3-architecture-review.md`） |
| 上游（只读） | `design/gdd/game-concept.md` **CN-002 v2.5**（1025 行）、`design/gdd/systems-index.md` **SYS-INDEX v1.5**（531 行，S1–S14 十四份全齐）、`design/gdd/systems/*.md`、`design/art/art-bible.md` **ART-001 v0.9**（864 行）、`docs/architecture/2026-12-21-engine-selection-preliminary.md` **v0.4**、**AR-001 / AR-002 / AR-003** |
| 配套 | `docs/architecture/adr/ADR-001..004`、评审文档 `2026-12-24-phase3-architecture-review.md` |
| 纪律 | **只读引用 `design/` 与 ART-001**，不修改任何上游；口径问题只在评审文档登记；本阶段不实现 `.gd` / `.tscn` / `.tres` 运行资产 |

> **本文定位**：把 14 份已定稿系统 GDD 变成「谁在哪个节点 / 哪个脚本 / 哪个资源里，按什么顺序、什么预算被调用」的一张施工图。**规则数值 / 档位 / 命名文法 / 断言编号一律不在此重定义**，凡涉及数值只给「出处 §x.y」；发现不一致只登记，不擅改。
>
> **单一真相源（架构必须体现，不得复制出第二份定义）**：S2 唯一判定源；S5 `params` 唯一数值源（47 条 `FormEntry`）；S8 `virtualSeedFor(runSeed, lineId)` 唯一虚性种子派生源；S10 调用序唯一权威（读法 A：3 层 ×〔4 普通房 + 独立 Boss 房〕= 15 间，层 6.0 min，局 ≈18 min）；S14 `canonicalBytes` / `(len, ordinal)` / `anchorsVersionHash` / `--release` 门；另有 S11 `registerFirstSeen` 初现唯一权威、S12 篆码编码、S13 `SaveEnvelope` 存档边界、S9 `applySelfDamage`。

---

## 0. 基线与结论摘要

| 项 | 口径 |
|---|---|
| 引擎 | Godot 4.x（稳定小版本**待钉**，见 ADR-001）；GDScript 为主，热循环下沉 C# / GDExtension 为预案 |
| 平台 | PC / Steam；最低规格 Steam Deck **1280×800（16:10）**；纯 2D；键鼠 + 手柄全流程 |
| 数值地基（**只读引用**） | `E100 = w×(100+C)`、`C = clamp(左+右, −40, +25)`、9 档 8 阈值每 5% 一档、`cooldownMs = 总念费×250ms`、`finalCooldownMs = cooldownMs×(100+chargeModPct+(overloaded?20:0)) div 100`、`chargeModPct −30%`、`overloadStunMs 1200`、`entropyDelta = ceil(30·A虚/T)`、`CONC_STEP_PPM = 20`、`coeffPpm = 1000+20×k`（k=0..12） |
| 4 套枚举集 | 1,224,561 / 7,544,865 / 11,102,666 / 22,132,782（S14 §4.2，规模已由 DP 复算锁定） |
| 键集（组名互异、不相交） | S5 22 / S6 14 / S7 8 / S8 4 / S9 19 / S10 12 / S11 16(codex) / S12 12(code) / S13 12(save) / S14 ∅ |
| 双语 | `textKey + zh + en`；S5 zh 146 / en 189；英文宽度 ×1.35、允许 2 行、12/24/40 字符上限（ART-001 v0.9 §5.1） |
| 可访问性 | **Standard** 起步（ART-001 v0.9 §2.5）；R-21 图标 **47 张 = MVP 42 + V1 5**，`ui_form_<formId>.png` |
| 帧目标 | 60 fps → **16.67 ms/帧**（Steam Deck 为硬目标）；预算分配见 §5 |

---

## 1. 模块分层

```
┌─ L4 表现 / 平台（持有节点与场景树，不持有游戏状态判定权） ──────────────────┐
│  UI（织台 / 预览 8 块 / HUD / 图鉴 / 结算）· VFX·SFX·飘字               │
│  S13 平台 façade（SteamFacade：云存档 / 成就 / 每日种子熵源）             │
├─ L3 局与编排（唯一调用序 = S10） ────────────────────────────────────────┤
│  S10 RunStructureState / buildNodes / tickRun / Settlement                │
│  S9  EnemyDirectorState（由 S10 持有并传进传出）/ CombatWorld 12 方法      │
│  S8  RunState（熵 / 失真 / 虚性种子）/ S7 CastRuntime（施法运行态）        │
├─ L2 核心规则（纯函数，RefCounted/Resource，不 extends Node、不碰 IO/输入） ─┤
│  façade: S1.validate → S3.adjacency → S2.resolveRatio → S4.compileSegments │
│  S5 FormView / params（只读注册表与文本层）                                │
│  S6 previewFor（只读消费 S2–S5，不重算）· S7 段强度 / 命中 / 冷却           │
├─ L1 基础（跨层共用、零业务逻辑） ─────────────────────────────────────────┤
│  fdiv(a,b) 显式 floor 助手 · mix32（唯一实现，S8 §5.3）· canonicalBytes    │
│  事件总线（按 owner 前缀分通道）· ID / StringName 常量 · 对象池 · 定点向量  │
├─ 横切（离线 / CI，不进运行时包） ─────────────────────────────────────────┤
│  S14 Validator / Simulation / authoring（唯一写者）· tests/· production/   │
└──────────────────────────────────────────────────────────────────────────┘
```

**依赖规则（强制，CI lint 可查）**：
1. **单向**：L2 不 import L3/L4；L3 不 import L4；L4 只读 L2/L3 的**输出结构**，不调判定函数、不写状态。
2. **façade 唯一装配点**（索引 §9.2 第 2 项 / AR-001 §2.2）：`S1.validate → S3.adjacency → S2.resolveRatio → S4.compileSegments → 合并 ResolvedSpell`；`sp.segments` 由 façade 回填；**S2 不调 S4、S3 不调 S2**。
3. **UI 不持有游戏状态**：UI 只消费 `PreviewView` / `CastResult` / `S9Evt` / `S10Evt` / `S11Evt` 等**只读投影**（引擎初评 v0.4 §5.3 第 ④ 层）。
4. **核心零热路径分配**：L2/L3 热路径用 `PackedInt32Array` SoA；帧内「扩容 0 / 新建对象 0 / string 拼接 0」三条可测（S7-A15 / AR-002 R-11）；GDScript 无法做到严格 0 分配 → 见 ADR-004。
5. **纯函数不读墙钟 / 不读 `rand`**：`now` 由 `CombatWorld.now()` 单调供；随机流一律 `mix32`（S8 §5.3 唯一实现），`simSeed` 固定。

---

## 2. 十四个 GDD 系统 → Godot 节点 / 脚本 / 资源 / `.tres` 映射表

> 「建议路径」来自各 GDD §5.3 / §7.5 的**文件落点建议（只建议，不强制）**；本表把它们钉成工程落点，并补上 Godot 节点形态与资源类型。**路径冲突 / 引擎不合法处见评审文档 B-* 与 ADR-002。**

| GDD | 层 | 脚本 / 节点形态 | 静态资源（只读 `.tres` / 表） | 运行时状态（内存，不落盘） | 入口（唯一对外） | 依赖 |
|---|---|---|---|---|---|---|
| **S1** 属性与权重 | L2 | `src/core/s1_weight/*.gd`（`RefCounted` 纯函数） | `data/catalogs/rune_catalog.tres`、`data/config/{thresholds,tier_coeffs,scale_table,casting_consts}.tres` | `Line` / `LineVerdict` | `validateLine` / `scaleOf` / `castingOf` | — |
| **S3** 相邻修正 | L2 | `src/core/s3_adjacency/*.gd` | `data/config/contrib_table.tres`、`char_tables.tres` | `AdjacencyResult{C_i, E100_i, A_attr, T}` | `adjacencyOf` | S1 |
| **S2** 配比判定（**唯一判定源**） | L2 | `src/core/s2_ratio/*.gd` + `src/core/resolve_facade.gd` | `data/config/{thresholds,warn_consts}.tres` | `ResolvedSpell`（**契约所有者 = S2**）/ `warnings[]` / `verdictTrace[]` | `resolveRatio` | S1, S3 |
| **S4** 修饰句法 | L2 | `src/core/s4_syntax/*.gd` | `data/catalogs/modifier_catalog.tres`、`data/config/modifier_table.tres` | `Segment[]` / `reactionMarks[]` | `compileSegments` | S1, S3 |
| **S5** 法相库与命名 | L2 | `src/core/s5_form/*.gd`（只读查表 + `FormView` 投影） | **`data/forms/form_entries.tres` 47 条 + `params`（§3.1.1 键字典 / §4.7.7 落值，唯一数值源）**；`data/locale/s5_*.csv`（zh 146 / en 189） | `FormView`（`overrides` 在此合并，S5 契约不变） | `FormView.entries[].params` / `textKey` | S2, S4 |
| **S6** 编辑器与预览 | L4 节点 | `src/ui/loom/*`（`Control` 树 + `_draw`）、`src/core/s6_preview/preview_for.gd`（纯投影） | `data/locale/s6_*.csv`（14 键） | `EditorState` / `LineState` / `PreviewView` / `CastRequest` | `previewFor(state)` / `CastRequest` | S2–S5（只读） |
| **S7** 施法与战斗 | L3 逻辑 | `src/combat/cast_combat_s7.gd`、`shot_pool_s7.gd`、`fan_dir_s7.gd`（8 向定点表 `FAN_DIR`） | `data/locale/s7_*.csv`（8 键）；数值读 S5 `params` | `CastRuntime` / `SegmentRuntime` / `Shot` / `CastResult` | `beginCast(request, world, now)` / `tick` / `finishCast` | S2, S3, S4, S5 |
| **S8** 虚与混沌 | L3 逻辑 | `src/combat/void_chaos_s8.gd`（`mix32` / `virtualSeedFor` / `virtualFactorPpm` / `distortInRuns` / `onEntropyAdd` **唯一实现**） | `data/locale/s8_*.csv`（4 键） | `RunState` / `EntropyRow[256]` / `DistortRow[64]` / `VoidLawRuntime` | `beginRun` / `onRoomClear` / `onLayerStart` / `onEntropyAdd` | S2, S5, S7 |
| **S9** 敌人、抗性、词条 | L3 + **CombatWorld** | `src/combat/combat_world_s9.gd`（**12 方法实现**）、`enemy_ai_s9.gd`、`drop_roll_s9.gd`、`layer_mod_draw_s9.gd`、`s9_constants.gd` | `data/enemies/{enemy_defs,layer_modifiers,wave_templates,drop_tables}.tres`、`data/locale/s9_*.json`（19 键） | `EnemyDirectorState` / `pool[32]` / `bullets[128]` / `PlayerState` | `beginRun/beginLayer/beginRoom/tickEnemies/rollDrop/onDistortTrigger/waveBudget/checkTemplate` + `CombatWorld` 12 方法 | S7, S8（只读 `mix32`） |
| **S10** 局结构（**调用序唯一权威**） | L3 编排 | `src/run/run_structure_s10.gd`、`room_seed_s10.gd`、`settlement_s10.gd` | `data/run/room_graph.tres`、`data/locale/s10_*.csv`（12 键） | `RunStructureState` / `RoomNode[15]` / `Settlement` | `beginRun/enterLayer/enterRoom/onS9Event/endRun` | S7, S9, S8 |
| **S11** 图鉴与元进度 | L3 逻辑 + L4 视图 | `src/meta/codex_s11.gd`（**`registerFirstSeen` 唯一权威**）、`engrave_s11.gd`、`src/ui/codex/*` | `data/codex/codex_entries.tres`（47 条）、`assets/ui/form/ui_form_<formId>.png`（**47 张**）、`data/locale/s11_*.csv`（16 键） | `CodexState` / `CodexEntry[47]` / `FirstSeenRecord` | `onSettlement` / `registerFirstSeen` | S5, S10 |
| **S12** 篆码与种子 | L3 逻辑 | `src/meta/share_code_s12.gd`、`seed_s12.gd` | `data/locale/s12_*.csv`（12 键）；只读依赖 `void_chaos_s8.gd`、`canonical_s14.gd` | `LineShareCode` / `RunShareCode` / `SeedHistory` | `encodeLine/decodeLine/encodeRun/decodeRun` | S8, S14（只读） |
| **S13** 存档与平台 | L4 平台 façade | `src/platform/save_s13.gd`、`achievement_s13.gd`、`steam_facade.gd` | `data/platform/achievements.tres`；`user://save_slot_{0,1}.json`（**见评审 B-2：`res://user/` 不可用**） | `SaveEnvelope` / `SaveRuntime` | `save/load/syncCloud/migrate/checkAchievements` | S11, S12, S14（只读哈希） |
| **S14** 平衡与校验 | 横切 CI | `src/tools/balance/{validator,simulation,anchor_check,authoring,canonical_s14}.gd`（纯 `RefCounted`，不 `extends Node`） | `data/balance/{anchors,overrides,typical_builds}.tres`（**唯一写者 = authoring.gd**）、`.cache/balance/` | `AnchorTable` / `HealthReport` / 4 套枚举流 | `run_balance --suite mvp|full|anchor|sim --mode dev|release` | S1–S8（只读） |

**节点树骨架（仅 L4 表现层进入场景树）**

```
Main (Node)
├── RunLayer (Node)                # 编排：挂 run_structure_s10.gd（_physics_process 固定步长）
│   ├── CombatWorld (Node2D)       # 挂 combat_world_s9.gd；12 方法实现 + enemy/bullet 池
│   ├── CastExecutor (Node)        # 挂 cast_combat_s7.gd；不建子弹节点（数据数组 + MultiMeshInstance2D）
│   └── VoidChaos (Node)           # 挂 void_chaos_s8.gd；无 _process，事件驱动
├── UILayer (CanvasLayer)          # 织台 / 预览 / HUD / 图鉴 / 结算；只读投影，不写状态
├── MetaLayer (Node)               # S11 / S12 / S13 façade
└── FxLayer (Node2D)               # ≤3 材质、GPUParticles2D、1 个全屏 pass（ART §4.6）
```

> **关键**：`CombatWorld` 是**唯一**实现 S7 §3.7 12 方法占位的类（`now / casterPos / casterFacing / casterAlive / query / applyHit / applyStatus / applyWard / spawnArea / bindToken / grantBuff / hasBlocker`）。`query` 返回 `targetId` 升序、只含 alive；`S7` 不建节点、不存 BLOCKER 区（S9 附录 C-13：4 个方法的语义仍待 S7 / 工程对齐 → 评审 N-* 登记）。

---

## 3. 数据流与帧内调用序

### 3.1 装配链（每次改动 / 每次施法一次，**非每帧**；引擎初评 v0.4 §5.6-(3)）

```
Line(有序) ──S1.validateLine──▶ S3.adjacencyOf(E100_i)
          ──S2.resolveRatio──▶ ResolvedSpell(+warnings/verdictTrace/entropyDelta/chargeModPct)
          ──S4.compileSegments──▶ sp.segments  [façade 回填]
          ──S5.FormView(overrides 合并)──▶ 名 / 文本 / params
          ├─▶ S6.previewFor → PreviewView（UI 只读投影；distortInRuns 的 runs/runsText）
          └─▶ S6.CastRequest（含只读 tokens，同引用）→ S7.beginCast(request, world, now)
```
- **MVP 不做结果缓存**（引擎初评 §5.6-(3)）；S6 的 `key3 = lineId+"#"+sig+"#"+scope` / `key5 = key3+"#"+locale` 只判定命中、不重算（索引 §7）。
- 若将来加缓存：key 必须是**整条有序咒线**，同分布异序必须 miss（初评 §7 高风险项）。

### 3.2 开局 / 层起 / 清房 / 局末（**S10 §4.2 唯一权威**，逐字对齐）

```
beginRun: S9.beginRun(PlayerState 满血) → S8.beginRun(voidSeed{A,B}) → enterLayer(0)
enterLayer: S8.onLayerStart(−20) → S9.beginLayer(抽 1–3 词条 + 层首 +20% 回复)
           → LAYER_ENTERED / LAYER_MODS_REVEALED / HEAL_APPLIED → enterRoom(nodes[l×5])
enterRoom: S9.beginRoom(node.roomIdx, templateId, isBoss, bounds) → ROOM_ENTERED
onS9Event(ROOM_CLEARED):
   ① phase=ROOM_CLEAR；② S8.onRoomClear(−12，Boss 房也调)
   ※ 清房 +5% 已由 S9 tickEnemies 第 6 步在发 ROOM_CLEARED 同刻自动执行
     （AR-003 R-01：S10 不得再调 healPlayer，只记 HEAL_APPLIED）
   ③ S9.rollDrop(dropTableId, dropSeed, node.roomIdx, scope, eligible)
     （AR-003 R-02：第三参 = 层内 0..4，非全局 roomSeq 0..14）
   → S10_ENTROPY_VENTED / HEAL_APPLIED / S10_DROP_ROLLED → enterInterlude → advance
endRun: Settlement 一次；RUN_END 后无 LAYER_START / beginRoom
```

### 3.3 帧内调用序（16.67 ms 预算，`_physics_process` 固定步长）

| # | 调用 | 归属 / 预算 | 备注 |
|---|---|---|---|
| 1 | `now = CombatWorld.now()` | L1 | 同帧一致、单调；不读墙钟 |
| 2 | 收 `S9Evt` 并按 owner 前缀分派 | L1 事件总线 | **先收事件再推进**（S10 §4.2 R3） |
| 3 | `S10.tickRun(state, dtMs, now)` | S10 ≤ 50 µs | 相位 / 计时 / `advance`，不含 `tickEnemies` |
| 4 | `S9.tickEnemies(state, dtMs, now)` | S9 ≤ 1000 µs @24 敌 | 意图环 → 出手表 → 敌弹步进 |
| 5 | `S7.tick(castRuntime, dtMs, world)` | S7 ≤ 1.0 ms | 只算 S7 自身算术；余数累加步进 `SIM_STEP_MS 20` |
| 6 | `world.query(shape, at)` × ≤18 | 工程参考值 ≤0.2 ms/次 → ≤3.6 ms | 5 形状 `RAY/RECT/CIRCLE/CELLS/GROUND_RING`；升序、只含 alive |
| 7 | `S7.applyHit / applyStatus / applyWard / spawnArea / bindToken / grantBuff / hasBlocker` | S9 `applyHit` ≤20 µs | `damageFactorPpm` 4 步链在 S9 |
| 8 | `S8.onEntropyAdd` / `onOverload` | S8 ≤0.01 ms | `ENTROPY_ADD{castId,lineId,delta}`；`OVERLOAD_EVENT` 不加熵 |
| 9 | `S9` 清房判定 → `ROOM_CLEARED` + 同刻 `healPlayer(5%)` | S9 §5.2 第 6 步 | S10 下一帧/同帧事件分派接（§3.2） |
| 10 | S11 `registerFirstSeen` / S12 编码 | 事件驱动，非每帧 | 只在 `Settlement` / 导入码时 |
| 11 | L4 UI diff（只读投影） | ≤2 ms 数据层（S6 R-23），非每帧 | 控件树**不重建**，只 diff 变更字段 |
| 12 | FxLayer / 渲染提交 | ART §4.6 | ≤3 材质 / overdraw ≤3 / 1 全屏 pass |

### 3.4 事件通道（避免同名载荷冲突，AR-003 R-04）

| 通道 | 前缀 / 例子 | 消费者 |
|---|---|---|
| `S9Evt` | `ROOM_CLEARED{roomSeq}` / `DROP_ROLLED` / `PLAYER_DIED` / `LAYER_MODS_DRAWN` | S10 `onS9Event` |
| `S10Evt` | **`S10_` 前缀**：`S10_ROOM_CLEARED` / `S10_DROP_ROLLED` / `S10_ENTROPY_VENTED` | UI / S11 / S13 |
| `VoidEvent` | `ENTROPY_CHANGED` / `DISTORT_TRIGGER` / `ENTROPY_VENT` / `VOID_LAW_ACTIVE` / `DISTORT_END` | HUD / S9（自伤） |
| `S11/12/13Evt` | 各自枚举，组名 `codex` / `code` / `save` | UI / 平台 |

> **禁止**：单一总线按短名分发（会重复消费 / 载荷缺字段）；事件对象一律带 `owner + seq`，`events[]` 一律**不序列化**（S13 §4.1）。

---

## 4. 持久化边界

| 边界 | 唯一所有者 | 规则 | 落点 |
|---|---|---|---|
| 存档信封 | **S13 `SaveEnvelope`** | `{schemaVersion, checksum, anchorsVersionHash, payload, savedAtMs}`；`SavePayload` 固定序 `run → codex → seeds → director → entropy`，**不排序、不改序、不补默认值** | `user://save_slot_0.json` / `_1.json`（+ `.tmp`） |
| 本地原子写 | S13 | `tmp → fsync → rename`；双槽轮转（永不覆盖刚成功槽）；读回校验 `checksum = sha256(canonicalBytes(payload))`；不符 → 删目标槽 + 回退 `lastGoodEnvelope` + `SAVE_ROLLED_BACK`；**只在 `RUN_END` / 局外状态变更写，不每帧写** | 同上 |
| 云冲突 | S13 | 5 类 `ConflictReason`（SCHEMA_MISMATCH / ANCHORS_CHANGED / CLOUD_NEWER / LOCAL_NEWER / SAME_TIME_DIFF_RUNSEQ）**一律 `CONFLICT` 等玩家选**，不静默覆盖；`CLOUD_UNREACHABLE` 本地续玩 | 平台 API 侧同一 `SaveEnvelope` |
| 图鉴态 | **S11 `CodexState`** | `entries[47]` / `firstSeen[]` / `engravedFormId` / `secrets[6]` / `characters[3]` / `stats`；`registerFirstSeen` 唯一权威；S11 只给 schema，**不写文件** | `user://codex_state.json`（由 S13 写） |
| 种子历史 | **S12 `SeedHistory`** | `runSeed` 三处同值（S8 `RunState` / S9 `EnemyDirectorState` / S10 `RunStructureState`），`beginRun` 前由工程一次填入；`newRunSeed` 永不返 0（0 = 夹具中性） | `user://seed_history.json`（由 S13 写） |
| 锚点版本 | **S14 `anchorsVersionHash = sha256(canonicalBytes(AnchorTable 去本字段))` hex64** | 入 `SaveEnvelope`（R1 不一致 → `SAVE_ANCHORS_CHANGED`，**标注、不重算、不改档**）、入 S12 `anchorsTag`（前 4 base32 字符，换版只标注不拒绝）；S13 / S12 **不算哈希** | `data/balance/anchors.tres`（只读） |
| 迁移 | S13 | `schemaHash` 只作字段集合指纹；无迁移链 → `SCHEMA_UNKNOWN` + 保留原档，不静默丢字段 | — |
| 成就 | S13 | 只读 S11 `secrets[].unlocked` / `entries[].seen`；幂等上报；平台失败只记 `ACHIEVEMENT_FAILED` | `data/platform/achievements.tres` |

**只读边界**：`res://data/**` 与 `src/core/**` 在运行时 / CI 恒 `read_only`；唯一写者 = 离线 `authoring.gd`（`data/balance/`）与 `save_s13.gd`（`user://`）。S14-A12 / S10-A11 / S13 I1 用 `upstreamHash` 前后比对在 CI 落实。

> ⚠️ **GDD 路径到引擎路径的映射**：S13 §4.2 / S11 §5.3 / S12 §5.3 写的是 `res://user/...`；Godot 导出后 `res://` 只读，持久化必须用 `user://`。**架构采用 `user://`，并在评审文档登记为上游口径问题（不擅改 GDD）**。

---

## 5. 性能预算与帧预算分配（60 fps / Steam Deck 1280×800）

| 模块 | 预算 | 出处 | 归层 |
|---|---|---|---|
| `S7.tick` 单帧（只算自身算术） | **≤ 1.0 ms** | S7 §7.4 / S7-A15 | L2/L3 |
| `world.query` | **单次 ≤0.2 ms、每帧 ≤18 次 → ≤3.6 ms** | S7 R-23 / S9 §7.4 | 工程（Spike ②） |
| `S9.tickEnemies` | **≤1000 µs/帧 @24 敌**（提案，`[占位]`） | S9 §7.4 | L3 |
| `S9.applyHit` | ≤20 µs | S9 §7.4 | L3 |
| `S10.tickRun`（不含 tickEnemies） | ≤50 µs/帧 | S10 §7.4 | L3 |
| `S8.onEntropyAdd` / `virtualFactorPpm` / `distortInRuns` | ≤0.01 / 0.005 / 0.001 ms；常驻 4KB/run | S8 §7.4 | L3 |
| `S6` 数据层 / UI diff | ≤2 ms（**改动时，非每帧**）；UI 只做 diff、不重建控件树 | S6 R-23 | L4 |
| 单次施法（`beginCast` + 全部 `fireSegment` 摊帧） | ≤2 ms（`NullWorld` 下 CI 测） | S7 §7.4 | L2 |
| 池上限 | `Shot` ≤18（`MAX_SHOTS_PER_CAST`）/ 单 cast ≤12；敌池 32 / 活跃 ≤24；敌弹 128 | S7-A15 / S9 §3.10 | L1 |
| 渲染 | 全弹幕 **≤3 材质**；overdraw ≤3；**最多 1 个全屏 pass**；60–120 弹 perf arena | ART-001 v0.9 §4.6 | L4 |
| 其余（输入 / 事件 / 表现提交 / 余量） | ≈ **8.9 ms**（16.67 − 上列 7.75 ms 上界） | 工程估算 | L1/L4 |

**CI / 离线预算（不占帧）**：`ENUM_MVP_11` ≤60 s（8 核，默认 CI 门）/ `5ATTR` ≤4 min / `V1W2` ≤6 min / `6ATTR` ≤12 min（只 `full`）/ `sim` ≤5 min / 内存 ≤512 MB 流式（S14 §5.8）。超 1.2× → 软门 S4 `CONCERNS`；超硬上限 → B-05 `FAIL(TIMEOUT)`。

**剖析优先**：先用 Godot Profiler + 自写 perf arena 定位，再按「`world.query` → 池化 → 渲染材质数 → UI 树」顺序优化；不靠猜（引擎初评 §5.4）。

---

## 6. 目录结构建议

```
project.godot                       # 钉定 Godot 4.x 稳定小版本（ADR-001）
src/
  core/                            # L2 纯函数（RefCounted / Resource，不 extends Node）
    fdiv.gd  mix32.gd              # L1 基础（mix32 唯一实现 = S8 §5.3 原文）
    resolve_facade.gd
    s1_weight/  s3_adjacency/  s2_ratio/  s4_syntax/  s5_form/  s6_preview/
  combat/                          # L3 战斗（S7 / S8 / S9）
    cast_combat_s7.gd  shot_pool_s7.gd  fan_dir_s7.gd
    void_chaos_s8.gd               # virtualSeedFor / virtualFactorPpm / mix32 唯一实现
    combat_world_s9.gd  enemy_ai_s9.gd  drop_roll_s9.gd  layer_mod_draw_s9.gd  s9_constants.gd
  run/                             # L3 编排（S10 唯一调用序）
    run_structure_s10.gd  room_seed_s10.gd  settlement_s10.gd
  meta/                            # S11 / S12
    codex_s11.gd  engrave_s11.gd  share_code_s12.gd  seed_s12.gd
  platform/                        # S13 + Steam façade
    save_s13.gd  achievement_s13.gd  steam_facade.gd
  ui/  loom/  codex/  hud/         # L4 表现（只读投影）
  tools/balance/                   # S14 横切（validator / simulation / anchor_check / authoring / canonical_s14）
data/                              # 只读资源（read_only；唯一写者 = authoring.gd）
  catalogs/{rune_catalog,modifier_catalog}.tres
  config/{thresholds,tier_coeffs,contrib_table,char_tables,inverse_laws,scale_table,casting_consts,warn_consts,modifier_table}.tres
  forms/form_entries.tres          # 47 条 + params（唯一数值源）
  balance/{anchors,overrides,typical_builds}.tres
  enemies/{enemy_defs,layer_modifiers,wave_templates,drop_tables}.tres
  run/room_graph.tres  codex/codex_entries.tres  platform/achievements.tres
  locale/{s5,s6,s7,s8,s9,s10,s11,s12,s13}_{zh,en}.csv   # 10 组键集，互不相交
assets/  ui/form/ui_form_<formId>.png (47) · sprites · shaders · fonts
tests/   unit/ (纯函数断言) · balance/run_balance.gd · fixtures/ (夹具重放) · perf_arena/
production/  reports/balance/<runId>.{md,json} · builds/ · spike_results/
user:// (运行时)  save_slot_{0,1}.json  codex_state.json  seed_history.json
```

- **代码内不得出现数值字面量**（索引 §9.2 第 2 项）：白名单外 3 位以上整数由 CI lint 报警；一切常量落 `.tres`。
- **文本**：10 组 `S*_KEY_SET` 按组名分文件，构建期 lint 检「组内键数 / 组间不相交 / 无数字字面量 / zh ≤16 字 / en ≤40 字符」（S5-A13 / S10-A13 等）。

---

## 7. 实现顺序与 Phase 4 门控

| 阶段 | 内容 | 通过条件 |
|---|---|---|
| P3-0 | 钉 Godot 小版本 + 3 项 Spike（见评审 §6） | Spike 全过或结论明确记录降级路径 |
| P3-1 | L1 基础 + façade + S1/S3/S2/S4 + `.tres` 常量 | AR-001 §2 三项工程答复（`fdiv` / façade / 全序）落实；14 组 Ex 用例逐值相等 |
| P3-2 | S5 `params` / S6 预览 / S7 施法 + `NullWorld` | 预览＝实测同 `Resolve()`；`S7-A15` 三条可测 |
| P3-3 | S9 `CombatWorld` + S8 熵 + S10 编排 | 15 间房读法 A 全流程可跑；清房三步一次（R-01）无双份回复 |
| P3-4 | S11/S12/S13 + Steam façade | 原子写 / 云冲突 5 类 / `anchorsVersionHash` 入档断言全过 |
| P3-5 | S14 CI 门 + 双语 / 图标 / 可访问性 | `run_balance --suite mvp --mode dev` ≤60 s；`--release` 门按 H5 生效 |

> **Phase 4 预制作门**：上表全绿 + 评审 CONCERNS 的 6 项拍板/验证闭环 + ADR-001 小版本与 Steam 绑定核实，方可进入资产与场景批量制作。
