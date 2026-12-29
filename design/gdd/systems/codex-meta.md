# 《织咒》GDD-S11 探索图鉴与元进度（Codex & Meta）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S11** |
| 系统编号 | **S11**（照 CN-002 §16.1） |
| 版本 | **v0.1**（波 3 第 1 份 · 首版；**S11 是「局外留下什么」的唯一规格**——拥有 **① 初现登记**、**② 区间图鉴（47 条 / 9 档 / 7 主态）**、**③ 铭刻**、**④ 秘传解锁 6 条**、**⑤ 相册 UI 契约**、**⑥ 元进度态 `CodexState`**、**⑦ R-21 图标预算消费（47 张 = MVP 42 + V1 5）**、**⑧ 与 S12 / S13 / S14 的接口**；`S11_KEY_SET` 16 键（附录 D）） |
| 变更记录 | 见 **附录 A**（v0.1 首版） |
| 上游 | **CN-002 v2.5**（§3.3 局外循环：相册 / 铭刻 / 秘传解锁 / 3 名角色 / **已登记的法相在构筑 UI 显示名与机制，但不显示精确配方** / §9.2 不显示配方 / §9.4 秘传解锁 6 条 + v2.5 注「阈值与每局初现 2–5 次只作目标，节奏由 GDD-S11 承接、覆盖率与经济基线只读 GDD-S14 锚点」 / §13.1 MVP 只做初现记录 / §13.3 1.0 / §16.1 **S11 行**（P1｜依赖 S5, S10｜下游 S12, S13））；**GDD-S5 v0.3**（47 条 `FormEntry`：`formId` / `iconKey = "icon.form." + formId` / zh+en 名 / `params` / `FORM_ENTRY_COUNT 47`（MVP 42 + V1 5）/ §2.4 `BANNED_TERMS` / 附录 D `S5_KEY_SET` 22 键）；**GDD-S10 v0.1**（`Settlement.codexPayloads[]` = `FirstSeenRow{kind, payloadId, roomSeq, layerIdx, firstSeen:false}` / `discoveredFormIds[]` / `outcome` / `roomsCleared`；§1.4 第 3 句「S10 不定义初现 / 图鉴 / 铭刻语义」/ §3.7 消费者表 / 附录 C-7「`firstSeen` 由 S11 回填」）；**GDD-S9 v0.1**（§7.2 输出给 S11：`DropResult` / `EnemyDef.enemyId` / `modifierId` 只读引用；**S9 不定义图鉴逻辑**）；**GDD-S1 v0.3**（爻符目录 11 爻符 MVP / 18 V1）、**GDD-S4 v0.3**（修饰目录 MVP 3 / V1 7）、**GDD-S2 v0.5**（九档 8 阈值 / 7 主态，只读作分组键）、**GDD-S3 v0.4**（生 tag 5 名，只读）、**GDD-S6 v0.2**（构筑 UI / 整理期编辑器，只读消费 S2–S5）、**GDD-S14 v0.2**（`AnchorTable` / `anchorsVersionHash` / `[INITIAL 基线·用户确认]`；**元进度经济只读锚点，不改结构**）、**ART-001 v0.9 §8.1**（**R-21 图标预算**：47 张 = MVP 42 + V1 5、图鉴卡 96px / 列表 48px / ≤24px 只缩不细化、SVG 源 + PNG 1×/2×、`icon.form.<formId>` → `ui_form_<formId>.png`、未发现态 `template.codex.unknown`「未见之相」不占配额、不进战斗 HUD、生 tag 图标 ≠ 相激印）；**本索引 v1.4**（§2 S11 行「待写」、§4.2 波 3、§7 术语表、§9.1 第 7 项「之后：S11 → S12 → S13」、§9.4 S9 C-9·C-10 / XR-02）；**AR-003 v0.1**（§5 遗留 3：`ui_form_<formId>.png` 命名与图标规格待 S11 对齐） |
| 依赖 | **S5**（47 条条目与 `iconKey` 只读）、**S10**（`Settlement.codexPayloads[]` 与 `discoveredFormIds[]` 只读）、**S9**（`DropResult` / `enemyId` / `modifierId` 只读引用）、**S1 / S4 / S2 / S3**（目录与分组键只读）、**S14**（锚点只读）、**ART-001 v0.9**（图标预算只读）、**S13**（`CodexState` 持久化由 S13 落盘，S11 只给字段清单） |
| 被依赖 | **S12**（`CodexState.engravedFormIds[]` / 已发现集合入篆码上下文）、**S13**（`CodexState` 可序列化字段清单 + 成就只读联动）、**S6**（构筑 UI 读「已登记显示名与机制」、铭刻起手可选）、**工程**（相册 UI / `ui_form_*` 资源加载） |
| 作者 / 日期 | 主理人代笔（原派 design-strategist，429 频率限制未重置）/ 2026-12-24 |
| 状态 | 首版 **v0.1**（**主理人代笔落盘**，见附录 A 注），待 engineering-lead 可实现性评审、用户审阅；**MVP 范围 = 只做初现记录**（CN-002 §16.1） |
| 数值约定 | 具体数字（47 条 / 6 秘传 / 2–5 次初现 / 3 名角色 / 96px / 48px）均为**概念期占位值**，标 `[占位]`；**规则本身（谁登记、怎么判初现、边界怎么处理）是定稿内容** |
| 主题口径 | **「织法」**：图鉴 = 织成的纹样册、初现 = 盖章、铭刻 = 把纹样织进起手经纬、秘传 = 解锁新丝；**建筑 / 地点专名不进任何 `codexId` / `formId` / `textKey` / `iconKey` / 断言名**（GDD-S5 §2.4 `BANNED_TERMS`） |
| 语言 | **中英双语**（`textKey` + zh + en）；zh ≤16 字 / en ≤40 字符，英文宽度预留 ×1.35、2 行、12/24/40 字符（ART-001 v0.9 §3.6 / §4.9） |
| 可访问性 | **Standard 起步**：已发现 / 未发现 用**文字 + 形码**双编码（不只靠灰化 / 颜色）；字号 100/125/150%、动效减弱、键鼠 + 手柄全流程可达（S6 `ActionId` 15 个不新增） |
| 最低规格 | **Steam Deck 1280×800**；图鉴卡 96px / 列表 48px 沿用 ART-001 v0.9 §8.1 占位规格，不引入新字号下限（20/16/14 px） |

> **怎么读这份 GDD**：S5 是「有哪些纹样」，S10 是「这一局打完留下什么清单」，**S11 是「这些东西怎么变成永久的册子与下一局的起手」**。S11 **不做判定**（档位 / 席位 / 法相名是 S2 的；一次施放怎么打是 S7 的；掉落是 S9 的；层房是 S10 的），只做四件事：**① 把 `Settlement.codexPayloads[]` 的 `firstSeen` 从 `false` 回填成真值并去重登记**；**② 按 47 条 / 9 档 / 7 主态组织相册，已登记显示名与机制、不显示精确配方**；**③ 铭刻 1 个本局初现为下一局起手可选**；**④ 按 6 条秘传条件解锁新爻符 / 修饰 / 虚 / 图鉴页**。S11 **不写存档文件**（S13 落盘）、**不生成篆码**（S12）、**不改锚点**（S14 只读）；发现上游口径问题只登记（附录 C），不擅改。

---

## 1. 职责边界

### 1.1 S11 拥有什么

| # | 拥有 | 一句话 |
|---|---|---|
| 1 | `CodexState` | 局外唯一持久态：47 条条目状态、铭刻槽、秘传、角色、统计、`anchorsVersionHash` 快照 |
| 2 | 初现判定 | `isFirstSeen(payloadId)` 与 `registerFirstSeen()`（**唯一权威**；S10 只置 `false` 占位） |
| 3 | 区间图鉴 | 47 条 × 9 档 × 7 主态的分组、已发现 / 未发现态、名与机制的显示口径 |
| 4 | 铭刻 | 每局结束 1 个本局初现法相 → 起手可选（图鉴 → 构筑的桥梁） |
| 5 | 秘传解锁 | 6 条 `SecretUnlock` 的条件判定与解锁物（阈值 `[占位]`，节奏交 S14 锚点） |
| 6 | 相册 UI 契约 | `ui_form_<formId>.png` 资源映射、96/48/24px 规格、未发现态 `template.codex.unknown` |
| 7 | `S11_KEY_SET` | 16 键自持玩家文本（附录 D） |
| 8 | 元进度经济口径 | 只读 S14 锚点表，**不编精确平衡数** |

