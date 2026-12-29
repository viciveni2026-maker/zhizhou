# 《织咒》GDD-S9 敌人、抗性与词条（Enemies & Layer Modifiers）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S9** |
| 系统编号 | **S9**（照 CN-002 §16.1） |
| 版本 | **v0.1**（波 2「对手与容器」第 1 份 · 首版；**S9 是「敌人侧与压力侧」的唯一规格**——只读 S1–S8/S14 的契约与纯函数，拥有 **① 敌人原型 / 行为 / 意图**、**② 抗性（4 档 × 6 属性 + 无相折半）**、**③ 每层随机词条（`LayerModifier` 12 条池、能否定主流比例）**、**④ 波次模板与压力预算**、**⑤ 玩家 HP / 护体 / 失真自伤结算（回填 S8 C-6 / S14 C-2）**、**⑥ `TTK_PROXY_HP_MILLISU`（回填 S14 C-10）**、**⑦ 掉落表 schema 与保底（面向 S10 / S11）**、**⑧ `CombatWorld` 实现契约（S7 §3.7 占位）**；`S9_KEY_SET` 19 键（附录 D）） |
| 变更记录 | 见 **附录 A**（v0.1 首版） |
| 上游 | **CN-002 v2.5**（§3.2 单局循环「每层 3–4 房 · 末房 Boss → 层间抗性词条刷新」/ 清房掉落 1–3 枚爻符 / §4.4 虚·**反抗性（抗性只生效一半、自身吃不到易伤）**·熵·失真（自伤 8% / 15% 基数未定）/ §6.2 相克环 5 对 + 生 tag 5 + 关系表 / §8.1 **G4 每层抗性词条**（「本层 火抗 +60% / 水易伤 +30%」「反伤」「弹道偏折」→ 上一层最优解被否定）· **G5 虚的熵**（反规则/反冷却/**抗性减半**）/ §8.2「每层抗性：本层主流属性抗性 **+40–60%** → 玩家自然转向」·「虚的期望与非虚同级，用熵定价」/ §13.1 **MVP：1 层 4 房 + 1 Boss；4 种敌人（含 1 个远程 + 1 个带抗性）** / §13.3 **1.0：3 层、8 敌人 + 3 Boss、抗性词条系统、法相 60–80** / §14 风险（「虚变最优或变无用」→ **每层有反虚词条（1.0）**、「反退化失效」→ 每层抗性轮换 + 平衡表 ±20% 检测、「弹幕性能」同屏 60–120 弹幕）/ §16.1 **S9 行**（敌人、抗性与词条｜敌人行为、抗性表、每层随机词条（能否定主流比例）｜P0｜上游 S7｜下游 S10, S14｜`systems/enemies-modifiers.md`）+ **S10 行**（局结构与层推进｜层/房/Boss、掉落（爻符/修饰）、15–20 分钟节奏、结算｜P0｜S7, S9｜下游 S11））；**GDD-S1 v0.3**（§3.1 六属性枚举与属性名 / §3.3 五行 5 + 虚 / §3.5 `totalCost` / §3.7 势 4 档 / §4.2 冷却基准三字段 `cooldownMs = totalCost×250`、`overloaded = totalCost ≥ 10`、`overloadStunMs 1200`）；**GDD-S2 v0.5**（§3.4 系数 / §3.6 `casting.finalCooldownMs` / §4.9 `chargeModPct = 虚显 ? −30 : 0` 与叠加式 / §4.4 七主态（只读，不复算））；**GDD-S3 v0.4**（相激 5 对撞名 + 5 生 tag —— S9 只作为「法相互动点」引用）；**GDD-S4 v0.3**（修饰 `裂 / 延 / 穿`（MVP）+ `引 / 返 / 爆 / 镇`（V1）；`MOD_SPLIT.params.splitCount 3`）；**GDD-S5 v0.3**（§3.1.1 `params` 字典、§4.7.7 47 条落值 —— 读数值唯一源；`TECH_VOID.hitBaseMilliSU 1000`）；**GDD-S6 v0.2**（只读：编辑器不属 S9）；**GDD-S7 v0.2**（**§3.7 `CombatWorld` 12 方法占位** / §3.5 `HitEvent{segIndex, shotSub, targetId, at, milliSU, damageType, channel, order}` / §3.8 `StatusApply.kind`（`SHRED / SLOW / VULN / BIND / BURN_STACK / BLIND`）· `BuffSpec.kind` · `AreaKind` / §4.5 通道表（`WARD` 量级 mSU、`WARD_PCT`、`VULN_PCT`、`SHRED_PCT`、`SLOW_PCT`）/ §4.8 相激执行（**伐 = `applyWard(−300‰ × 当前护体)`**）/ §4.9 命中与 `HIT_REPEAT_GUARD_MS 200` / §4.10 `chargeReadyAt`·`stunUntilMs` / §4.7.3 `PHASELESS`「抗性只生效一半 / 自己吃不到易伤由 S9 实现」/ **B-24 施法者死亡（归 S9 裁定）** / §7.4 `world.query` 单次 ≤ 0.2 ms、每帧 ≤ 18 次（R-23）/ §8.3 9 项占位）；**GDD-S8 v0.2**（§3.3 失真枚举 `DistortKind{SELF_HURT 0, DISORDER 1, TURBULENCE 2, ENEMY_BUFF 3}` / §3.4 `DISTORT_TRIGGER{kind, amount, ms, entropyBefore}` / §4.4.3「`SELF_HURT` 执行归 **S9（HP）**、`DISORDER` 段号由 S9 用 `runSeed` 派生、`ENEMY_BUFF` 增益种类由 S10 掷」/ §4.4.7 1.0 表（`SELF_HURT` 15% / `DISORDER 3000` / `TURBULENCE 3000` / `ENEMY_BUFF 5000`）/ §4.3 泄熵（`ENTROPY_ROOM_CLEAR 12`、`ENTROPY_LAYER_START 20` —— S10 调）/ §4.6 `virtualFactorPpm`、§5.3 `mix32` / **附录 C-6 `DISTORT_SELF_DMG_BASIS` 交 S9**）；**GDD-S14 v0.2**（§3.8 常量表 **`TTK_PROXY_HP_MILLISU` `[占位]`（S9 给）** / §4.6 模拟器 `dpsProxyMilliSUPerSec = expectedOutputMilliSU × 1000 div cycleMs`、`cycleMs = finalCooldownMs + overloadStunMs`、`ttkProxyMs = TTK_PROXY_HP_MILLISU × 1000 div max(1, dpsProxy)`、`stubWorld(hp = TTK_PROXY_HP_MILLISU)` / §3.2 量锚 `perPointExpectation` 4 势字面锚 `8,000,000 / 10,000,000 / 12,000,000 / 14,400,000` µSU/念 / **附录 C-10 目标 HP 属 S9**、**C-2 自伤基数交 S9**）；**本索引 v1.4**（§9.1 第 5 项「之后：S9 / S10 → S11」、§9.4 登记）；**ART-001 v0.9**（**只读**：§4.1 T-2 敌方无彩+硬边+尖形+无 bloom、需属性用蚀色+灰印 glyph / T-3 可拾取爻符纸白底+细金边+glyph+念点 / G2 **敌弹 100% 不透明** / G6 **敌弹核心直径 ≥ 角色高 1/10** / G7 敌弹在最高层 / G10 可读性评审场景 / G12 配额 / §5.1 1280×800 角色高 ≈66–73px / §5.5 **Boss 血条（屏顶长墨条、朱砂填充、纸白 1px 边框、名 24–28px、阶段刻度竖线、裂墨切换）** · **敌人小血条仅精英/Boss 显示** / §6.2 敌人 4 种（冲撞/远程/蓄力/炮台、含 1 个带抗性、高 64–128px）+ Boss 1 个（320–480px、可先 1 阶段）、1 层 = 4 房 + 1 Boss） |
| 依赖 | **S7 `CombatWorld` / `HitEvent` / `StatusApply`（占位）**、**S2 `damageType` / `PHASELESS`**、**S8 `DISTORT_TRIGGER` + `mix32`**、**S14 量锚 / 模拟器指标定义**（只读）；S1 属性枚举与名、S3 相激名、S4 修饰、S5 `params`（只读，不重算） |
| 被依赖 | **S10**（局结构：层/房/Boss 排布、调用 `beginLayer` / `tickEnemies` / `rollDrop` / `waveBudget`、持有 `EnemyDirectorState`）、**S11**（图鉴初现登记：只读 `DropResult` / `EnemyDef` 的 `payloadId` 引用）、**S14**（读 `TTK_PROXY_HP_MILLISU` = **80000**、`deniedPpm` 口径、`ROOM_TARGET_MS`）、**工程**（`CombatWorld` 实现、对象池、AI tick、HUD 血条 / 词条揭示） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-23 |
| 状态 | 波 2 产出 **v0.1**（首版），待 engineering-lead 可实现性评审、用户审阅 |
| 数值约定 | S9 **不重算任何上游判定**：属性 / 档位 / 占比 / 势 / 冷却 / `entropyDelta` 全读 S1–S8；S9 只拥「敌人侧与压力侧」的规则量。**所有非字面锚提案一律标 `[初始锚点·待试玩标定]`**；所有未定内容标 `[占位]`；**不编精确平衡数**。单位：HP / 伤害 / 护体 = `mSU`（毫伤害单位，1 SU = 1000 mSU = 1,000,000 µSU）；受伤系数 = `ppm`（‰，1000 = 100%）；时长 = `ms`；距离 = 格（×10 定点 `tenths`） |
| 主题口径 | 题材 = **「织法」**（五行丝线 / 断线 / 纹样）；**建筑 / 地点专名（墨夜经阁 / 织机楼阁 等）不得进任何 `textKey`、`enemyId`、`modifierId`、`archetype`、断言名、事件 ID**（照 GDD-S5 §2.4 `BANNED_TERMS`）；敌人 / 词条的玩家文案一律经 `S9_KEY_SET`（`template.layer.*` / `template.enemy.*`），**不占 S5 的 `name.*` / `textKey`** |
| 语言 | **中文（设计文档）**；玩家文本 **中英双语 19 键**（`S9_KEY_SET`，附录 D；zh + en；`en` 为工作译文，可被 UI 直接取、不得改词义）；串内无数字字面量（数字经 `{0}` / `{1}` args） |
| 可访问性 | **Standard 起步**（照 `design/accessibility-requirements.md`）：敌人意图 / 特征**形码 + 文本双编码**（不依赖颜色，色盲可读）、**敌弹 100% 不透明**（ART G2）、**敌弹核心 ≥ 角色高 1/10**（ART G6）、Boss 血条**形 + 字**（阶段刻度竖线 + 裂墨）、**升档不报黄 / 词条揭示不占警告配额**（照 ART G12）；1280×800 可读尺寸照 ART §5.1。**S9 不写具体美术规格**（画法归 ART-001 v0.8） |

> **怎么读这份 GDD**：S7 的 §3.7 把 `CombatWorld` 写成 **12 个方法的占位**并注明「抗性表、易伤、护体值的**存储**与结算规则归 S9」；CN-002 §8.1 **G4** 说「每层随机刷新抗性词条 → 上一层的比例最优解被否定，必须现场改比例/改顺序」。S9 就是这两句话的正文：**S9 拥有「敌人侧与压力侧」**——敌人有几种（`EnemyArchetype` 6 + Boss 2）、每种怎么打你（`EnemyDef` + 意图）、你打它为什么会变弱（`ResistProfile` 4 档 × 6 属性 + 无相折半）、每一层往你的主流上压什么（`LayerModifier` 12 条池，由 `runSeed` 确定性抽取）、一房该塞多少血（`WaveTemplate` + `waveBudget`）、清房掉什么（`DropTable` + 保底）、以及 **失真自伤扣多少（`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`）** 和 **S14 的目标 HP（`TTK_PROXY_HP_MILLISU = 80000`）**。**S9 不做判定**（档位 / 席位 / 命名的判定是 S2 的；一次施放怎么打是 S7 的；熵怎么累是 S8 的；层房怎么排 / 节奏怎么咬是 S10 的）；**S9 不写玩家文本以外的资产**（画法归 ART-001 v0.8）；发现上游口径问题只登记（附录 C），不擅改。

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**给定 `runSeed`、层号与波次模板，产出这一层的敌人素材与词条（`EnemyDef` / `LayerModifier` / `WaveTemplate` / `DropTable`），在其存活期间实现 `CombatWorld` 的受击 / 抗性 / 护体 / 状态 / 死亡结算与敌人 AI tick，并把失真自伤（`DISTORT_TRIGGER`）与「目标 HP」两个跨系统量落成整数裁定。**

### 1.2 本系统负责（in scope）

| # | 职责 | 依据 |
|---|---|---|
| 1 | **`EnemyDef` 目录**：`enemyId` / `archetype` / 基准 HP（`hpBaseMilliSU`）/ 护体 / `resistProfile` / 体型与速度 / `behaviorParams` / `tags` / `dropTableId` / `depthRange` / `isBoss` / `phaseCount`；**MVP 4 种敌人**（与 CN-002 §13.1 / ART §6.2 逐项对齐）+ **1.0 追加 4 种 = 8 种** + **Boss 2 原型**（MVP 1 个 · 1.0 3 个 def） | CN-002 §13.1 / §13.3；ART §6.2；§3.1 / §4.8 |
| 2 | **行为原型库（`EnemyArchetype` 6 条）**：`BEH_CHARGE` 直线冲锋 / `BEH_VOLLEY` 远程弹幕 / `BEH_CHARGE_SHOT` 蓄力重击 / `BEH_TURRET` 炮台驻守 / `BEH_MELEE` 贴身缠斗（1.0）/ `BEH_SHIELD` 护体精英（1.0）；每条给「威胁来源 / 玩家应对 / 与法相的互动点」；**Boss 2 原型** `BOSS_WARDEN` / `BOSS_WEAVER` | 任务卡 T28-2；§4.8 |
| 3 | **`EnemyRuntime` / `EnemyDirectorState`**：HP、护体（`wardMilliSU` + `wardUntilMs`）、状态（`StatusApply` 6 种）、**意图**（`IntentKind` 6 值 + `intentUntilMs`）、Boss 阶段（`phaseIdx` / `phaseCount`）、连击窗口（`hitStreak` / `lastHitAtMs`）、池与 `instanceId` 分配 | §3.2 / §4.2 / §5.5 |
| 4 | **抗性表（`ResistTable` / `ResistProfile`）**：**4 档** `VULN / NORMAL / TOUGH / IMMUNE` ↔ 受伤系数 `1300 / 1000 / 600 / 0` ‰；**覆盖 6 属性**（`byElement[5]` + 虚走 `generalBand`）；**`PHASELESS` 折半**（`VOID_HALF_PPM = 500`，最后一步）；`MODF_VOID_WARD` 可上调为 750（1.0） | CN-002 §4.4 反抗性 / §8.1 G5；§4.1 |
| 5 | **`applyHit(targetId, HitEvent)`**：受伤系数链（档 → 属性词条 → 通用词条 → 连击衰减 → 无相折半）→ `applied = milliSU × x div 1000` → 护体先吸收 → 扣 HP → 死亡 / 分裂 / 反伤 / 事件；**`applyWard`**（正 / 负 delta 含 S7 伐 `−300‰ × 当前护体`）；**`applyStatus`** 的生效判据（S7 只发不判） | S7 §3.7 / §4.8 / §4.5；§4.2–§4.3 |
| 6 | **每层随机词条 `LayerModifier`（12 条池）**：`{modifierId, category, params, effect, counter, scope}`；**抽取 `drawLayerModifiers(runSeed, layerIdx, usedModIds, scope)`**（`mix32` 同 S8 §5.3；每层 1–3 条、同层不重复、跨层去重、耗尽夹紧）；**「能否定主流比例」的可测口径 `deniedPpm`** + 目标区间 | CN-002 §8.1 G4 / §8.2 / §14；§4.6–§4.7 |
| 7 | **`WaveTemplate` 与压力预算**：模板 `{templateId, rank, groups[{enemyId, count, delayMs, isElite}], maxAlive, hpBudgetSharePpm}`；`waveBudget(layerIdx, roomIdx)` 整数式 + 层倍率表；**整局 15–20 分钟 → 每房 / Boss / 整理 时间目标**；只给素材与预算，**排布归 S10** | CN-002 §16.1 S10 行；§4.9 |
| 8 | **玩家 HP（`PlayerState`）与失真自伤（回填 S8 C-6 / S14 C-2）**：`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`（最大生命 × `amount%`，`raw = max(1, hpMax × amount div 100)`）；**护体先吸收**；**自伤不致死**（`hp' = max(1, hp − want)`）；`applySelfDamage` 归 **S9**；入战初始（满血）与回复来源（清房 `+5%`、层首 `+20%`，`[占位]`；**无药**） | S8 §4.4.3 / 附录 C-6；S14 附录 C-2；§4.4–§4.5 |
| 9 | **`TTK_PROXY_HP_MILLISU` 裁定（回填 S14 C-10）**：**80,000 mSU**（`= 10 念「术」级量锚 = 80 SU`），配 5 行与量锚（8 / 10 / 12 / 14.4 M µSU/念）的换算；`[初始锚点·待试玩标定]` | S14 §3.8 / §4.6 / 附录 C-10；§4.10 |
| 10 | **`DropTable` / `DropResult` / `rollDrop`**：schema（`RUNE` / `MODIFIER` / `SECRET_FRAGMENT` / `CODEX` 4 类）、每房 `1–3` 抽、权重、**保底**（连续 3 房无 `MODIFIER` → 第 4 房必出 1 枚）；给 S10 的调用入口与 S11 的 `payloadId` 接口 | CN-002 §3.2；§4.11 |
| 11 | **`CombatWorld` 实现契约**：S9 实现 S7 §3.7 的 12 个方法；`CASTER_ID = 0`、敌人 `instanceId ≥ 1`；`query` 升序（S7 要求）；**S9 裁定 S7 B-24（施法者死亡后 in-flight 照常跑完）** | S7 §3.7 / B-24；§7.1–§7.2 |
| 12 | **可访问性与可读性编码**：敌人意图 / 特征的**形码（轮廓 / 姿态 / 前摇）+ 文本标签**双编码；状态图标对照；`PHASELESS` 命中复用 `template.combat.phaseless`（S7）；只引用 ART-001 v0.8，**不写美术规格** | ART §4.1 / §5.5 / G2·G6·G7·G12；§4.12 |
| 13 | **性能 / 上限 / 池化**：`MAX_ENEMIES_ALIVE 24` / `ENEMY_POOL_CAP 32` / `ENEMY_BULLET_CAP 128`；超限 `SPAWN_DENIED`（不静默丢）；AI tick 预算 `[占位·待工程实测]`；配合 `world.query ≤ 0.2 ms × 18/帧`（归工程） | S7 §7.4（R-23）；§4.13 / §7.4 |
| 14 | **`S9_KEY_SET`（19 键）**：`template.layer.*` 13 键（banner + 12 词条名）+ `template.enemy.boss.*` 2 + `template.enemy.intent.*` 4；zh + en | 附录 D |

### 1.3 本系统不负责（out of scope → 谁管）

| 不做 | 归属 | 说明 |
|---|---|---|
| 层数 / 房数 / 房序 / Boss 放哪层 / 层间整理时长 / 结算界面 | **S10**（`run-structure.md`） | S9 只给素材（`EnemyDef` / `WaveTemplate` / `DropTable`）与预算；**采用哪张模板、哪房出什么、何时清房结算，全归 S10** |
| 掉落**在哪个房间 / 哪一层**给、给几份、结算入档 | **S10 / S11** | S9 给 `DropTable` 与 `rollDrop`；S10 决定何时调；S11 决定卡片怎么展示、初现怎么登记 |
| 初现登记 / 图鉴条目 / 秘传解锁 / 铭刻 | **S11**（`codex-meta.md`） | S9 只在 `DropTable` 里引用 `payloadId`（不定义图鉴逻辑）；`CODEX` / `SECRET_FRAGMENT` 的实际发放入 S11 |
| 一次施放怎么打（弹体、命中形状、时序、`CastResult`、冷却 / 硬直） | **S7**（`cast-combat.md`） | S7 调 `world.applyHit/applyWard/applyStatus`；S9 **不重算** `segScales` / `damageMilliSU` / `hitCount`；S7 的 `HitEvent.milliSU` 是 S9 唯一入参 |
| 熵怎么加 / 怎么泄 / 失真抽哪类（`DISTORT_TRIGGER` 的 `kind`） | **S8**（`void-chaos.md`） | S8 只发 `{kind, amount, ms, entropyBefore}`；**S9 只执行 `SELF_HURT`（HP）**；`DISORDER` 段号由 S9 用 `runSeed` 派生（1.0）、`TURBULENCE` 归 S9/S10、`ENEMY_BUFF` 种类由 S10 掷 |
| 档位 / 席位 / 主态 / 法相 / 命名的**判定** | **S2 / S3 / S4 / S5** | S9 只读 `damageType`（S7 从 S2 来）与 `PHASELESS`；**抗性不改 S2 的任何判定**（不重算占比 / 档位） |
| 数值锚点表 / 量锚 / 形锚 / 预算 / 门限 | **S14**（`balance-validator.md`） | S9 只**填两个洞**（`TTK_PROXY_HP_MILLISU` / `DISTORT_SELF_DMG_BASIS`）并给 `deniedPpm` 可测口径；**不改 S14 的结构 / 门限** |
| 画法 / 配色 / 图标 / 血条造型 / 动画 / 敌弹外观 | **ART-001 v0.8** | S9 只写「必须可读什么」（意图 / 特征 / 状态），**不写几 px、什么色** |
| 音频 / 音效 | **音频** | S9 只发 `sfxEvent` ID（§3.8） |
| 引擎节点 / 物理体 / 寻路实现 / 内存布局 | **工程** | S9 给契约与预算；`EnemyRuntime` 是数据（SoA 由工程选型） |
| 存档 / 篆码 / 复现编码 | **S12 / S13** | S9 提供 `EnemyDirectorState` 可序列化字段清单（§7.2），不定义编码格式 |

### 1.4 与 S10 的分工边界（**S9 给素材与规则，S10 给排布与节奏**）

| 问题 | S9 答 | S10 答 |
|---|---|---|
| 「第 2 层第 3 房出哪只怪、出几只、隔多久出」 | 给 `WaveTemplate`（`groups` / `delayMs` / `maxAlive` / `hpBudgetSharePpm`）与 `waveBudget(layerIdx, roomIdx)` | 选模板 / 选 `roomIdx` / 决定是否 `MODF_REINFORCE` 加波 |
| 「这一层词条什么时候刷新、亮给玩家看多久」 | 给 `drawLayerModifiers` 与 `LayerModifier` 文本键 | 在**层开始**（`S8.onLayerStart` 同一刻）调 `S9.beginLayer(layerIdx)`，并决定揭示时机（建议：层首展示，玩家可跳过） |
| 「清房掉 1–3 枚是什么」 | 给 `DropTable` 与 `rollDrop`（含保底） | 决定**何时**调（清房后）、掉落的展示与拾取流程 |
| 「Boss 放哪层、层 3 谁守」 | 给 `BOSS_WARDEN` / `BOSS_WEAVER` 行为规格与 def | 决定层 → Boss 映射、Boss 房编号、Boss 阶段切换演出时刻 |
| 「整局几分钟、每房几分钟」 | 给 `ROOM_TARGET_MS / BOSS_TARGET_MS / INTERLUDE_TARGET_MS` 与预算式（§4.9） | 决定房数（MVP 1 层：4 房 + 1 Boss）与是否超时调预算 |
| 「玩家死了 / Boss 死了之后」 | 发 `PLAYER_DIED` / `ROOM_CLEARED` / `ENEMY_DIED` 事件 | 调 `S8.onRoomClear` / `RUN_END` / 结算界面 |

- S9 **不持久化** `EnemyDirectorState`（S10 的 run 容器持有，按层传入 / 传出）；S9 **不写** `RunState`（S8 的）。
- S10 若要把 `EnemyDef` 的 `depthRange` 与自己的层表对齐，只读 §3.1；冲突 → 记 S10 附录 C，**不改 S9**。

### 1.5 入参契约（**只读四对**）

| # | 对什么 | 不成立时 | 说明 |
|---|---|---|---|
| **R1** | **`HitEvent` 是唯一伤害入参**：S9 只读 `HitEvent{segIndex, shotSub, targetId, at, milliSU, damageType, channel, order}`；`targetId ≥ 1`（`CASTER_ID = 0` 不接 `applyHit`） | `targetId == 0` → 忽略并记 `S9_EVT` 的 `BAD_TARGET`（不抛）；`milliSU ≤ 0` → no-op | S9 **不读** `Shot` / `CastRuntime` / `CastResult`（S7 内部）；`channel ∈ {HIT, TICK, BURST}` 只用于**连击衰减**（只计 `HIT`，§4.2） |
| **R2** | **`damageType` 只读 S7**：`∈ {WOOD, FIRE, EARTH, METAL, WATER, PHASELESS}`（S7 §3.5 `DamageType`）；S9 不产出 `damageType`、不把虚段改回五行 | 出现未知值 → 按 `NORMAL 1000` 处理并记 `UNKNOWN_DAMAGE_TYPE`（不猜） | `PHASELESS` 的语义由 S2/S7 定（虚显 ⇒ 全段无相）；S9 只按 §4.1 折半 |
| **R3** | **`DISTORT_TRIGGER` 只读 S8**：`{kind, amount, ms, entropyBefore}`；MVP 恒 `SELF_HURT / 8 / 0`；1.0 `SELF_HURT 15` | 非 `SELF_HURT` 的 `kind` 在 MVP 出现 → 忽略并记 `DISTORT_KIND_UNSUPPORTED`（MVP 只做 `SELF_HURT`） | S8 **只给百分比**，S9 负责「基数 × 百分比 → 点数 → 护体 → HP」（§4.4） |
| **R4** | **锚点与指标只读 S14**：`ANCHOR_BASE_MICROSU 8,000,000` / `ANCHOR_TOL_PPM 200` / 量锚 4 势字面锚 / `dpsProxyMilliSUPerSec` 与 `ttkProxyMs` 的定义 | 不可写；S9 只**填** `TTK_PROXY_HP_MILLISU` 与 `DISTORT_SELF_DMG_BASIS` 两洞 | §4.10 的换算必须以 S14 §4.6 的式为准；不一致 → 记附录 C，不改 S14 |

- **`mix32` 复用 S8 §5.3 的同一函数**（全 uint32、无浮点）；S9 不另立第二套混洗。
- S9 **不改** S7 的 `HIT_REPEAT_GUARD_MS 200`（同一 `shotId` + `targetId` 的去重是 S7 的）；S9 的连击衰减（`CHANNEL_WEAK`）是**另一维度**（同目标连续 `HIT` 的受伤系数衰减），两者叠加时**先去重、后衰减**。
- S9 **不写** `ResolvedSpell` / `LineState` / `CastRuntime` / `RunState`；敌人侧的写出物一律在 `EnemyDirectorState` / `PlayerState` / `S9Evt` 内。

---

## 2. 设计目标与体验映射

### 2.1 支柱映射（CN-002 §2 的 P1–P6）

| 支柱 | S9 的落点 | 说明 |
|---|---|---|
| **P1 比例即法** | **抗性不改判定**：`applyHit` 只把 `milliSU` 乘上受伤系数（§4.1），**不碰** `A/T/p/tier/mainState`；同一线对同一敌人，无论敌人抗性怎么变，S2 的档位 / 法相名 / `pPermille` **一字不动**（S9-A02） | 「比例」仍是玩家读得懂的那套；抗性只是「打上去痛不痛」 |
| **P2 顺序不是装饰** | 词条的**池序**就是结算顺序（属性词条 → 通用词条 → 连击衰减 → 无相折半，整数逐步取整）；`drawLayerModifiers` 对同一 `runSeed` 恒同序列（S9-A03） | 层词条也可「复现」：同一局的层 1 次次相同 |
| **P3 深度来自规则交互** | 6 条行为原型每条都写「与法相的互动点」（`BIND` 断冲锋、`SLOW` 拉破绽、`伐` 削护体、`弹射` 清群…）；**不带一个「万能解法」**（§4.8） | 敌人不是血包：每种的破绽都能被某条法相的意思碰到 |
| **P4 强必有代价，且代价当场可见** | ① **词条揭示**：层开始就把本层 1–3 条亮给玩家（`template.layer.banner` + 逐条名），**不藏**；② **失真自伤**：`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` 且**不致死**（保底 1 HP），代价可算；③ **带抗性敌人**（炮台 `generalBand TOUGH 600`）可读——蚀色 + 灰印 glyph（ART T-2） | 代价都不是暗雷：词条在层首可见、自伤有保底、抗性有形码 |
| **P5 探索即内容** | **抗性轮换 → 逼你改比例 → 每次改都可能「初现」**（CN-002 §14）；S9 只给「否定主流」的可测口径 `deniedPpm` 与 12 条词条的「反制」列，不定义图鉴 | 压力直接转化成探索（S11 记账） |
| **P6 每次按键都能看到** | **意图形码 + 文本双编码**（§4.12）：前摇（`WINDUP`）必有形码；Boss 阶段切换「裂墨」（ART §5.5）；受击闪白 + 伤害数字（工程）；`PHASELESS` 命中复用 `template.combat.phaseless`（S7） | 「敌人要干嘛」当场可读，不靠猜 |

### 2.2 设计目标（可验证）

| # | 目标 | 可验证 |
|---|---|---|
| **G1** | **抗性可算、可读、不改法**：4 档 ↔ 受伤系数固定；`applyHit` 不改 S2 判定；`PHASELESS` 只折半 | S9-A01 / A02 / A05 |
| **G2** | **词条可复现**：同 `runSeed` + `layerIdx` → 同一组词条（序列逐值）；同层不重复、跨层不重复、耗尽夹紧 | S9-A03（3 seeds × 3 层夹具） |
| **G3** | **词条能否定主流比例（可测）**：`deniedPpm ≥ DENY_MIN_PPM`（提案 150）在 1.0 每局 ≥2/3 层成立、均值 ≥ 300；单层为 0 不判违规（压力类层） | S9-A04；§4.6 口径 |
| **G4** | **代价有底**：失真自伤 = 最大生命 × `amount%`，护体先吸收、**不致死**（保底 1 HP） | S9-A06（5 个边界值） |
| **G5** | **目标可标定**：`TTK_PROXY_HP_MILLISU = 80000` 与量锚 8/10/12/14.4 M µSU/念 的 5 行换算逐值 = S14 `ttkProxyMs` 同式结果 | S9-A07 |
| **G6** | **掉落可复现、有保底**：`rollDrop` 同种子同结果；每房 1–3 抽；连续 3 房无 `MODIFIER` → 第 4 房必出 | S9-A08 |
| **G7** | **上限可守**：同屏 ≤ 24、池 32、敌弹 128；超限有声（`SPAWN_DENIED`）不静默 | S9-A09 |
| **G8** | **闭合与只读**：`CombatWorld` 12 方法全实现、`query` 升序、`CASTER_ID 0`；S9 不写 S2/S7/S8/S14 的任何状态 | S9-A10 / A11 / A16 |

### 2.3 范围分层（MVP / 1.0 / 愿景）

| 项 | **MVP（P0 最小）** | **1.0（P1 全）** | 愿景 |
|---|---|---|---|
| **敌人** | **4 种**：冲撞（`BEH_CHARGE`）/ 远程（`BEH_VOLLEY`）/ 蓄力（`BEH_CHARGE_SHOT`）/ 炮台（`BEH_TURRET`，**带抗性** `generalBand TOUGH`）；**Boss 1 个**（`BOSS_WARDEN`，**1 阶段**） | **8 种**（+ 贴身 `BEH_MELEE`、护体精英 `BEH_SHIELD`、连射远程、易伤冲撞）；**3 Boss**（2 原型 3 def，`BOSS_WEAVER` 3 阶段 + 抗性轮换） | 更多层换皮（换 `EnemyDef` 表 + 蚀色）；每日种子 |
| **行为原型** | **4 条在跑**（`BEH_CHARGE` / `BEH_VOLLEY` / `BEH_CHARGE_SHOT` / `BEH_TURRET`；**库共 6 条**，另 2 条先落规格不实例化） | **6 条全开** | 更多原型（召唤 / 地形） |
| **抗性** | 4 档 × `generalBand` + `byElement[5]` 骨架；**1 个带抗性敌人**（炮台 TOUGH 600）；`PHASELESS` 折半 500 | 同上 + **`MODF_VOID_WARD`**（折半 750）+ Boss 抗性轮换 | 动态抗性（受击积累） |
| **层词条** | **池 4 条**（`MODF_RESIST` / `MODF_VULN` / `MODF_CHANNEL_WEAK` / `MODF_REGEN`）、单层（唯一 1 层）1–3 条 | **池 12 条**（+ `REFLECT` / `FRENZY` / `SPLIT` / `TOUGH` / `VOID_WARD` / `ANTIHEAL` / `REINFORCE` / `ELITE`）、**3 层每层重抽**（跨层去重） | 词条叠层 / 环境词条 |
| **波次** | `WAVE_MVP_TRASH`（435,000 mSU）、`WAVE_MVP_BOSS`（900,000）；`ROOM_HP_BUDGET` 600,000 起 | 每层 `LAYER_HP_MULT_PPM [1000,1250,1500]` + 房内 `ROOM_STEP_PPM 100`；更多模板 | 动态难度（玩家强度反馈） |
| **玩家 HP / 自伤** | `hpMax 100,000`；自伤 8% = 8,000；护体吸收；**不致死**；清房 `+5%`（无药） | 自伤 15% = 15,000；层首 `+20%`；1.0 的 `DISORDER`（段号 S9 派生） | — |
| **掉落** | `RUNE` + `MODIFIER` 2 类；保底 3 房 | + `SECRET_FRAGMENT` / `CODEX`（交 S11） | 角色倾向 / 权重倾斜 |

### 2.4 口径对照（玩家词 ↔ 规则键）与禁用词

| 玩家会听到的 | 规则 / 报告键（本文件用） | 备注 |
|---|---|---|
| 「这层的怪有抗性 / 火抗 +50%」 | `ResistProfile.generalBand` / `byElement[attr]` 的 `ResistBand` + `MODF_RESIST.params.resistDownPct` | 「抗 +50%」= 受伤 ×(100−50)/100（= 500‰） |
| 「易伤 / 虚能穿一半」 | `MODF_VULN.params.vulnUpPct` / `VOID_HALF_PPM` | 无相「抗性只生效一半」= 折半 500 |
| 「本层词条」 | `LayerModifier` / `LayerModState.layerMods[]` | 玩家词「本层词条」只在 `S9_KEY_SET` |
| 「一层的怪有多硬」 | `hpBaseMilliSU` / `waveBudget` | 单位 mSU |
| 「怪要出手了」 | `EnemyRuntime.intent`（`IntentKind`）+ `intentUntilMs` | 形码 + 文本双编码（§4.12） |
| 「精英 / 炮台」 | `isElite` / `Archetype` / `tags` | 小血条仅精英 / Boss（ART §5.5） |
| 「失真自伤扣多少」 | `DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`、`amount`（8 / 15） | 基数 = **最大生命** |
| **禁用词** | 墨夜经阁 / 织机楼阁 等建筑、地点专名 → **不进** `enemyId` / `modifierId` / `archetype` / `S9_KEY_SET` / 断言名 / 事件 ID | 照 S5 §2.4 `BANNED_TERMS`；enemyId 全小写 ASCII（`enemy.charger` 等） |

---

## 3. 数据契约

> 全部结构为**纯数据**（`Resource` / `RefCounted`，不 `extends Node`）；S9 的长驻状态只有两份：`EnemyDirectorState`（S10 的 run 容器持有）与 `PlayerState`（工程 run 容器持有）。**S9 不写** `RunState`（S8）/ `CastRuntime`（S7）/ `ResolvedSpell`（S2）。

### 3.1 `EnemyDef`（敌人定义；目录 `res://data/enemies/enemy_defs.tres`）

```
EnemyDef {
  enemyId: string,                 # 主键：`enemy.*` / `boss.*`（全小写 ASCII；不含建筑/地点专名）
  archetype: EnemyArchetype,       # 6 + 2 行为原型（§3.9 / §4.8）
  hpBaseMilliSU: int,              # 基准 HP（mSU）；> 0
  wardBaseMilliSU: int,            # 初始护体（mSU）；缺省 0
  resistProfile: ResistProfile,    # §3.3；必填 generalBand
  moveSpeedTenths: int,            # 速度（格/秒 ×10）；驻守型 0
  combatRadiusTenths: int,         # 战斗半径（格 ×10）；命中/接触判定 [占位]
  behaviorParams: dict,            # 按原型定键（§4.8 表）
  tags: string[],                  # MELEE/RANGED/COMMIT/STATIONARY/RESISTANT/SHIELD/BOSS（只作可读性与筛选，不进结算）
  dropTableId: string | null,      # 引用 DropTable；null → 不掉
  depthMin: int, depthMax: int,    # 可出现层区间（0 基，闭区间；0..2）
  isBoss: bool,
  phaseCount: int,                 # ≥1；非 Boss 恒 1
  eliteEligible: bool              # 可被 MODF_ELITE 升格（Boss 恒 false）
}
```

| 校验 | 规则 |
|---|---|
| 主键 | `enemyId` 全目录唯一；`enemy.*` 非 Boss、`boss.*` 必 `isBoss == true`（`isBoss` ↔ 前缀 1:1） |
| 层域 | `0 ≤ depthMin ≤ depthMax ≤ 2`（1.0 三层；MVP 只用层 0） |
| 原型 | `archetype ∈ EnemyArchetype`；`phaseCount > 1` 只允许 `BOSS_*` |
| 抗性 | `resistProfile.generalBand ∈ ResistBand`；`byElement[*]` 可缺（缺省回退 `generalBand`，§3.3） |
| Boss | `isBoss` → `dropTableId != null` 且 `eliteEligible == false` |

**MVP 4 种敌人（逐项对齐 CN-002 §13.1 与 ART-001 v0.8 §6.2；数值 `[初始锚点·待试玩标定]`）**

| `enemyId` | `archetype` | `hpBaseMilliSU` | `generalBand` | `byElement` | 速度 / 半径 | `tags` | `dropTableId` | 层 | 对齐 |
|---|---|---|---|---|---|---|---|---|---|
| `enemy.charger` | `BEH_CHARGE` | 60,000 | `NORMAL` | — | 38 / 9 | `MELEE` | `DT_TRASH_A` | 0–2 | ART「冲撞」· 高 64–128px |
| `enemy.archer` | `BEH_VOLLEY` | 45,000 | `NORMAL` | — | 24 / 8 | `RANGED` | `DT_TRASH_A` | 0–2 | ART「远程」= CN-002 §13.1「1 个远程」 |
| `enemy.charger_burst` | `BEH_CHARGE_SHOT` | 75,000 | `NORMAL` | — | 20 / 10 | `MELEE`, `COMMIT` | `DT_TRASH_B` | 0–2 | ART「蓄力」 |
| `enemy.turret` | `BEH_TURRET` | 90,000 | **`TOUGH`** | — | 0 / 11 | `RANGED`, `RESISTANT`, `STATIONARY` | `DT_TRASH_B` | 0–2 | ART「炮台」= CN-002 §13.1「1 个带抗性」 |

> `enemy.turret` 的 `generalBand = TOUGH`（受伤系数 **600‰**，即全伤 −40%；`PHASELESS` 走折半 → **800‰**，§4.1）就是 MVP 的「带抗性敌人」；其抗性**可读**：无彩 + 蚀色 + 灰印 glyph（ART T-2）。

**1.0 追加 4 种（凑 8）+ Boss 3 def（2 原型）** — 数值 `[初始锚点·待试玩标定]`

| `enemyId` | `archetype` | `hpBaseMilliSU` | `generalBand` | `byElement` | 速度 / 半径 | `tags` | `dropTableId` | 层 |
|---|---|---|---|---|---|---|---|---|
| `enemy.lasher` | `BEH_MELEE` | 66,000 | `NORMAL` | — | 44 / 9 | `MELEE` | `DT_TRASH_A` | 0–2 |
| `enemy.wardenling` | `BEH_SHIELD` | 78,000 | `NORMAL` | `METAL: TOUGH` | 26 / 10 | `SHIELD` | `DT_TRASH_B` | 0–2 |
| `enemy.crossbow` | `BEH_VOLLEY` | 42,000 | `NORMAL` | — | 22 / 8 | `RANGED` | `DT_TRASH_A` | 1–2 |
| `enemy.rammer` | `BEH_CHARGE` | 78,000 | `NORMAL` | `WATER: VULN` | 40 / 10 | `MELEE` | `DT_TRASH_B` | 1–2 |
| `boss.warden` | `BOSS_WARDEN` | 900,000 | `NORMAL` | — | 16 / 24 | `BOSS` | `DT_BOSS` | 0–2（MVP 用此） |
| `boss.weaver` | `BOSS_WEAVER` | 1,125,000 | `NORMAL` | 阶段表（§4.8） | 14 / 26 | `BOSS` | `DT_BOSS` | 1 |
| `boss.warden_final` | `BOSS_WARDEN` | 1,350,000 | `NORMAL` | — | 18 / 26 | `BOSS` | `DT_BOSS` | 2 |

- **1.0 3 Boss = 3 def / 2 原型**（`boss.warden` 1 阶段 MVP → `phaseCount 2`；`boss.weaver` `phaseCount 3` 带抗性轮换；`boss.warden_final` `phaseCount 3`）。**层 → Boss 映射归 S10**。
- `enemy.rammer` 的 `byElement{WATER: VULN}` 是 1.0 的「带易伤敌人」：水伤 ×1.3（1300‰），其它 1000。

### 3.2 `EnemyRuntime` / `EnemyDirectorState`（敌人运行态；S9 拥有）

```
EnemyRuntime {
  instanceId: int,                 # ≥1；run 内单调、不复用（nextInstanceId++）
  enemyId: string,                 # 引用 EnemyDef
  hpMilliSU: int, hpMaxMilliSU: int,       # 0..hpMax
  wardMilliSU: int, wardUntilMs: int,      # 0..；now ≥ wardUntilMs → 0（§4.3）
  resistProfile: ResistProfile,            # 初始 = def.resistProfile 深拷贝；Boss 阶段切换可换 byElement（§5.3）
  pos: Vec2i, facing: Vec2i,              # 格 ×10 定点
  moveSpeedTenths: int,
  alive: bool, isElite: bool,
  phaseIdx: int, phaseCount: int,         # Boss；非 Boss 0 / 1
  intent: IntentKind, intentUntilMs: int, # 意图（§4.8 / §4.12）
  nextActionAtMs: int,
  statuses: StatusState[],                # §4.2 状态
  lastHitAtMs: int, hitStreak: int,       # 连击窗口（§4.2）
  spawnedAtMs: int,
  spawnSource: "TEMPLATE" | "SPLIT" | "REINFORCE",
  canSplit: bool,                         # = spawnSource == TEMPLATE && !isBoss && alive
  frenzyApplied: bool, layerEliteApplied: bool,
  regenAppliedK: int,                     # MODF_REGEN 已结算的第 k 个 1 s 点（§5.2；spawn 时 0）
  nextWardAtMs: int,                      # BEH_SHIELD 下一次起盾时刻（§5.3；非盾原型恒 0）
  strikeHitDone: bool,                    # 本次 STRIKE 是否已对玩家结算过（§5.3；进 STRIKE 置 false）
  strikeFiredCount: int,                  # 本次 STRIKE 已发敌弹数（§5.3 表 B；进 STRIKE 置 0）
  strikeStartMs: int,                     # 本次 STRIKE 进入时刻（§5.3 表 B 算发弹节拍；进 STRIKE 置 now）
  tags: string[], dropTableId: string | null
}
StatusState { kind: StatusKind, amountPpm: int, untilMs: int, stacks: int }
EnemyBullet { bulletId: int, ownerInstanceId: int, pos: Vec2i, dir: Vec2i,
              speedTenths: int, radiusTenths: int, damageMilliSU: int, ttlMs: int,
              rem: int, alive: bool }    # rem = 位移余数累加（照 S7 §4.9 的 R-12 余数法，§5.4）
PendingGroup { enemyId: string, count: int, atMs: int, isElite: bool,
               source: "TEMPLATE" | "REINFORCE" }    # 本房待发的延迟组（§5.1）
```

```
EnemyDirectorState {                 # S10 的 run 容器持有；S9 读写
  runSeed: int, scope: "MVP" | "V1",
  layerIdx: int,                     # 0..2
  usedModIds: string[],              # 跨层去重（本 run 已抽过的 modifierId）
  layerMods: LayerModifier[],        # 本层 1–3 条（beginLayer 落盘）
  nextInstanceId: int,               # 从 1 起
  roomSeq: int,                      # 由 S10 传入（本层第几房，0 基）
  enemies: EnemyRuntime[],           # 活跃（池视图）
  pool: EnemyRuntime[ENEMY_POOL_CAP],    # 32（复用；instanceId 不复用）
  bullets: EnemyBullet[ENEMY_BULLET_CAP],# 128
  drop: { roomsSinceModifier: int, lastPityRoomSeq: int | null },
  spawnDeniedCount: int,
  nextBulletId: int,                 # 敌弹 id（从 1 起，单调不复用）
  roomEliteCount: int,               # 本房已升格精英（MODF_ELITE 上限，beginRoom 置 0）
  roomSpawnedCount: int,             # 本房已成功生成数（防「全被拒」误判清房，beginRoom 置 0）
  roomClearEmitted: bool,            # 本房 ROOM_CLEARED 是否已发（beginRoom 置 false）
  pendingGroups: PendingGroup[],     # 本房未发延迟组（atMs 升序；含 MODF_REINFORCE 追加组）
  roomBounds: RectTenths,            # 房界（格×10；S10 经 beginRoom 传入；缺省 0 → 不判出界）
  events: S9Evt[]                    # 本帧外发（工程消费后清空）
}
```

| 规则 | 说明 |
|---|---|
| `instanceId` | 由 `EnemyDirectorState.nextInstanceId` 分配（从 1 起）；**回收后不复用**（池槽复用、id 不复用） |
| `alive == false` | `applyHit` / `applyWard` 对死敌 **no-op**（只回 `ENEMY_DAMAGED` 之外不产生任何状态变化；`ENEMY_DIED` 恰一次，§4.2） |
| 池 | `pool` 容量 32 ≥ `MAX_ENEMIES_ALIVE 24`（留 8 给 `MODF_SPLIT` 子代 / `MODF_REINFORCE` 增援）；满 → `SPAWN_DENIED{reason: "POOL_FULL"}` |
| 序列化（S12/S13） | `EnemyDirectorState` 可序列化字段 = 上列全部（`pool` 只序列化活跃槽）；**S9 只给字段清单，不定义编码** |

### 3.3 `ResistTable` / `ResistProfile`（抗性表）

```
ResistBand ∈ { VULN, NORMAL, TOUGH, IMMUNE }               # 4 档
RESIST_BAND_PPM[ResistBand] = { VULN: 1300, NORMAL: 1000, TOUGH: 600, IMMUNE: 0 }   # 受伤系数 ‰

ResistProfile {
  generalBand: ResistBand,          # 通用档：五行未列时 + 无相（虚）用（第 6 列）
  byElement: { WOOD?: ResistBand, FIRE?: ResistBand, EARTH?: ResistBand,
               METAL?: ResistBand, WATER?: ResistBand },   # 缺省 → generalBand
  voidHalfPpm: int | null           # null → 层默认 VOID_HALF_PPM (500)；仅 1.0 的 Boss / VOID_WARD 用
}
```

| 6 属性覆盖（任务卡 3） | 受伤系数来源 | 说明 |
|---|---|---|
| 木 / 火 / 土 / 金 / 水（5 行） | `RESIST_BAND_PPM[byElement[attr] ?? generalBand]` | `damageType ∈ {WOOD, FIRE, EARTH, METAL, WATER}`（S7 §3.5） |
| 虚（第 6 列） | `RESIST_BAND_PPM[generalBand]`，然后 **`PHASELESS` 折半**：`1000 + ((x − 1000) × voidHalfPpm) div 1000` | `damageType == PHASELESS` 才走（虚显 ⇒ 全段无相，S7 §4.7.3）；`voidHalfPpm` 默认 `VOID_HALF_PPM = 500`（CN-002 §4.4「只生效一半」），`MODF_VOID_WARD` → `750` |

- **档位 4 值 ↔ `ppm` 的字面映射只有这一处**；其余文件只引用 `RESIST_BAND_PPM`（S14 可读作锚点）。
- `byElement[*]` 缺省回退 `generalBand`（不出现「未定义档」；S9-A01 逐敌人检查 6 列全有值）。
- **抗性不是万能钥匙**：4 档只改「打上去疼不疼」，**不改** S2 的档位 / `pPermille` / 法相名，也**不改** S7 的 `segScales` / `damageMilliSU`（只改 `applied`）；`IMMUNE` 也不能挡住 `PHASELESS`（最小 500‰，带 `VOID_WARD` 250‰）。

### 3.4 `LayerModifier` / `LayerModState`（每层随机词条）

```
LayerModifier {
  modifierId: string,            # MODF_*（12 条，§4.7 目录）
  category: "DENY" | "STEER" | "PRESSURE",   # 否定 4 / 导向 1 / 压力 7
  params: dict,                  # 见 §4.7（全 `[占位·待试玩标定]`）
  effect: string,                # 规则一句话（文档）
  counter: string,               # 反制手段（文档）
  scope: "MVP" | "V1"
}
LayerModState { layerIdx: int, layerMods: LayerModifier[], usedModIds: string[] }
```

| 集 | 内容 | 用途 |
|---|---|---|
| `POOL_V1`（12） | `[MODF_RESIST, MODF_VULN, MODF_CHANNEL_WEAK, MODF_REFLECT, MODF_REGEN, MODF_FRENZY, MODF_SPLIT, MODF_TOUGH, MODF_VOID_WARD, MODF_ANTIHEAL, MODF_REINFORCE, MODF_ELITE]` | **池序 = 结算顺序**（§4.1 / §4.2 按此序乘）；1.0 全部可抽 |
| `POOL_MVP`（4） | `[MODF_RESIST, MODF_VULN, MODF_CHANNEL_WEAK, MODF_REGEN]` | MVP 仅此 4 条可抽（`⊂ POOL_V1`，保序）；MVP 只有 1 层 |

- `LayerModifier` 是**目录条目**（static 数据）；`LayerModState` 是**本层实例**（`beginLayer` 抽签结果）。
- `usedModIds` 归 S10 的 run 容器持有（`EnemyDirectorState.usedModIds`），`drawLayerModifiers` 只读它、返回新值。

### 3.5 `WaveTemplate` / `WaveGroup` / `waveBudget`（波次与压力）

```
WaveGroup    { enemyId: string, count: int, delayMs: int, isElite: bool }
WaveTemplate { templateId: string, rank: "TRASH" | "ELITE" | "BOSS",
               groups: WaveGroup[], maxAlive: int, hpBudgetSharePpm: int }
```

| `templateId` | `rank` | `groups`（`delayMs`） | Σ`hp`（mSU） | `maxAlive` | scope |
|---|---|---|---|---|---|
| `WAVE_MVP_TRASH` | `TRASH` | `charger×3 (0)` + `archer×2 (0)` + `charger_burst×1 (8000)` + `turret×1 (8000)` | 180,000+90,000+75,000+90,000 = **435,000** | 8 | MVP |
| `WAVE_MVP_ELITE_MIX` | `ELITE` | `wardenling×1 (0)` + `archer×2 (0)` + `charger×2 (4000)` | 78,000+90,000+120,000 = **288,000** | 6 | V1 |
| `WAVE_MVP_BOSS` | `BOSS` | `boss.warden×1 (0)` | **900,000** | 2 | MVP |
| `WAVE_V1_BOSS_WEAVER` | `BOSS` | `boss.weaver×1 (0)` | **1,125,000** | 4 | V1 |
| `WAVE_V1_BOSS_FINAL` | `BOSS` | `boss.warden_final×1 (0)` | **1,350,000** | 4 | V1 |

- `maxAlive` ≤ `MAX_ENEMIES_ALIVE 24`；`hpBudgetSharePpm` 恒 `1000`（= 模板按当前 scope 全额；S10 若想「双模板混房」可由 S10 自设份额，S9 不替它决定）。
- `delayMs = 0` = 开场同帧出；`> 0` = 开场后延迟出（增援波）。
- **`waveBudget(layerIdx, roomIdx, isBoss)`**（§5.6）：`base = isBoss ? BOSS_HP_BUDGET_MILLISU (900,000) : ROOM_HP_BUDGET_MILLISU (600,000)` → `× LAYER_HP_MULT_PPM[min(layerIdx, 2)] div 1000` → `× (1000 + roomIdx × ROOM_STEP_PPM 100) div 1000`。
- 预算来源：`时间目标 × BUDGET_REF_DPS_MILLISU_PER_S (40,000) × BUDGET_DPS_UPTIME_PPM (250) div 1,000,000`（§4.9）→ 房 600,000 / Boss 900,000（层 0）。
- 约束：模板 `Σhp ≤ waveBudget`（超 → `TEMPLATE_OVER_BUDGET`，S9 拒绝该模板并记事件，**不静默超发**）。

### 3.6 `DropTable` / `DropEntry` / `DropResult`（掉落）

```
DropEntry  { kind: "RUNE" | "MODIFIER" | "SECRET_FRAGMENT" | "CODEX",
             payloadId: string | null,     # RUNE→runeId(S1) / MODIFIER→modifierId(S4) / 其它→S11 的 id；null = 由 eligible 池抽
             weightPpm: int,               # 权重（‰；同表 Σweight 校验 1000 的倍数不强制，按相对权）
             countMin: int, countMax: int, # 该条目一次给的份数（1..3）
             guaranteed: bool }            # true → 恒在抽取前放入（不吃权重）
DropTable  { dropTableId: string, drawMin: int, drawMax: int, entries: DropEntry[],
             pityModifier: bool }          # true → 参与「连续 3 房无 MODIFIER」保底
DropResult { roomSeq: int, draws: [DropDraw{kind, payloadId, count, guaranteed, pity}],
             pityTriggered: bool }
```

| `dropTableId` | `drawMin..drawMax` | `entries`（`kind` / 权重 / 份数 / 必出） | `pityModifier` |
|---|---|---|---|
| `DT_TRASH_A` | 1..2 | `RUNE` 800 / 1–1 / false；`MODIFIER` 200 / 1–1 / false | true |
| `DT_TRASH_B` | 1..3 | `RUNE` 700 / 1–1 / false；`MODIFIER` 300 / 1–1 / false | true |
| `DT_BOSS` | 1..1 | `RUNE` 1000 / 2–3 / **true**；`MODIFIER` 1000 / 1–1 / **true**；`CODEX` 1000 / 1–1 / **true**（V1）；非必出：`RUNE` 1000 / 1–1 / false；`SECRET_FRAGMENT` 250 / 1–1 / false（V1） | false |

- **权重口径**：`weightPpm` 只用于**非必出**条目；`totalWeightPpm = Σ(非必出.entries.weightPpm)`（`DT_TRASH_A 1000` / `DT_TRASH_B 1000` / `DT_BOSS 1250`），`r = seed mod totalWeightPpm` 落入前缀和即命中。
- **`rollDrop(table, rollSeed, roomSeq, scope, eligible)`**（§5.7）：`eligible = {RUNE: [...], MODIFIER: [...]}` 由调用方（S10 / S11 从 S1 / S4 / S5 目录读）传入 → **S9 不硬编码任何爻符 / 修饰 ID**；`payloadId != null` 时直接用它（`eligible` 不含该 id → 该条 `SKIPPED` 并记 `DROP_PAYLOAD_UNKNOWN`）。
- **保底**（`DROP_PITY_ROOMS = 3`）：`EnemyDirectorState.drop.roomsSinceModifier` 每次 `rollDrop` 返回后更新（有 `MODIFIER` → 0；无 → +1）；**`≥ 3` 且 `pityModifier == true` → 本次必出 1 枚 `MODIFIER`**（`pity = true`，`pityTriggered = true`，`roomsSinceModifier` 归 0）。
- `CODEX` / `SECRET_FRAGMENT` 的实际语义归 **S11**（S9 只透传 `kind` + `payloadId`）；MVP 不出这两类。

### 3.7 `PlayerState`（玩家 HP / 护体；S9 拥有，工程 run 容器持有）

```
PlayerState {
  hpMaxMilliSU: int,        # 入战 = PLAYER_HP_MAX_BASE_MILLISU (100,000) [初始锚点·待试玩标定]
  hpMilliSU: int,           # 0..hpMax；0 → alive=false
  alive: bool,              # = hpMilliSU > 0
  wardMilliSU: int, wardUntilMs: int,      # 护体（S7 垒 / 1.0 同源）
  pos: Vec2i, facing: Vec2i,               # 玩家位置 / 朝向（S10 / 工程写；S9 只读 → casterPos() / casterFacing()）
  radiusTenths: int,                       # 玩家受击半径（格×10；PLAYER_RADIUS_TENTHS，[占位] 提案 4）
  lastDamagedAtMs: int,     # S7 钩子 onCasterDamaged 写入（§4.5）
  iframeUntilMs: int,       # 恒 0（IFRAME_MS = 0；钩子位保留）
  lastSelfHurtAtMs: int     # 最近一次失真自伤
}
```

- `pos / facing` 由 S10 / 工程写（移动与输入不归 S9）；S9 的 `CombatWorld.casterPos() / casterFacing() / casterAlive()` 只读这三字段 + `alive`；**S9 不改玩家位置**（`BIND` 只写敌人）。

- **入战初始**：`hpMilliSU = hpMaxMilliSU`（满血）、`wardMilliSU = 0`、`iframeUntilMs = 0`。
- **回复来源**（无药 / 无消耗品，MVP 与 1.0 都不做——登记附录 C）：清房 `healPlayer(hpMax × HEAL_ROOM_CLEAR_PCT 5 div 100)`、层首 `healPlayer(hpMax × HEAL_LAYER_START_PCT 20 div 100)`（受 `MODF_ANTIHEAL` 影响，§4.5）。
- `CASTER_ID = 0`：`applyWard(0, delta, durMs)` 写玩家的 `wardMilliSU / wardUntilMs`（S7 §4.5 `WARD` 通道的目标 = 施法者自己）。

### 3.8 对外事件 `S9Evt` 与 `fxEvent` / `sfxEvent`

| `S9Evt.type` | 载荷 | 何时 |
|---|---|---|
| `ENEMY_SPAWNED` | `{instanceId, enemyId, isElite, source}` | `spawnEnemy` 成功 |
| `ENEMY_DAMAGED` | `{instanceId, rawMilliSU, appliedPpm, appliedMilliSU, absorbedMilliSU, hpAfter, wardAfter}` | 每次 `applyHit`（含 `applied == 0` 的免疫命中） |
| `ENEMY_DIED` | `{instanceId, enemyId, bySplit, roomSeq}` | HP 首达 0（恰一次） |
| `PLAYER_DAMAGED` | `{rawMilliSU, absorbedMilliSU, hpLoss, cause ∈ {ENEMY_HIT, REFLECT, SELF_HURT}, hpAfter}` | 玩家扣血（自伤也走此处，`cause = SELF_HURT`） |
| `PLAYER_HEALED` | `{amount, cause ∈ {ROOM_CLEAR, LAYER_START}}` | 回复（实际回复量） |
| `PLAYER_DIED` | `{cause}` | `hp == 0`（恰一次） |
| `ROOM_CLEARED` | `{roomSeq}` | 本房敌人清空（S10 据此调 S8 `onRoomClear`） |
| `LAYER_MODS_DRAWN` | `{layerIdx, ids[]}` | `beginLayer` 抽完词条 |
| `DROP_ROLLED` | `{roomSeq, draws[], pityTriggered}` | `rollDrop` 完成 |
| `SPAWN_DENIED` | `{reason ∈ {ALIVE_CAP, POOL_FULL, BULLET_CAP}}` | 生成被拒（不静默） |
| `S9_NOTE` | `{code}`（`BAD_TARGET` / `UNKNOWN_DAMAGE_TYPE` / `DISTORT_KIND_UNSUPPORTED` / `TEMPLATE_OVER_BUDGET` / `DROP_PAYLOAD_UNKNOWN`） | 警告性备注（不中止） |

| `fxEvent` | 何时 | 备注（画法归 ART） |
|---|---|---|
| `fx.enemy.spawn` | 敌人出现 | A 层无彩剪影（ART T-2） |
| `fx.enemy.hit` | `applyHit` 的 `applied > 0` | 受击闪白（ART §4.5） |
| `fx.enemy.die` | `ENEMY_DIED` | — |
| `fx.enemy.elite` | `isElite` 升格 | 精英小血条出现（ART §5.5） |
| `fx.enemy.boss.phase` | Boss `phaseIdx` 变化 | 阶段刻度竖线 + 裂墨（ART §5.5） |
| `fx.enemy.bullet.fire` | 敌弹出膛 | 敌弹 Z7 最高层、100% 不透明（ART G2 / G7） |

| `sfxEvent` | 何时 |
|---|---|
| `sfx.enemy.hit` / `sfx.enemy.die` | 命中 / 死亡 |
| `sfx.enemy.fire` | 敌弹出膛 / 冲撞出手 |
| `sfx.layer.mods` | `LAYER_MODS_DRAWN`（层首词条揭示） |

### 3.9 枚举

```
EnemyArchetype  ∈ { BEH_CHARGE, BEH_VOLLEY, BEH_CHARGE_SHOT, BEH_TURRET,      # MVP 4 条
                    BEH_MELEE, BEH_SHIELD,                                    # V1 2 条
                    BOSS_WARDEN, BOSS_WEAVER }                                # Boss 2 原型
ResistBand      ∈ { VULN=0, NORMAL=1, TOUGH=2, IMMUNE=3 }
IntentKind      ∈ { IDLE, ADVANCE, AIM, WINDUP, STRIKE, RECOVER }
StatusKind      ∈ { SHRED, SLOW, VULN, BIND, BURN_STACK, BLIND }              # = S7 StatusApply.kind（只读）
DamageKind      ∈ { WOOD, FIRE, EARTH, METAL, WATER, PHASELESS }              # = S7 DamageType（只读）
ModCategory     ∈ { DENY, STEER, PRESSURE }
SpawnSource     ∈ { TEMPLATE, SPLIT, REINFORCE }
DropKind        ∈ { RUNE, MODIFIER, SECRET_FRAGMENT, CODEX }
SpawnsDeniedReason ∈ { ALIVE_CAP, POOL_FULL, BULLET_CAP }
```

### 3.10 常量表（**S9 自持**；非字面规则一律 `[初始锚点·待试玩标定]` 或 `[占位]`）

| 常量 | 值 | 性质 | 说明 |
|---|---|---|---|
| `CASTER_ID` | **0** | 字面规则 | 玩家（施法者）id；敌人 `instanceId ≥ 1` |
| `VOID_HALF_PPM` | **500** | **字面规则** | CN-002 §4.4「抗性只生效一半」→ 折半系数；`MODF_VOID_WARD` 可改 750 |
| `RESIST_BAND_PPM[4]` | `1300 / 1000 / 600 / 0` | `[初始锚点·待试玩标定]` | VULN / NORMAL / TOUGH / IMMUNE 的受伤系数（‰） |
| `MAX_ENEMIES_ALIVE` | **24** | `[初始锚点·待试玩标定]` | 同屏活跃上限 |
| `ENEMY_POOL_CAP` | **32** | 结构值（≥ 24 + 8 余量） | 敌人池槽 |
| `ENEMY_BULLET_CAP` | **128** | `[占位·待工程实测]` | 敌弹池（同屏 60–120 弹幕，CN-002 §14） |
| `SPAWN_BUDGET_US` | `[占位·待工程实测]` | `[占位]` | 单次生成（含池取）预算 |
| `AI_TICK_BUDGET_US` | `[占位·待工程实测]`（提案 1000 = 1 ms/帧，含 24 敌） | `[占位]` | `tickEnemies` 每帧预算 |
| `HIT_RESOLVE_TARGET_US` | `[占位·待工程实测]`（提案 20） | `[占位]` | 单次 `applyHit` 参考 |
| `LAYER_MOD_COUNT_SPAN` | **3** | 字面规则（`n = 1 + h mod 3`） | 每层 1–3 条 |
| `LAYER_SALT` / `LAYER_STEP` / `LAYER_DRAW_K` | `0x4D4F4453` / `0x9E3779B1` / `0x85EBCA6B` | 工程确定性常量 | `mix32` 混洗输入（改它 = 改序列） |
| `LAYER_MOD_USED_CAP` | **12** | 结构值（= `POOL_V1` 长度） | 跨层去重的上限 |
| `DENY_MIN_PPM` | **150** | `[初始锚点·待试玩标定]` | 「否定主流」单层门（§4.6） |
| `DENY_AVG_PPM` | **300** | `[初始锚点·待试玩标定]` | 1.0 每局 3 层平均目标 |
| `DENY_LAYERS_MIN` | **2** | `[初始锚点·待试玩标定]` | 1.0 每局 3 层中达标层数 |
| `CHANNEL_REPEAT_WINDOW_MS` | **500** | `[初始锚点·待试玩标定]` | 连击窗口 |
| `CHANNEL_REPEAT_DECAY_PPM` | **150** | `[初始锚点·待试玩标定]` | 每次 −15pp |
| `CHANNEL_REPEAT_FLOOR_PPM` | **400** | `[初始锚点·待试玩标定]` | 连击衰减下限（−60%） |
| `TTK_PROXY_HP_MILLISU` | **80,000** | `[初始锚点·待试玩标定]`（**回填 S14 C-10**） | S14 目标 HP；= 10 念「术」级量锚 |
| `DISTORT_SELF_DMG_BASIS` | **`MAX_HP_PCT`** | **裁定**（回填 S8 C-6 / S14 C-2） | 自伤基数 = 最大生命 |
| `DISTORT_SELF_DMG_LETHAL` | **false** | **裁定** | 自伤不致死（保底 1 HP） |
| `PLAYER_HP_MAX_BASE_MILLISU` | **100,000** | `[初始锚点·待试玩标定]` | 入战最大生命 |
| `HEAL_ROOM_CLEAR_PCT` | **5** | `[初始锚点·待试玩标定]` | 清房回复（最大生命 %） |
| `HEAL_LAYER_START_PCT` | **20** | `[初始锚点·待试玩标定]` | 层首回复（1.0；MVP 单层无感） |
| `IFRAME_MS` | **0** | 裁定（钩子位保留） | MVP/1.0 默认无无敌帧 |
| `ROOM_HP_BUDGET_MILLISU` | **600,000** | `[初始锚点·待试玩标定]` | 普通房 HP 预算（层 0 房 0；§4.9 推导） |
| `BOSS_HP_BUDGET_MILLISU` | **900,000** | `[初始锚点·待试玩标定]` | Boss 房 HP 预算（层 0） |
| `BUDGET_REF_DPS_MILLISU_PER_S` | **40,000** | `[初始锚点·待试玩标定]` | 预算参考 DPS（= 「法」6 念无修饰 `dpsProxy`） |
| `BUDGET_DPS_UPTIME_PPM` | **250** | `[初始锚点·待试玩标定]` | 预算假设的有效输出时间占比（25%） |
| `LAYER_HP_MULT_PPM[3]` | `1000 / 1250 / 1500` | `[初始锚点·待试玩标定]` | 层倍率（非降） |
| `ROOM_STEP_PPM` | **100** | `[初始锚点·待试玩标定]` | 房序步进（每房 +10%） |
| `ROOM_TARGET_MS` / `BOSS_TARGET_MS` / `INTERLUDE_TARGET_MS` | `60,000` / `90,000` / `30,000` | `[初始锚点·待试玩标定]` | 时间目标（§4.9） |
| `RUN_TARGET_MIN_MS` / `RUN_TARGET_MAX_MS` | `900,000` / `1,200,000` | 只读 CN-002（15–20 min） | 整局窗口（1.0） |
| `DROP_DRAW_MIN` / `DROP_DRAW_MAX` | **1** / **3** | 只读 CN-002 §3.2（1–3 枚） | 每房抽数界 |
| `DROP_PITY_ROOMS` | **3** | `[初始锚点·待试玩标定]` | 连续 N 房无 `MODIFIER` → 下房必出 |
| `S9_KEY_SET` | **19** | 自持文本键 | 附录 D |
| `RESIST_PPM_MAX` | **2000** | `[占位·防爆]` | `damageFactorPpm` 上界（clamp 0..2000） |
| `VULN_BONUS_CAP_PPM` | **1000** | `[占位]` | `SHRED / VULN` 状态加算合计封顶（×2.0 为限） |
| `SLOW_FLOOR_PPM` | **200** | `[占位]` | 减速下限（最多 −80%；`BEH_TURRET` 移速 0 → 无效） |
| `BURN_STACK_CAP` | **5** | `[占位]` | `BURN_STACK` 叠层上限（只记层、不扣血） |
| `STATUS_DEFAULT_DUR_MS` | **2000** | `[占位]` | `StatusApply.durMs ≤ 0` 时的时长 |
| `WARD_CAP` | **300,000** | `[占位]` | 护体上限（`applyWard` 正 delta 夹紧） |
| `WARD_BASE_DUR_MS` | **3000** | `[占位]` | `EnemyDef.wardBaseMilliSU > 0` 时的初始护体时长（§5.5） |
| `PLAYER_RADIUS_TENTHS` | **4** | `[占位]` | 玩家受击半径（0.4 格；敌弹圆-圆 / 冲锋接触判定） |
| `BULLET_TTL_MS` | **4000** | `[占位]` | 敌弹存活上限（超时回收） |
| `BOSS_PHASE_RECOVER_MS` | **1200** | `[占位]` | Boss 切阶段后 `RECOVER` 时长（§5.3） |
| `RECOVER_DEFAULT_MS` | **400** | `[占位]` | `behaviorParams.recoverMs` 缺省值 |
| `IDLE_GAP_MS` | **600** | `[占位]` | `behaviorParams.cycleMs` 缺省（`windupMs + recoverMs + 本值`） |
| `REINFORCE_DELAY_MS` | **12000** | `[占位]` | `MODF_REINFORCE` 追加组的发出时刻（房内相对 `spawnedAtMs`） |
| `REINFORCE_COUNT` | **1** | `[占位]` | `MODF_REINFORCE` 追加组份数（`extraWaves 1` × 1 只末组同类） |
| `DROP_SALT` | `0x44524F50` | 工程确定性常量 | `rollDrop` 的 `mix32(rollSeed XOR DROP_SALT)`（"DROP"） |
| `DIR12[12]` | 12 个单位向量（千分位，见 §5.4） | 工程确定性常量 | Boss 环弹 / 扇形弹的整数方向表（**无三角函数**） |

> **交 S14 锚点表的 S9 侧数值**：`RESIST_BAND_PPM` 4 值 / `MAX_ENEMIES_ALIVE 24` / `ENEMY_BULLET_CAP 128` / `DENY_MIN_PPM·AVG·LAYERS` / 房与 Boss 预算与层倍率 / 时间目标 / 回复 % / `PLAYER_HP_MAX_BASE_MILLISU` / **`TTK_PROXY_HP_MILLISU = 80000`**。**`DISTORT_SELF_DMG_BASIS` / `DISTORT_SELF_DMG_LETHAL` 是裁定不是提案**（§4.4）。

---

## 4. 规则与判定细则

> 全整数、无浮点、无 `rand`（`mix32` 同 S8 §5.3）；`div` 一律 floor（工程走 `fdiv`，照索引 §9.2）。**本节含 4 条 S9 内裁定（D-1..D-4）**：D-1 `CASTER_ID = 0`；D-2 伤害系数链的**池序 + 取整顺序**；D-3 `DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` + **不致死**；D-4 玩家死亡后 in-flight cast 照常跑完（S7 B-24 的 S9 侧裁定）。

### 4.1 抗性结算（伤害系数链，D-2）

**档位 → 受伤系数**（唯一字面映射，§3.3）：`VULN 1300 / NORMAL 1000 / TOUGH 600 / IMMUNE 0`（‰，1000 = 正常）。

```
damageFactorPpm(e, damageType) → x:            # 受伤系数（‰）
 0  if damageType == PHASELESS:
        x = RESIST_BAND_PPM[e.resistProfile.generalBand]              # 虚（第 6 列）走通用档
    else:
        x = RESIST_BAND_PPM[e.resistProfile.byElement[damageType] ?? e.resistProfile.generalBand]
 1  for m in layerMods 按 POOL_V1 下标升序:                               # 池序 = 结算顺序
        f = modFactorPpm(m, damageType)      # 见下表；不适用 → 1000（不参与）
        x = x × f div 1000
 2  if damageType == PHASELESS:
        x = 1000 + ((x − 1000) × voidHalfPpm) div 1000                  # voidHalfPpm：缺省 500；MODF_VOID_WARD → 750
 3  return clamp(x, 0, RESIST_PPM_MAX 2000)
```

| 层词条 | `modFactorPpm(m, damageType)` | 对五行 | 对 `PHASELESS` |
|---|---|---|---|
| `MODF_RESIST` | `damageType` ∈ `m.params.attrs` 且 五行 → `1000 − resistDownPct(50)` = **500**；否则 1000 | 只打被抽属性 | **不适用（1000）** |
| `MODF_VULN` | `damageType` ∈ `m.params.attrs` 且 五行 → `1000 + vulnUpPct(30)` = **1300**；否则 1000 | 只抬被抽属性 | **不适用（1000）** |
| `MODF_TOUGH` | 恒 `allPpm(850)` | 850 | **850** |
| `MODF_VOID_WARD` | 不乘（0 步进 `voidHalfPpm`：`500 → 750`） | — | 改折半系数 |
| 其余 8 条（`CHANNEL_WEAK` 在 §4.2；`REFLECT/REGEN/FRENZY/SPLIT/ANTIHEAL/REINFORCE/ELITE` 不进系数链） | 1000 | — | — |

**档位 × 无相折半 的全表（`*` 为 `voidHalfPpm 500`；`†` 为带 `MODF_VOID_WARD(750)`）**

| 敌人 `generalBand` | 五行命中 `x` | `PHASELESS` `x` * | `PHASELESS` `x` † |
|---|---|---|---|
| `VULN` 1300 | 1300 | **1150** | **1225** |
| `NORMAL` 1000 | 1000 | **1000** | **1000** |
| `TOUGH` 600 | 600 | **800** | **700** |
| `IMMUNE` 0 | 0 | **500** | **250** |

**词条叠加夹具（五行·火 命中，`generalBand NORMAL`）**

| 本层词条（池序） | `x` 链 | 结果 |
|---|---|---|
| 无 | 1000 | **1000** |
| `MODF_RESIST{火, 50}` | 1000 × 500 div 1000 | **500** |
| `MODF_VULN{火, 30}` | 1000 × 1300 div 1000 | **1300** |
| `MODF_RESIST{火,50}` + `MODF_VULN{火,30}` | 1000 → 500 → 500×1300 div 1000 | **650** |
| `MODF_TOUGH{850}` | 1000 × 850 div 1000 | **850** |
| `MODF_RESIST{火,50}` + `MODF_TOUGH{850}` | 1000 → 500 → 425 | **425** |
| `MODF_TOUGH{850}` + `PHASELESS`（`generalBand NORMAL`） | 1000 → 850 → 1000+(850−1000)×500 div 1000 | **925** |
| `generalBand TOUGH` + `MODF_TOUGH{850}` + `PHASELESS` | 600 → 510 → 1000+(510−1000)×500 div 1000 | **755** |

- **「不把属性克制做成万能钥匙」**：① 抗性**只改 `applied`**（§4.2），不改 S2 的档位 / 席位 / `pPermille` / 法相名（S9-A02）；② 4 档里没有「克制倍率 2× 以上」——最高 `VULN + VULN 词条` 也就 `1300 × 1300 div 1000 = 1690`（`RESIST_PPM_MAX 2000` 封顶）；③ `IMMUNE` 不是绝对盾（`PHASELESS` 至少 500‰）；④ 相生相克环（CN-002 §6.2）是 S3 的**线内相邻修正**，S9 **不碰**、也不在抗性里重造一套「属性克制表」。
- **`PHASELESS` 的处理**（CN-002 §4.4「反抗性」）：走 `generalBand` + 最后折半 —— **抗性只生效一半；易伤也只吃一半**（`VULN 1300 → 1150`）；五行属性词条（`RESIST / VULN` 的 `attrs`）**不作用于 `PHASELESS`**（否则等于双罚）。
- `voidHalfPpm` 优先级：`resistProfile.voidHalfPpm`（非 null）> `MODF_VOID_WARD.params.voidHalfPpm(750)` > `VOID_HALF_PPM(500)`。

### 4.2 `applyHit` 结算（S7 §3.7 的 `world.applyHit(targetId, hit)`）

```
applyHit(targetId, hit):
 0  if targetId < 1:                       S9_NOTE BAD_TARGET;  return
 1  e = 活跃敌(targetId);  if e == null || !e.alive:  return                    # 死敌 no-op（不再发事件）
 2  if hit.milliSU <= 0:  return
 3  x = damageFactorPpm(e, hit.damageType)                                       # §4.1
 4  if hit.channel == "HIT":
        if now − e.lastHitAtMs <= CHANNEL_REPEAT_WINDOW_MS(500):  e.hitStreak += 1
        else:                                                      e.hitStreak  = 1
        e.lastHitAtMs = now
        if 本层含 MODF_CHANNEL_WEAK:
            k = e.hitStreak
            x = x × max(CHANNEL_REPEAT_FLOOR_PPM(400), 1000 − CHANNEL_REPEAT_DECAY_PPM(150) × (k − 1)) div 1000
 5  applied  = hit.milliSU × x div 1000
 6  absorbed = min(e.wardMilliSU, applied);   e.wardMilliSU −= absorbed          # 护体先吸收
 7  want     = applied − absorbed
 8  before   = e.hpMilliSU;  e.hpMilliSU = max(0, e.hpMilliSU − want)
 9  evt ENEMY_DAMAGED{instanceId, rawMilliSU: hit.milliSU, appliedPpm: x, appliedMilliSU: applied,
                       absorbedMilliSU: absorbed, hpAfter: e.hpMilliSU, wardAfter: e.wardMilliSU}
10  covered = before − e.hpMilliSU                                              # 实际扣血
11  if covered > 0 && 本层含 MODF_REFLECT:
        reflect = covered × MODF_REFLECT.params.reflectPpm(100) div 1000
        damagePlayer(reflect, cause: REFLECT)                                  # §4.5（护体吸收，可致死）
12  if e.hpMilliSU == 0 && e.alive:
        e.alive = false;  evt ENEMY_DIED{instanceId, enemyId, bySplit: false, roomSeq}
        fx.enemy.die; sfx.enemy.die
        if 本层含 MODF_SPLIT && e.canSplit:
            spawnEnemy(e.enemyId, hp = e.hpMaxMilliSU × MODF_SPLIT.params.hpPpm(500) div 1000,
                       source: SPLIT, canSplit: false, isElite: false)            # §5.5（不再分裂）
13  if applied > 0:  fx.enemy.hit; sfx.enemy.hit
```

| 规则 | 说明 |
|---|---|
| `channel` | **只有 `HIT` 计连击**（`TICK` 空地跳 / `BURST` 延迟爆发不计、也不重置窗口）；S7 的 `HIT_REPEAT_GUARD_MS 200`（同 `shotId` + `targetId` 去重）**先于**此处由 S7 做，S9 不重复去重 |
| `CHANNEL_REPEAT_WEAK` 连击表（`k = 1..`） | `1000 / 850 / 700 / 550 / 400 / 400 / …`（第 5 击起钉在 400）；窗口内无 `HIT` 超 500 ms → 下一次 `k = 1`；**换目标 = 各自计**（`hitStreak` 是 per-enemy） |
| 免疫命中 | `applied == 0` → `absorbed 0`、`want 0`、`hp` 不变、`ENEMY_DAMAGED` 照发（`appliedMilliSU 0`）、`fx` 不发；**连击仍计次**（`k` 前进） |
| 护体吸收 | `absorbed = min(ward, applied)`；`ward` 的到期清理在 `tickEnemies` 开头（§4.3） |
| 反伤基数 | **实际扣血 `covered`**（不含被护体吸收的部分、不含被 `IMMUNE` 挡下的部分、不含溢出过量） |
| 死亡 | `ENEMY_DIED` **恰一次**（`alive` 先置 false）；`MODF_SPLIT` 子代 `source = SPLIT`、`canSplit = false`、不继承精英；子代 `instanceId` 取自 `nextInstanceId` |
| `MODF_ELITE` | 不在此处；由 `spawnEnemy` 在生成时按层词条升格（`hp × elitePpm div 1000`、`isElite = true`；Boss / 已精英 / 子代不升格） |
| 浮点 | 无；所有除法 `div` floor；`applied` 为 0 的免疫不产生「0 伤害的 `ENEMY_DAMAGED` 之外的任何副作用」 |

**`applyStatus(targetId, status)` 的生效判据**（S7 只「读通道终值 → 调 `applyStatus`」，判「是否生效」归 S9）：

> S7 v0.2 §3.8 只冻结了 `StatusApply.kind` 的 6 值；S9 在此**声明字段约定** `StatusApply{kind, amountPpm, durMs}`（并登记附录 C-1，待 S7 后续版本 / 工程对齐，**S9 不擅改 S7**）。`durMs ≤ 0` → 用 `STATUS_DEFAULT_DUR_MS`（`[占位]`，提案 2000）。

| `StatusKind` | S9 规则（对敌人） | 同 kind 重复施加 | 备注 |
|---|---|---|---|
| `SHRED` | 受伤系数 ×`(1000 + amountPpm × stacks) div 1000`（与 `VULN` 同类，**加算**） | `amountPpm = max(old, new)`；`untilMs = max` | 金·破甲 |
| `VULN` | 同上（`(1000 + amountPpm) div 1000`；与 `SHRED` 相加进同一 `vulnBonusPpm`） | 同上 | 水·易伤 |
| `SLOW` | 移速 ×`(1000 − amountPpm) div 1000`（下限 `SLOW_FLOOR_PPM 200`）；**`BEH_TURRET` 移速 0 → 无效** | 同上 | 水·减速 |
| `BIND` | 强制 `intent = IDLE`、不可移动；`WINDUP` 中被打断 → 立刻转入 `RECOVER`（完整破绽） | 延长 `untilMs` | 木·束缚 |
| `BLIND` | 不可进入 `AIM`（跳过瞄准，退回 `ADVANCE → IDLE` 一档） | 同上 | 蒸爆附带 800 ms（S7） |
| `BURN_STACK` | 只记 `stacks += 1`（上限 `BURN_STACK_CAP 5`），**不扣血**（DOT 伤害是 S7 的 `TICK` 命中） | 叠层 | 只作可读性 |

- 状态到期：`tickEnemies` 开头统一清（`now ≥ untilMs` → 移除）；`amountPpm` 为 0 的施加忽略。
- `SHRED` / `VULN` 计入 `damageFactorPpm` 的**第 1.5 步**（放在池序词条之后、`PHASELESS` 折半之前）：`x = x × (1000 + vulnBonusPpm) div 1000`（`PHASELESS` **不吃** `VULN / SHRED` 状态，同 §4.1 的对称口径：吃不到易伤）。
- `vm`：`vulnBonusPpm = Σ_{SHRED, VULN} amountPpm × stacks`（整数加算，封顶 `VULN_BONUS_CAP_PPM 1000`）。

### 4.3 `applyWard(targetId, deltaMilliSU, durMs)`（S7 通道 `WARD` / `WARD_PCT` / 伐 的落点）

```
applyWard(targetId, deltaMilliSU, durMs):
 0  p = (targetId == 0) ? player : 活跃敌(targetId);  if p == null:  return
 1  if deltaMilliSU > 0:
        if durMs <= 0:  return                               # 不吸收无时长的护体（S9_NOTE BAD_WARD_DUR）
        p.wardMilliSU   = min(WARD_CAP, p.wardMilliSU + deltaMilliSU)     # WARD_CAP [占位]（提案 300,000）
        p.wardUntilMs   = max(p.wardUntilMs, now + durMs)
 2  else:
        p.wardMilliSU   = max(0, p.wardMilliSU + deltaMilliSU)            # 负 delta = 削（如 S7 的伐：−300‰ × 当前护体）
        # 不刷新、不缩短 wardUntilMs
```

- **到期**：`tickEnemies` 开头（与状态同处）`if now ≥ p.wardUntilMs: p.wardMilliSU = 0`（对玩家在 `tickPlayer` 同一处）。
- 负 delta 夹紧 ≥ 0：`ward 10,000` 收到 `applyWard(−3,000)` → `7,000`；`ward 1,000` 收到 `−3,000` → `0`。
- **伐**（S7 §4.8 `CLASH_METAL_WOOD`）：S7 自己算 `−300‰ × 当前护体` 并作为 `deltaMilliSU` 传来；S9 只做加法与夹紧（**不重算 300‰**）。
- `applyWard(0, …)` 写玩家 `PlayerState.wardMilliSU / wardUntilMs`（S7 的 `TECH_EARTH` 垒走 `WARD` 通道）。
- 护体**对所有来源等量吸收**（`HIT/TICK/BURST`、`REFLECT`、失真自伤皆先吃护体；唯一例外：护体不阻挡 `BIND` 之类的状态——状态不走护体）。

### 4.4 失真自伤 settle（**回填 S8 C-6 / S14 C-2；裁定 D-3**）

**裁定**：`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`（**最大生命**的百分比）；`DISTORT_SELF_DMG_LETHAL = false`（**不致死**，保底 1 HP）。

```
onDistortTrigger(trigger):                                   # S8 的 DISTORT_TRIGGER{kind, amount, ms, entropyBefore}
  if trigger.kind != SELF_HURT(0):
        S9_NOTE DISTORT_KIND_UNSUPPORTED;  return            # MVP：只实现 SELF_HURT（CN-002 §13.1）
  applySelfDamage(trigger.amount)                            # amount = 8（MVP）/ 15（1.0）；★ S9 才算点数

applySelfDamage(amountPct) → SelfDamageResult:
 0  if amountPct <= 0 || !player.alive:  return NO_OP                 # 死后 no-op（否则 max(1, …) 会「复活」，B-14）
 1  raw      = max(1, player.hpMaxMilliSU × amountPct div 100)      # DISTORT_SELF_DMG_BASIS = MAX_HP_PCT；最少 1
 2  absorbed = min(player.wardMilliSU, raw);  player.wardMilliSU −= absorbed     # 护体先吸收
 3  want     = raw − absorbed
 4  newHp    = max(1, player.hpMilliSU − want)                      # DISTORT_SELF_DMG_LETHAL = false → 保底 1 HP
 5  actualLoss = player.hpMilliSU − newHp
 6  player.hpMilliSU = newHp;  player.lastSelfHurtAtMs = now
 7  evt PLAYER_DAMAGED{rawMilliSU: raw, absorbedMilliSU: absorbed, hpLoss: actualLoss,
                        cause: SELF_HURT, hpAfter: newHp}
 8  return {raw, absorbed, want, actualLoss, floorHit: (newHp == 1 && want > actualLoss)}
```

| 项 | 裁定 / 说明 |
|---|---|
| 基数 | **最大生命**（`hpMaxMilliSU`），不是当前生命 —— 与血量无关的固定代价（可预算） |
| 结算归属 | **S9**（`applySelfDamage`）；**S8 只发 `amount` 百分比**（不传点数）；**S7 不参与**；`hpMaxMilliSU` 从 `PlayerState` 取 |
| 护体 | **先吸收**（`min(ward, raw)`）；`ward` 不足 → 余量吃 HP；`ward` 过期（`now ≥ wardUntilMs`）→ 按 0 算 |
| 最少扣 1 | `raw = max(1, …)`（`hpMax 1` 时 `amount 8%` → `raw = 1`）；**实际扣血**在 `hp == 1` 时为 `0`（保底优先于「最少扣 1」——`hp' = max(1, …)` 是后置夹紧） |
| 不致死 | `hp' ≥ 1` 恒成立 → `PLAYER_DIED.cause` 永不出现 `SELF_HURT`；`floorHit = true` 是可测标志（§8.2 P16） |
| 时点 | 与 `DISTORT_TRIGGER` **同帧**（S8 §4.4.1：在 `finishCast` 之后）；`now` 取该帧时钟 → 护体是否生效只看 `now < wardUntilMs` |
| 与 `MODF_ANTIHEAL` | **无关**（自伤不是疗愈）；与 `MODF_REFLECT` 无关 |

**夹具（§8.2 P14–P16）**

| 输入 | `raw` | `absorbed` | `want` | 新 `hp` | `actualLoss` | `floorHit` |
|---|---|---|---|---|---|---|
| `hpMax 100,000, amount 8, ward 0, hp 100,000` | 8,000 | 0 | 8,000 | **92,000** | 8,000 | false |
| `hpMax 100,000, amount 15, ward 0, hp 100,000` | 15,000 | 0 | 15,000 | **85,000** | 15,000 | false |
| `hpMax 100,000, amount 8, ward 5,000, hp 50,000` | 8,000 | 5,000 | 3,000 | **47,000** | 3,000 | false |
| `hpMax 100,000, amount 8, ward 0, hp 2,000` | 8,000 | 0 | 8,000 | **1** | **1,999** | **true** |
| `hpMax 100,000, amount 8, ward 0, hp 1` | 8,000 | 0 | 8,000 | **1** | **0** | **true** |
| `hpMax 1, amount 8, ward 0, hp 5` | **1** | 0 | 1 | **4** | 1 | false |
| `hpMax 100,000, amount 8, ward 20,000, hp 100,000` | 8,000 | 8,000 | 0 | **100,000** | 0 | false |

### 4.5 玩家受伤 / 回复 / 入战（S7 B-24 的 S9 侧裁定 D-4）

```
damagePlayer(rawMilliSU, cause):                 # 敌方攻击 / 反伤；可致死
 0  if rawMilliSU <= 0 || !player.alive:  return 0
 1  absorbed = min(player.wardMilliSU, rawMilliSU);  player.wardMilliSU −= absorbed
 2  hpLoss   = min(player.hpMilliSU, rawMilliSU − absorbed)
 3  player.hpMilliSU −= hpLoss;  player.lastDamagedAtMs = now
 4  evt PLAYER_DAMAGED{rawMilliSU, absorbedMilliSU: absorbed, hpLoss, cause, hpAfter}
 5  if player.hpMilliSU == 0 && player.alive:
        player.alive = false;  evt PLAYER_DIED{cause}
 6  return hpLoss

healPlayer(rawHeal, cause):                      # 清房 / 层首
 0  if rawHeal <= 0 || !player.alive:  return 0
 1  heal = rawHeal
 2  if 本层含 MODF_ANTIHEAL:  heal = heal × (1000 − healDownPct(500)) div 1000      # −50%
 3  actual = min(heal, player.hpMaxMilliSU − player.hpMilliSU)
 4  player.hpMilliSU += actual;  evt PLAYER_HEALED{amount: actual, cause}
 5  return actual
```

| 项 | 规则 |
|---|---|
| 入战 | `beginRun`：`PlayerState{hpMax = PLAYER_HP_MAX_BASE_MILLISU (100,000), hp = hpMax, ward 0, alive true, iframeUntilMs 0}`（满血开局；**无药 / 无消耗品**，MVP 与 1.0 都不做——登记附录 C） |
| 回复来源 | ① 清房：`onRoomClearHeal()` = `healPlayer(hpMax × HEAL_ROOM_CLEAR_PCT 5 div 100, ROOM_CLEAR)` = **5,000**（`hpMax 100,000`）；② 层首：`onLayerStartHeal()` = `healPlayer(hpMax × HEAL_LAYER_START_PCT 20 div 100, LAYER_START)` = **20,000**（1.0；MVP 单层不触发第二层） |
| `MODF_ANTIHEAL` | 只作用于 `healPlayer`（`−50%` → 清房 2,500）；**不作用于自伤、不作用于护体** |
| 致死 | 敌方攻击 / 反伤**可致死**（`hp' = 0`，`PLAYER_DIED`）——与失真自伤（不致死）区分；`PLAYER_DIED` 由 S10 接 `RUN_END` |
| 无敌帧 | `IFRAME_MS = 0`（MVP/1.0 默认无无敌帧）；`PlayerState.iframeUntilMs` 字段保留钩子位（S7 `onCasterDamaged` 写入 `lastDamagedAtMs`；日后启用只改 `IFRAME_MS`） |
| **S7 B-24（施法者死亡）** | 玩家 `alive == false` 后：**已 in-flight 的 `CastRuntime` 照常跑完**（S7 B-24 口径）；`applyHit` 仍对敌人结算（弹已出手）；`beginCast` 由 S7 自拒 `DEAD`（S7 §1.4）；**S9 不额外打断**；S10 收 `PLAYER_DIED` → 结算 |
| `onCasterDamaged` | S9 写 `lastDamagedAtMs = now`；不减少、不抵消本次伤害（钩子位仅记录） |

### 4.6 每层词条抽取 与「能否定主流比例」的可测口径

**4.6.1 `drawLayerModifiers(runSeed, layerIdx, usedModIds, scope)`（纯函数、无状态）**

```
drawLayerModifiers(runSeed, layerIdx, usedModIds, scope) → LayerModifier[]:
 0  if layerIdx < 0 || layerIdx > 2:  S9_NOTE LAYER_OUT_OF_RANGE;  return []        # 1.0 只有 3 层
 1  catalog = (scope == "MVP") ? POOL_MVP : POOL_V1                                 # 保池序
 2  avail   = [m for m in catalog if m.modifierId not in usedModIds]
 3  h       = mix32( ((runSeed XOR LAYER_SALT) + (layerIdx + 1) × LAYER_STEP) mod 2^32 )
 4  n       = 1 + (h mod LAYER_MOD_COUNT_SPAN(3))                                   # 1..3 条
 5  n       = min(n, avail.length)                                                   # 耗尽夹紧（0 也可）
 6  seed    = mix32( h XOR LAYER_DRAW_K )
 7  out     = []
 8  repeat n:
       seed = mix32( (seed + LAYER_STEP) mod 2^32 )
       k    = seed mod avail.length
       m    = avail[k];  avail.remove(k);  out.push(m)
       if m.needsAttrs:                                                             # 只有 MODF_RESIST / MODF_VULN
           s1 = mix32( (seed + LAYER_STEP) mod 2^32 );  cnt   = 1 + (s1 mod 2)      # 1–2 个属性
           s2 = mix32( (s1  + LAYER_STEP) mod 2^32 );   start = s2 mod 5
           m.params.attrs = [ (start + j) mod 5 for j in 0..cnt−1 ]                 # 相生序相邻；五行下标 0=木 1=火 2=土 3=金 4=水
 9  return out
```

- `needsAttrs`：只有 `MODF_RESIST` 与 `MODF_VULN`（`attrs` 由种子子抽，**不是静态**）；其余 10 条 `params` 静态。
- `beginLayer(layerIdx)`：`layerMods = drawLayerModifiers(...)`；`usedModIds += ids`（跨层去重）；发 `LAYER_MODS_DRAWN` + `sfx.layer.mods` → 工程按 `template.layer.banner` + 逐条文本揭示。
- **不重复**：同层内 `avail` 抽一少一；跨层 `usedModIds` 去重。
- **上限**：每层 ≤ 3；3 层累计 ≤ 9 < 12（正常不会耗尽；耗尽仍夹紧，见 B-06）。

**夹具 A — `POOL_V1`（12 条池，3 层跨层去重；`runSeed` = 20261223 / 1 / 0）**

| `runSeed` | 层 0 | 层 1 | 层 2 |
|---|---|---|---|
| **20261223** | `[MODF_CHANNEL_WEAK]` | `[MODF_VOID_WARD, MODF_REFLECT, MODF_REGEN]` | `[MODF_ANTIHEAL, MODF_ELITE, MODF_REINFORCE]` |
| **1** | `[MODF_FRENZY, MODF_SPLIT, MODF_VULN{attrs:[木,火]}]` | `[MODF_REINFORCE, MODF_REFLECT, MODF_VOID_WARD]` | `[MODF_CHANNEL_WEAK, MODF_RESIST{attrs:[水,木]}, MODF_ELITE]` |
| **0** | `[MODF_ELITE, MODF_ANTIHEAL, MODF_RESIST{attrs:[金]}]` | `[MODF_VULN{attrs:[木,火]}, MODF_TOUGH, MODF_FRENZY]` | `[MODF_VOID_WARD]` |

（共 7 / 9 / 7 条，run 内互不重复；`attrs` 下标：木 0 火 1 土 2 金 3 水 4）

**夹具 B — `POOL_MVP`（4 条池；MVP 只有层 0 → 只列层 0）**

| `runSeed` | 层 0 |
|---|---|
| **20261223** | `[MODF_CHANNEL_WEAK]` |
| **1** | `[MODF_VULN{attrs:[火]}, MODF_CHANNEL_WEAK, MODF_REGEN]` |
| **0** | `[MODF_REGEN, MODF_VULN{attrs:[金]}, MODF_RESIST{attrs:[金]}]` |

**4.6.2 「能否定主流比例」的可测口径（S9 定义；由 S14 `Simulation` 执行）**

```
deniedPpm(layerIdx):
  prevBest  = 上一层参考最优线：
                layerIdx ≥ 1 → S14 Simulation 的 argmax_line（按 dpsProxyMilliSUPerSec 取最大）
                layerIdx == 0（MVP 单层）→ REF_LINES 5 条（五行各 1 主属性 × 势「法」6 念 × 无修饰）中 dps 最高者
  dpsBefore = dpsProxyMilliSUPerSec(prevBest, 无本层词条)
  dpsAfter  = dpsProxyMilliSUPerSec(prevBest, 含本层词条)            # 含 DENY 类词条（§4.7 category）
  deniedPpm = (dpsBefore − dpsAfter) × 1000 div max(1, dpsBefore)
  hasAlternative = ∃ 线 L ≠ prevBest 使 dpsProxyMilliSUPerSec(L, 含本层词条) ≥ dpsBefore
```

| 目标（`[初始锚点·待试玩标定]`） | 值 |
|---|---|
| 单层「否定门」 | `deniedPpm ≥ DENY_MIN_PPM = 150`（−15% 以上） |
| 1.0 每局 3 层达标层数 | `≥ DENY_LAYERS_MIN = 2` |
| 1.0 每局 3 层均值 | `≥ DENY_AVG_PPM = 300` |
| `hasAlternative` | 期望 `hasAlternativeRatePpm ≥ 500`（有路可走，不是死局） |
| **单层 `deniedPpm == 0`** | **不判违规**（该层只抽到 `STEER / PRESSURE` 类——压力层、导向层；记 info） |

- **只有 `DENY` 类词条计入 `deniedPpm`**（`MODF_RESIST / MODF_TOUGH / MODF_CHANNEL_WEAK / MODF_VOID_WARD`）；`STEER`（`VULN`）与 `PRESSURE` 类（`REFLECT / REGEN / FRENZY / SPLIT / ANTIHEAL / REINFORCE / ELITE`）**不计入**——它们不改「打得多疼」，改的是「要付什么」。
- **实算例**：`prevBest` = 火主 6 念「法」线（量锚 `10.0 M µSU/念` → 60,000 mSU/次、`finalCooldownMs 1500`、`dpsProxy 40,000`）；本层 `MODF_RESIST{attrs:[火], resistDownPct 50}` → 火伤 ×500‰ → `dpsAfter 20,000` → **`deniedPpm = (40,000 − 20,000) × 1000 div 40,000 = 500 ≥ 150` ✓**；水主 6 念「法」线 `40,000 ≥ 40,000` → `hasAlternative = true` ✓。
- 反例（不违规）：`runSeed 20261223` 的层 0 只有 `[MODF_CHANNEL_WEAK]`（对单发「法」线 `k = 1` 不起效）→ `deniedPpm = 0` → 该层为「压力类层」不达标但不违规；下一层 `[VOID_WARD, REFLECT, REGEN]` 对非虚线 `deniedPpm = 0`；同一 run 的层 2 `[ANTIHEAL, ELITE, REINFORCE]` 也是压力层 → **该 `runSeed` 的 3 层 `deniedPpm` 全 0 → 均值 0 < 300 → 记 CONCERNS（1.0 调参输入：应把 `RESIST` 权重…不，`drawLayerModifiers` 无权重——由 S14 据此判「词条池顺序 / 条数 / 锚」是否要调）**。→ 这正说明 `DENY_LAYERS_MIN / DENY_AVG_PPM` 是**统计目标**不是硬门；`runSeed` 越均匀分布越接近目标。
- **S14 接法建议**（不改 S14 v0.1）：`Simulation` 增 3 个指标 `deniedPpmPerLayer` / `denyLayersPerRun` / `hasAlternativeRatePpm`（`[占位·待 S14 v0.2]`）；`REF_LINES` 由 S14 生成（S9 只给口径）。

### 4.7 词条目录（`POOL_V1` 12 条；`POOL_MVP` = 前 4 条中的 `RESIST / VULN / CHANNEL_WEAK / REGEN`）

| # | `modifierId` | `category` | `scope` | `params`（`[初始锚点·待试玩标定]`） | 效果（规则） | 反制手段（玩家侧） |
|---|---|---|---|---|---|---|
| 0 | `MODF_RESIST` | `DENY` | MVP | `{attrs:[1–2 五行], resistDownPct: 50}` | 本层 `attrs` 的五行伤害 ×`(1000 − 50) div 1000` = **500‰**；`PHASELESS` 不受 | 换属性 / 换主成分；虚不吃 |
| 1 | `MODF_VULN` | `STEER` | MVP | `{attrs:[1–2 五行], vulnUpPct: 30}` | 本层 `attrs` 的五行伤害 ×`(1000 + 30) div 1000` = **1300‰**；`PHASELESS` 不受 | **反着用**：把主流转向被抬的属性（导向） |
| 2 | `MODF_CHANNEL_WEAK` | `DENY` | MVP | `{repeatDecayPpm: 150, floorPpm: 400, windowMs: 500}` | 同目标 500 ms 窗口内第 `k` 次 `HIT` 起 受伤系数 ×`max(400, 1000 − 150(k−1)) div 1000`（`1000/850/700/550/400`） | 单发重击 / 用 `裂` 分目标 / 拉长出手间隔（> 500 ms） |
| 3 | `MODF_REFLECT` | `PRESSURE` | V1 | `{reflectPpm: 100}` | `HIT` 实际扣血 `covered` 的 10% 反伤玩家（护体可吸收；可致死） | 玩家护体（S7 垒）/ 高伤单发（反伤按实际扣血，不加量） |
| 4 | `MODF_REGEN` | `PRESSURE` | MVP | `{regenPpm: 20, intervalMs: 1000}` | 每 1 s 回复 `hpMax × 20 div 1000`（2%/s；不死不回、不超 `hpMax`） | 爆发速杀 / 集火（别让它活过 1 s） |
| 5 | `MODF_FRENZY` | `PRESSURE` | V1 | `{frenzyAtMs: 20000, frenzyPpm: 1300}` | 进房 20 s 后：`moveSpeed` 与出手节奏 ×1.3（`frenzyApplied` 一次） | 速清 / 控住（`BIND`、`SLOW`） |
| 6 | `MODF_SPLIT` | `PRESSURE` | V1 | `{copies: 1, hpPpm: 500}` | 敌人死亡（`source == TEMPLATE && canSplit`）→ 生成 1 只同类 `hpMax × 50%` 子代（`SPLIT`，不再分裂） | 点杀先后 / 范围清场（`弹射`、域） |
| 7 | `MODF_TOUGH` | `DENY` | V1 | `{allPpm: 850}` | **全部伤害**（含 `PHASELESS`）×0.85 → 任何线 `deniedPpm = 150` | 堆势 / 换高伤线 / `MODF_VULN` 导向 |
| 8 | `MODF_VOID_WARD` | `DENY` | V1 | `{voidHalfPpm: 750}` | `PHASELESS` 折半系数 `500 → 750`（虚的穿透变弱：`IMMUNE` 命中 500→250、`TOUGH` 800→700） | **不用虚 / 卸虚**（回到五行线） |
| 9 | `MODF_ANTIHEAL` | `PRESSURE` | V1 | `{healDownPct: 50}` | `healPlayer` ×50%（清房 5,000 → 2,500；层首 20,000 → 10,000）；不影响自伤 | 早用回复 / 无伤过房 |
| 10 | `MODF_REINFORCE` | `PRESSURE` | V1 | `{extraWaves: 1}` | 每房追加 1 波增援（取模板末组同类，延迟 `REINFORCE_DELAY_MS [占位]`） | 群体清场 / 留终结技 |
| 11 | `MODF_ELITE` | `PRESSURE` | V1 | `{elitePpm: 1300, count: 1}` | 每房 1 只敌人升格精英：HP ×1.3、`isElite = true`、显示小血条（ART §5.5） | 优先击杀 / 控住（精英不改变原型行为） |

- **类别计数**：`DENY 4`（`RESIST / CHANNEL_WEAK / TOUGH / VOID_WARD`）· `STEER 1`（`VULN`）· `PRESSURE 7`（其余）= 12（S9-A13）。
- **反虚词条**（CN-002 §14：「每层有『反虚词条』（1.0）」）→ `MODF_VOID_WARD`（1.0；MVP 不抽）。
- **「弹道偏折」的落点**：CN-002 §8.1 G4 举例的「弹道偏折」在 S9 落成 **`MODF_CHANNEL_WEAK`（连击衰减）**——不改 S7 的弹体运动（S9 不碰 `Shot`），只改「同目标被打第二下起」的受伤系数（登记附录 C-2）。
- **「反伤」的落点**：CN-002 §8.1 G4 的「反伤」= `MODF_REFLECT`（按实际扣血 10% 回敬玩家）。

### 4.8 敌人行为原型（6 条 + Boss 2 条）

> `behaviorParams` 全部 `[初始锚点·待试玩标定]`。行为状态机只有 6 个意图：`IDLE / ADVANCE / AIM / WINDUP / STRIKE / RECOVER`（`IntentKind`），**意图写在 `EnemyRuntime.intent` + `intentUntilMs`**，工程据此渲染形码（§4.12）。

| 原型 | 威胁来源 | 玩家应对 | 与法相的互动点 | `behaviorParams` 键（提案值） |
|---|---|---|---|---|
| `BEH_CHARGE`（冲撞） | 距玩家 ≤ `triggerRangeTenths 40` → `WINDUP 800 ms` → `STRIKE` 直线冲锋（`dashTenths 30`、`dashSpeedTenths 60`，接触玩家 → `damagePlayer(hitMilliSU)`）→ `RECOVER 600 ms` | 侧移让开；`WINDUP` 时集火 | `BIND` 打断 → 直接 `RECOVER`；`SLOW` 降低起冲；`裂` 多段打冲锋后破绽 | `{triggerRangeTenths 40, windupMs 800, dashTenths 30, dashSpeedTenths 60, hitMilliSU [占位], recoverMs 600, cycleMs 2200}` |
| `BEH_VOLLEY`（远程） | 保持 `keepRangeTenths 50` → `AIM 500 ms` → 连发 `shots 3` 发敌弹（`shotGapMs 180`、`bulletSpeedTenths 24`、`bulletMilliSU`/发、`bulletRadiusTenths 3`）→ `RECOVER 500 ms` | 走位躲弹；贴近逼它退 | `BIND` / `BLIND` 让它不能瞄准；`弹射` 清群时顺带打到 | `{keepRangeTenths 50, aimMs 500, shots 3, shotGapMs 180, bulletSpeedTenths 24, bulletMilliSU [占位], bulletRadiusTenths 3, recoverMs 500, cycleMs 2600}` |
| `BEH_CHARGE_SHOT`（蓄力） | `WINDUP 1500 ms`（范围 `strikeRadiusTenths 25` 预警）→ `STRIKE` 范围重击（`hitMilliSU`）→ `RECOVER 1200 ms`（长破绽） | 前摇别站圈里；破绽期集火 | 前摇 `BIND` 打断 → 立刻 `RECOVER` 全程破绽；`SLOW` 拉长破绽；`势` 高的线吃满破绽 | `{triggerRangeTenths 60, windupMs 1500, strikeRadiusTenths 25, hitMilliSU [占位], recoverMs 1200, cycleMs 4000}` |
| `BEH_TURRET`（炮台） | 驻守不动；每 `cycleMs 2800` 扇形 `volleyCount 3` 发（`fanHalfMillirad 300`、`bulletSpeedTenths 20`）；`generalBand TOUGH`（**带抗性**） | 绕背 / 找掩体；蚀色 + 灰印 glyph 可读（ART T-2） | `VULN` 状态 + 高伤单发速杀；`SLOW` / `BIND` 对它无效（移速 0）；`PHASELESS` 可绕一半抗性 | `{cycleMs 2800, volleyCount 3, fanHalfMillirad 300, bulletSpeedTenths 20, bulletMilliSU [占位], bulletRadiusTenths 3}` |
| `BEH_MELEE`（贴身·V1） | 高速贴到 `closeRangeTenths 12` → `WINDUP 400 ms` → 短打（`hitMilliSU`）→ `RECOVER 300 ms` | 拉开距离 / 控住 | `SLOW` 最有效；`BIND` 定身后集火 | `{closeRangeTenths 12, windupMs 400, hitMilliSU [占位], recoverMs 300, cycleMs 1200}` |
| `BEH_SHIELD`（护体·V1） | 每 `shieldCycleMs 6000` 给自己 `applyWard(+shieldMilliSU, shieldDurMs 3000)`；近身短打（`windupMs 500`） | 先破护体再打 HP | **`伐`（`CLASH_METAL_WOOD`：`applyWard(−300‰ × 当前护体)`，S7 §4.8）直接削 30% 护体**；`裂` 多段磨护体 | `{shieldCycleMs 6000, shieldMilliSU [占位], shieldDurMs 3000, closeRangeTenths 14, windupMs 500, hitMilliSU [占位]}` |

**Boss 原型（2 条；行为归 S9，层 → Boss 排布归 S10）**

| 原型 | 文本键 | 阶段 | 行为 | 备注 |
|---|---|---|---|---|
| `BOSS_WARDEN`（守关者） | `template.enemy.boss.warden` | **MVP：`phaseCount 1`**；1.0：`2` | P1：强化冲撞（`WINDUP 900 ms`、`dashTenths 40`）+ 环弹幕（`ringShots 12`）；P2（1.0）：速度 ×1.3 + 召唤 2 小怪（`SUMMON` 走 `spawnEnemy(source: TEMPLATE)`） | MVP 用 `boss.warden`（900,000 mSU，`WAVE_MVP_BOSS`） |
| `BOSS_WEAVER`（织主） | `template.enemy.boss.weaver` | 1.0：`phaseCount 3` | P1 扇形弹幕（强化 `BEH_VOLLEY`）+ `byElement{FIRE: IMMUNE}`；P2 `byElement{WATER: IMMUNE}` + 蓄力重击；P3 `byElement{METAL: IMMUNE}` + 召唤（**阶段切换 = 抗性轮换**：转属性） | 1.0 用 `boss.weaver`（1,125,000 mSU，层 1） |

- **阶段推进规则**（全部 Boss）：`phaseThresholdMilliSU(phaseIdx) = hpMaxMilliSU × (phaseCount − phaseIdx − 1) div phaseCount` → HP 首次 `≤` 阈值 → `phaseIdx += 1`、`intent = RECOVER`（`BOSS_PHASE_RECOVER_MS [占位]` 提案 1200）、`fx.enemy.boss.phase`、`sfx.enemy.fire`；`BOSS_WEAVER` 同时换 `resistProfile.byElement` 为本阶段表。例：`phaseCount 2` 阈值 `hpMax × 1 div 2`（50%）；`phaseCount 3` → 66.6% / 33.3%。
- **Boss 血条**：工程读 `hpMilliSU / hpMaxMilliSU / phaseIdx / phaseCount / enemyId`；造型归 ART §5.5（屏顶长墨条、朱砂填充、阶段刻度竖线、裂墨）。**S9 不写尺寸**。
- `Elite`：由 `MODF_ELITE` 升格（`elitePpm 1300`、`count 1`）；`enemy.charger 60,000 → 78,000`、`enemy.turret 90,000 → 117,000`；精英**不改原型行为**（只加 HP + 小血条）。
- `MODF_SPLIT` 子代：`enemy.turret 90,000 → 子代 45,000`（`hpMax × 500 div 1000`）；`enemy.charger 60,000 → 30,000`；子代 `canSplit = false`、`isElite = false`。
- `MODF_REGEN`：`enemy.charger 60,000` → 每 1 s **+1,200**（`60,000 × 20 div 1000`）。

### 4.9 波次与压力预算、节奏目标

**4.9.1 `waveBudget`**

```
waveBudget(layerIdx, roomIdx, isBoss) → milliSU:
  base = isBoss ? BOSS_HP_BUDGET_MILLISU(900,000) : ROOM_HP_BUDGET_MILLISU(600,000)
  t1   = base × LAYER_HP_MULT_PPM[min(layerIdx, 2)] div 1000        # [1000, 1250, 1500]
  t2   = t1 × (1000 + roomIdx × ROOM_STEP_PPM(100)) div 1000
  return t2
```

| `(layerIdx, roomIdx)` | `isBoss = false` | `isBoss = true` |
|---|---|---|
| `(0, 0)` | **600,000** | **900,000** |
| `(0, 1)` / `(1, 0)` | **660,000** / **750,000** | 990,000 / 1,125,000 |
| `(0, 2)` / `(2, 0)` | **720,000** / **900,000** | 1,080,000 / 1,350,000 |
| `(0, 3)` / `(2, 3)` | **780,000** / **1,170,000** | 1,170,000 / 1,755,000 |

- 预算推导：`预算 = 时间目标 × BUDGET_REF_DPS_MILLISU_PER_S (40,000) × BUDGET_DPS_UPTIME_PPM (250) div 1,000,000` → 房 `60,000 × 40,000 × 250 / 10⁶ = 600,000`；Boss `90,000 × 40,000 × 250 / 10⁶ = 900,000`。
- 模板约束：`Σ(group.count × hpBase) ≤ waveBudget`（MVP `WAVE_MVP_TRASH 435,000 ≤ 600,000` = 72.5%；`WAVE_MVP_BOSS 900,000 = 900,000` ✓；1.0 `WAVE_V1_BOSS_WEAVER 1,125,000 = budget(1)`、`WAVE_V1_BOSS_FINAL 1,350,000 = budget(2)` ✓）。超 → `S9_NOTE TEMPLATE_OVER_BUDGET`、拒绝该模板（不超发）。
- 压力曲线随层：`×1.0 / ×1.25 / ×1.5`（非降，`LAYER_HP_MULT_PPM`）；房内随房序 `+10%/房`（`ROOM_STEP_PPM 100`）。

**4.9.2 节奏目标（15–20 分钟整局；只给目标，排布归 S10）**

```
layerTargetMs = roomCount × ROOM_TARGET_MS(60,000) + BOSS_TARGET_MS(90,000) + INTERLUDE_TARGET_MS(30,000)
runTargetMs   = Σ layerTargetMs  ∈ [RUN_TARGET_MIN_MS 900,000, RUN_TARGET_MAX_MS 1,200,000]
```

| 读法 | `roomCount` | 每层 | 3 层整局（1.0） | MVP（1 层） | 窗口 |
|---|---|---|---|---|---|
| **读法 A**（CN-002 §16.1「局 = 1 层：4 房 + 1 Boss」= 4 普通房 + 1 Boss 房） | 4 | `240,000 + 90,000 + 30,000 = 360,000 ms`（**6.0 min**） | **18.0 min** | 6.0 min | ✅ ∈ [15, 20] |
| **读法 B**（CN-002 §3.2「每层 3–4 房 · 末房 Boss」= 房数含 Boss） | 3 | `180,000 + 90,000 + 30,000 = 300,000 ms`（**5.0 min**） | **15.0 min** | 5.0 min | ✅ ∈ [15, 20] |

- **两种读法都落在 15–20 分钟窗口内** → S10 选哪一种都不会破窗（登记附录 C-3，S10 拍板）。
- 单房 60 s 的内部构成建议（`[占位]`，不是规则）：接敌 + 前摇读条 ~15 s、输出窗口 ~25 s（对应 `BUDGET_DPS_UPTIME_PPM 250`）、清场 + 拾取 ~15 s、过场 ~5 s。

### 4.10 `TTK_PROXY_HP_MILLISU` 裁定（**回填 S14 C-10**）

**裁定**：`TTK_PROXY_HP_MILLISU = 80000`（mSU，`[初始锚点·待试玩标定]`）。

- **量锚来源**：`ANCHOR_BASE_MICROSU = 8,000,000 µSU/念`（S14 §3.8 字面规则；= 8 SU/念）→ `80,000 mSU = 80,000,000 µSU` = **80 SU = 10 念「术」级量锚**（`÷ 8.0 SU/念`）。
- **与 S14 公式的关系**（S14 §4.6 原文，不改）：`dpsProxyMilliSUPerSec = expectedOutputMilliSU × 1000 div cycleMs`；`cycleMs = finalCooldownMs + overloadStunMs`；`ttkProxyMs = TTK_PROXY_HP_MILLISU × 1000 div max(1, dpsProxy)` = `80,000,000 div dpsProxy`。
- **换算表**（纯直击线，`dot 0 / backfire 0`；`perPoint` 取 S14 量锚 4 势字面锚 → `expectedOutput = perPoint × totalCost div 1000`；`finalCooldownMs` 读 S2 §4.9；`overloaded = totalCost ≥ 10`、`overloadStunMs 1200` 读 S1）

| 参考线 | `perPoint`（µSU/念） | `expectedOutput`（mSU） | `finalCooldownMs` | `+stun` | `cycleMs` | `dpsProxy`（mSU/s） | `ttkProxyMs` |
|---|---|---|---|---|---|---|---|
| 术 · 3 念（基准） | 8,000,000 | 24,000 | 750 | 0 | 750 | **32,000** | **2,500** |
| 法 · 6 念 | 10,000,000 | 60,000 | 1,500 | 0 | 1,500 | **40,000** | **2,000** |
| 宗 · 8 念 | 12,000,000 | 96,000 | 2,000 | 0 | 2,000 | **48,000** | **1,666** |
| 禁 · 10 念（过载） | 14,400,000 | 144,000 | 3,000（2,500×120 div 100） | 1,200 | 4,200 | **34,285** | **2,333** |
| 法 · 6 念 + 虚显（`chargeModPct −30`） | 10,000,000 | 60,000 | 1,050（1,500×70 div 100） | 0 | 1,050 | **57,142** | **1,400** |

- **读法**：`TTK_PROXY_HP_MILLISU = 80,000` 就是「用参考线（势 4 档）打死一个标准靶要 1.4–2.5 s」的那条靶；**过载让「禁」的 TTK 反而变长（2,333 ms > 法 2,000 ms）**——P4「强必有代价」的数值体现。
- 与敌人 HP 量级对照：MVP 4 敌 `45,000–90,000 mSU` ≈ **0.56–1.13 × 靶**（一只杂兵 ≈ 0.8–2.2 s 的「法」线直击）→ 标定「一只杂兵 = 一次性 TTK 代理靶」的直觉锚；Boss `900,000` = 11.25 × 靶。
- **S14 不改结构**（其附录 C-10）：`stubWorld(hp = TTK_PROXY_HP_MILLISU)` 读到的就是 80000；`ttkProxyMs` 公式同式逐值一致（S9-A07）。**S9 不回写 S14 文件**（登记附录 C-4，待 S14 或索引回填）。

### 4.11 掉落与保底（`rollDrop`）

```
rollDrop(table, rollSeed, roomSeq, scope, eligible) → DropResult:
 0  seed = mix32( rollSeed XOR DROP_SALT )                        # DROP_SALT = 0x44524F50 ("DROP")
 1  draws = []
 2  for e in table.entries where e.guaranteed:                    # 必出条目先放（不吃权重、不占抽数）
        draws += resolve(e, seed, roomSeq, eligible, guaranteed: true, pity: false)
 3  n = table.drawMin + ( mix32(seed + STEP) mod (table.drawMax − table.drawMin + 1) )     # 1..3
 4  for i in 0..n−1:                                              # 抽数 = n（必出条目另计）
        seed = mix32(seed + STEP);  r = seed mod totalWeightPpm
        e = 按 entries（非 guaranteed）weightPpm 前缀和定位 r；无匹配 → 跳过
        draws += resolve(e, seed, roomSeq, eligible, guaranteed: false, pity: false)
 5  pityTriggered = false
 6  if table.pityModifier && director.drop.roomsSinceModifier >= DROP_PITY_ROOMS(3)
        && draws 中没有 kind == MODIFIER:
        draws += 保底 MODIFIER（从 eligible.MODIFIER 用 seed 抽 1 个，count 1，pity: true）
        pityTriggered = true
 7  director.drop.roomsSinceModifier = (draws 含 MODIFIER ? 0 : director.drop.roomsSinceModifier + 1)
 8  evt DROP_ROLLED{roomSeq, draws, pityTriggered};  return {roomSeq, draws, pityTriggered}

resolve(e, seed, roomSeq, eligible, guaranteed, pity):
  id = e.payloadId ?? eligible[e.kind][ seed mod eligible[e.kind].length ]
  cnt = e.countMin + ( mix32(seed + STEP) mod (e.countMax − e.countMin + 1) )
  return {kind: e.kind, payloadId: id, count: cnt, guaranteed, pity}
```

- `eligible` 由调用方（S10/S11）提供（`RUNE` 从 S1 目录、`MODIFIER` 从 S4 目录、`SECRET_FRAGMENT` / `CODEX` 从 S11 目录）——**S9 不内嵌任何爻符 / 修饰 id**。
- 保底规则（`DROP_PITY_ROOMS 3`）：`roomsSinceModifier` 每 `rollDrop` 后更新；**连续 3 房无 `MODIFIER` → 下一房必出 1 枚**（`pity: true`，`pityTriggered: true`），随后归 0。
- 掉落数：每房 `drawMin..drawMax ∈ [1, 3]`（CN-002 §3.2「清房 → 掉落 1–3 枚」）。
- `DT_BOSS` 必出 `RUNE 2–3` + `MODIFIER 1`（+ V1 `CODEX 1`）。
- **保底不被 `guaranteed` 条目顶掉**：`pity` 检查在「必出 + 抽数」之后，看 `draws` 里**有没有 `MODIFIER`**；BOSS 表 `pityModifier == false`（本来必出 1 枚修饰）。

### 4.12 可访问性与可读性（**只写「必须可读什么」，画法归 ART-001 v0.8**）

| 必须可读的信息 | 形码（不依赖颜色） | 文本（`S9_KEY_SET`） | 依据（ART v0.8） |
|---|---|---|---|
| 敌人**意图**（要干嘛） | 6 意图各 1 个姿态 / 轮廓变化：`ADVANCE` 前倾、`AIM` 抬起、`WINDUP` 蓄势（+ 预警区）、`STRIKE` 出手、`RECOVER` 垂势（破绽）、`IDLE` 静止；**`WINDUP` 必有形码**（≥0.4 s 的预警） | `template.enemy.intent.advance/aim/windup/strike`（`IDLE` / `RECOVER` 不出文本，只靠形码） | §4.1 T-2（无彩 + 硬边 + 尖形）、§5.5 |
| 敌人**带抗性** | 该属性的**蚀色** + **灰印 glyph**（无 bloom） | 无（不弹字；层首词条揭示时已经说过） | T-2 |
| **敌弹** | 100% 不透明、核心直径 ≥ 角色高 1/10、在最高层（Z7） | 无 | G2 / G6 / G7 |
| **精英 / Boss** | 小血条（仅精英 / Boss）+ 阶段刻度竖线 + 裂墨 | `template.enemy.boss.warden` / `.weaver` | §5.5 |
| **本层词条** | 层首逐条图标（形 + 字；红 / 黄配额**不占**，G12） | `template.layer.banner` + 12 条 `template.layer.*` | G12、C-4f（info 不占红黄） |
| **失真自伤** | 复用 S8 / 工程的失真提示 | `template.distort.selfhurt`（S8 4 键之一，**不在 S9**） | S8 附录 D |
| **无相命中** | 复用 S7 的 `fx.hit.phaseless` | `template.combat.phaseless`（S7 8 键之一，**不在 S9**） | S7 §4.13 |

- **双编码**：所有「状态 / 意图 / 词条」都同时有**形**与**字**；色盲（灰度）可读；`S9_KEY_SET` 串短（zh ≤ 16 字 / en ≤ 40 字符）以适应 1280×800（ART §5.1：正文 20 / 标签 16 / 小字 14px）。
- 敌人**不做**「文字常驻名条」（小怪无名；只有 Boss 名走 `template.enemy.boss.*`）——避免屏幕噪声（G12）。
- 词条揭示不触发 `fx.command.*` 号令级事件（不是号令；`sfx.layer.mods` 轻量）。
- 动效减弱（`reduceMotion`）：意图形码保留（不清）、预警区保留；只降闪烁 / 屏震（工程 + ART）。

### 4.13 性能 / 上限 / 池化

| 项 | 规则 |
|---|---|
| 同屏上限 | `MAX_ENEMIES_ALIVE 24`（活跃敌 ≤ 24）；`maxAlive` 模板字段 ≤ 24；`ENEMY_POOL_CAP 32`（留 8 给 `SPLIT` / `REINFORCE`）；`ENEMY_BULLET_CAP 128` |
| 超限 | `spawnEnemy` / 发敌弹被拒 → `SPAWN_DENIED{reason}`（`ALIVE_CAP` / `POOL_FULL` / `BULLET_CAP`）并 `spawnDeniedCount += 1`；**不静默丢、不抛** |
| 池 | `pool: EnemyRuntime[32]`、`bullets[128]`；**槽复用、`instanceId` 不复用**；`spawnEnemy` 进池 → 取空闲槽（0 新建节点，SoA 由工程选型） |
| `tickEnemies(state, dtMs, now)` | 每帧一次：① 清过期护体 / 状态；② 每敌 AI 状态机 1 步（`intent` 计时 / 移动 / 出手 / 敌弹步进与碰撞玩家）；③ `MODF_REGEN` 回血、`MODF_FRENZY` 触发；④ Boss 阶段判定。预算 `AI_TICK_BUDGET_US [占位·待工程实测]`（提案 1,000 µs/帧 @24 敌） |
| `applyHit` | O(1)（查表 + 至多 3 次乘除 + 1 次事件）；`HIT_RESOLVE_TARGET_US [占位]`（提案 20 µs） |
| `world.query` | **归工程**（S7 R-23）：单次 ≤ 0.2 ms、每帧 ≤ 18 次；S9 的 `CombatWorld.query(shape, at)` 只扫描活跃敌（≤ 24，升序返回），不扫池空槽 |
| 敌弹 | S7 **不生成敌弹**（S7 §4.9 注：ART Z7 归 S9/S10）；S9 的 `EnemyBullet` 只做 `pos += dir × speed × dt div 1000` 与圆-圆碰撞（角色半径 × 弹半径）；无物理引擎 |
| 池化确定性 | 池槽复用的对象状态必须**全字段重置**（`instanceId` 新、`hp/hitStreak/statuses/ward/intent` 清空）→ 同输入重跑 byte-equal（S9-A16） |
| 1280×800 | 敌弹核心 ≥ 角色高 1/10（ART G6）；意图形码的屏幕尺寸由 ART §5.1 定；S9 只要求「≥ 1 个可辨形码」 |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

> 全部函数 pure（除显式传 `state` / `player` 的写者）；无浮点、无 `rand`、`mix32` 同 S8 §5.3；`div` 一律 floor。**调用方**：S10（局 / 层 / 房 生命周期与计时）、工程（逐帧 `tickEnemies`、传 `dtMs` / `now`）。**S9 不调 S10**（只发事件）。名字前缀 `now` 一律取 `CombatWorld.now()` 的值（同帧一致）。

### 5.1 生命周期：`beginRun` / `beginLayer` / `beginRoom`

```
beginRun(state, runSeed, scope, bounds):
 0  state.runSeed = runSeed;  state.scope = scope
 1  state.usedModIds = [];  state.nextInstanceId = 1;  state.nextBulletId = 1
 2  state.drop = {roomsSinceModifier: 0, lastPityRoomSeq: null}
 3  state.spawnDeniedCount = 0;  state.roomEliteCount = 0;  state.roomSpawnedCount = 0
 4  state.roomClearEmitted = false;  state.pendingGroups = [];  state.roomBounds = bounds
 5  for slot in state.pool: slot.alive = false;  for b in state.bullets: b.alive = false   # 池清零（不留上局）
 6  player ← PlayerState{hpMaxMilliSU: PLAYER_HP_MAX_BASE_MILLISU(100,000), hpMilliSU: hpMax,
                        alive: true, wardMilliSU: 0, wardUntilMs: 0,
                        pos: (0,0), facing: (1000,0), radiusTenths: PLAYER_RADIUS_TENTHS(4),
                        iframeUntilMs: 0, lastDamagedAtMs: 0, lastSelfHurtAtMs: 0}       # 满血开局（§4.5）
```

```
beginLayer(state, layerIdx) → bool:
 0  if layerIdx < 0 || layerIdx > 2:  S9_NOTE LAYER_OUT_OF_RANGE;  return false        # B-08
 1  state.layerIdx = layerIdx
 2  mods = drawLayerModifiers(state.runSeed, layerIdx, state.usedModIds, state.scope)   # §4.6.1
 3  state.layerMods = mods;  for m in mods: state.usedModIds.push(m.modifierId)        # 跨层去重
 4  state.roomEliteCount = 0;  state.roomSpawnedCount = 0;  state.roomClearEmitted = false
 5  healPlayer(player.hpMaxMilliSU × HEAL_LAYER_START_PCT(20) div 100, LAYER_START)     # 1.0 层首 +20%（受 ANTIHEAL）
 6  evt LAYER_MODS_DRAWN{layerIdx, ids: [m.modifierId]};  sfx.layer.mods                 # 工程按 §4.12 揭示
 7  return true
```

```
beginRoom(state, roomIdx, templateId, isBoss, bounds) → bool:
 0  t = WAVE_TEMPLATES[templateId];  if t == null:  S9_NOTE UNKNOWN_TEMPLATE;  return false
 1  state.roomSeq = roomIdx;  state.roomBounds = bounds
 2  state.roomEliteCount = 0;  state.roomSpawnedCount = 0;  state.roomClearEmitted = false
 3  groups = t.groups（保序拷贝，每项带 source: TEMPLATE）
 4  if 层含 MODF_REINFORCE && t.rank != "BOSS":                                        # §4.7 / B-25
        last = t.groups[t.groups.length − 1]
        groups += {enemyId: last.enemyId, count: REINFORCE_COUNT(1),
                   delayMs: REINFORCE_DELAY_MS(12000), isElite: false, source: REINFORCE}
 5  need = Σ_{g in groups} g.count × ENEMY_DEFS[g.enemyId].hpBaseMilliSU
 6  if need > waveBudget(state.layerIdx, roomIdx, isBoss):                             # §5.6 / B-22
        S9_NOTE TEMPLATE_OVER_BUDGET{templateId, need, budget};  return false          # 拒整张模板（不半开）
 7  state.pendingGroups = [ {enemyId: g.enemyId, count: g.count, atMs: now + g.delayMs,
                              isElite: g.isElite, source: g.source} for g in groups where g.delayMs > 0 ]
 8  for g in groups where g.delayMs == 0:                                              # 开场同帧，按 groups 序
        repeat g.count: spawnEnemy(state, g.enemyId, {source: g.source, isElite: g.isElite})   # §5.5
 9  return true
```

- **`beginRoom` 是唯一实例化入口**：S10 选模板 / `roomIdx` / `isBoss`（= 「这房出什么」）；**房内延迟组由 S9 自己按时发**（§5.2 第 1 步）；`hpBudgetSharePpm` 恒 1000 → 全额可用。
- 未满 1 帧的墙钟语义：`atMs` 是绝对毫秒（`beginRoom` 的 `now` + `delayMs`）；同刻多组按 `pendingGroups` 入列序发放。

### 5.2 `tickEnemies(state, dtMs, now)`（每帧一次，工程调）

```
tickEnemies(state, dtMs, now):
 0  # 0 过期清理：玩家护体 → 敌护体 → 敌状态（§4.3 / §4.2）
    if now >= player.wardUntilMs:  player.wardMilliSU = 0               # now == wardUntilMs 即过期（B-11）
    for e in activeEnemies(state):                                      # 活跃 = pool 里 alive 的槽
        if now >= e.wardUntilMs:  e.wardMilliSU = 0
        e.statuses = [s for s in e.statuses if s.untilMs > now]
 1  # 1 本房延迟组发放（atMs ≤ now；atMs 升序、同刻入列序）
    for g in state.pendingGroups where g.atMs <= now:
        repeat g.count: spawnEnemy(state, g.enemyId, {source: g.source, isElite: g.isElite})
        remove g
 2  # 2 敌 AI（按 instanceId 升序 → 同帧出手序确定性）
    for e in activeEnemies(state) sorted by instanceId:  tickEnemyAI(e, dtMs, now)      # §5.3
 3  # 3 敌弹步进 + 与玩家碰撞 + 回收（§5.4）
    tickBullets(state, dtMs, now)
 4  # 4 词条持续效果（只在本层含该词条时执行）
    if 层含 MODF_REGEN:
        for e in activeEnemies(state):
            kNow = (now − e.spawnedAtMs) div 1000                                        # 每 1 s 一个回血点
            while e.regenAppliedK < kNow:
                e.regenAppliedK += 1
                if e.hpMilliSU < e.hpMaxMilliSU:
                    e.hpMilliSU = min(e.hpMaxMilliSU, e.hpMilliSU + e.hpMaxMilliSU × regenPpm(20) div 1000)
    if 层含 MODF_FRENZY:
        for e in activeEnemies(state) where !e.frenzyApplied && now − e.spawnedAtMs >= frenzyAtMs(20000):
            e.frenzyApplied = true                                                   # 移速 / 节奏 ×1300 div 1000（§5.3）
 5  # 5 Boss 阶段（§5.3 checkBossPhase）
    for e in activeEnemies(state) where e.phaseCount > 1:  checkBossPhase(e, now)
 6  # 6 清房判定（roomSpawnedCount > 0 防「全被拒」误判，B-16）
    if !state.roomClearEmitted && state.roomSpawnedCount > 0
       && activeEnemies(state).isEmpty() && state.pendingGroups.isEmpty():
        state.roomClearEmitted = true
        evt ROOM_CLEARED{roomSeq: state.roomSeq}
        healPlayer(player.hpMaxMilliSU × HEAL_ROOM_CLEAR_PCT(5) div 100, ROOM_CLEAR)   # 清房 +5%（同刻自动，§4.5）
```

- `activeEnemies(state)` 恒按 `instanceId` 升序给出（池槽顺序 ≠ id 序；实现按 id 排序或维护有序索引均可，对外序必须升序）。
- **推荐顺序不可乱**：过期清理 → 发组 → AI → 弹 → 持续效果 → Boss 阶段 → 清房（谁先结算会影响「同帧打死又回血」的边界，P08 锁定）。
- `MODF_REGEN` 的 `while` 是「把漏掉的整秒补回」（帧抖动 / 卡顿不欠账），且**全部整数**：`regenAppliedK` 只增不减。
- `dtMs = 0` 合法（纯读一帧）：不发新组、不移动、只做清理与判定。

### 5.3 `tickEnemyAI(e, dtMs, now)`、意图环（表 A）与出手（表 B）

```
tickEnemyAI(e, dtMs, now):
 0  if !e.alive:  return
 1  if hasStatus(e, BIND):  e.intent = IDLE;  return        # 定身：不动、不起手（B-26；WINDUP 被打断的转 RECOVER 在 applyStatus 里做）
 2  if now >= e.intentUntilMs:  e.intent = nextIntent(e);  e.intentUntilMs = now + intentDurMs(e, e.intent)
 3  match e.intent:
        IDLE:     if now >= e.nextActionAtMs && canStart(e):  e.intent = firstIntent(e);  e.intentUntilMs = now + intentDurMs(...)
        ADVANCE:  stepMove(e, axisToward(e, player.pos), moveSpeed(e), dtMs)
                  if arrive(e):  e.intentUntilMs = now                   # 到点：立刻进下一意图
        AIM:      e.facing = dirMilli(axisToward(e, player.pos))         # 锁向（此后不再追，可被走位躲）
        WINDUP:   （不动；工程读 e.intent / intentUntilMs 渲形码 + 预警区，§4.12）
        STRIKE:   onStrike(e, now)                                       # 表 B（同一 STRIKE 只结算一次）
        RECOVER:  （不动：破绽）

moveSpeed(e)  = e.moveSpeedTenths × slowPpm(e) div 1000 × (e.frenzyApplied ? 1300 : 1000) div 1000
slowPpm(e)    = hasStatus(e, SLOW) ? max(SLOW_FLOOR_PPM(200), 1000 − slowAmountPpm(e)) : 1000
stepMove(e, axis, speedTenths, dtMs):
  step = speedTenths × dtMs div 1000                                   # 格×10
  e.pos[axis] = clamp(e.pos[axis] + sign × step, bounds[axis].lo, bounds[axis].hi)   # 越界夹在房界上，不穿墙
dist10(a, b)  = max(|a.x − b.x|, |a.y − b.y|)                          # 格×10 的 L∞ 距离（全整数，无开方）
axisToward(a, b) → (axis, sign):  |Δx| ≥ |Δy| → x 轴，否则 y 轴；sign = sign(b − a)
```

> **位移只走主轴（4 向）**：没三角函数、没浮点；斜向走位（8 向）若工程要做，取等长逐帧位移的等价类即可——**判定仍用 `dist10` 的 L∞**（圆-圆近似的 AABB 口径，与敌弹 / 接触判定统一）。
> **`nextActionAtMs` 置位**：在「开环进入第一个攻击意图」时置（表 A 最后列），`IDLE` 只在 `now ≥ nextActionAtMs` 才开新环 → `cycleMs` 即「两次出手的最短间隔」（`WINDUP + STRIKE + RECOVER` 已含在 `cycleMs` 内 → 剩余 `IDLE` 为 `cycleMs − 三者`，负数则夹 0 并立刻开环）。

**表 A — 意图环（每原型 1 条；时长读 `behaviorParams`，缺省读 §3.10）**

| `archetype` | 环（→ 环上顺序） | `canStart` / `arrive` | 开环时 `nextActionAtMs` | `nextIntent` 的下一意图 |
|---|---|---|---|---|
| `BEH_CHARGE` | `ADVANCE` → `WINDUP 800` → `STRIKE 500` → `RECOVER 600` → `IDLE` | 可开：`dist10 ≤ triggerRangeTenths 40`；到达：`dist10 ≤ triggerRangeTenths` | 进 `WINDUP`：`now + cycleMs 2200` | ADVANCE→WINDUP→STRIKE→RECOVER→IDLE |
| `BEH_VOLLEY` | `ADVANCE` → `AIM 500` → `STRIKE 540` → `RECOVER 500` → `IDLE` | 可开：`dist10 ≤ volleyRangeTenths 90`（`[占位]`）；到达：`dist10 ≥ keepRangeTenths 50` | 进 `AIM`：`now + cycleMs 2600` | ADVANCE→AIM→STRIKE→RECOVER→IDLE |
| `BEH_CHARGE_SHOT` | `ADVANCE` → `WINDUP 1500` → `STRIKE 0` → `RECOVER 1200` → `IDLE` | 可开 / 到达：`dist10 ≤ triggerRangeTenths 60` | 进 `WINDUP`：`now + cycleMs 4000` | ADVANCE→WINDUP→STRIKE→RECOVER→IDLE |
| `BEH_TURRET` | `STRIKE 0` → `IDLE` | 可开：恒（驻守不追，`moveSpeedTenths 0`） | 进 `STRIKE`：`now + cycleMs 2800` | STRIKE→IDLE |
| `BEH_MELEE`（V1） | `ADVANCE` → `WINDUP 400` → `STRIKE 0` → `RECOVER 300` → `IDLE` | 到达：`dist10 ≤ closeRangeTenths 12` | 进 `WINDUP`：`now + cycleMs 1200` | 同 CHARGE |
| `BEH_SHIELD`（V1） | 同 `BEH_MELEE`（`closeRangeTenths 14`、`windupMs 500`、`RECOVER = recoverMs ?? RECOVER_DEFAULT_MS 400`、`cycleMs = windup + recover + IDLE_GAP_MS 600`） | 同上 | 同上 | 同上 |
| `BOSS_WARDEN` | `WINDUP 900` → `STRIKE`（冲 `dashTenths 40` @ `dashSpeedTenths 60` = 666 ms）→ `RECOVER 800` → `AIM 600` → `STRIKE 0`（环弹 12）→ `RECOVER 800` → `IDLE` | 可开：恒（`nextActionAtMs = now`） | 开环：`now` | 线性走完回 `WINDUP` |
| `BOSS_WEAVER`（V1） | 按阶段：P1 `AIM 500 → STRIKE 0（扇 5 弹）→ RECOVER 600`；P2 `WINDUP 1000 → STRIKE 0（范围重击 30）→ RECOVER 1000`；P3 同 P1 + 召唤 2 只 `enemy.wardenling`（`source: REINFORCE`，每阶段一次） | 可开：恒 | 开环：`now` | 线性 |

- `STRIKE 0` = 进入即结算、当帧 `intentUntilMs = now` → 下一帧进下一意图（不占时长）。
- **`BEH_SHIELD` 独立起盾钟**（不占意图）：`spawn` 时 `nextWardAtMs = now + shieldCycleMs`；`tickEnemyAI` 每帧：`if now ≥ e.nextWardAtMs: applyWard(e.instanceId, shieldMilliSU, shieldDurMs 3000); e.nextWardAtMs += shieldCycleMs(6000)`（用 `+=` 不丢拍）。
- `MODF_FRENZY`：`e.frenzyApplied == true` 后 `moveSpeed` ×1.3，且**表 A 的 `intentDurMs` 也要除 1.3**？——**不**（S9 只改移速，不改读条 / 出手节奏；CN-002 §8.1 通例「加压不改规则形状」）。**登记为口径选择**：`frenzy` 只加移速（A15 锁）。

**表 B — `onStrike(e, now)`（按原型；每 STRIKE 至多结算 1 次「对玩家」伤害）**

| `archetype` | STRIKE 动作（进入 STRIKE 的那一帧 `strikeHitDone = false`） |
|---|---|
| `BEH_CHARGE` / `BOSS_WARDEN` 冲 | 每帧沿**进入 STRIKE 时锁定的主轴**位移 `dashSpeedTenths`；`if !strikeHitDone && dist10(e, player) ≤ e.combatRadiusTenths + player.radiusTenths` → `damagePlayer(hitMilliSU, ENEMY_HIT)`、`strikeHitDone = true`；直到位移走满 `dashTenths` 或 `now ≥ intentUntilMs` |
| `BEH_VOLLEY` | 每帧：`while e.strikeFiredCount < shots(3) && now − strikeStartMs ≥ e.strikeFiredCount × shotGapMs(180)` → `fireEnemyBullet(dir: e.facing, speedTenths 24, radiusTenths 3, bulletMilliSU 每发)`、`strikeFiredCount += 1` → 三发时刻 = 0 / 180 / 360 ms |
| `BEH_CHARGE_SHOT` | STRIKE 进入帧：`if dist10(e, player) ≤ strikeRadiusTenths(25)` → `damagePlayer(hitMilliSU, ENEMY_HIT)`；`strikeHitDone = true`（预警区半径 = `strikeRadiusTenths`，工程按 `WINDUP` 渲） |
| `BEH_TURRET` | STRIKE 进入帧：以 `e.facing` 对应 `DIR12` 下标 `base` 为中心，发 `DIR12[base−1..base+1]` 3 发（`fanHalfMillirad 300` ≈ ±1 档 = 30° 步进） |
| `BEH_MELEE` / `BEH_SHIELD` | STRIKE 进入帧：`if dist10(e, player) ≤ closeRangeTenths + 2` → `damagePlayer(hitMilliSU, ENEMY_HIT)` |
| `BOSS_WARDEN` 环弹 | STRIKE 进入帧：`DIR12` 12 向各 1 发 `fireEnemyBullet`（`ringShots 12`） |
| `BOSS_WEAVER` | P1：`DIR12` 连续 5 向（`base−2..base+2`）；P2：`dist10(e, player) ≤ 30` → `damagePlayer`；P3：同 P1 + `spawnEnemy(enemy.wardenling, source: REINFORCE) × 2`（每阶段一次） |

- **每次进入 STRIKE 重置 `strikeHitDone = false`、`strikeFiredCount = 0`、`strikeStartMs = now`**（在 `nextIntent` 把 `STRIKE` 置为当前意图处做）；离开 STRIKE 不必复位。
- `BEH_VOLLEY` 的三发时刻 = `strikeStartMs + 0 / 180 / 360`（`shotGapMs 180 × j`）→ `S9-A15` 锁这三个时刻。
- **`BEH_CHARGE_SHOT` 预警区**（`strikeRadiusTenths 25`）与 `BEH_CHARGE` 的冲锋线（`WINDUP` 期）**必须可读**（§4.12：`WINDUP` 必有形码；画法归 ART）。

```
checkBossPhase(e, now):
 0  if e.phaseCount <= 1 || !e.alive:  return
 1  th = e.hpMaxMilliSU × (e.phaseCount − e.phaseIdx − 1) div e.phaseCount      # 2 阶段：50%；3 阶段：66.6% / 33.3%
 2  if e.phaseIdx + 1 < e.phaseCount && e.hpMilliSU <= th:                        # ≤ 触发（B-21）
        e.phaseIdx += 1
        e.intent = RECOVER;  e.intentUntilMs = now + BOSS_PHASE_RECOVER_MS(1200)
        e.nextActionAtMs = now;  e.strikeHitDone = true
        if def.archetype == BOSS_WEAVER:  e.resistProfile.byElement = BOSS_WEAVER_PHASE_RESIST[e.phaseIdx]
        fx.enemy.boss.phase;  sfx.enemy.fire
```

- `BOSS_WEAVER_PHASE_RESIST[1..3]` = `{FIRE: IMMUNE}` / `{WATER: IMMUNE}` / `{METAL: IMMUNE}`（§4.8「阶段切换 = 抗性轮换」；P1 是 `phaseIdx 0` → `{FIRE: IMMUNE}`）。
- **回血（`MODF_REGEN`）不会让 Boss 退回上一阶段**：`phaseIdx` 只增、判据是「当前 `hp ≤ th`」的**向下穿越**；`hp` 回到 `th` 以上不再判（没有「回阶段」分支）。

### 5.4 敌弹 `fireEnemyBullet` / `tickBullets` 与 `query(shape, at)`

```
fireEnemyBullet(state, owner, dir, speedTenths, radiusTenths, damageMilliSU, ttlMs?) → bulletId | null:
 0  b = state.bullets 最低空闲槽；if b == null:  evt SPAWN_DENIED{BULLET_CAP};  state.spawnDeniedCount += 1;  return null
 1  id = state.nextBulletId;  state.nextBulletId += 1
 2  b ← {bulletId: id, ownerInstanceId: owner.instanceId, pos: owner.pos, dir,
         speedTenths, radiusTenths, damageMilliSU, ttlMs: ttlMs ?? BULLET_TTL_MS(4000), rem: 0, alive: true}
 3  fx.enemy.bullet.fire;  sfx.enemy.fire
 4  return id

tickBullets(state, dtMs, now):
 for b in state.bullets sorted by bulletId where b.alive:
    b.rem += b.speedTenths × dtMs
    step  = b.rem div 1000;  b.rem = b.rem mod 1000                    # 余数累加（同 S7 §4.9 的 R-12）
    b.pos.x += (b.dir.x × step) div 1000;  b.pos.y += (b.dir.y × step) div 1000
    b.ttlMs −= dtMs
    if b.ttlMs <= 0:  b.alive = false;  continue
    if outOfBounds(b.pos, state.roomBounds):  b.alive = false;  continue
    if dist10(b.pos, player.pos) <= b.radiusTenths + player.radiusTenths:
        damagePlayer(b.damageMilliSU, ENEMY_HIT);  b.alive = false      # 命中即消（不穿人、不弹）
```

| 规则 | 说明 |
|---|---|
| 敌弹归属 | 掉血走 `damagePlayer`（`cause ENEMY_HIT`）→ 玩家护体先吸收（§4.5）；**不经过 `applyHit`**（`HitEvent` 是 S7→敌人 的通道；敌人 → 玩家不走它） |
| 敌弹上限 | `ENEMY_BULLET_CAP 128`；满 → `SPAWN_DENIED{BULLET_CAP}`（不静默，B-16）；同屏 60–120 弹（CN-002 §14）在 128 内 |
| `DIR12[12]`（千分位整数向量） | `0:(1000,0) 1:(866,500) 2:(500,866) 3:(0,1000) 4:(−500,866) 5:(−866,500) 6:(−1000,0) 7:(−866,−500) 8:(−500,−866) 9:(0,−1000) 10:(500,−866) 11:(866,−500)`；`base` = `DIR12` 中与 `e.facing` 主轴最近的一档（0/3/6/9） |
| 玩家位置 | `player.pos` 由 S10 / 工程写（S9 只读）；敌弹不撞敌、不撞地形（`hasBlocker` 只对 S7 的弹体生效） |
| 出界 | `roomBounds` 缺省（0 尺寸）→ 不判出界，只靠 `ttlMs` 回收 |

```
query(shape, at) → int[]:
 0  out = [];  f = casterFacing()                                    # 前向形状的朝向（千分位单位向量）
 1  for e in activeEnemies(state)（instanceId 升序）:
        if hitShape(shape, at, f, e.pos, e.combatRadiusTenths):  out.push(e.instanceId)
 2  return out                                                        # 必为升序（S7 §3.7 / I7）
```

| `HitShape`（S7 §4.9） | 整数包含判定（`rel = e.pos − at`） |
|---|---|
| `CIRCLE{r}` / `GROUND_RING{r}` | `dist10(e.pos, at) ≤ r + e.combatRadiusTenths` |
| `RAY{len, halfW}` | `proj = (f.x×rel.x + f.y×rel.y) div 1000`；`perp = abs(f.x×rel.y − f.y×rel.x) div 1000`；`0 ≤ proj ≤ len` 且 `perp ≤ halfW + e.combatRadiusTenths` |
| `RECT{len, wid}` | 同上 `proj` / `perp`；`0 ≤ proj ≤ len` 且 `perp ≤ wid div 2 + e.combatRadiusTenths` |
| `CELLS{w,h}` | `0 ≤ rel.x ≤ w×10` 且 `0 ≤ rel.y ≤ h×10`（`at` 为左上角；`[占位]` 语义以 S7 §4.9 为准） |

- **只扫活跃敌（≤ 24）**，不扫池空槽；`query` 复杂度 O(活跃敌 × 常数)，在 `world.query ≤ 0.2 ms、每帧 ≤ 18 次`（S7 R-23，归工程）内。
- `query` 是纯读：**不改任何状态**（`casterFacing()` 也纯读 `player.facing`）。

### 5.5 `spawnEnemy(state, enemyId, opts)`（§4.2 的 `SPLIT` / `MODF_ELITE` / `MODF_REINFORCE` 落点）

```
spawnEnemy(state, enemyId, opts) → instanceId | null:
    opts = { hpMilliSU?, pos?, source: "TEMPLATE"|"SPLIT"|"REINFORCE", isElite?: bool, canSplit?: bool }
 0  def = ENEMY_DEFS[enemyId];  if def == null:  S9_NOTE UNKNOWN_ENEMY;  return null
 1  if activeEnemies(state).length >= MAX_ENEMIES_ALIVE(24):  evt SPAWN_DENIED{ALIVE_CAP};  spawnDeniedCount += 1;  return null
 2  slot = state.pool 最低空闲槽（alive == false）；if slot == null:  evt SPAWN_DENIED{POOL_FULL};  spawnDeniedCount += 1;  return null
 3  hp = opts.hpMilliSU ?? def.hpBaseMilliSU
 4  elite = (opts.isElite == true)
    if !elite && 层含 MODF_ELITE && opts.source == "TEMPLATE" && def.eliteEligible
       && state.roomEliteCount < MODF_ELITE.params.count(1):
           elite = true;  state.roomEliteCount += 1
           hp = hp × MODF_ELITE.params.elitePpm(1300) div 1000          # B-18
 5  id = state.nextInstanceId;  state.nextInstanceId += 1
 6  slot ← EnemyRuntime{instanceId: id, enemyId, hpMilliSU: hp, hpMaxMilliSU: hp,
        wardMilliSU: def.wardBaseMilliSU,
        wardUntilMs: (def.wardBaseMilliSU > 0) ? now + WARD_BASE_DUR_MS(3000) : 0,
        resistProfile: def.resistProfile（深拷贝）, pos: opts.pos ?? roomBounds 左下入口,
        facing: dirMilli(axisToward(slot, player.pos)), moveSpeedTenths: def.moveSpeedTenths,
        alive: true, isElite: elite, phaseIdx: 0, phaseCount: def.phaseCount,
        intent: IDLE, intentUntilMs: now, nextActionAtMs: now, statuses: [],
        lastHitAtMs: now − (CHANNEL_REPEAT_WINDOW_MS + 1), hitStreak: 0,
        spawnedAtMs: now, spawnSource: opts.source,
        canSplit: (opts.canSplit ?? (opts.source == "TEMPLATE")) && !def.isBoss,
        frenzyApplied: false, layerEliteApplied: elite, regenAppliedK: 0,
        nextWardAtMs: now + (def.behaviorParams.shieldCycleMs ?? 0), strikeHitDone: true,
        tags: def.tags, dropTableId: def.dropTableId}
 7  state.roomSpawnedCount += 1
 8  evt ENEMY_SPAWNED{instanceId: id, enemyId, isElite: elite, source: opts.source}
    fx.enemy.spawn;  if elite:  fx.enemy.elite
 9  return id
```

| 规则 | 说明 |
|---|---|
| `instanceId` | 由 `nextInstanceId` 单调分配，**复用池槽、不复用 id**（S12/S13 的复现编码靠它） |
| 槽重置 | 第 6 步是**整对象构造**（非字段增量赋值）→ 上一只的 `statuses / hitStreak / ward / intent / phaseIdx / regenAppliedK` 全清（B-16 / A16） |
| `MODF_SPLIT` | 由 `applyHit` 第 12 步调用：`spawnEnemy(e.enemyId, {hpMilliSU: e.hpMaxMilliSU × 500 div 1000, source: SPLIT, canSplit: false, isElite: false})` → 子代 `canSplit false`（不再分裂）、**不继承精英**、不占 `roomEliteCount` |
| `MODF_ELITE` | 只在 `source == TEMPLATE`、`def.eliteEligible`（Boss 恒 false）、`roomEliteCount < 1` 时升格；**每房仅 1 只**（`beginRoom` 置 0）；子代 / 增援 / 已精英不升格 |
| `MODF_REINFORCE` | `beginRoom` 第 4 步追加 1 组（模板末组同类、`count 1`、`delayMs 12000`、`source REINFORCE`）；`canSplit false`（不分裂）、不升精英 |
| 位置 | `opts.pos` 缺省 = `roomBounds` 左下入口（S10 给界）；位置越界按 `clamp` 夹回界内 |
| 命名 | `source ∈ {TEMPLATE, SPLIT, REINFORCE}` 与 `SpawnSource` 枚举逐值一致 |

### 5.6 `waveBudget(layerIdx, roomIdx, isBoss)` 与 `checkTemplate`

```
waveBudget(layerIdx, roomIdx, isBoss) → milliSU:
 0  base = isBoss ? BOSS_HP_BUDGET_MILLISU(900,000) : ROOM_HP_BUDGET_MILLISU(600,000)
 1  t1   = base × LAYER_HP_MULT_PPM[clamp(layerIdx, 0, 2)] div 1000       # [1000, 1250, 1500]
 2  t2   = t1 × (1000 + roomIdx × ROOM_STEP_PPM(100)) div 1000
 3  return t2
```

| `(layerIdx, roomIdx)` | 普通房 `isBoss false` | Boss 房 `isBoss true` |
|---|---|---|
| `(0, 0)` | **600,000** | **900,000** |
| `(0, 1)` / `(1, 0)` | 660,000 / 750,000 | 990,000 / 1,125,000 |
| `(0, 2)` / `(2, 0)` | 720,000 / 900,000 | 1,080,000 / 1,350,000 |
| `(0, 3)` / `(2, 3)` | 780,000 / 1,170,000 | 1,170,000 / 1,755,000 |

```
checkTemplate(state, templateId, roomIdx, isBoss) → {ok, need, budget, reason}:
 0  t = WAVE_TEMPLATES[templateId];  if t == null:  return {ok: false, reason: "UNKNOWN_TEMPLATE"}
 1  need = Σ_{g in t.groups} g.count × ENEMY_DEFS[g.enemyId].hpBaseMilliSU
 2  if 层含 MODF_REINFORCE && t.rank != "BOSS":
        need += REINFORCE_COUNT(1) × ENEMY_DEFS[t.groups[last].enemyId].hpBaseMilliSU
 3  b = waveBudget(state.layerIdx, roomIdx, isBoss)
 4  return {ok: need <= b, need, budget: b, reason: need <= b ? "OK" : "TEMPLATE_OVER_BUDGET"}
```

- 模板 vs 预算（§3.5 表）：`WAVE_MVP_TRASH 435,000 ≤ 600,000`（72.5%）；`WAVE_MVP_ELITE_MIX 288,000 ≤ 750,000`；两张 Boss 模板 `1,125,000 = budget(1,0)`、`1,350,000 = budget(2,0)` 恰等 → **`checkTemplate` 必须用 `≤` 不是 `<`**。
- `MODF_REINFORCE` 加组后：`WAVE_MVP_TRASH` 435,000 + 末组 `enemy.turret` 90,000 = **525,000 ≤ 600,000** ✓；`WAVE_MVP_ELITE_MIX` 288,000 + 末组 `enemy.charger` 60,000 = **348,000 ≤ 750,000** ✓。
- 预算是「HP 预算」不是「DPS 门」：`预算 = 时间目标 × BUDGET_REF_DPS_MILLISU_PER_S(40,000) × BUDGET_DPS_UPTIME_PPM(250) div 1,000,000`（§4.9）→ 房 600,000 / Boss 900,000；S14 的 `ttkProxyMs` 是「单靶 TTK」，两者不是同一个数（§4.10 末段）。

### 5.7 `rollDrop(table, rollSeed, roomSeq, scope, eligible)` 与 `resolve`

```
rollDrop(table, rollSeed, roomSeq, scope, eligible) → DropResult:
 0  seed = mix32(rollSeed XOR DROP_SALT)                                  # DROP_SALT = 0x44524F50
 1  draws = []
 2  for e in table.entries where e.guaranteed:                            # 必出：不吃权重、不占抽数
        d = resolve(e, seed, eligible, guaranteed: true, pity: false);  if d != null:  draws.push(d)
 3  n = table.drawMin + (mix32(seed + STEP) mod (table.drawMax − table.drawMin + 1))    # STEP = LAYER_STEP 0x9E3779B1
 4  rest = [e for e in table.entries where !e.guaranteed]
    totalWeightPpm = Σ_{e in rest} e.weightPpm                            # DT_TRASH_A 1000 / DT_TRASH_B 1000 / DT_BOSS 1250
 5  for i in 0..n−1:
        if rest.isEmpty() || totalWeightPpm <= 0:  break
        seed = mix32(seed + STEP)
        r = seed mod totalWeightPpm
        e = rest 中首个使「Σ_{j ≤ 该} rest[j].weightPpm > r」的条目（前缀和定位）
        d = resolve(e, seed, eligible, guaranteed: false, pity: false);  if d != null:  draws.push(d)
 6  pityTriggered = false
    if table.pityModifier && state.drop.roomsSinceModifier >= DROP_PITY_ROOMS(3)
       && draws 中没有 kind == "MODIFIER":
        pool = eligible["MODIFIER"] ?? []
        if pool.isEmpty():  S9_NOTE DROP_PAYLOAD_UNKNOWN
        else:  draws.push({kind: "MODIFIER", payloadId: pool[seed mod pool.length], count: 1,
                           guaranteed: false, pity: true});  pityTriggered = true
 7  hasMod = ∃ d in draws where d.kind == "MODIFIER"
    state.drop.roomsSinceModifier = hasMod ? 0 : state.drop.roomsSinceModifier + 1     # B-23
    if pityTriggered:  state.drop.lastPityRoomSeq = roomSeq
 8  evt DROP_ROLLED{roomSeq, draws, pityTriggered};  return {roomSeq, draws, pityTriggered}

resolve(e, seed, eligible, guaranteed, pity) → DropDraw | null:
 0  pool = eligible[e.kind] ?? []
    if e.payloadId != null:
        if e.payloadId not in pool:  S9_NOTE DROP_PAYLOAD_UNKNOWN;  return null       # 作废不重抽（B-24）
        id = e.payloadId
    else:
        if pool.isEmpty():  S9_NOTE DROP_PAYLOAD_UNKNOWN;  return null
        id = pool[ mix32(seed + STEP) mod pool.length ]
 1  cnt = e.countMin + (mix32(seed + STEP) mod (e.countMax − e.countMin + 1))
 2  return {kind: e.kind, payloadId: id, count: cnt, guaranteed, pity}
```

- **`totalWeightPpm` 只在「非必出条目」上算**（§3.6 权重口径）；`r ∈ [0, totalWeightPpm)`，前缀和严格 `>` 命中（`r == 前缀和` → 进下一条，避免权重 0 条目被选中）。
- `draws` 长度 = 必出条数（`DT_TRASH_* 0` / `DT_BOSS 3`）+ `n` + `pity(0/1)`；`DT_BOSS` 的 `n = 1..1` → 必出 3 + 1 抽 = 4 个 `DropDraw`（V1 含 `CODEX`）。
- `eligible` 由调用方（S10 / S11）给：`eligible = {RUNE: [runeId…], MODIFIER: [modifierId…], SECRET_FRAGMENT: […], CODEX: […]}`, 全从上游目录读 → **S9 源码不出现任何爻符 / 修饰 / 图鉴常量**（I11）。
- `MODIFIER` 的 `payloadId` 不是「本层词条」（`LayerModifier` 是逐层随机，不进掉落）；它就是 S4 的修饰符 id（`eligible.MODIFIER`）。

### 5.8 复杂度与预算

| 函数 | 复杂度 | 预算 / 依据 |
|---|---|---|
| `tickEnemies` | O(活跃敌 24 + 敌弹 128 + 待发组) | `AI_TICK_BUDGET_US`（提案 1,000 µs/帧 @24 敌；`[占位·待工程实测]`） |
| `tickEnemyAI` | O(1) / 敌 + O(statuses ≤ 6) | 计入上行 |
| `applyHit` | O(1)：≤ 4 乘除 + ≤ 2 事件 | `HIT_RESOLVE_TARGET_US`（提案 20 µs） |
| `applyStatus` / `applyWard` / `applySelfDamage` / `damagePlayer` / `healPlayer` | O(1) | — |
| `query` | O(活跃敌 24)，形状常数 | `world.query ≤ 0.2 ms × ≤ 18 / 帧`（S7 R-23，归工程） |
| `drawLayerModifiers` | O(12) / 次（层首） | 一次性 |
| `rollDrop` | O(entries ≤ 5 + n ≤ 3) / 房 | 一次性 |
| `spawnEnemy` | O(32) 找空闲槽（或空闲栈 O(1)） | `SPAWN_BUDGET_US`（`[占位·待工程实测]`） |
| 内存 | `pool 32 × EnemyRuntime` + `bullets 128` + `events`（每帧 ≤ 24×3 + 1 条） | 静态、无动态分配 |

### 5.9 调用序（**S10 视角**；S9 不调 S10）

1. `beginRun(state, runSeed, scope, bounds)` → `beginLayer(state, 0)`（收 `LAYER_MODS_DRAWN`）
2. 逐房：`beginRoom(state, roomIdx, templateId, isBoss, bounds)` → 每帧 `tickEnemies(state, dtMs, now)` → 收 `ROOM_CLEARED` → `rollDrop(table, rollSeed, roomIdx, scope, eligible)`（`table`：`rank TRASH/ELITE` → `DT_TRASH_A/B`，`rank BOSS` → `DT_BOSS`；**选哪张表由 S10 按模板 `rank` 或自定**）→ 取 `state.events` 分派（工程渲染 / S8 `onRoomClear` / S11 登记）
3. 层末：`beginLayer(state, layerIdx + 1)`；层间整理由 S10 按 `INTERLUDE_TARGET_MS(30,000)` 计时（可跳过）
4. **失真自伤**：S8 发 `DISTORT_TRIGGER` → 同帧调 `S9.onDistortTrigger(trigger)`（§4.4；**同帧**、在 `finishCast` 之后）
5. **死亡**：`PLAYER_DIED` → S10 停止新施放并走结算；S9 的 `tickEnemies` 仍可继续（in-flight cast 照常跑完，§4.5 D-4）
6. `PLAYER_DIED` / 层数走完 → run 结束（`RUN_END` 归 S10）；S9 不再写任何状态

---

## 6. 边界情形（`B-01..B-26`；逐条给结果）

> 原则：**不静默**（有 `S9_NOTE` 或 `SPAWN_DENIED`）、**不复活**（`alive == false` 后只读）、**不欠账**（`while` 补回）、**不重抽**（确定性优先于「给个能用的」）。

| # | 情形 | 处置（结果） | 锁它的断言 / 用例 |
|---|---|---|---|
| **B-01** | `IMMUNE` 命中（五行） | `x = 0` → `applied 0`、`absorbed 0`、`want 0`、`hp` 不变；`ENEMY_DAMAGED` **照发**（`appliedMilliSU 0`）、`fx.enemy.hit` / `sfx` **不发**；**连击仍计次**（`hitStreak += 1`）；不死 | A05 / P08 |
| **B-02** | `IMMUNE` × `PHASELESS` | 折半：`1000 + ((0 − 1000) × 500) div 1000 = 500`；带 `MODF_VOID_WARD(750)` → `250`；**永不为 0** | A05 / P08 |
| **B-03** | `damageType` 不在 6 值 | 按 `NORMAL 1000` 处理（**不折半**）+ `S9_NOTE UNKNOWN_DAMAGE_TYPE` | A14 / P08 |
| **B-04** | `targetId` 非法 | `0` 或 `null` → `S9_NOTE BAD_TARGET`；不存在的 id / 已死 → 静默 no-op（无事件、不计数） | A14 / P19 |
| **B-05** | `hit.milliSU ≤ 0` | no-op（不计连击、不发事件、不发 `fx`） | A14 |
| **B-06** | 词条池耗尽（`avail` 空） | `n = min(n, avail.length)`（→ 0）；`LAYER_MODS_DRAWN{ids: []}` 照发、`layerMods []`；**不报错**。3 层 ≤ 9 < 12 → 只有手改 `usedModIds` 才会耗尽 | A03（夹具含 0 条行）/ A14 |
| **B-07** | `usedModIds` 含未知 id / 重复 / 池外 id | 只在 `catalog` 成员上过滤（未知 id 不参与抽取）；`usedModIds` 原样保留、不清理 | A03 |
| **B-08** | `layerIdx` 越界（< 0 或 > 2） | `S9_NOTE LAYER_OUT_OF_RANGE`；`drawLayerModifiers` 返 `[]`；`beginLayer` 返 false 且**不改 `state.layerIdx`** | A14 |
| **B-09** | `MODF_REGEN` 边界 | 满血不回（`regenAppliedK` 照前进，`while` 不欠账）；回血夹在 `hpMax`；`alive false` 不在 `activeEnemies` → 不受理；**Boss 回血不倒退阶段**（`phaseIdx` 只增）。例 `enemy.charger 60,000` → 每 1 s `+1,200` | A15 / P10 |
| **B-10** | `applyWard` 参数边界 | 正 `delta` 且 `durMs ≤ 0` → 忽略 + `S9_NOTE BAD_WARD_DUR`；`delta == 0` → no-op；负 `delta` 夹紧 ≥ 0、**不刷 / 不缩** `wardUntilMs`（`10,000 − 3,000 → 7,000`；`1,000 − 3,000 → 0`） | A14 / P15 |
| **B-11** | 护体到期边界 | `now == wardUntilMs` → **已过期**（`now ≥ wardUntilMs → 0`）；正 `delta` 夹 `WARD_CAP 300,000` | A14 |
| **B-12** | 自伤低血线 | `hp 2,000` → `newHp = max(1, 2,000 − 8,000) = 1`、`actualLoss 1,999`、`floorHit true`；`hp 1` → `newHp 1`、`actualLoss 0`、`floorHit true`；`hpMax 1` → `raw = max(1, 0) = 1` | A06 / P16 |
| **B-13** | 自伤护体足额 | `ward 20,000 ≥ raw 8,000` → `absorbed 8,000`、`want 0`、`hp` 不变、`actualLoss 0`、`floorHit false`；护体减 8,000 | A06 / P15 |
| **B-14** | 自伤与「减疗 / 无敌帧 / 死亡」 | 与 `MODF_ANTIHEAL` **无关**；不吃 `iframeUntilMs`（恒 0）；`player.alive == false` → `onDistortTrigger` / `applySelfDamage` **no-op**（否则 `max(1, …)` 会「复活」） | A06 / P16 |
| **B-15** | 玩家死亡后 | `damagePlayer` / `healPlayer` no-op（`!alive`）；`applyHit` **仍结算**（in-flight cast 照常跑完，D-4）；`beginCast` 由 S7 自拒 `DEAD`；`PLAYER_DIED` 恰一次（`hp == 0 && alive` 才置 `alive false`） | A06 / P16 |
| **B-16** | 上限 / 池满 | 第 25 只活跃 → `SPAWN_DENIED{ALIVE_CAP}`；池 32 满 → `POOL_FULL`（仅「活跃 < 24 且池满」才见，正常不可达）；第 129 发敌弹 → `BULLET_CAP`；`spawnDeniedCount` 单调 +1、**不静默丢**；`roomSpawnedCount` 只记成功；`roomSpawnedCount == 0` 时**不发 `ROOM_CLEARED`** | A09 / P18 |
| **B-17** | `MODF_SPLIT` 子代边界 | `canSplit false`（不再分裂，防无限）；`isElite false`；不占 `roomEliteCount`；踩 `ALIVE_CAP` / `POOL_FULL` → 不入场（`SPAWN_DENIED`，**不递归重试**）；`hpMilliSU = hpMax × 500 div 1000`（`turret 90,000 → 45,000`） | A15 / P11 |
| **B-18** | `MODF_ELITE` 每房 1 只 | `beginRoom` 置 `roomEliteCount 0`；Boss（`eliteEligible false`）/ 子代 / 增援 / 已精英不再升格；用掉 1 只后其余不升格；`hp = hpBase × 1300 div 1000`（`charger 60,000 → 78,000`、`turret 90,000 → 117,000`） | A15 / P11 |
| **B-19** | `MODF_CHANNEL_WEAK` 窗口边界 | `now − lastHitAtMs == 500` → **仍计连击**（`≤`）；`501` → 新 `hitStreak = 1`；`TICK` / `BURST` 不计、也**不重置** `lastHitAtMs`；`k` 表 `1000 / 850 / 700 / 550 / 400`（第 5 击起钉 400）；换目标各自计 | A15 / P09 |
| **B-20** | `MODF_REFLECT` 取整 / 致死 | `reflect = covered × 100 div 1000` floor → `covered < 10` → 0（不反）；`covered == 0` → 不反；反伤吃玩家护体、**可致死**（`cause REFLECT`） | A15 / P10 |
| **B-21** | Boss 阶段阈值 | `hp == th` → 触发（`≤`）；`phaseCount 1` → 无阈值恒不切；一击把 hp 打到 0 → `applyHit` 先置 `alive false` → `checkBossPhase` 早退（**死人不切阶段**） | A15 / P19 |
| **B-22** | 模板超预算 | `S9_NOTE TEMPLATE_OVER_BUDGET` + `beginRoom` 返 false：**一只都不生成**（不半开）；`checkTemplate` 与 `beginRoom` 用同一 `need`（含 `REINFORCE` 加组） | A14 / P13 |
| **B-23** | 掉落保底边界 | `roomsSinceModifier == 2` 的这次 `rollDrop` **不出保底**（本次后变 3 → 第 4 房才触发）；`≥ 3` 且 draws 无 `MODIFIER` → 出 1 枚 `pity: true`；`DT_BOSS` `pityModifier false` → 不触发（必出 1 枚 `MODIFIER` 自己把计数清 0） | A08 / P12 |
| **B-24** | `payloadId` 未知 / `eligible` 空 | `SKIPPED` + `S9_NOTE DROP_PAYLOAD_UNKNOWN`，**该抽作废不重抽**（不改变 `n`、不挪 `seed`）；保底池空 → 不出保底、`pityTriggered false` | A08 / P12 |
| **B-25** | `MODF_FRENZY` / `MODF_REINFORCE` 边界 | `FRENZY`：`now − spawnedAtMs ≥ 20000` 且 `!frenzyApplied` → 置 `true` 一次；**只改移速**（×1300 div 1000），不改读条 / 出手时长；与 `SLOW` 叠时顺序固定 `slow → frenzy`（两个 `div 1000`）。`REINFORCE`：每房 1 组、`beginRoom` 一次性挂 `pendingGroups`、`BOSS` 模板不加、S10 无需再调 | A15 / P11 |
| **B-26** | `BIND` / `SLOW` 对意图 | `BIND` 打断 `WINDUP` → 立刻 `RECOVER`（完整破绽）；`STRIKE`（冲刺中）被打 `BIND` → 停在原地转 `IDLE`，到期后从 `IDLE` 重开环；`SLOW` 对 `BEH_TURRET`（`moveSpeedTenths 0`）**无效**；`SLOW` 下限 `200`（最多 −80%）；`BIND` 对 `STRIKE` 已发出的敌弹**不回收** | A15 / P09 |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 不成立时 |
|---|---|---|
| **S1 v0.3** | 六属性枚举与属性名（`WOOD / FIRE / EARTH / METAL / WATER`）；`totalCost`、`overloaded = totalCost ≥ 10`、`overloadStunMs 1200` | 不改；只作 §4.10 换算表的输入 |
| **S2 v0.5** | `damageType` / `PHASELESS` 语义；`finalCooldownMs` 与 `chargeModPct` | S9 不重算 S2 任何判定（I3）；`applyHit` 前后 S2 快照必须相等 |
| **S3 v0.4** | 相激 5 对撞名（`CLASH_*`）与生 tag 5 个（**只作文字引用 / 互动点**，S9 不重算） | 不改 |
| **S4 v0.3** | 修饰 id 列表（`eligible.MODIFIER` 由 S10/S11 传入；S9 不硬编码） | 缺 → `DROP_PAYLOAD_UNKNOWN`、`SKIPPED` |
| **S5 v0.3** | `TECH_VOID.hitBaseMilliSU 1000`（只读，§4.9 的量锚注）；`params` 键命名口径 | 缺 → 用兜底 1000（不改 S5） |
| **S7 v0.2** | `HitEvent{segIndex, shotSub, targetId, at, milliSU, damageType, channel, order}`；`StatusApply.kind` 6 值；`DamageType` 6 值；`HitShape` 5 种；`CombatWorld` 12 方法；`HIT_REPEAT_GUARD_MS 200`；`world.query ≤ 0.2 ms × 18 /帧` | 未知 `damageType` → NORMAL；`targetId 0` → `BAD_TARGET`；**不擅改 S7** |
| **S8 v0.2** | `DISTORT_TRIGGER{kind, amount, ms, entropyBefore}`；`mix32`（§5.3 原文）；`ENTROPY_*` 只读 | 非 `SELF_HURT` → `DISTORT_KIND_UNSUPPORTED`（MVP 只做 `SELF_HURT`） |
| **S14 v0.2** | `ANCHOR_BASE_MICROSU 8,000,000` / `ANCHOR_TOL_PPM 200` / 量锚 4 势字面锚 / `dpsProxyMilliSUPerSec`、`ttkProxyMs` 的定义式 | 不改；不一致 → 附录 C |
| **CN-002 v2.5** | §3.2 单局循环、§4.4 反抗性、§8.1 G4/G5、§8.2、§13.1 / §13.3、§14、§16.1 S9 行 | 冲突 → 附录 C |

### 7.2 输出（给谁）

| 给谁 | 给什么 | 形式 |
|---|---|---|
| **S10** | `beginRun / beginLayer / beginRoom / tickEnemies / rollDrop / onDistortTrigger / waveBudget / checkTemplate`；`EnemyDirectorState`（S10 的 run 容器持有）；`S9Evt` 流（`ROOM_CLEARED` / `PLAYER_DIED` / `ENEMY_DIED` / `DROP_ROLLED` / `LAYER_MODS_DRAWN` / `SPAWN_DENIED` / `S9_NOTE`） | 纯函数 + 状态写者（`state` 由 S10 传进传出） |
| **S11** | `DropResult{roomSeq, draws[{kind, payloadId, count, guaranteed, pity}], pityTriggered}`；`EnemyDef.enemyId`（图鉴条目 `payloadId` 引用）；`modifierId`（图鉴） | 只读引用；**S9 不定义图鉴逻辑 / 初现登记** |
| **S14** | `TTK_PROXY_HP_MILLISU = 80000`；`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`；`DISTORT_SELF_DMG_LETHAL = false`；`deniedPpm` 口径 + `DENY_MIN_PPM 150 / DENY_AVG_PPM 300 / DENY_LAYERS_MIN 2`；`RESIST_BAND_PPM[4]`；`MAX_ENEMIES_ALIVE 24 / ENEMY_BULLET_CAP 128`；预算与层倍率；时间目标；回复 % | 锚点 / 指标定义（S14 不改结构） |
| **工程** | `CombatWorld` 12 方法实现（§7.6）；`fxEvent` 6 个 / `sfxEvent` 3 个 ID；`tickEnemies(state, dtMs, now)`；池 `pool[32]` / `bullets[128]`；HUD 读字段（`hpMilliSU / hpMaxMilliSU / phaseIdx / phaseCount / enemyId / isElite / intent / intentUntilMs`） | 直接调用 + 事件队列 |
| **S12 / S13** | `EnemyDirectorState` 可序列化字段清单 = §3.2 全字段（`pool` 只序列化 `alive` 槽、`events` 不序列化、`pendingGroups` 序列化 `{enemyId, count, atMs, isElite, source}`） | 字段清单；**不定义编码格式** |

### 7.3 不变量（跨系统，**I1–I12**）

| # | 不变量 | 可测 |
|---|---|---|
| **I1** | **只读上游**：S9 不写 S1–S8 与 S14 的任何状态 / 文件；运行前后其 `.tres` 与源码 `sha256` 不变 | A11 |
| **I2** | **全整数 / 无浮点 / 无 `rand`**：`mix32` 是唯一混洗；`div` 一律 floor；同输入两次跑逐值相等 | A11 / A16 |
| **I3** | **`applyHit` 不改 S2 判定**：`tier / mainState / pPermille / 法相名 / finalCooldownMs` 在 `applyHit` 前后相等；S9 源码不出现这些字段的赋值 | A02 |
| **I4** | **系数链次序固定**：`档位 → 池序词条（属性词条 → 通用词条）→ 状态 vulnBonus → 无相折半 → clamp[0, 2000]`；每步 `div 1000` floor | A01 / A03 |
| **I5** | **`PHASELESS` 只折半**：五行属性词条 `MODF_RESIST / MODF_VULN` 不对它生效；不吃 `SHRED / VULN` 状态；`IMMUNE → 500`（带 `VOID_WARD → 250`），**永不为 0** | A05 |
| **I6** | **词条集合律**：每层 1–3 条、同层不重复、跨层不重复（`usedModIds`）；`POOL_MVP ⊂ POOL_V1` 保序 4 条；`LAYER_MODS_DRAWN` 每层恰一次 | A03 / A13 |
| **I7** | **`instanceId` 单调不复用；`query` 升序**且只含 `alive`；`CASTER_ID = 0` 且 `targetId ≥ 1` | A10 |
| **I8** | **一次死亡恰一次 `ENEMY_DIED`**；`alive == false` 后所有写入 no-op（除已发事件）；`PLAYER_DIED` 恰一次 | A06 / A09 |
| **I9** | **自伤不致死**：`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`、`hp' = max(1, hp − want)`、`PLAYER_DIED.cause ≠ SELF_HURT` | A06 |
| **I10** | **预算非降**：`layerIdx ↑` 或 `roomIdx ↑` → `waveBudget` 不减；`Σhp ≤ waveBudget` 才能实例化（`checkTemplate.ok` ⟺ `beginRoom` 可开） | A14 |
| **I11** | **掉落结构**：`draws.length = 必出数 + n + pity`；`n ∈ [drawMin, drawMax]`；保底仅当 `roomsSinceModifier ≥ 3` 且无 `MODIFIER`；S9 源码**不出现爻符 / 修饰 id 字面量** | A08 |
| **I12** | **池复用全字段重置**：复用槽的 `instanceId` 新、`statuses / hitStreak / ward / intent / phaseIdx / regenAppliedK / strikeHitDone` 全清 → 重跑 byte-equal | A16 |

### 7.4 性能 / 确定性

| 项 | 规则 |
|---|---|
| 帧预算 | `tickEnemies` ≤ `AI_TICK_BUDGET_US`（提案 1,000 µs / 帧 @24 敌；`[占位·待工程实测]`）；`applyHit` ≤ `HIT_RESOLVE_TARGET_US`（提案 20 µs） |
| `world.query` 预算 | **归工程**：单次 ≤ 0.2 ms、每帧 ≤ 18 次（S7 R-23）；S9 的 `query` 只扫活跃敌（≤ 24）→ 常数 |
| 确定性输入 | 只依赖 `(state 内容, dtMs, now)`；`now` 由 `CombatWorld.now()` 单调供（同帧一致）；**不读墙钟、不读随机数** |
| 顺序 | `activeEnemies` 按 `instanceId` 升序；`bullets` 按 `bulletId` 升序；`pendingGroups` 按 `atMs` 升序、同刻入列序 |
| 整数安全 | 全部 `int32` 以内：`hpMax × amountPct` 例 `100,000 × 15 = 1,500,000`；`hpMax × (phaseCount−…)` 例 `1,350,000 × 2 = 2,700,000`；`speedTenths × dtMs` 例 `60 × 50 = 3,000`；`covered × 100` 例 `90,000 × 100 = 9,000,000`；`mix32` 全 `uint32`（S8 §5.3） |
| 帧率无关 | 位移 / 弹步进按 `dtMs` 比例算（余数法不丢速度）；回血用 `while` 补拍 → 不同 `dtMs` 序列下同一时刻的累计结果相等（除 `floor` 边界，A16 只锁 `dtMs = 16` 固定序列） |

### 7.5 文件落点建议（**只建议，不强制**）

| 项 | 建议路径 |
|---|---|
| 敌人定义 | `res://data/enemies/enemy_defs.tres`（`EnemyDef[]`，按 `enemyId` 排序） |
| 层词条目录 | `res://data/enemies/layer_modifiers.tres`（`LayerModifier[]` = `POOL_V1`，按 `POOL_V1` 池序） |
| 波次模板 | `res://data/enemies/wave_templates.tres`（`WaveTemplate[]`，按 `templateId` 排序） |
| 掉落表 | `res://data/enemies/drop_tables.tres`（`DropTable[]`，按 `dropTableId` 排序） |
| 实现 | `res://src/combat/combat_world_s9.gd`（`CombatWorld` 12 方法 + `tickEnemies` + 纯函数）、`res://src/combat/enemy_ai_s9.gd`、`res://src/combat/drop_roll_s9.gd`、`res://src/combat/layer_mod_draw_s9.gd` |
| 配置常量 | `res://src/combat/s9_constants.gd`（§3.10 那张表逐键；`S9_KEY_SET` 文本键走 locale 文件 `res://data/locale/s9_*.json`） |

### 7.6 接口清单（**给工程 / S10 的签名**）

```
# 生命周期（S10 调）
beginRun(state: EnemyDirectorState, runSeed: int, scope: String, bounds: RectTenths) -> void
beginLayer(state: EnemyDirectorState, layerIdx: int) -> bool
beginRoom(state: EnemyDirectorState, roomIdx: int, templateId: String, isBoss: bool, bounds: RectTenths) -> bool
tickEnemies(state: EnemyDirectorState, dtMs: int, now: int) -> void
rollDrop(table: DropTable, rollSeed: int, roomSeq: int, scope: String, eligible: Dictionary) -> DropResult
onDistortTrigger(trigger: DistortTrigger) -> SelfDamageResult
waveBudget(layerIdx: int, roomIdx: int, isBoss: bool) -> int
checkTemplate(state: EnemyDirectorState, templateId: String, roomIdx: int, isBoss: bool) -> Dictionary

# 纯函数（可单测）
drawLayerModifiers(runSeed: int, layerIdx: int, usedModIds: String[], scope: String) -> LayerModifier[]
damageFactorPpm(e: EnemyRuntime, damageType: String) -> int
deniedPpm(layerIdx: int, prevBestDpsProxyMilliSUPerSec: int, dpsBefore: int, dpsAfter: int) -> int
applySelfDamage(player: PlayerState, amountPct: int) -> SelfDamageResult
damagePlayer(player: PlayerState, rawMilliSU: int, cause: String) -> int
healPlayer(player: PlayerState, rawHeal: int, cause: String) -> int

# CombatWorld（S7 §3.7 的 12 方法，S9 实现）
now() -> int
casterPos() -> Vec2i
casterFacing() -> Vec2i
casterAlive() -> bool
query(shape: HitShape, at: Vec2i) -> int[]           # 升序；只含 alive
applyHit(targetId: int, hit: HitEvent) -> void
applyStatus(targetId: int, status: StatusApply) -> void
applyWard(targetId: int, deltaMilliSU: int, durMs: int) -> void
spawnArea(area: AreaSpec) -> int                     # S9 侧：转交工程（区域落地 / 视觉）；S9 只记账 areaId
bindToken(scope: String, at: Vec2i, token: TokenSpec) -> void   # TARGET → 施 status BIND；ZONE/CELL → 转交工程
grantBuff(buff: BuffSpec) -> void                    # 归 S7/工程（玩家 buff）；S9 仅转发
hasBlocker(at: Vec2i) -> bool                        # 查 S7 的 BLOCKER 区（截流 / 土堤）；S9 只读区表
```

---

## 8. 验收标准（可自动化）

### 8.1 断言清单（**16 条** `S9-A01..A16`）

| ID | 断言 | 类型 |
|---|---|---|
| **S9-A01** | **抗性 4 档 × 6 属性覆盖齐全**：`RESIST_BAND_PPM` 4 值逐值 `1300 / 1000 / 600 / 0`；逐敌人（MVP 4 + 1.0 4 + Boss 3）6 列全有值（`byElement` 缺省回退 `generalBand`）；档位 ↔ 系数映射**只在 §3.3 一处**（无第二张大表）；`PHASELESS` 折半全表 4 行 × 2 列逐值 `1150 / 1225 / 1000 / 1000 / 800 / 700 / 500 / 250` | 穷举 / 夹具 |
| **S9-A02** | **抗性不改 S2 判定**：对 (任一敌人 × 任一 `damageType` × 任一 `layerMods`) 用 S2 façade 取快照 `{tier, mainState, pPermille, 法相名, finalCooldownMs}` → 调 `applyHit` → 再取：**五项逐项相等**；源码 lint：S9 无 `pPermille` / `tier` / `mainState` 赋值、不调 S2 写者 | 单测 + lint |
| **S9-A03** | **词条抽取确定性**：夹具 A（3 `runSeed` × 3 层 = 9 行）与夹具 B（3 行）**逐值**；`n ∈ [1,3]` 且 `n ≤ avail.length`；同层 `ids` 无重复；跨层 `usedModIds` 无重复；同输入二次调用逐值相等；耗尽 → `n` 夹 0 且 `LAYER_MODS_DRAWN{ids: []}`；`layerIdx` 越界 → `[]` | 夹具 |
| **S9-A04** | **`deniedPpm` 可测口径**：按 §4.6.2 公式、以 S14 `dpsProxyMilliSUPerSec` 重算 → 实算例 `40,000 → 20,000 ⇒ 500 ≥ 150`、`hasAlternative true`；**只有 `DENY` 类 4 条计入**；`deniedPpm == 0` 的单层**不判违规**（记 info）；常量 `DENY_MIN_PPM 150` / `DENY_AVG_PPM 300` / `DENY_LAYERS_MIN 2`、`hasAlternativeRatePpm ≥ 500` 在表 | 用例（读 S14 指标） |
| **S9-A05** | **`PHASELESS` 不被常规抗性挡、可被词条抑制**：`IMMUNE × PHASELESS = 500`（带 `MODF_VOID_WARD` → `250`）；`TOUGH → 800 / 700`；`RESIST{attrs} / VULN{attrs}` 对 `PHASELESS` 恒 `1000`（不生效）；`SHRED / VULN` 状态对 `PHASELESS` 不生效；`MODF_TOUGH` 对它生效（850）→ **折半后永不为 0** | 夹具 |
| **S9-A06** | **自伤裁定**：§4.4 的 7 行夹具逐值（`raw / absorbed / want / 新 hp / actualLoss / floorHit`）；`amount ∈ [1,100]` 穷举 → `hp' ≥ 1` 恒成立、`PLAYER_DIED.cause ≠ SELF_HURT`；`player.alive == false` → no-op（不复活）；`floorHit == (newHp == 1 && want > actualLoss)` | 夹具 + 穷举 |
| **S9-A07** | **TTK 基准与 S14 锚点一致**：`TTK_PROXY_HP_MILLISU == 80000`；§4.10 五行换算逐值 `dpsProxy 32,000 / 40,000 / 48,000 / 34,285 / 57,142 → ttkProxyMs 2,500 / 2,000 / 1,666 / 2,333 / 1,400`；`stubWorld(hp) == 80000`；`ANCHOR_BASE_MICROSU 8,000,000` 与 S14 字面相等；`80,000 mSU ÷ 8.0 SU/念 = 10 念` | 用例 |
| **S9-A08** | **掉落与保底**：抽数 ∈ 表界（`DT_TRASH_A 1..2` / `DT_TRASH_B 1..3` / `DT_BOSS 1..1`）；`DT_BOSS` 必出 3 条（`RUNE 2–3` + `MODIFIER 1` + `CODEX 1`）+ 1 抽 + 0 保底 = 4 `DropDraw`；`roomsSinceModifier` 走 `0→1→2→3→0` 且 `≥3` 才触发（`pity: true`）；同 seed 两次逐值相等；`payloadId` 未知 → `SKIPPED` 不重抽；`DT_BOSS.pityModifier == false` | 用例 |
| **S9-A09** | **上限 / 池化**：第 25 只活跃 → `SPAWN_DENIED{ALIVE_CAP}`；池满 → `POOL_FULL`；第 129 发敌弹 → `BULLET_CAP`；`spawnDeniedCount` 每次 +1（**不静默**）；`ENEMY_POOL_CAP 32 ≥ MAX_ENEMIES_ALIVE 24`；`roomSpawnedCount == 0` 不发 `ROOM_CLEARED` | 用例 |
| **S9-A10** | **`CombatWorld` 闭合**：§7.6 的 12 个方法签名齐全（`now / casterPos / casterFacing / casterAlive / query / applyHit / applyStatus / applyWard / spawnArea / bindToken / grantBuff / hasBlocker`）；`query` 返回**升序**、只含 `alive`、5 形状各 1 夹具通过；`CASTER_ID == 0` 且 `targetId ≥ 1`；空 `state` 下 `query → []` 不抛 | 接口 lint + 夹具 |
| **S9-A11** | **只读上游**：运行前后 S1–S8 / S14 的 `.tres` 与源码 `sha256` 不变；写句柄只出现 `EnemyDirectorState` / `PlayerState` 与 `data/enemies/`；S9 源码不赋值 `RunState` / `CastRuntime` / `ResolvedSpell` | 架构 lint |
| **S9-A12** | **行为不依赖 UI**：`tickEnemies` / `applyHit` 在 headless（无 `Node`、`fxEvent` 消费者为空）与带 UI 两种环境下输出逐值相等；S9 源码不 `extends Node` / 不 `get_tree()` / 不读屏幕；`fxEvent` / `sfxEvent` 只是字符串 ID；`intent` 只在 `state` 内 | lint + 回归 |
| **S9-A13** | **词条目录**：12 条 `modifierId` 唯一；类别计数 **`DENY 4`（`RESIST / CHANNEL_WEAK / TOUGH / VOID_WARD`）/ `STEER 1`（`VULN`）/ `PRESSURE 7`**；`params` 键 ↔ §4.7 表一一对应、无未知键；`POOL_MVP` ⊂ `POOL_V1` 且保序 4 条；`scope` 标注 `MVP 4 / V1 12` | lint |
| **S9-A14** | **健壮性 / 缺省**：未知 `damageType` → `NORMAL 1000` + NOTE（不折半）；`targetId 0 / null` → `BAD_TARGET`；`milliSU ≤ 0` → no-op；正 ward 且 `durMs ≤ 0` → 忽略 + `BAD_WARD_DUR`；`layerIdx` 越界 → `[]` 且不改 `layerIdx`；`damageFactorPpm` 夹在 `[0, 2000]`；`checkTemplate` 与 `beginRoom` 判据同式 | 用例 |
| **S9-A15** | **词条语义逐条（12 条）**：`RESIST 500`；`VULN 1300`；`CHANNEL_WEAK k 表 1000/850/700/550/400`；`REFLECT 100‰ × covered`；`REGEN 20‰/s`（`charger 60,000 → +1,200`）；`FRENZY 20,000 ms 后 ×1300`；`SPLIT 1 只 / hp 500‰`；`TOUGH 850`；`VOID_WARD 750`；`ANTIHEAL 50%`；`REINFORCE 1 组`；`ELITE 1300 / 1 只` | 夹具 |
| **S9-A16** | **池化确定性**：复用同一槽两次 → `instanceId` 不同、`statuses / hitStreak / ward / intent / phaseIdx / regenAppliedK / strikeHitDone / strikeFiredCount` 全清；同 `runSeed` + 同 `dtMs` 序列双跑 → `events` 序列逐值相等（byte-equal） | 回归 |

### 8.2 可执行用例（`P01–P20`；**P14–P16 = 自伤夹具**）

| # | 输入 | 期望 |
|---|---|---|
| **P01** | 扫 11 个 `EnemyDef` 的 `resistProfile` 6 列 | 6 列全有值；`enemy.turret.generalBand TOUGH` → 五行 600；`enemy.wardenling.byElement.METAL TOUGH` → 金 600 / 其余 1000；`enemy.rammer.byElement.WATER VULN` → 水 1300 |
| **P02** | `damageFactorPpm` 4 档 × 无相（500 / 750） | `1150 / 1225 / 1000 / 1000 / 800 / 700 / 500 / 250`（§4.1 表逐值） |
| **P03** | §4.1 叠加夹具 8 行（火 命中 `NORMAL`） | `1000 / 500 / 1300 / 650 / 850 / 425 / 925 / 755` |
| **P04** | 任一 (敌人, `damageType`, `layerMods`) → S2 快照 → `applyHit` → 快照 | S2 五字段逐项相等；无 S2 写调用（记录调用白名单） |
| **P05** | `drawLayerModifiers(20261223 / 1 / 0, 层 0..2, used, "V1")` | §4.6 夹具 A 9 行逐值（`20261223: [CHANNEL_WEAK] [VOID_WARD, REFLECT, REGEN] [ANTIHEAL, ELITE, REINFORCE]` 等） |
| **P06** | 同上 `scope "MVP"`（层 0） | 夹具 B 3 行逐值（`20261223: [CHANNEL_WEAK]`；`1: [VULN{火}, CHANNEL_WEAK, REGEN]`；`0: [REGEN, VULN{金}, RESIST{金}]`） |
| **P07** | `deniedPpm` 实算例 + 反例 | `40,000 → 20,000 ⇒ 500 ≥ 150`、`hasAlternative true`；`runSeed 20261223` 三层纯压力/导向 → `deniedPpm 0`，**单层 0 不违规**、均值得 CONCERNS（统计目标） |
| **P08** | `PHASELESS` 对 `IMMUNE` / `TOUGH` / 带 `VOID_WARD` / 五行词条 | `500 / 800 / 250 / 700`；`MODF_RESIST{金}` 对 `PHASELESS` 恒 1000；未知 `damageType` → 1000 + NOTE |
| **P09** | `MODF_CHANNEL_WEAK`：k = 1..6；窗口 500 vs 501；`TICK` 混入 | `1000 / 850 / 700 / 550 / 400 / 400`；`now−lastHit == 500` 仍计、`501` 重置为 1；`TICK / BURST` 不改 `hitStreak` 与 `lastHitAtMs` |
| **P10** | `MODF_REFLECT` / `REFLECT` 取整 / `REGEN` / `FRENZY` | `covered 1,000` → 反伤 100（玩家护体先吃）；`covered 9` → 0；`charger 60,000` 每 1 s +1,200（不超 `hpMax`）；`now − spawnedAtMs ≥ 20000` → `frenzyApplied true`、`moveSpeed 38 → 49`（`38 × 1300 div 1000`） |
| **P11** | `MODF_SPLIT` / `MODF_ELITE` / `MODF_REINFORCE` | `turret 90,000 → 子代 45,000`、`canSplit false`、`isElite false`；`charger 60,000 → 78,000`（精英）且本房仅 1 只；`WAVE_MVP_TRASH` + 增援 → `need 525,000 ≤ 600,000` |
| **P12** | `rollDrop`（`DT_TRASH_A` 已知 seed；保底链 4 次；`DT_BOSS`） | 抽数 `1..2`；前 3 次无 `MODIFIER` → 第 4 次 `pityTriggered true` 且含 `pity: true` 一枚；`DT_BOSS` draws = 必出 3 + 抽 1；同 seed 双跑逐值相等 |
| **P13** | `waveBudget` 表 + 超预算模板 | `600,000 / 900,000 / 660,000 / 750,000 / 780,000 / 1,170,000 / 1,350,000` 逐值；`need = 900,001` → `TEMPLATE_OVER_BUDGET` + `beginRoom false` + **0 生成** |
| **P14** | **自伤 8% / 15%**：`hpMax 100,000, hp 100,000, ward 0` | 8 → `raw 8,000`、`hp 92,000`、`actualLoss 8,000`、`floorHit false`；15 → `raw 15,000`、`hp 85,000` |
| **P15** | **自伤 × 护体**：`ward 5,000, hp 50,000` / `ward 20,000, hp 100,000` | 前者 `absorbed 5,000`、`want 3,000`、`hp 47,000`；后者 `absorbed 8,000`、`hp 100,000`、`actualLoss 0` |
| **P16** | **自伤底 / 死亡守卫**：`hp 2,000` / `hp 1` / `hpMax 1, hp 5` / `alive false` / `amount 0` | `hp 1, actualLoss 1,999, floorHit true`；`hp 1, actualLoss 0, floorHit true`；`raw 1 → hp 4`；`alive false` → no-op（**不复活**）；`amount 0` → no-op |
| **P17** | TTK 五行（§4.10 表） | `dpsProxy 32,000 / 40,000 / 48,000 / 34,285 / 57,142 → 2,500 / 2,000 / 1,666 / 2,333 / 1,400` ms |
| **P18** | 上限：活跃 24 → 25；敌弹 128 → 129；构造池满 | `SPAWN_DENIED{ALIVE_CAP}` / `{BULLET_CAP}` / `{POOL_FULL}`；`spawnDeniedCount` 逐次 +1；`activeEnemies` 仍 24 / 128 |
| **P19** | `query` 5 形状各 1（敌人乱序生成、含 1 只死敌、3 个空槽） | 返回**升序** id 列；不含死敌 / 空槽；`CIRCLE{r}` 在 `dist10 == r + radius` 计入；`RAY` 背向目标不计 |
| **P20** | 双跑：同 `runSeed` + 同 `dtMs` 序列（`beginRun → beginLayer → beginRoom → tick × N → rollDrop`） | `events` 序列逐值相等（byte-equal）；S1–S8 / S14 文件 hash 不变；`instanceId` 从 1 连续 |

### 8.3 占位数值清单（S9 自持）

| 项 | 现状 | 谁定 |
|---|---|---|
| `RESIST_BAND_PPM[4]`（1300 / 1000 / 600 / 0） | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| `MAX_ENEMIES_ALIVE 24` / `ENEMY_POOL_CAP 32` / `ENEMY_BULLET_CAP 128` | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| 敌 HP（`enemy.*` 8 条 + `boss.*` 3 条） | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| `behaviorParams` 全表（射程 / 前摇 / `hitMilliSU` / `bulletMilliSU` / `shieldMilliSU`） | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| `POOL_V1` 12 条 `params`（`resistDownPct` 等） | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| `DENY_MIN_PPM 150` / `DENY_AVG_PPM 300` / `DENY_LAYERS_MIN 2` | `[初始锚点·待试玩标定]` | S9 + S14 |
| `PLAYER_HP_MAX_BASE_MILLISU 100,000` / `HEAL_ROOM_CLEAR_PCT 5` / `HEAL_LAYER_START_PCT 20` | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| `ROOM_HP_BUDGET_MILLISU 600,000` / `BOSS_HP_BUDGET_MILLISU 900,000` / `LAYER_HP_MULT_PPM` / `ROOM_STEP_PPM 100` | `[初始锚点·待试玩标定]` | S9 + S14 |
| `ROOM_TARGET_MS 60,000` / `BOSS_TARGET_MS 90,000` / `INTERLUDE_TARGET_MS 30,000` | `[初始锚点·待试玩标定]` | S9 + S10 |
| `DROP_PITY_ROOMS 3` / `DT_*` 权重与份数 | `[初始锚点·待试玩标定]` | S9 + 试玩 |
| `WARD_CAP 300,000` / `STATUS_DEFAULT_DUR_MS 2000` / `BULLET_TTL_MS 4000` / `REINFORCE_DELAY_MS 12000` / `BOSS_PHASE_RECOVER_MS 1200` / `RECOVER_DEFAULT_MS 400` / `IDLE_GAP_MS 600` / `WARD_BASE_DUR_MS 3000` / `VULN_BONUS_CAP_PPM 1000` / `SLOW_FLOOR_PPM 200` / `BURN_STACK_CAP 5` / `PLAYER_RADIUS_TENTHS 4` / `RESIST_PPM_MAX 2000` | `[占位]` | S9 + 工程 |
| `AI_TICK_BUDGET_US` / `HIT_RESOLVE_TARGET_US` / `SPAWN_BUDGET_US` | `[占位·待工程实测]` | 工程 |
| **`TTK_PROXY_HP_MILLISU 80000`** | `[初始锚点·待试玩标定]` | **S9 已填**（回填 S14 C-10） |
| **`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` / `DISTORT_SELF_DMG_LETHAL = false`** | **裁定**（不是提案） | **S9 已定**（回填 S8 C-6 / S14 C-2） |
| `IFRAME_MS 0` | 裁定（钩子位保留） | S9（C-6） |

### 8.4 断言来源覆盖自查（任务卡 ①–⑫ + 自加 4 项 → 落点）

| 任务卡项 | 断言 | 用例 |
|---|---|---|
| ① 抗性档位与 6 属性覆盖齐全 | S9-A01 | P01–P03 |
| ② 抗性不改 S2 档位 / 不重算占比 | S9-A02 | P04 |
| ③ 词条抽取确定性 / 不重复 / 层数上限 | S9-A03 | P05–P06 |
| ④ 词条否定主流比例的可测口径 | S9-A04 | P07 |
| ⑤ 虚 `PHASELESS` 不被常规抗性挡（可被词条抑制） | S9-A05 | P08 |
| ⑥ 自伤基数规则 + 护体吸收 / 最少 1 / 不致死边界 | S9-A06 | P14–P16 |
| ⑦ `TTK` 基准与 S14 锚点一致 | S9-A07 | P17 |
| ⑧ 掉落保底 | S9-A08 | P12 |
| ⑨ 同屏上限 / 池化 | S9-A09 / **S9-A16** | P18 / P20 |
| ⑩ 与 S7 `CombatWorld` 接口闭合 | S9-A10 | P19 |
| ⑪ 敌人行为不依赖 UI | S9-A12 | —（lint） |
| ⑫ 禁用词 / 织法题材命名 | §8.5 文本 lint（附录 D） | —（lint） |
| 自加 ⑬ 只读上游 | S9-A11 | P20 |
| 自加 ⑭ 12 条池 / 类别计数 | S9-A13 | P11 |
| 自加 ⑮ 词条语义逐条数值 | S9-A15 | P09–P11 |
| 自加 ⑯ 健壮性 / 缺省 / 非法输入 | S9-A14 | P08 / P13 / P18 |

### 8.5 文本 lint（自查，交 CI）

| 检查 | 规则 |
|---|---|
| 键数 | **19** = `template.layer.banner` 1 + `template.layer.*` 12 + `template.enemy.boss.*` 2 + `template.enemy.intent.*` 4（与附录 D 逐行、与 §4.12 引用一致） |
| 长度 | zh ≤ 16 字 / en ≤ 40 字符（1280×800：ART §5.1 正文 20 / 标签 16 / 小字 14px） |
| 无数字 | 串内无 `0–9` 字面量；数字一律 `{0}` / `{1}` args；`template.layer.resist / .vuln` 的 `{0}` = 属性名（S1 属性名表渲染；1–2 个以 `·` 连） |
| 禁用词 | 无建筑 / 地点专名（照 S5 §2.4 `BANNED_TERMS`）；无未解简写；`enemyId` / `modifierId` / `archetype` 全小写 ASCII |
| 配额 | 词条揭示走 `template.layer.*`（info 级，**不占**红 / 黄警告配额，ART G12）；无 `fx.command.*` |
| 双编码 | 19 键各有形码对应（§4.12）；意图 6 值中 `IDLE` / `RECOVER` **无文本**（只形码）故不入键集 |
| 唯一 | 19 键 zh 互不同文、en 互不同文（`boss.warden` vs `boss.weaver` 不同名；无重名） |

---

## 附录 A · 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| **v0.1** | 2026-12-23 | **首版（波 2「对手与容器」第 1 份；T28）**：① 职责边界（S9 = 敌人侧与压力侧唯一规格；in 14 项 / out 11 项 / 与 S10 分工表 / 入参只读 R1–R4）；② 支柱 P1–P6 + 目标 G1–G8 + 范围分层（MVP 4 敌 + 1 Boss / 1.0 8 敌 + 3 Boss + 12 条词条）；③ 数据契约：`EnemyDef`（11 def）· `EnemyRuntime` · `EnemyDirectorState` · `EnemyBullet` · `PendingGroup` · `ResistTable` / `ResistProfile`（4 档 × 6 属性 + 无相折半）· `LayerModifier` / `LayerModState`（`POOL_V1` 12 / `POOL_MVP` 4）· `WaveTemplate`（5 张）· `DropTable`（3 张）· `PlayerState` · `S9Evt` 12 类 + `fxEvent` 6 + `sfxEvent` 4 · 枚举 9 套 · 常量表 60 行；④ 规则：`damageFactorPpm` 4 步链 + `applyHit` + `applyStatus` 生效判据 + `applyWard` + **失真自伤裁定（`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` / `DISTORT_SELF_DMG_LETHAL = false`）** + 玩家受伤/回复/入战 + **D-1 `CASTER_ID 0` · D-2 池序取整 · D-4 死后 in-flight 跑完** + `drawLayerModifiers` 与 `deniedPpm` 口径 + 12 条词条目录（DENY 4 / STEER 1 / PRESSURE 7）+ 8 条行为原型 + `waveBudget` / 节奏两读法 + **`TTK_PROXY_HP_MILLISU = 80000` 与 5 行换算** + `rollDrop` 保底 + 可读性编码 + 上限/池化；⑤ 算法 §5.1–§5.9（生命周期 / `tickEnemies` / `tickEnemyAI` 意图环表 A + 出手表 B + `checkBossPhase` / 敌弹与 `query` 5 形状 / `spawnEnemy` / `waveBudget` + `checkTemplate` / `rollDrop` + `resolve` / 复杂度 / 调用序）；⑥ 边界 `B-01..B-26`；⑦ 接口 I1–I12 + 性能 + 文件落点 + 接口清单；⑧ `S9-A01..A16` + `P01–P20` + 占位清单 + 覆盖自查 + 文本 lint；⑨ 附录 C 缺口 `C-1..C-13` + 待用户拍板 4 项；⑩ **`S9_KEY_SET` 19 键（zh + en）**。**未改 CN-002 v2.4 / S1–S8 / S14 / ART-001 / 索引 v1.1（另升 v1.2）** |

---

## 附录 B · 与 CN-002 v2.4 的条款对照

| 本 GDD | CN-002 v2.4 | 状态 |
|---|---|---|
| §3.1 MVP 4 敌（含 1 远程 `enemy.archer` + 1 带抗性 `enemy.turret`）+ 1 Boss | §13.1 | 一致（逐项对齐 ART §6.2） |
| §3.1 1.0 8 敌 + 3 Boss | §13.3 | 一致（`boss.weaver` 3 阶段 + 抗性轮换） |
| §4.1 4 档 × 6 属性 + 无相折半 | §4.4 反抗性「抗性只生效一半、吃不到易伤」；§8.1 G5 | 一致（`VOID_HALF_PPM 500`，最后一步折半） |
| §4.1 抗性不改判定 | §2 P1 比例即法；§8.2 抗性只改「打上去疼不疼」 | 一致（S9-A02 锁） |
| §4.6 / §4.7 每层 1–3 条词条、`deniedPpm` | §8.1 **G4**「每层刷新抗性词条 → 否定上一层最优解」；§8.2「+40–60%」`[占位]` | 一致（`MODF_RESIST resistDownPct 50`：+100% 抗 = 伤害 ×500‰；落在 +40–60% 区间内） |
| §4.7 `MODF_REFLECT` / `MODF_CHANNEL_WEAK` | §8.1 G4 举例「反伤」「弹道偏折」 | 部分（「弹道偏折」落成连击衰减，**不改 S7 弹体**；C-2） |
| §4.7 `MODF_VOID_WARD`（反虚词条，1.0） | §14 风险「每层有反虚词条（1.0）」 | 一致（`voidHalfPpm 750`：折半被抑制 250 / 700） |
| §4.4 自伤 8%（MVP）/ 15%（1.0） | §4.4 失真·惩罚（8% / 15% 基数未定） | 一致 + **定基数 = 最大生命、不致死**（C-4） |
| §4.9 `waveBudget` 600,000 / 900,000 / 层倍率 | §16.1 S10 行「15–20 分钟节奏」 | 一致（5 行 / 6 行两种读法都在窗口内，C-3） |
| §4.10 `TTK_PROXY_HP_MILLISU 80000` | §8.2「虚的期望与非虚同级，用熵定价」（量锚 §8.2） | 一致（10 念「术」量锚） |
| §4.11 清房掉 1–3 / 保底 3 房 | §3.2 单局循环「清房 → 掉落 1–3 枚爻符或修饰符」 | 一致（保底为 S9 自加，CN-002 未涉） |
| §3.10 `MAX_ENEMIES_ALIVE 24` / `ENEMY_BULLET_CAP 128` / 同屏 60–120 弹 | §14「同屏 60–120 弹幕」性能风险 | 一致（128 > 120） |
| §4.12 意图形码 + 文本双编码 | §16.1 S9 行「敌人行为」+ ART §5.5 | 一致（只写「必须可读什么」） |
| §7 S9 × S10 分工 | §16.1 S9 / S10 两行 | 一致（S9 给素材与规则，S10 给排布） |
| `S9_KEY_SET` 19 键 | — | 超出（CN-002 未给文本键；本文件自持） |
| 附录 D 「织法」命名 | §2 题材口径 | 一致（无建筑 / 地点专名） |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 位置 | 现象 | 本文件的口径 / 处置 |
|---|---|---|---|
| **C-1** | S7 v0.2 §3.8 `StatusApply.kind` | 只冻结了 6 个 `kind` 值，**字段未定义** | **S9 声明约定** `StatusApply{kind, amountPpm, durMs}`（§4.2）；`durMs ≤ 0` → `STATUS_DEFAULT_DUR_MS 2000`；待 S7 后续版本 / 工程对齐（S9 不擅改 S7） |
| **C-2** | CN-002 §8.1 G4 举例「弹道偏折」 | 是否要「偏折敌弹」未定 | 落成 **`MODF_CHANNEL_WEAK`**（同目标连击衰减 ×`1000/850/700/550/400`）——**不改 S7 的 `Shot` 运动**（S9 不碰弹体）；释义见 §4.7 注 |
| **C-3** | CN-002 §3.2「每层 3–4 房 · 末房 Boss」vs §16.1「1 层：4 房 + 1 Boss」 | 房数两读法：A（4 普通房 + 1 Boss 房）/ B（3 房含 Boss） | 两种都在 15–20 min 窗口内（A 18.0 / B 15.0 min；§4.9.2）→ **S10 选一种即可**，S9 的 `waveBudget` / 时间目标两读法都成立 |
| **C-4** | S14 v0.1 §3.8 / 附录 C-10；S8 v0.1.1 附录 C-6 | `TTK_PROXY_HP_MILLISU` `[占位]`；`DISTORT_SELF_DMG_BASIS` 未定 | **S9 已填/已定**：`TTK_PROXY_HP_MILLISU = 80000`；`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`；`DISTORT_SELF_DMG_LETHAL = false`。**S9 不回写上游文件** → 待 S14 v0.2 / S8 引用或索引 v1.2 登记，用户确认 |
| **C-5** | 索引 §2 / ART-001 | 任务卡期望 **ART v0.9**，实际仍 **v0.8**（art-director 的 T26 未落） | **〔v1.4 / AR-003 R-06：ART-001 v0.9 已落（T26，864 行）；复核确认 v0.9 只改引用串与 §8.1 的 R-21 图标预算小表，§4.1 / §5.1 / §5.5 / G2·G6·G7·G12 条款号与敌人 / 血条规格不变 → 已关闭〕** 本文件原按 v0.8 引，现按 v0.9 同上条款号 |
| **C-6** | CN-002 未定：药 / 消耗品 / 无敌帧 | `IFRAME_MS = 0`（无无敌帧钩子位保留）；**无药、无消耗品**（MVP 与 1.0 都不做） | 回复只靠清房 `+5%`、层首 `+20%`；`PlayerState.iframeUntilMs` 保留钩子位（启用只改 `IFRAME_MS`）；待用户拍板 |
| **C-7** | S7 v0.2 **B-24**（施法者死亡） | 「已 in-flight 的 `CastRuntime` 照常跑完」归 S9 裁定 | S9 侧口径 = **照常跑完**（§4.5 / §5.9 D-4）：`applyHit` 仍结算、`beginCast` 由 S7 自拒 `DEAD`；若 S7 后续改口径 → S9 跟随 |
| **C-8** | S14 v0.1 `Simulation` 指标 | `deniedPpm` 的 3 个指标与 `DENY_*` 阈值未在 S14 表内 | 建议 S14 v0.2 增 `deniedPpmPerLayer` / `denyLayersPerRun` / `hasAlternativeRatePpm`（`[占位]`）；阈值 `DENY_MIN_PPM 150 / DENY_AVG_PPM 300 / DENY_LAYERS_MIN 2` 由 S9 提案 → 待 S14 落表 |
| **C-9** | S10 未写（`run-structure.md`） | 调用序、`roomBounds`、`opts.pos`、Boss 层 → 映射、`table` 选择未定 | §5.9 给调用序与入参；`beginRoom` 的 `bounds` / `isBoss` / `templateId` 由 S10 传；**层 → Boss 映射归 S10**，S9 只给 3 个 Boss def |
| **C-10** | `MODF_SPLIT` / `MODF_ELITE` / `MODF_REINFORCE` 与 S10 的增援 / 排布边界 | 谁加波、谁加精英未定 | **S9 在 `beginRoom` 一次性挂 `pendingGroups` + `roomEliteCount`**；S10 无需再调、也不再另加；若 S10 想自定义增援 → 记 S10 附录 C，不改 S9 |
| **C-11** | CN-002 未定「敌人受击硬直 / 顿帧」 | 受击是否有硬直、顿帧 | **S9 不设**（受击只有 `fx.enemy.hit` 闪白 + 伤害数字；`BIND` 才是打断手段）；`WINDUP` 只有 `BIND` 能打断（§5.3 / B-26） |
| **C-12** | S11 未写（`codex-meta.md`） | 图鉴 `payloadId` 的语义、`SECRET_FRAGMENT` / `CODEX` 的发放 | S9 只**透传** `kind + payloadId`（`DropResult`）；`CODEX` / `SECRET_FRAGMENT` 的 id 来自 `eligible`（S11 给）；语义归 S11 |
| **C-13** | S7 v0.2 §3.7 `spawnArea / bindToken / grantBuff / hasBlocker` | 4 个方法的语义 S7 未细化 | S9 侧：`spawnArea` / `grantBuff` / `hasBlocker` 只**转发 / 只读**（工程或 S7 的区域 / 增益表）；`bindToken(scope TARGET)` → `applyStatus(BIND)`，`ZONE / CELL` → 转发工程；待 S7 / 工程对齐 |

**需用户拍板（4 项，均不阻塞 v0.1 评审）**

| # | 事项 | 选项 |
|---|---|---|
| 1 | 「每层几房」读法（C-3） | A：4 普通房 + 1 Boss（层 6.0 min，1.0 整局 18.0 min）/ B：3 房含 Boss（层 5.0 min，整局 15.0 min）——**都合规**，由 S10 拍 |
| 2 | `TTK_PROXY_HP_MILLISU 80000`、`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`、`LETHAL false` 是否回写 CN-002 / S14 / S8（C-4） | ① 由 S14 v0.2 / S8 引用（不动原文件）/ ② 出 CN-002 v2.5 补一段 |
| 3 | 是否启用无敌帧 / 是否加「药」（C-6） | 当前：**无无敌帧、无药**（回复只靠清房 5% + 层首 20%） |
| 4 | 「弹道偏折」是否接受落成连击衰减（C-2） | 接受 `MODF_CHANNEL_WEAK`（不改 S7 弹体）/ 另立 1.0 的真偏折词条（超出本版） |

---

## 附录 D · `S9_KEY_SET`（**19 键** × zh / en；不占 S5 `textKey`）

| # | key | zh | en | args | 用在哪 |
|---|---|---|---|---|---|
| 1 | `template.layer.banner` | 本层词条 | Layer Modifiers | — | 层首揭示标题（§4.12） |
| 2 | `template.layer.resist` | 本层：{0} 抗性增强 | Layer: {0} Resist Up | `{0}` 属性名 | `MODF_RESIST` |
| 3 | `template.layer.vuln` | 本层：{0} 易伤 | Layer: {0} Vulnerable | `{0}` 属性名 | `MODF_VULN` |
| 4 | `template.layer.channel_weak` | 本层：连击衰减 | Layer: Repeat Fades | — | `MODF_CHANNEL_WEAK` |
| 5 | `template.layer.reflect` | 本层：反伤 | Layer: Reflect | — | `MODF_REFLECT` |
| 6 | `template.layer.regen` | 本层：自愈 | Layer: Regrowth | — | `MODF_REGEN` |
| 7 | `template.layer.frenzy` | 本层：迟则狂 | Layer: Delay Frenzy | — | `MODF_FRENZY` |
| 8 | `template.layer.split` | 本层：死后分裂 | Layer: Split on Death | — | `MODF_SPLIT` |
| 9 | `template.layer.tough` | 本层：全体坚韧 | Layer: All Toughened | — | `MODF_TOUGH` |
| 10 | `template.layer.void_ward` | 本层：反虚结界 | Layer: Void Warded | — | `MODF_VOID_WARD` |
| 11 | `template.layer.antiheal` | 本层：疗愈减半 | Layer: Healing Halved | — | `MODF_ANTIHEAL` |
| 12 | `template.layer.reinforce` | 本层：增援一波 | Layer: One More Wave | — | `MODF_REINFORCE` |
| 13 | `template.layer.elite` | 本层：精英现身 | Layer: An Elite Appears | — | `MODF_ELITE` |
| 14 | `template.enemy.boss.warden` | 守关者 | Gatekeeper | — | `BOSS_WARDEN` 名（Boss 血条，ART §5.5） |
| 15 | `template.enemy.boss.weaver` | 织主 | Loom Sovereign | — | `BOSS_WEAVER` 名 |
| 16 | `template.enemy.intent.advance` | 逼近 | Advancing | — | `intent == ADVANCE` |
| 17 | `template.enemy.intent.aim` | 瞄准 | Aiming | — | `intent == AIM` |
| 18 | `template.enemy.intent.windup` | 蓄势 | Windup | — | `intent == WINDUP`（预警前摇） |
| 19 | `template.enemy.intent.strike` | 出手 | Striking | — | `intent == STRIKE` |

- **`IDLE` / `RECOVER` 无文本**：只靠形码（`IDLE` 静止、`RECOVER` 垂势）→ 不占键、不入 lint 计数。
- 字面规则（比照 S7 / S8 的 `*_KEY_SET` 体例，不占 S5 的 `textKey` 命名空间）：**一律 `template.*` 前缀**；`en` 为工作译文，可被 UI 直接取、不得改词义。
- 本表无玩家数字文案（数字走 `{0}` args 或由工程从 `params` 生成）——**串内无 0–9 字面量**（§8.5）。
- 附录 D 之外**不新增**任何 `template.*` 键：`template.distort.selfhurt` 属 **S8**（4 键之一）、`template.combat.phaseless` 属 **S7**（8 键之一）——**S9 不复写**。

<!-- T28-APPEND -->