### 1.2 S11 不拥有什么

| 不拥有 | 归谁 | 依据 |
|---|---|---|
| 47 条条目的内容 / `formId` / `iconKey` / 双语名 | S5 v0.3 | S5 §3.3 / §3.6；S11 只读注册表 |
| 档位 / 席位 / 法相名 / `ResolvedSpell` | S2 v0.5 | 索引 §5.1–§5.4 唯一口径 |
| 敌人定义 / 掉落抽取 / 保底 | S9 v0.1 | S9 §7.2 只给 `DropResult` |
| 层 / 房 / 掉落排布 / `Settlement` 结构 | S10 v0.1 | S10 §1.4 第 3 句 |
| 「初现 2–5 次 / 解锁阈值」的精确值 | S14 v0.2 锚点 / 试玩标定 | CN-002 v2.5 §9.4 注 |
| 存档文件读写 / 云同步 / 成就上报 | S13 | S11 只给 `CodexState` 可序列化字段清单 |
| 篆码编码 / `runSeed` / `virtualSeed` 派生 | S12 / S8 | S8 §7.2「S8 是 `virtualSeed` 唯一派生源；S12 只编码」 |
| 图标出图 / 色票 / 画法 | ART-001 v0.9 §8.1 | R-21 预算；S11 只消费资源名 |
| 构筑 UI 的编辑器判定 | S6 v0.2 | S11 只提供「已登记显示名与机制」与铭刻起手项 |

### 1.3 入参三对（R1–R3）

| # | 对子 | 口径 |
|---|---|---|
| **R1** | `Settlement.codexPayloads[]` 与 `Settlement.discoveredFormIds[]` | 同一局的两份输入：**前者给「拾到 / 遇到的东西」**（`RUNE` / `MODIFIER` / `SECRET_FRAGMENT` / `CODEX`），**后者给「本局施放中出现过的 `formId`」**（S10 §3.6 只收集、不判是否新发现）；二者来源不同、**不互相替代** |
| **R2** | `CodexState.anchorsVersionHash` 与 S14 `anchorsVersionHash` | 只读快照，用于识别「锚点已换版 → 图鉴统计需重算」；**S11 不改锚点**；不一致 → `S11_NOTE ANCHORS_HASH_CHANGED`（不崩、不覆盖历史） |
| **R3** | `payloadId` 与 S5 `FormEntry.formId` / S1 爻符 id / S4 修饰 id | `kind == CODEX` 或 `discoveredFormIds[]` 的项必须能在 **S5 的 47 条**里查到恰好 1 条（S5-A01 闭合口径）；查不到 → `CODEX_UNKNOWN_FORM`（记事件、不造条目） |

> **红线**：S11 不得实现第二份 `iconKey` 命名、第二份 `virtualSeedFor`、第二份 `firstSeen` 判定（S10 的 `firstSeen:false` 只是占位，判定归 S11）。

---

## 2. 目标与体验映射

### 2.1 支柱对照（CN-002 §2 的 P1–P6）

| 支柱 | S11 怎么承担 | 验证 |
|---|---|---|
| **P1 比例即法** | 图鉴显示名与机制，**不显示精确配方**（§9.2）；玩家仍需自己试比例 | A04 / A11 |
| **P2 顺序不是装饰** | 「同料异序」对照页（秘传「反排」页）保留两种顺序 → 2 个不同法相 | A07 |
| **P3 深度来自规则交互** | 47 条条目被 9 档 / 7 主态复用；图鉴按「区间」而非「清单」组织 | A03 |
| **P4 强必有代价** | 铭刻每局**仅 1 个**、且必须来自本局初现（不能拿仓库存货） | A05 |
| **P5 探索即内容** | 初现盖章 / 相册 / 秘传三条线构成局外循环 | A02 / A06 |
| **P6 每次按键都能看到** | 已发现 / 未发现 双编码（文字 + 形码），不靠灰化单通道 | A10 |

### 2.2 目标（G1–G8）

| # | 目标 | 可测 |
|---|---|---|
| **G1** | 初现**恰一次、永久、可复现**：同 `payloadId` 二次出现不重复盖章 | A01 / A02 |
| **G2** | 47 条闭合：S5 每条恰对应 1 个 `CodexEntry`，0 命中 / 多命中都记事件 | A03 |
| **G3** | 不泄露配方：UI 只读 `nameKey` / `mechanismKey` / `iconKey`，源码无 `recipe` / 权重 / 顺序字段 | A04 / A11 |
| **G4** | 铭刻 1 个 / 局、只取本局初现、下一局起手可选 | A05 |
| **G5** | 6 条秘传条件可判定、解锁物有 owner、跨局不重复解锁 | A06 / A07 |
| **G6** | 图标预算 47 张（MVP 42 + V1 5）与 `ui_form_<formId>.png` 一一对应，未发现态不占配额 | A08 |
| **G7** | 元进度经济只读 S14 锚点，阈值全标 `[占位]` | A09 |
| **G8** | `S11_KEY_SET` 16 键自持、与上游键集不相交、Standard 双编码 | A10 |

### 2.3 MVP / 1.0 / 愿景

| 范围 | 内容 |
|---|---|
| **MVP** | **只做初现记录**（CN-002 §16.1）：`registerFirstSeen` / `CodexState.entries[].seen` / 结算面板「本局初现」一行；**不做相册 UI、不做铭刻、不做秘传、不做角色**；图标预算 MVP 42 张由 ART 侧先出，S11 只登记键 |
| **1.0** | 完整相册（47 条 / 9 档 / 7 主态）、铭刻、6 条秘传、3 名角色、V1 5 张图标、`S11_KEY_SET` 全键 |
| 愿景 | 每日种子挑战榜单（S12）、社区图鉴页（S13 云） |

### 2.4 口径与禁用词

- 「初现」= 首次让某个 `payloadId` 进入 `CodexState.entries[].seen = true`；**与「拾取」区分**（拾到已发现的爻符不算初现）。
- 「区间图鉴」= 按 9 档 / 7 主态 / 47 条分组的相册；**不叫「配方书 / 合成表」**。
- 「铭刻」= 把 1 个本局初现的法相登记为下一局起手可选；**不叫「继承 / 装备 / 升级」**。
- 禁用词照 GDD-S5 §2.4 `BANNED_TERMS`：建筑 / 地点专名不进 `codexId` / `formId` / `textKey` / `iconKey` / 断言名 / 报告字段。
- 玩家文本一律 `textKey` + zh + en；**串内不写数字字面量**（数字走 `args` / `{0}`）。

---

## 3. 数据契约

> 全部结构为**纯数据**（`Resource` / `RefCounted`，不 `extends Node`）；S11 长驻状态只有一份 `CodexState`（由 S13 落盘）。S11 **不写** `ResolvedSpell`（S2）/ `CastRuntime`（S7）/ `RunState`（S8）/ `AnchorTable`（S14）。

### 3.1 `CodexState`（局外持久态）

```
CodexState {
  schemaVersion: int,                 # 1（S13 存档信封用）
  anchorsVersionHash: String,         # S14 v0.2 §3.5 只读快照（R2）
  entries: CodexEntry[],              # 47 条，索引 = S5 FORMS 的 formId 序（§3.2）
  firstSeenLog: FirstSeenRecord[],    # 只增不改，上限 CODEX_LOG_CAP 512（环形）
  engraved: EngraveSlot,              # §3.4
  secrets: SecretState[6],            # §3.5
  characters: CharacterState[3],      # 1.0；MVP 恒 [ {unlocked:true, ...} ]
  stats: MetaStats,                   # §3.6
  events: S11Evt[],                   # §3.7；环形上限 S11_EVENT_CAP 256
  updatedAtMs: int                    # S13 写；S11 不读墙钟，只接工程传入的 now
}
```

### 3.2 `CodexEntry` / `FirstSeenRecord`

```
CodexEntry {
  formId: String,                    # S5 §3.3 主键（47 条），唯一
  iconKey: String,                   # "icon.form." + formId（S5 §3.6，只读）
  nameKey: String, mechanismKey: String,   # S5 双语键（只读；**不含配方**）
  kind: FormKind,                    # TECH / COMBINE / AFF / TRACE / STAIN / LAW / CLASH / GEN（S5 §3.3 分组）
  tierBand: TierBand,                # 9 档分组键（S2 v0.5 §3.1，只读）
  mainState: MainState,              # 7 主态分组键（S2 v0.5 §4.4，只读）
  scope: enum {MVP, V1},             # 与 S5 FORM_ENTRY_COUNT 的 42 / 5 分期一致
  seen: bool,                        # 初现盖章（S11 唯一写者）
  firstSeenRunId: String | null,
  firstSeenRoomSeq: int,             # S10 全局 0..14（S10 §3.6 / AR-003 R-02）
  firstSeenAtMs: int,
  seenCount: int                     # 累计出现次数（不参与「是否初现」判定）
}
FirstSeenRecord { runId, payloadId, kind, roomSeq, layerIdx, atMs, engravedCandidate: bool }
```

- **`scope == V1` 的 5 条在 MVP 不显示**（ART-001 v0.9 §8.1「消费方 S11 图鉴（`scope = V1` 条目不显示）」），但 `entries[]` 仍保留 47 条（闭合 A03）。
- **未发现态**：`seen == false` → UI 走 `template.codex.unknown`（「未见之相」/「Unseen Form」），**不加载 `ui_form_<formId>.png`**、不占图标配额。
- `tierBand` / `mainState` 是**只读分组键**（从 S5 条目的静态元数据取），S11 不重算 S2 判定。

### 3.3 枚举

| 枚举 | 值 |
|---|---|
| `PayloadKind` | `RUNE` / `MODIFIER` / `SECRET_FRAGMENT` / `CODEX` / `FORM`（后 1 个来自 `discoveredFormIds[]`） |
| `FormKind` | `TECH` / `COMBINE` / `AFF` / `TRACE` / `STAIN` / `LAW` / `CLASH` / `GEN`（S5 §3.3 八组） |
| `TierBand` | 9 档：主 / 次一~次四 / 痕一~痕二 / 染 / 未成（S2 v0.5 §3.1，**只读**） |
| `MainState` | 单主 / 并主 / 泛相 / 纯泛 / 虚主 / 全虚 / 圆满（S2 v0.5 §4.4 七主态，**只读**） |
| `SecretId` | `SECRET_VOID_RUNE` / `SECRET_QUENCH` / `SECRET_MOD_EXPAND` / `SECRET_COMBINE_PAGE` / `SECRET_FULL_HEX` / `SECRET_REVERSE_PAGE`（CN-002 §9.4 六条） |
| `S11Evt` | 10 类（§3.7） |

### 3.4 `EngraveSlot`（铭刻）

```
EngraveSlot {
  pending: String | null,       # 结算面板待选（本局初现中的 1 个 formId）
  engravedFormId: String | null,# 已铭刻（下一局起手可选）
  engravedAtRunId: String | null,
  usedInRunId: String | null    # 防同一铭刻被多局重复消费
}
```

- **每局至多 1 个**、且 `pending` 只能取自 `Settlement.discoveredFormIds[] ∩ 本局新盖章`（A05）。
- 铭刻**不改 S1 起始爻符池的内容**，只给 S6 构筑 UI 一个「起手可选」入口（CN-002 §3.3「下一局可从一条带它骨架的初始咒线开始」）；**不定义骨架配方**（归 S1 / S6，S11 只给 `formId`）。

### 3.5 `SecretState`（6 条秘传）

| `secretId` | 触发条件（CN-002 §9.4，`[占位]` 目标值） | 解锁物 | owner |
|---|---|---|---|
| `SECRET_VOID_RUNE` | 首次让一条线里五行有效占比全部 ≥10%（痕二及以上） | 虚爻符（权 1/2/3） | S1 目录 |
| `SECRET_QUENCH` | 首次「熵 ≥80 且未失真」**或** 首次清完一房时熵 <10 | 修饰「镇」（1.0，泄熵） | S4 目录 |
| `SECRET_MOD_EXPAND` | 首次触发对应相激后达成某条件（例：蒸爆命中 ≥3） | 修饰位扩展 | S4 / S6 |
| `SECRET_COMBINE_PAGE` | 首次并主 | 相册「合体字」页 | S11 自身 |
| `SECRET_FULL_HEX` | 首次 虚主 + 五基础全同显 | 「全逆·六合」登记 | S5 / S11 |
| `SECRET_REVERSE_PAGE` | 首次用同基础配比的两种顺序分别初现 2 个不同法相 | 相册「同料异序」对照页 | S11 自身 |

- `SecretState{secretId, unlocked:bool, unlockedAtRunId, conditionCursor:int}`；**条件判定只读上游计数器**（S2 `ResolvedSpell` / S8 `RunState` / S7 `CastResult` / S10 `Settlement`），S11 不重算规则。
- **阈值与「每局初现 2–5 次」只作目标**（CN-002 v2.5 §9.4 注）：具体数值挂 S14 v0.2 锚点表 `[INITIAL 基线]` / 试玩标定，**S11 不编精确平衡数**（A09）。

### 3.6 `MetaStats` / `CharacterState`

```
MetaStats { runsPlayed, runsWon, roomsClearedTotal, firstSeenTotal, engraveCount, secretsUnlocked,
            lastRunId, lastAnchorsVersionHash }
CharacterState { characterId, unlocked, startCostCap, startRunePoolId, tendency }
```

- 3 名角色（CN-002 §3.3「1.0 提供 3 名」）的**起始念上限 / 起始爻符池 / 法术倾向**只作只读数据，`[占位]`；MVP 恒 1 名已解锁。

### 3.7 `S11Evt`（10 类，工程消费）

| 事件 | 载荷 | 何时 |
|---|---|---|
| `CODEX_FIRST_SEEN` | `{payloadId, kind, formId?, roomSeq, runId}` | 盖章成功（`seen false → true`） |
| `CODEX_DUPLICATE` | `{payloadId}` | 已发现项再次出现（只记 `seenCount += 1`） |
| `CODEX_UNKNOWN_FORM` | `{formId}` | R3 不成立（S5 查不到） |
| `CODEX_PAGE_UNLOCKED` | `{pageId}` | `SECRET_COMBINE_PAGE` / `SECRET_REVERSE_PAGE` |
| `SECRET_UNLOCKED` | `{secretId, unlockTarget}` | 6 条任一解锁 |
| `ENGRAVE_PENDING` / `ENGRAVE_COMMITTED` | `{formId, runId}` | 结算面板待选 / 确认 |
| `CODEX_ICON_LOADED` | `{formId, resourceName, sizePx}` | 图鉴卡加载 `ui_form_<formId>.png` |
| `ANCHORS_HASH_CHANGED` | `{old, new}` | R2 不一致（不覆盖历史） |
| `S11_NOTE` | `{code, detail}` | 非法迁移 / 上限溢出 / 未知 kind |

> `events` / `firstSeenLog` 环形上限 256 / 512，溢出丢最旧（同 S8 `SEEN_CAST_CAP` 口径）；**不进篆码**。

### 3.8 常量表

| 常量 | 值 | 性质 | 来源 |
|---|---|---|---|
| `FORM_ENTRY_COUNT` | **47**（MVP 42 + V1 5） | 规则（S5 独占） | S5 §3.3 / §8.3；ART-001 v0.9 §8.1 |
| `ICON_RESOURCE_PREFIX` | `ui_form_` | 工程契约（ART-001 新立） | ART-001 v0.9 §8.1；AR-003 §5 |
| `ICON_CARD_PX` / `ICON_LIST_PX` / `ICON_MIN_PX` | 96 / 48 / 24 | `[占位·待验证]` | ART-001 v0.9 §8.1 |
| `SECRET_COUNT` | 6 | 规则 | CN-002 §9.4 |
| `CHARACTER_COUNT` | 3（1.0） | 规则 | CN-002 §3.3 |
| `ENGRAVE_PER_RUN` | 1 | 规则 | CN-002 §3.3 |
| `FIRST_SEEN_PER_RUN_TARGET` | 2–5（`[占位]`） | 目标值 | CN-002 v2.5 §9.4 注 / S14 锚点 |
| `CODEX_LOG_CAP` / `S11_EVENT_CAP` | 512 / 256 | 工程上限 | §3.1 / §3.7 |
| `CODEX_SCHEMA_VERSION` | 1 | 规则 | §3.1 / S13 |

---

## 4. 规则

### 4.1 初现登记（唯一权威）

```
onSettlement(state, settlement, now):
 0  if settlement == null: S11_NOTE NO_SETTLEMENT; return
 1  R2：state.anchorsVersionHash != settlement.anchorsVersionHash
        → ANCHORS_HASH_CHANGED + 记 stats.lastAnchorsVersionHash；**不覆盖** entries[]
 2  candidates = []
 3  for row in settlement.codexPayloads:            # FirstSeenRow（S10 §3.6）
        if row.kind not in PayloadKind: S11_NOTE UNKNOWN_KIND; continue
        candidates += [ {payloadId: row.payloadId, kind: row.kind,
                         roomSeq: row.roomSeq, layerIdx: row.layerIdx} ]
 4  for formId in settlement.discoveredFormIds:     # S10 只收集、不判是否新发现
        if S5.lookup(formId) == null: CODEX_UNKNOWN_FORM{formId}; continue   # R3
        candidates += [ {payloadId: formId, kind: FORM, roomSeq: null, layerIdx: null} ]
 5  for c in candidates（按 candidates 入列序，去重同 payloadId）:
        registerFirstSeen(state, c, settlement.runId, now)
 6  prepareEngrave(state, settlement, now)
 7  checkSecrets(state, settlement, now)
 8  state.stats.runsPlayed += 1; if outcome == VICTORY: runsWon += 1
 9  state.updatedAtMs = now; evt CODEX_SETTLEMENT_DONE（记 S11_NOTE 亦可）

registerFirstSeen(state, c, runId, now):
 0  e = findEntry(state, c.payloadId)              # FORM → entries[formId]；其余 → 目录项（§4.1 注）
 1  if e == null: S11_NOTE UNKNOWN_PAYLOAD; return
 2  e.seenCount += 1
 3  if e.seen: CODEX_DUPLICATE{payloadId}; return  # **不重复盖章、不改写 firstSeen* 字段**
 4  e.seen = true; e.firstSeenRunId = runId; e.firstSeenRoomSeq = c.roomSeq ?? -1; e.firstSeenAtMs = now
 5  firstSeenLog += FirstSeenRecord{..., engravedCandidate: (c.kind == FORM)}
 6  evt CODEX_FIRST_SEEN
```

- **R1 分流**：`codexPayloads[]` 的 `RUNE` / `MODIFIER` / `SECRET_FRAGMENT` / `CODEX` 记进**目录项**（不进 47 条 `entries[]`）；`discoveredFormIds[]` 的 `FORM` 记进**47 条 `entries[]`**。二者不混。
- **`row.firstSeen` 是 S10 的占位 `false`**：S11 **不读它做判定**，只按本函数回填（S10 附录 C-7 / AR-003 §5 遗留 3）。
- **同帧多次同 id** 只盖一次（`seenCount` 仍逐次累加），顺序按 `candidates` 入列序（I2 全序）。

### 4.2 区间图鉴与显示口径

| 分组轴 | 取值 | 来源（只读） |
|---|---|---|
| 条目 | 47 条 `FormEntry` | S5 §3.3 |
| 档位区间 | 9 档 8 阈值 | S2 v0.5 §3.1 |
| 主态 | 7 主态 | S2 v0.5 §4.4 |
| 分期 | MVP 42 / V1 5 | S5 / ART-001 v0.9 §8.1 |

- **已登记显示名与机制**（`nameKey` / `mechanismKey` / `iconKey`），**仍不显示精确配方**（CN-002 §3.3 / §9.2）：`CodexEntry` 与 UI 契约中**不得出现** `recipe` / 权重序列 / 爻符顺序 / `E100` / `C` / `A` 等判定输入字段（A04 / A11）。
- **未发现态**：`template.codex.unknown`（「未见之相」/「Unseen Form」）+ 形码（空框 / 断线纹），**不加载图标**、不占 47 张配额（A08）。
- **`scope == V1` 的 5 条在 MVP 不显示**（但仍在 `entries[]` 里，闭合 A03）。
- 生 tag 5 条图标 **≠ 相激印**，只在图鉴 / 判定明细出现（ART-001 v0.9 §4.3「生不做印、不触号令」不变）。

### 4.3 图标资源映射（R-21 消费，AR-003 §5 遗留 3 对齐）

```
iconResourceName(formId) = "ui_form_" + formId + ".png"     # 全小写 snake_case 由 S5 formId 保证
```

| 项 | 口径 |
|---|---|
| 一一对应 | `entries[].iconKey = "icon.form." + formId` → `ui_form_<formId>.png`，**47 张 = MVP 42 先做 + V1 5 后置**；S11 不另起名（**确认 ART-001 v0.9 §8.1 的〔需核对〕项**） |
| 尺寸 | 图鉴卡 96px / 列表 48px；≤24px 只缩不细化笔触；SVG 源 + PNG 1×/2×；`[占位·待验证]` 由 S11 卡实际尺寸回填 |
| 画法 | 单线线形 + 属性色（ART-001 §2.2 色票，不引入新色相）+ 纸白 1px 描边；**不做逐帧**（归 ART，S11 不判） |
| 不占配额 | 未发现态走 `template.codex.unknown`；S14 锚点表不涉；**不进战斗 HUD** |
| 事件 | 加载成功发 `CODEX_ICON_LOADED{formId, resourceName, sizePx}`；缺资源 → `S11_NOTE ICON_MISSING`（不崩、不画占位方块替代形码） |

### 4.4 铭刻

| 步 | 规则 |
|---|---|
| 1 | `prepareEngrave`：候选 = 本局 `CODEX_FIRST_SEEN` 且 `kind == FORM` 的 `formId` 列表（A05）；空 → `pending = null`，不出 UI |
| 2 | 玩家在结算面板选 **至多 1 个** → `ENGRAVE_PENDING`；跳过 → `pending = null` |
| 3 | `commitEngrave`：`engravedFormId = pending`、`engravedAtRunId = runId`、`usedInRunId = null`、`pending = null`、`stats.engraveCount += 1` → `ENGRAVE_COMMITTED` |
| 4 | 下一局开局：S6 构筑 UI 读 `engravedFormId` → 提供「起手可选」入口；**S11 不改 S1 起始爻符池、不定义骨架配方** |
| 5 | 消费后 `usedInRunId = runId`（防同一铭刻被多局重复消费）；**不自动清空** `engravedFormId`（可再次选同一铭刻，需再 `commit`） |

### 4.5 秘传解锁

```
checkSecrets(state, settlement, now):
 0  for s in state.secrets where !s.unlocked:
 1      hit = evalSecretCondition(s.secretId, settlement, state)   # 只读上游计数器
 2      if hit: s.unlocked = true; s.unlockedAtRunId = settlement.runId
                evt SECRET_UNLOCKED{secretId, unlockTarget}
                if secretId in {COMBINE_PAGE, REVERSE_PAGE}: evt CODEX_PAGE_UNLOCKED{pageId}
 3  stats.secretsUnlocked = count(unlocked)
```

- `evalSecretCondition` **只读**：五行有效占比 / 熵 / `distortCount` / 相激命中数 / `mainState` / `form.inverseLaws` / `Settlement.discoveredFormIds[]`；**S11 不重算 S2 / S7 / S8 判定**。
- 阈值全部 `[占位]`（CN-002 v2.5 §9.4 注），由 S14 v0.2 锚点表 / 试玩标定回填；**S11 不编精确平衡数**（A09）。
- 解锁物的**内容**归 S1 / S4 / S5；S11 只置 `unlocked` 并发事件，不写上游目录。

### 4.6 与 S13 / S12 / S14 的边界

| 边界 | 口径 |
|---|---|
| S13 存档 | S11 只给 `CodexState` 可序列化字段清单（§3.1 全字段；`events` 不序列化、`firstSeenLog` 序列化）；**不写文件、不做云同步、不上报成就**（成就只读 `secrets[]` / `entries[].seen` 联动） |
| S12 篆码 | S11 不生成码；只提供 `engravedFormIds` 与已发现集合作 S12 的上下文（S12 只编码） |
| S14 锚点 | `anchorsVersionHash` 只读快照；元进度经济（初现率 / 铭刻率 / 解锁曲线）只读 `AnchorTable` INITIAL 基线，**不改结构、不编精确数** |
| S6 构筑 UI | 只读「已登记显示名与机制」+ 铭刻起手项；**不接管编辑器判定** |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

> 全部函数 pure（除显式传 `state` 的写者）；无浮点、无 `rand`；`div` 一律 floor（索引 §9.2 `fdiv` 助手口径）；`now` 由工程单调提供，**不读墙钟**。

### 5.1 `buildCodexState(scope)`（开局/首次启动）

```
buildCodexState(scope):
 0  state = CodexState{schemaVersion: 1, anchorsVersionHash: S14.anchorsVersionHash, ...}
 1  for f in S5.FORMS（按 formId 序，47 条）:
        entries += CodexEntry{formId: f.formId, iconKey: f.iconKey,
                             nameKey: f.nameKey, mechanismKey: f.mechanismKey,
                             kind: f.kind, tierBand: f.tierBand, mainState: f.mainState,
                             scope: f.scope, seen: false, firstSeenRunId: null,
                             firstSeenRoomSeq: -1, firstSeenAtMs: -1, seenCount: 0}
 2  secrets = 6 条 SecretState{unlocked:false}
 3  characters = (scope == MVP) ? 1 已解锁 : 3（1.0）
 4  return state
```

### 5.2 `checkCodexInvariants(state)`（CI 用，纯只读）

```
checkCodexInvariants(state) → violations[]:
 0  entries.length == 47 && 各 formId 唯一且 == S5.FORMS 序              # A03
 1  for e in entries: e.iconKey == "icon.form." + e.formId                 # A08
 2  for e in entries where e.seen: e.firstSeenRunId != null && e.firstSeenAtMs >= 0  # A02
 3  engraved.pending == null || (pending ∈ 本局初现 FORM 集)                # A05
 4  secrets.length == 6 && unlocked 计数 == stats.secretsUnlocked           # A06
 5  anchorsVersionHash == stats.lastAnchorsVersionHash || ANCHORS_HASH_CHANGED 已记  # A09
 6  firstSeenLog.length <= 512 && events.length <= 256                      # I2
 7  entries[].* 无 recipe / weightSeq / order / E100 / C / A 字段           # A04 / A11
```

### 5.3 文件落点建议（**只建议，不强制**）

| 项 | 建议路径 |
|---|---|
| 图鉴静态元数据 | `res://data/codex/codex_entries.tres`（47 条，按 `formId` 排序；**只读**，运行时不改） |
| 局外持久态 | `res://user/codex_state.json`（**由 S13 写**；S11 只给 schema） |
| 图标资源 | `res://assets/ui/form/ui_form_<formId>.png`（47 张，ART 出图） |
| 实现 | `res://src/meta/codex_s11.gd`（`CodexState` + `onSettlement` / `registerFirstSeen` / `checkSecrets`）、`res://src/meta/engrave_s11.gd` |

---

## 6. 边界与不变量（B-01..B-20）

| # | 边界 | 期望 |
|---|---|---|
| **B-01** | `Settlement == null` | `S11_NOTE NO_SETTLEMENT`，`CodexState` 不变 |
| **B-02** | 同 `payloadId` 同帧多次 | 只盖一次章；`seenCount` 逐次累加；`CODEX_DUPLICATE` 每次 1 条 |
| **B-03** | `discoveredFormIds[]` 含 S5 查不到的 `formId` | `CODEX_UNKNOWN_FORM`，不造条目、不静默跳过 |
| **B-04** | `codexPayloads[].kind` 未知 | `S11_NOTE UNKNOWN_KIND`，跳过该行 |
| **B-05** | `row.firstSeen == true`（上游误填） | **忽略该字段**，仍按 `registerFirstSeen` 判定（S10 只置 `false` 占位） |
| **B-06** | `scope == MVP` | V1 5 条不显示；铭刻 / 秘传 / 角色不激活；**只做初现记录** |
| **B-07** | `anchorsVersionHash` 变了 | `ANCHORS_HASH_CHANGED`，不覆盖 `entries[]` / 不重算历史统计 |
| **B-08** | 本局无新盖章 | `pending = null`，不出铭刻 UI |
| **B-09** | 铭刻选了非本局初现 | 拒绝 + `S11_NOTE ENGRAVE_NOT_ELIGIBLE` |
| **B-10** | 同一铭刻被多局消费 | `usedInRunId` 防重复；不自动清空 `engravedFormId` |
| **B-11** | 秘传条件同帧多命中 | 按 `secrets[]` 序逐条判，恰 1 条 `SECRET_UNLOCKED` / 条 |
| **B-12** | `ui_form_<formId>.png` 缺失 | `S11_NOTE ICON_MISSING` + 形码；不画占位方块、不崩 |
| **B-13** | 未发现态 | 走 `template.codex.unknown`，不加载图标、不占配额 |
| **B-14** | `firstSeenLog` 超 512 / `events` 超 256 | 环形丢最旧；不影响盖章 / 铭刻 / 解锁 |
| **B-15** | 结算在 `RUN_END` 后重复到达 | `onSettlement` 按 `runId` 幂等：同 `runId` 二次 → `S11_NOTE DUPLICATE_SETTLEMENT`（`stats.runsPlayed` 不重复加） |
| **B-16** | 已发现的 V1 条目在 MVP 显示 | 不显示；`seen` 状态仍保留（切到 V1 后可见） |
| **B-17** | 生 tag 5 条图标 | 只在图鉴 / 判定明细；**不上相激印、不进战斗 HUD** |
| **B-18** | 图鉴 UI 显示配方字段 | 构建期 lint fail（A04 / A11） |
| **B-19** | S13 存档读回旧 `schemaVersion` | S11 只给 schema；迁移归 S13，S11 不猜字段 |
| **B-20** | 与 S12 / S14 交互 | 只读 / 只发事件，不写其状态 |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 不成立时 |
|---|---|---|
| **S10 v0.1** | `Settlement.codexPayloads[]` / `discoveredFormIds[]` / `outcome` / `roomsCleared` / `runId` / `anchorsVersionHash` | null → B-01；重复 `runId` → B-15 |
| **S5 v0.3** | 47 条 `FormEntry` / `iconKey` / `nameKey` / `mechanismKey` / `FORM_ENTRY_COUNT` / `BANNED_TERMS` | 查不到 → `CODEX_UNKNOWN_FORM` |
| **S9 v0.1** | `DropResult` / `enemyId` / `modifierId`（`payloadId` 引用来源） | 缺 → `UNKNOWN_PAYLOAD` |
| **S1 v0.3 / S4 v0.3** | 爻符 / 修饰目录（解锁物 owner） | S11 不写目录 |
| **S2 v0.5 / S3 v0.4** | 9 档 / 7 主态 / 生 tag 5 名（只读分组键） | 不改 |
| **S14 v0.2** | `AnchorTable` / `anchorsVersionHash` / INITIAL 基线 | 不一致 → `ANCHORS_HASH_CHANGED` |
| **ART-001 v0.9 §8.1** | 47 张图标预算 / `ui_form_<formId>.png` / 96·48·24px | 缺资源 → `ICON_MISSING` |
| **S13 / 工程** | `now`（单调） | 不读墙钟 |

### 7.2 输出（给谁）

| 给谁 | 给什么 | 形式 |
|---|---|---|
| **S13** | `CodexState` 可序列化字段清单（§3.1 全字段；`events` 不序列化） | 字段清单；**不定义存档格式** |
| **S12** | `engravedFormId` / 已发现集合（只读上下文） | 字段；**不定义编码** |
| **S6 / 工程 UI** | 已登记 `nameKey` / `mechanismKey` / `iconKey`、未发现态 `template.codex.unknown`、铭刻起手项、`S11_KEY_SET` 16 键 | 只读查询 + 事件 |
| **S1 / S4 / S5** | `SECRET_UNLOCKED{secretId, unlockTarget}`（解锁物内容归上游） | 事件 |
| **S14** | `MetaStats`（初现率 / 铭刻率 / 解锁曲线的只读输入） | 统计字段 |
| **工程** | `S11Evt` 10 类 / `CODEX_ICON_LOADED` | 事件队列 |

### 7.3 不变量（I1–I12）

| # | 不变量 | 可测 |
|---|---|---|
| **I1** | **只读上游**：不写 S1–S10 / S14 任何状态；运行前后其 `.tres` 与源码 `sha256` 不变 | A11 |
| **I2** | **全整数 / 无浮点 / 无 `rand`**；同输入两次跑逐值相等；顺序按入列序 | A14 |
| **I3** | **初现唯一**：`seen false → true` 恰一次，`firstSeen*` 字段写后不改写 | A01 / A02 |
| **I4** | **47 条闭合**：`entries.length == 47`、与 S5 `FORMS` 逐字一致、`iconKey` 派生式一致 | A03 / A08 |
| **I5** | **不泄露配方**：`CodexEntry` / UI 契约无 `recipe` / 权重序列 / 顺序 / `E100` / `C` / `A` | A04 / A11 |
| **I6** | **铭刻 1 / 局**：候选必是本局初现 `FORM`，`pending` 至多 1 | A05 |
| **I7** | **秘传 6 条**：条件只读上游计数器、阈值 `[占位]`、跨局不重复解锁 | A06 / A07 / A09 |
| **I8** | **图标映射**：`icon.form.<formId>` → `ui_form_<formId>.png` 一一对应、47 张、未发现不占额 | A08 |
| **I9** | **键集自持**：`S11_KEY_SET` 16 键（`template.codex.*`）、与 S5 22 / S6 14 / S7 8 / S8 4 / S9 19 / S10 12 / S14 ∅ 不相交 | A10 |
| **I10** | **幂等结算**：同 `runId` 二次 `onSettlement` 不改 `stats` / 不重复盖章 | A02 / B-15 |
| **I11** | **MVP 范围**：只做初现记录；V1 5 条不显示、铭刻/秘传/角色不激活 | A12 |
| **I12** | **S13 / S12 边界**：只给字段清单 / 只读上下文，不写存档、不生成篆码 | A11 |

### 7.4 性能 / 确定性

| 项 | 规则 |
|---|---|
| 帧预算 | `onSettlement` ≤ `CODEX_SETTLE_BUDGET_US`（提案 200 µs / 局末一次，`[占位·待工程实测]`）；`registerFirstSeen` O(1)（`formId` 字典） |
| 确定性输入 | 只依赖 `(CodexState 内容, Settlement, now)`；**不读墙钟、不读随机数** |
| 顺序 | `entries` 按 `formId` 升序（同 S5）；`candidates` 按 `codexPayloads[]` 序 + `discoveredFormIds[]` 序；`secrets` 按 `SecretId` 序 |
| 整数安全 | 全部 `int32` 以内：`firstSeenRoomSeq ≤ 14`、`CODEX_LOG_CAP 512`、`seenCount` 累计 `[占位]` 上限 `INT32_MAX` 前钳制 |
| 幂等 | `onSettlement` 按 `runId`；`registerFirstSeen` 按 `seen` 位 |

---

## 8. 验收

### 8.1 断言（S11-A01..A15）

| # | 断言 | 类型 | 期望 |
|---|---|---|---|
| **S11-A01** | **初现唯一**：同 `payloadId` 连续 3 次出现 → `CODEX_FIRST_SEEN` 恰 1 条、`CODEX_DUPLICATE` 恰 2 条、`seenCount == 3` | 运行期 | 1 / 2 / 3 |
| **S11-A02** | **`firstSeen` 回填**：`row.firstSeen == false`（S10 占位）→ 盖章后 `entries[].seen == true`、`firstSeenRunId` / `RoomSeq` / `AtMs` 三项齐；同 `runId` 二次结算不改 `stats.runsPlayed` | 运行期 | 幂等 |
| **S11-A03** | **47 条闭合**：`buildCodexState(V1).entries.length == 47`，逐条与 S5 `FORMS` 的 `formId` 相等；MVP 42 / V1 5 分期计数一致 | CI 穷举 | 47 / 42 / 5 |
| **S11-A04** | **不泄露配方**：`CodexEntry` schema 与 UI 契约源码无 `recipe` / `weightSeq` / `order` / `E100` / `C` / `A` 字段；UI 只读 `nameKey` / `mechanismKey` / `iconKey` | CI lint | 0 命中 |
| **S11-A05** | **铭刻 1 / 局**：候选 = 本局 `CODEX_FIRST_SEEN ∩ FORM`；选非本局初现 → `ENGRAVE_NOT_ELIGIBLE`；`stats.engraveCount` 恰 +1 | 运行期 | 1 |
| **S11-A06** | **秘传 6 条**：`secrets.length == 6`，逐条条件命中 → `SECRET_UNLOCKED` 恰 1 条 / 条；重复命中不重复解锁；`stats.secretsUnlocked` 同步 | 运行期 | 6 / 6 |
| **S11-A07** | **对照页**：`SECRET_REVERSE_PAGE` 命中（同基础配比两顺序 → 2 个不同法相）→ `CODEX_PAGE_UNLOCKED{reverse}`；`SECRET_COMBINE_PAGE` 同理 | 运行期 | 2 页 |
| **S11-A08** | **图标映射**：47 条 `iconKey` 逐条派生 `ui_form_<formId>.png`；MVP 42 + V1 5 分期；未发现态 0 次 `CODEX_ICON_LOADED`；缺资源 → `ICON_MISSING` 不崩 | lint + 运行期 | 47 / 42 / 5 |
| **S11-A09** | **只读锚点**：`anchorsVersionHash` 不一致 → `ANCHORS_HASH_CHANGED` 且 `entries[]` 不变；6 条阈值全标 `[占位]`，S11 源码无精确平衡数 | CI lint | 0 变更 |
| **S11-A10** | **文本 lint**：`S11_KEY_SET` 16 键、与上游键集不相交、串内无 0–9 字面量、zh ≤16 字 / en ≤40 字符；已发现/未发现双编码 | CI lint | 0 告警 |
| **S11-A11** | **只读上游**：S1–S10 / S14 / ART-001 的 `.tres` 与源码 `sha256` 前后相等；`ResolvedSpell` 前后 byte-equal | CI 哈希 | 0 变更 |
| **S11-A12** | **MVP 范围**：`scope=MVP` → 只 `registerFirstSeen` 生效；V1 5 条不显示、铭刻/秘传/角色不激活 | 运行期 | 1 条路径 |
| **S11-A13** | **环形上限**：`firstSeenLog` 513 条 → 丢最旧、剩 512；`events` 257 → 剩 256；盖章结果不变 | 运行期 | 512 / 256 |
| **S11-A14** | **确定性**：同 `(CodexState, Settlement, now)` 跑两次 → `entries[]` / `firstSeenLog` / `secrets[]` / `events[]` byte-level 相等；无浮点、无 `rand` | 夹具重放 | 相等 |
| **S11-A15** | **事件与键集**：`S11Evt` 10 类齐全；`CODEX_UNKNOWN_FORM` / `UNKNOWN_KIND` / `NO_SETTLEMENT` / `DUPLICATE_SETTLEMENT` 各恰 1 条 | 运行期 | 10 类 |

### 8.2 用例（P01–P16）

| # | 场景 | 关键值 / 期望 |
|---|---|---|
| **P01** | 首次启动 `buildCodexState(V1)` | 47 条、`seen` 全 false、`secrets` 6、`characters` 3（1.0） |
| **P02** | 首次启动 `buildCodexState(MVP)` | 47 条仍在、V1 5 条不显示、`characters` 1、只开放初现路径 |
| **P03** | 结算：`codexPayloads` 3 行 + `discoveredFormIds` 2 个 | `candidates` 5 项；`FORM` 2 项进 47 条 `entries[]`，其余 3 项进目录项（R1 分流） |
| **P04** | 同 id 重复 | `TECH_FIRE` 连出 3 次 → `seenCount 3`、1 条 `CODEX_FIRST_SEEN`、2 条 `CODEX_DUPLICATE` |
| **P05** | `row.firstSeen == true`（上游误填） | 忽略该字段；按 `entries[].seen` 判，不产生假初现 |
| **P06** | 查不到的 `formId` | `CODEX_UNKNOWN_FORM{FOO}`，`entries.length` 仍 47 |
| **P07** | 图标映射 | `TECH_FIRE` → `icon.form.TECH_FIRE` → `ui_form_tech_fire.png`；96px 卡 / 48px 列表各 1 次 `CODEX_ICON_LOADED` |
| **P08** | 未发现态 | `TECH_WATER.seen == false` → `template.codex.unknown`「未见之相」+ 空框形码，0 次图标加载 |
| **P09** | 铭刻 | 本局初现 `TECH_FIRE` / `COMBINE_XX` → 候选 2；选 1 → `engravedFormId` 落值、`engraveCount 1`；下一局 S6 出现起手可选 |
| **P10** | 铭刻越界 | 选未初现的 `LAW_YY` → `ENGRAVE_NOT_ELIGIBLE`，`pending` 清空 |
| **P11** | 秘传「虚爻」 | 五行有效占比全 ≥10% → `SECRET_VOID_RUNE` 解锁、`SECRET_UNLOCKED{解锁物: 虚爻符}` |
| **P12** | 秘传「镇」 | 熵 ≥80 且未失真（或清房熵 <10）→ `SECRET_QUENCH`；重复命中不重复解锁 |
| **P13** | 反排页 | 同基础配比两顺序初现 2 个不同法相 → `CODEX_PAGE_UNLOCKED{reverse}` |
| **P14** | 锚点换版 | `anchorsVersionHash` 变 → `ANCHORS_HASH_CHANGED`，`entries[]` 与 `firstSeenLog` 不变 |
| **P15** | 幂等 / 环形 | 同 `runId` 二次结算 → `DUPLICATE_SETTLEMENT`、`runsPlayed` 不重复加；日志 513 条 → 512 |
| **P16** | 缺资源 / MVP | `ui_form_tech_fire.png` 缺 → `ICON_MISSING` + 形码不崩；`scope=MVP` 下铭刻 UI 不出现 |

### 8.3 占位清单（交 S14 锚点表 / 试玩标定）

| # | 占位 | 值 | 归属 |
|---|---|---|---|
| 1 | `FIRST_SEEN_PER_RUN_TARGET` | 2–5 次 | S14 v0.2 锚点 |
| 2 | 6 条秘传阈值 | `[占位]` | S14 v0.2 锚点 / 试玩 |
| 3 | `ICON_CARD_PX` / `ICON_LIST_PX` / `ICON_MIN_PX` | 96 / 48 / 24 | ART-001 v0.9 §8.1〔待验证〕，由 S11 卡实际尺寸回填 |
| 4 | `CODEX_SETTLE_BUDGET_US` | 200 µs | 工程实测 |
| 5 | `CODEX_LOG_CAP` / `S11_EVENT_CAP` | 512 / 256 | 工程 |
| 6 | 3 名角色的 `startCostCap` / `startRunePoolId` / `tendency` | `[占位]` | S1 / S11（1.0） |
| 7 | 铭刻「起手骨架」配方 | `[占位]` | S1 / S6（S11 只给 `formId`） |
| 8 | 初现率 / 铭刻率 / 解锁曲线 | `[INITIAL 基线]` | S14 v0.2 |

### 8.4 覆盖自查

① 八节（§1–§8）+ 附录 A–D 齐全；② 头部信息表含 GDD-S11 / 系统编号 / 版本 / 上游（CN-002 v2.5 + S5 v0.3 / S10 v0.1 / S9 v0.1 / S14 v0.2 / ART-001 v0.9 / 索引 v1.4 / AR-003）/ 依赖·被依赖 / 题材口径「织法」/ 双语 / Standard / Steam Deck 1280×800；③ **15 断言 + 16 用例 + 20 边界 + 12 不变量**；④ 47 条闭合与分期逐值可算（P01–P03 / P07）；⑤ **未改上游**：CN-002 v2.5 / S1–S10 / S14 v0.2 / ART-001 v0.9 未动（8 条缺口只登记 → 附录 C）；⑥ **只读**：S11 不写 S2 / S5 / S7 / S8 / S10 / S14 状态，写句柄只 `CodexState`；⑦ `S11_KEY_SET` 16 键自持、与上游键集不相交；⑧ 全整数 / 无 `rand` / 幂等结算；⑨ **S13 / S12 / S14 边界**：只给字段清单 / 只读上下文 / 只读锚点，不定义存档、篆码、平衡数值语义。

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.1** | 2026-12-24 | **首版**：§1 职责边界（拥有 8 项 / 不拥有 10 项 / 入参 R1–R3）· §2 目标与体验（P1–P6 / G1–G8 / MVP·1.0·愿景 / 口径与禁用词）· §3 数据契约（`CodexState` / `CodexEntry`·`FirstSeenRecord` / 6 枚举 / `EngraveSlot` / 6 条 `SecretState` / `MetaStats`·`CharacterState` / `S11Evt` 10 类 / 常量表）· §4 规则（初现登记 / 区间图鉴与显示口径 / **图标资源映射 R-21 消费** / 铭刻 / 秘传解锁 / 与 S13·S12·S14 边界）· §5 算法（`buildCodexState` / `checkCodexInvariants` / 文件落点）· §6 边界 B-01..B-20 · §7 接口（输入 / 输出 / I1–I12 / 性能与确定性）· §8 验收（**15 断言 S11-A01..A15 + 16 用例 P01–P16 + 8 占位 + 覆盖自查**）· 附录 B（CN-002 对照 + 决策 D-1..D-9）· 附录 C 缺口 C-1..C-8 · 附录 D `S11_KEY_SET` 16 键。**落版注**：波 3 原派 design-strategist，该成员遇 429 频率限制（重置 2026-12-24 21:30:57）失败；**本文件由主理人按既定任务卡与上游落盘版本代笔完成**，未虚构成员评审结论 |

---

## 附录 B · 上游对照与 GDD 内决策

### B.1 CN-002 v2.5 对照（12 行）

| CN-002 | S11 落点 |
|---|---|
| §3.3 相册（每次初现永久登记） | §4.1 `registerFirstSeen` / §3.2 `CodexEntry.seen` |
| §3.3 已登记显示名与机制、不显示精确配方 | §4.2 / A04 / I5 |
| §3.3 铭刻（1 个本局初现 → 起手可选） | §3.4 / §4.4 / A05 |
| §3.3 秘传解锁（首次达成 → 新爻符/修饰/虚） | §3.5 / §4.5 |
| §3.3 3 名角色（1.0） | §3.6 `CharacterState[3]` |
| §9.2 不显示精确配方 | §4.2 / A04 |
| §9.4 六条秘传与触发条件 | §3.5 六行表 |
| §9.4 v2.5 注（阈值与初现节奏交 S11 / 覆盖率只读 S14） | §3.5 / §8.3 / A09 |
| §13.1 MVP 只做初现记录 | §2.3 / A12 |
| §13.3 1.0 全量 | §2.3 |
| §16.1 S11 行（P1 / 依赖 S5, S10 / 下游 S12, S13） | 头部 / §1.2 / §7.2 |
| §16.1 依赖图 `S11 → S12 → S13` | §4.6 / §7.2 |

### B.2 GDD 内决策（D-1..D-9，**不动上游**）

| # | 决策 | 理由 |
|---|---|---|
| **D-1** | **`row.firstSeen` 只作占位，S11 不读它判初现** | S10 只置 `false`（S10 附录 C-7 / AR-003 §5）；判定唯一源 = `CodexEntry.seen` |
| **D-2** | **R1 双输入分流**：`codexPayloads[]` → 目录项，`discoveredFormIds[]` → 47 条 `entries[]` | S10 §3.6 明确两者来源不同、不互相替代 |
| **D-3** | **V1 5 条在 `entries[]` 里保留、MVP 只是不显示** | 闭合 A03 与 ART-001 v0.9「`scope = V1` 条目不显示」同时满足 |
| **D-4** | **确认 `ui_form_<formId>.png` 命名**（ART-001 v0.9 §8.1 的〔需核对〕项） | AR-003 §5 遗留 3；47 张与 `iconKey` 一一对应，不另起名 |
| **D-5** | **铭刻不定义「起手骨架」配方**，只给 `formId` | S1 / S6 持有起始爻符池；S11 不越界（CN-003 §3.3 只说「带它骨架」） |
| **D-6** | **秘传条件只读上游计数器**，阈值全标 `[占位]` | CN-002 v2.5 §9.4 注；S11 不重算 S2/S7/S8 判定 |
| **D-7** | **`onSettlement` 按 `runId` 幂等** | 防结算面板重入 / 云存档回放重复加统计 |
| **D-8** | **未发现态不加载图标、不占 47 张配额** | ART-001 v0.9 §8.1「未发现态走 `template.codex.unknown`，不占图标配额」 |
| **D-9** | **`S11_KEY_SET` 用 `template.codex.*` 组并含 `unknown`** | ART-001 v0.9 已引用该键；由 S11 自持可避免第二份定义 |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 发现 | 位置 | 影响 | S11 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | `CodexEntry.tierBand` / `mainState` 在 S5 条目里未显式给列 | S5 §3.3 47 条清单；§3.2 | 图鉴的 9 档 / 7 主态分组键无静态来源 | S11 按 `formId` 的 `kind` + S2 只读映射推分组，标 `[占位·待 S5 补列]`；**不改 S5** | S5 / 工程 |
| **C-2** | 47 张图标的 96/48/24px 是〔待验证〕占位 | ART-001 v0.9 §8.1 | 图鉴卡实际尺寸未定 | 沿用占位、由 S11 卡尺寸回填（A08 / §8.3 第 3 项） | ART / S11 |
| **C-3** | 铭刻「起手骨架」配方未定义 | CN-002 §3.3；S1 v0.3 | 「带它骨架的初始咒线」无 owner | S11 只给 `engravedFormId`（D-5） | S1 / S6 |
| **C-4** | 6 条秘传触发条件的**计数器来源**散在 S2/S7/S8/S10 | CN-002 §9.4 | `evalSecretCondition` 需跨文档读 | 只读上游字段清单（§4.5）；阈值 `[占位]`，不改上游 | S14 / 工程 |
| **C-5** | 3 名角色的起始参数 `[占位]` | CN-002 §3.3；§3.6 | 1.0 才用 | `CharacterState` 留字段，MVP 恒 1 名 | S1 / S11（1.0） |
| **C-6** | `CodexState` 存档 schema 迁移 | §3.1 `schemaVersion`；S13 未写 | 旧档读回无规则 | S11 只给 schema，**迁移归 S13** | **S13** |
| **C-7** | 篆码里要不要带已发现集合 | CN-002 §9.5；S12 未写 | 码长 8–12 字符可能不够 | S11 只提供只读上下文（§4.6），编码取舍归 S12 | **S12** |
| **C-8** | 元进度经济精确数（初现率 / 铭刻率 / 解锁曲线） | CN-002 v2.5 §9.4 注 | 试玩前无值 | 全标 `[INITIAL 基线]`、只读 S14 锚点表（A09） | **S14 v0.2** 标定 |

> **不阻塞项**：C-2/C-3/C-5 由 1.0 或试玩承接；C-1/C-4 归 S5 / 工程只读核对；C-6/C-7/C-8 归 S13 / S12 / S14。**S11 不据此改任何上游文件**。

---

## 附录 D · S11 自持文本键（`S11_KEY_SET`，16 键 × zh / en）

| `textKey` | args | zh | en | 用途 / 何时出现 |
|---|---|---|---|---|
| `template.codex.unknown` | — | `未见之相` | `Unseen Form` | 未发现态（ART-001 v0.9 §8.1 已引用） |
| `template.codex.title` | — | `织纹册` | `Pattern Codex` | 相册标题 |
| `template.codex.firstseen` | 0 `name` | `初现 · {0}` | `First Sighting · {0}` | `CODEX_FIRST_SEEN` |
| `template.codex.duplicate` | — | `已入册` | `Already Recorded` | `CODEX_DUPLICATE` |
| `template.codex.page` | 0 `idx`（整数） | `第 {0} 页` | `Page {0}` | 相册分页 |
| `template.codex.band` | 0 `name` | `区间 · {0}` | `Band · {0}` | 9 档分组标题 |
| `template.codex.state` | 0 `name` | `主态 · {0}` | `Aspect · {0}` | 7 主态分组标题 |
| `template.codex.scope` | 0 `name` | `分期 · {0}` | `Stage · {0}` | MVP 42 / V1 5 |
| `template.codex.engrave` | — | `铭刻` | `Engrave` | 铭刻按钮 |
| `template.codex.engrave.pick` | 0 `n`（整数） | `选 {0} 枚纹样` | `Pick {0} pattern` | `ENGRAVE_PENDING` |
| `template.codex.engrave.done` | — | `已铭刻` | `Engraved` | `ENGRAVE_COMMITTED` |
| `template.codex.secret` | — | `秘传` | `Secret Art` | 秘传区标题 |
| `template.codex.secret.unlocked` | 0 `name` | `解锁 · {0}` | `Unlocked · {0}` | `SECRET_UNLOCKED` |
| `template.codex.secret.locked` | — | `未解` | `Locked` | 未解锁态（双编码） |
| `template.codex.page.unlocked` | 0 `name` | `新页 · {0}` | `New Page · {0}` | `CODEX_PAGE_UNLOCKED` |
| `template.codex.icon.missing` | — | `纹样待补` | `Pattern Pending` | `ICON_MISSING`（形码替代） |

> 键名文法同 S5/S6/S7/S8/S9/S10（`template.<组>.<码>`）；**`组 = codex` 专属 S11**，与 `S5_KEY_SET` 22 / `S6_KEY_SET` 14 / `S7_KEY_SET` 8 / `S8_KEY_SET` 4 / `S9_KEY_SET` 19 / `S10_KEY_SET` 12 / `S14_KEY_SET` ∅ **均不相交**；`template.codex.unknown` 即 ART-001 v0.9 §8.1 引用的未发现态键（D-9）。
> **不重建**：法相名 / 机制名（S5 `template.form.*` / `template.*` 22 键）、判定说明（S5 `template.trace.*`）、警告（S5 `template.warn.*` 8 码）、编辑器错误（S6 `template.err.*` 14 键）、层词条（S9 `template.layer.*` 13 键）、层房进度（S10 `template.run.*` 12 键）。
> 串内**无 0–9 字面量**（数字走 `{0}` / args）；zh ≤16 字 / en ≤40 字符、英文宽度预留 ×1.35（ART-001 v0.9 §3.6 / §4.9）；已发现 / 未发现 用**文字 + 形码**双编码，不只靠灰化。
