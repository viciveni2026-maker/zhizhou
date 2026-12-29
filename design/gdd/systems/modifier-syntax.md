# 系统 GDD · S4 修饰与句法编译（Modifier & Syntax Compiler）

| 字段 | 内容 |
|---|---|
| 系统编号 | **S4** |
| GDD 编号 | **GDD-S4** |
| 版本 | **v0.3**（Phase 2 首波 · 句法读；**v0.3 = AR-002 回修 R-03（`reactionMarks.formId`）+ C2-9（叠乘 → 同种叠乘 / 异种正交）+ S8 附录 C-5（`镇` params 落值 20 / 上限 3）**；v0.2 = 仅对齐上游引用至 CN-002 v2.1（AR-001 R-16）） |
| 上游 | **CN-002 v2.1** §4.3（修饰符表）、§6.5（段与结、「引」）、§5.3 Step 8（段表）、§13.1（MVP 3 修饰）、§8.2（U5：修饰不入量锚、单列效果预算）、§9.4（「镇」1.0）、§6.6（念费→冷却/过载）；v2.1 的 D1/D2/D3 三项裁定**不触及本系统**（见附录 B） |
| 依赖系统 | **S1**（`w`/`W`/`totalCost`/Step 0 合法性/势）、**S3**（只读 `E100`/`C`/边界与相激标记） |
| 被依赖系统 | **S5**（段文本/效果表）、**S6**（编辑器念费预算、段序 UI、`引` 箭头）、**S7**（执行段表）、**S8**（「镇」泄熵）、**S14**（效果预算表落值） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-22 |
| 状态 | 首波产出 v0.3（**AR-002 回修 3 条 + S8 附录 C-5**；规则数值 / 用例向量不变），待用户审阅 |
| 数值约定 | 修饰念费（2/1/1/1/2/2）、效果参数（×3/40%、0.5s、+2、50%、半径 2 格）、结式 +20% 均为 `[占位]`；**句法规则（附着、叠乘顺序、不改权重、占念费、结在末段）为定稿口径**，逐字对齐 CN-002 v2.1 |

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**定义修饰目录（6 个 + 1.0「镇」）与句法规则：把每枚修饰附着到「其后最近的元素爻」，同爻多修饰按书写顺序叠乘，标记「结」（线序末段 +20%），并把线编译成段列表 `Segment[]`（属性 / 基础 `w` / 有效 `E100` / 修饰链 / 相激标记 / 结式标记 / 执行顺序与「引」的提前触发）。**

> CN-002 §5.1 的第四读法：**句法读（顺序/修饰）回答"它怎么动"**；修饰**不占权重**，只花念买句法。

### 1.2 本系统负责（in scope）

| # | 负责内容 | 对应 CN-002 |
|---|---|---|
| 1 | 修饰目录（数据表）：`裂 / 延 / 穿`（MVP）+ `引 / 返 / 爆`（1.0）+ `镇`（1.0，泄熵） | §4.3、§13.1、§9.4 |
| 2 | 修饰**念费**（`ModifierDef.cost`）——S1 求和为 `modifierCost` | §4.3、§5.3 Step 0 |
| 3 | **附着规则**：作用于**其后最近的元素爻**（即"该段"）；多个按书写顺序成链 | §4.3 注 |
| 4 | **叠乘**：同爻多修饰**按书写顺序**依次作用（链序 = 书写序） | §4.3、§5.3 Step 8 |
| 5 | **不改权重**：修饰不进 `w`/`S_attr`/`W`，**不进 S3 相邻** → `C/E100/A/T/p/九档/法相名` 全不变 | §4.3 注 |
| 6 | **「结」**：线序**末段** `+20%` `[占位]`（`isCoda` 标记 + 常量 `codaMultiplierPpm=1200`） | §6.5 |
| 7 | **段列表** `Segment[]` 编译：段序 / 修饰链 / 相激标记映射（生 tag 附后段；激 对撞锚于边界→后段）/ 结标记 / `引` 提前触发（`pulls` / `pulledBy`） | §5.3 Step 8 段表、§6.5 |
| 8 | **效果预算表骨架**（U5：修饰不进「每点念期望强度」锚，单列；数值由 S14 落表） | §8.2、§15.1 U5 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不负责的事 | 归属 | 说明 |
|---|---|---|
| 合法性（`E-01…E-09`）、`W`/`totalCost`/势/冷却/过载 | **S1** | S4 读 `LineVerdict`；**不重复校验**（只断言 S1 已通过） |
| 相邻关系、`C`、`E100`、相激名 | **S3** | S4 只**搬运** `E100` 与 `boundaries` 到段上 |
| 有效占比/九档/席位/法相/命名 | **S2** | 修饰不改这些（§4.3 断言） |
| **段强度结算、弹道、伤害、范围、命中、时序、对撞执行、`结` 的乘法落地、`引` 的实际提前量** | **S7** | S4 只交 `Segment` 的**数据**（含 `isCoda`、`pulls`、`modifiers` 链序） |
| 修饰数值/预算的标定 | **S14** | S4 的 `params` 全是 `[占位]`，表结构齐全 |
| 修饰文案、图标、动效 | **S5 / ART-001** | S4 只给 `modifierId` 与 `displayKey`（引用键） |
| 熵累计、失真、泄熵数值（「镇」） | **S8** | 1.0；S4 只登记 `QUENCH` 修饰与其念费 |

---

## 2. 设计目标与体验映射

| 支柱 / 目标 | S4 的承担 | 可验证标准 |
|---|---|---|
| **P2 顺序不是装饰** | ① 修饰附着"其后最近爻" → 位置决定句法；②「引」改变执行顺序 | 交换修饰位置/顺序 → `segments[].modifiers` 链变；`pulls` 变 |
| **P4 强必有代价** | 修饰**占念费** → 进 `totalCost` → 冷却与过载；与"多买一点比例"直接在 12 念预算里竞争（G2） | `totalCost == W + Σcost`；加 1 修饰 → 冷却 `+250ms`；`totalCost` 跨 10 → 过载 |
| **P4 代价可见（U5）** | 修饰**不进量锚**（`1 E = 8 期望伤害` 不覆盖修饰）；走**效果预算表**（覆盖/时机/命中/控制四维估值） | S14 锚点表不得含"修饰=多少 E"的换算；本 GDD §4.6 提供表骨架 |
| **P6 每按一次都能看到你排的线跑起来** | 段表就是"玩家排的序"的机器可读版（段序 + 修饰链 + 相激标记 + 结徽） | `SegmentList` 与 UI 列表一一对应（S6 直接渲染） |
| **认知负荷** | 修饰只回答"这一段怎么走"；**不参与配比**（不出现于占比条/档位/法相名） | `p_attr` 与 `spellName` 在加/删修饰前后**逐字不变** |

---

## 3. 数据契约

### 3.1 `ModifierId` 枚举（7 值）

| 枚举 | 中文 | 键 | 范围 `scope` | 一句话（照 CN-002 §4.3 / §9.4） |
|---|---|---|---|---|
| `SPLIT` | **裂** | `MOD_SPLIT` | `MVP` | 该段分裂 ×3，每发 40% 强度 |
| `DELAY` | **延** | `MOD_DELAY` | `MVP` | 该段延迟 0.5 秒后触发（期间可预蓄/移动） |
| `PIERCE` | **穿** | `MOD_PIERCE` | `MVP` | 该段穿透 +2 个目标 |
| `PULL` | **引** | `MOD_PULL` | `V1` | 该段命中后立即「牵出」其后最近的一段（提前触发，形成追猎） |
| `RETURN` | **返** | `MOD_RETURN` | `V1` | 该段回旋折返，回程 50% 强度再命中一次 |
| `BURST` | **爆** | `MOD_BURST` | `V1` | 该段结束时在落点产生范围爆炸（半径 2 格） |
| `QUENCH` | **镇** | `MOD_QUENCH` | `V1` | 1.0 泄熵修饰（消耗念，泄熵；数值由 S8） |

### 3.2 `ModifierDef`（数据表字段）

| 字段 | 类型 | 单位 | 取值范围 / 枚举 | 默认 | 说明 |
|---|---|---|---|---|---|
| `modifierId` | string | — | `MOD_*`（稳定主键） | — | 不本地化 |
| `name` | string | — | 裂/延/穿/引/返/爆/镇 | — | 显示名（S5 可本地化键） |
| `cost` | int | 念 | `1` 或 `2` `[占位]` | — | **修饰念费**；进 `modifierCost` |
| `scope` | enum | — | `MVP` / `V1` | `V1` | MVP 只用 `SPLIT/DELAY/PIERCE` |
| `attachRule` | enum | — | `FOLLOWING_ELEMENT`（唯一值） | 同 | 附着"其后最近元素爻" |
| `effectKind` | enum | — | `SPLIT / DELAY / PIERCE / PULL / RETURN / BURST / QUENCH` | — | 与 `modifierId` 一一对应 |
| `params` | object | — | 见 §3.3 | — | 全 `[占位]`；S7 消费 |
| `budgetDims[]` | enum[] | — | `覆盖 / 时机 / 命中数 / 控制 / 熵管理` | — | 效果预算表维度（U5） |
| `implementer` | enum | — | `S7`（`QUENCH` → `S8`） | `S7` | 谁执行 |
| `displayKey` | string | — | 引用键 | — | 美术/文案引用（非美术规格） |

### 3.3 修饰数据表（全表，`[占位]`）

| `modifierId` | 名 | `cost` | `scope` | `params`（`[占位]`） | `budgetDims` | 执行 |
|---|---|---|---|---|---|---|
| `MOD_SPLIT` | 裂 | **2** | `MVP` | `{splitCount: 3, perShotScalePpm: 400}` | 覆盖 / 命中数 | S7 |
| `MOD_DELAY` | 延 | **1** | `MVP` | `{delayMs: 500}` | 时机 | S7 |
| `MOD_PIERCE` | 穿 | **1** | `MVP` | `{pierceAdd: 2}` | 命中数 | S7 |
| `MOD_PULL` | 引 | **1** | `V1` | `{pullNextSegment: true}` | 时机 | S7 |
| `MOD_RETURN` | 返 | **2** | `V1` | `{returnScalePpm: 500}` | 命中数 | S7 |
| `MOD_BURST` | 爆 | **2** | `V1` | `{radiusCells: 2}` | 覆盖 | S7 |
| `MOD_QUENCH` | 镇 | `[占位]`（建议 1） | `V1` | **`{entropyRelief: 20}`**（`[占位·待 S14]`；**v0.3 · S8 附录 C-5**：= GDD-S8 `QUENCH_VENT`）、`stackCap: 3`（多枚 **加算**、上限 3 枚） | 熵管理 | **S8**（`entropyRelief` / `stackCap` 落值；S8 §4.7） |

> **MVP 上架 = 裂 / 延 / 穿**（与 CN-002 §13.1 一致）；`引/返/爆/镇` 在 MVP 构建里应不可选（S1 `E-09`）。**「镇」的 `entropyRelief` / `stackCap` 由 S8 落下（v0.3）；`cost` 仍 `[占位]`、归 S1/S4**。

### 3.4 `ModifierInstance` / `Segment` / `SegmentList`

```
ModifierInstance {
  tokenIdx: int,            # 该修饰在原线 tokens 里的下标
  modifierId: ModifierId,
  order: int                # 同一元素爻上的书写序（0,1,2…）
}
Segment {
  index: int,               # 段序（0-based，= elemIdx）
  tokenIdx: int,            # 该元素爻在原线 tokens 的下标
  elemIdx: int,             # = index（元素爻序列下标，与 S3 runes[i] 对齐）
  runeId: string, element: ElementType, w: int,
  e100: int,                # 来自 S3（含相邻修正；只读）
  c: int,                   # 来自 S3（只读；供判定说明）
  modifiers: ModifierInstance[],           # 按书写顺序（叠乘链序）
  isCoda: bool,             # 线序末段（结）：+20% `[占位]`
  pulls: int|null,          # 仅带 PULL 且非末段 → index+1
  pulledBy: int[],          # 哪些段把它"牵出"
  reactionMarks: [ { kind: "GENERATE"|"CLASH", tag: string, formId: string, boundaryIdx: int,
                     sink: "ON_TARGET"|"EVENT" } ]   # 来自 S3
}
SegmentList {
  segments: Segment[],
  codaIdx: int,                       # = segments.length − 1
  codaMultiplierPpm: int,             # 1200 `[占位]`
  modifierCost: int,                  # Σ cost（应与 S1 LineVerdict.modifierCost 相等）
  pullEdges: [ {from: int, to: int} ],
  hasCoda: bool                       # 恒 true（≥1 段）
}
```

| 字段 | 类型 | 单位 | 取值范围 | 默认 |
|---|---|---|---|---|
| `order` | int | — | `0..k−1`（k = 同爻修饰数 ≤ 该线修饰总数 ≤ 12） | — |
| `e100` | int | E100 | `w×{60,75,85,100,110,125}` | — |
| `isCoda` | bool | — | 恰 1 段为 `true`（`index == n−1`） | `false` |
| `pulls` | int \| null | 段下标 | `i+1` 或 `null` | `null` |
| `reactionMarks.sink` | enum | — | `GENERATE → ON_TARGET`（后段留效果，如焦土）；`CLASH → EVENT`（对撞事件） | — |
| `reactionMarks.formId` | string | — | **v0.3 · R-03**：由 `tag` 按 `TAG_TO_FORM_ID`（10 行，**只读 = S5 §4.5.4 / §3.3 的名→`formId` 表**）映射：`蒸爆→CLASH_WATER_FIRE`、`熔断→CLASH_FIRE_METAL`、`伐→CLASH_METAL_WOOD`、`破土→CLASH_WOOD_EARTH`、`截流→CLASH_EARTH_WATER`、`焦土→GEN_FIRE_EARTH`、`薪火→GEN_WOOD_FIRE`、`矿脉→GEN_EARTH_METAL`、`凝露→GEN_METAL_WATER`、`抽枝→GEN_WATER_WOOD`；查不到 → 断言 fail | — |

### 3.5 常量表（S4 拥有）

| 常量 | 值 | 说明 |
|---|---|---|
| `ATTACH_RULE` | `FOLLOWING_ELEMENT` | 附着"其后最近元素爻" |
| `STACK_RULE` | `MULTIPLICATIVE_IN_WRITTEN_ORDER` | 同爻多修饰：**同种叠乘（书写序）、异种正交**（v0.3 · C2-9，见 §4.2） |
| `CODA_MULTIPLIER_PPM` | `1200`（+20%）`[占位]` | 结 |
| `CODA_TARGET` | `线序末段`（`index == n−1`） | **不受「引」影响** |
| `MVP_MODIFIERS` | `{SPLIT, DELAY, PIERCE}` | 范围门 |
| `V1_MODIFIERS` | `{PULL, RETURN, BURST, QUENCH}` | 范围门 |
| `TAG_TO_FORM_ID` | 10 行（上表 `reactionMarks.formId` 列） | **只读 S5 §4.5.4**（S5 为唯一定名处；S4 只搬运，不另造） |
| `QUENCH_STACK_CAP`（S8 所有） | `3` 枚 `[占位]` | 多枚 `镇` 的泄熵加算上限（GDD-S8 §3.9 / §4.7） |

---

## 4. 规则与判定细则

### 4.1 附着（逐字 CN-002 §4.3 注）

- 修饰**作用于其后最近的一个元素爻**（"该段"）。**一个修饰只附 1 段**（不是"其后所有"）。
- 附着判定按 **token 序**（不是元素序）：`[裂][火3]` → 裂附 `火3`；`[火3][裂][土1]` → 裂附 `土1`；`[火1][裂]` → **非法**（S1 `E-03`，修饰后无爻）。
- **修饰不算一爻**：S3 的相邻判定**只在元素爻序列上取**（元素爻下标 `elemIdx` 与 `Segment.index` 一一对应）→ 修饰**不打断相邻**（`[火1][裂][土1]` 的 `E100` 与 `[火1][土1]` 相同，见 S3-A10）。
- **修饰不产生段**：段数 == 元素爻数（`segments.length == elementCount ≥ 1`）。

### 4.2 叠乘（同爻多修饰）

- 同一爻上的多个修饰**按书写顺序**排成链 `modifiers[0..k−1]`（`order` = 书写序）。
- **v0.3 改写（AR-002 C2-9 / R-09 · 与 S7 §4.4 / 附录 C-9 对齐）：三类 MVP 修饰彼此正交，只有同种重复才叠乘**：
  - **异种正交**：`裂` / `延` / `穿` 各作用于不同维度（弹数、时机、穿透）→ **链序不产生行为差**：`[裂][延][火3]` ≡ `[延][裂][火3]`（数据层 `modifiers[].order` 仍不同，供溯源与调试；S7 执行结果逐字段相等）。
  - **同种叠乘**：同爻有 k 枚 `裂` → 发数 `3^k`、每发 `400^k` ‰；**截断 `SPLIT_STACK_MAX_SHOTS 9`**（归 S7，S7 §4.4）。`延` 加算（每枚 `+delayMs`）、`穿` 加算（每枚 `+pierceAdd`）。
  - **S4 的职责仍是保序**（`modifiers[]` 按书写序）与**原样搬运参数**；数值行为与叠乘截断归 **S7**（`[占位]`，S7 §4.4 / §5.5）。
- **不再说「顺序有意义」**：v0.2 的「`[裂][延][火3]` ≠ `[延][裂][火3]`」已由本节取代（**行为同**；见 §6 #5/#6 改写）。
- 不相邻的修饰互不影响（例如 `[裂][火1][穿][火2]`：裂→火1，穿→火2，两段各带 1 个修饰）。

### 4.3 不改权重、只占念费（逐字 CN-002 §4.3 注 + §13.1）

| 量 | 加/删修饰后是否变化 | 断言 |
|---|---|---|
| `baseWeight` / `wSum=W` / `S_attr` | **不变** | S4-A08 |
| S3 的 `C` / `E100` / `A_attr` / `T` / 关系 / 相激 | **不变** | S4-A08 |
| S2 的 `pPermille` / `tier` / `seats` / `mainState` / `spellName` / 逆法 / 熵增量 | **不变** | S4-A09 |
| `modifierCost` → `totalCost` | **变**（+修饰念费） | S4-A07 |
| `cooldownMs`（= totalCost × 250）、`overloaded`（totalCost ≥ 10） | **可变**（经 `totalCost`） | S4-A07 |
| **势 `scale`**（读 `W`，`W` 不含修饰） | **不变** | S1-A06/S4-A10 |

> 例（CN-002 Ex13A）：`[裂][火3][火3][火1]` → `W=7`（势 **宗**，×1.50）、`modifierCost=2`、`totalCost=9`（不过载）、`cooldownMs=2250`。对比 Ex13B `[火3]×4`：`W=12`（势 **禁**）、`totalCost=12`、过载、3000ms。

### 4.4 「结」（coda）——归层决定

- **判定**：`isCoda = (index == segments.length − 1)`（**线序末段**）；**不受「引」/「延」/执行顺序影响**（`引` 拉早执行不改变"谁是末段"）。
- **归属**：**S4 定义并产出**（`isCoda` 标记 + `codaMultiplierPpm=1200` 常量）；**数值乘算在 S7 段强度结算里执行**（S4 不结算伤害）。
- **结算位置（S7 口径）**：`段强度 = (E100/100) × 势倍率 × (isCoda ? 1.20 : 1.00) × 修饰链效果`；即**结在修饰链之后**再乘（`[占位]`；若 S14 认为应在链前，只改 S7 一处，S4 输出不变）。
- 为什么放末段：把**高 E 的爻放末位**有真实收益 → 顺序轴（P2）有直接回报（CN-002 §6.5）。

### 4.5 段、执行顺序与「引」

- 段序 = 线序（`Segment.index` 升序）；`execOrder` 默认 = 段序。
- **「引」（`MOD_PULL`）**：该段**命中后立即**牵出其后最近的一段（`pulls = index + 1`），使其提前触发（S7 决定提前量与并发规则 `[占位]`）；被牵出的段 `pulledBy += [index]`。
  - `引` 在**末段** → `pulls = null`（其后无段；**不是非法**，只是无效果；`verdictTrace` 记一条 info）。
  - 多段各带 `引` → 各自 `pulls = i+1`；`[引][火1][引][火1]` → 段0 `pulls=1`、段1（末段）`pulls=null`。
  - 被牵出段的 `isCoda` 不变（仍是线序末段 → 仍吃 +20%）。
- **「延」（`MOD_DELAY`）**只改该段触发时机（+500ms `[占位]`），不改段序/段数。
- **「裂」**把 1 段变 3 发（每发 40% `[占位]`）→ 段数不变，**弹数**变（S7 的池化/预算由工程把关）。

### 4.6 效果预算表骨架（U5：单列，不进量锚；数值由 S14 落表）

> **原则**：`1 E = 8 期望伤害` 的量锚**只覆盖基础规则与权重/修正**；修饰的价值用 **4 维效果预算** 估值，不与 E 换算。

| `modifierId` | 覆盖维 `[占位]` | 时机维 `[占位]` | 命中数维 `[占位]` | 控制维 `[占位]` | 估计方法（S14） | 目标档 `[占位]` |
|---|---|---|---|---|---|---|
| `MOD_SPLIT` 裂（cost 2） | 中（3 发扇形） | — | 高（×3） | — | 期望命中数 × 每发 40% × 覆盖概率 | 每 2 念 ≈ +1 次命中 |
| `MOD_DELAY` 延（cost 1） | — | 高（预蓄 0.5s） | — | — | 生存窗口 / 预判命中率（主观量表） | 定性「中」 |
| `MOD_PIERCE` 穿（cost 1） | — | — | 中（+2 目标） | — | 平均队列 2.2 敌的贯穿期望 `[占位]` | 每 1 念 ≈ +0.8 命中 |
| `MOD_PULL` 引（cost 1） | — | 高（追猎/连段） | 中 | 中 | 对移动目标的有效命中率提升 `[占位]` | 定性「中–高」 |
| `MOD_RETURN` 返（cost 2） | — | — | 中（回程 50%） | — | 回程命中率 × 50% `[占位]` | — |
| `MOD_BURST` 爆（cost 2） | 高（半径 2 格） | — | 高（范围） | — | 落点 2 格内敌数期望 `[占位]` | — |
| `MOD_QUENCH` 镇（`[占位]`） | — | — | — | 高（泄熵） | 每次施放 泄熵 `[占位]`（S8） | 1.0 |

- 表由 **S14 落值**（本 GDD 只给结构）；`S14` 验收要求：同一 `modifierId` 的 `params` 改动，只需改表 1 处 + 回归"效果预算 vs 实测命中/生存窗口"。

### 4.7 范围分层

| 项 | MVP（5–7 周）`[占位]` | 1.0 | 后续 |
|---|---|---|---|
| 修饰上架 | **裂 / 延 / 穿** | 6 个（+ 引 / 返 / 爆） | 「镇」（S8）/ 更多 |
| 修饰位合计 | 三修饰 `读 → 挂` | 全 6 | 同上 |
| 1.0「辅线」 | —（两线） | 可选第 3 线（只放 1–2 修饰的小口） | 更多 |
| 预制 UI | 列表型（上下箭头 + 点选） | 拖拽 | — |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

### 5.1 `compileSegments(lineVerdict, adjacency, modifierCatalog) → SegmentList`

```
 1  require(lineVerdict.ok == true)                # S1 已过 Step 0；否则直接返回 Err(E-xx)
 2  pending = []; segments = []; modifierCost = 0
 3  for (tokenIdx, t) in line.tokens:              # 左→右（书写序）
 4      if t.kind == MODIFIER:
 5          m = modifierCatalog[t.modifierId]
 6          pending.append({ tokenIdx, modifierId: t.modifierId, order: pending.length })
 7          modifierCost += m.cost
 8          continue
 9      # t.kind == ELEMENT
10      elemIdx = segments.length
11      seg = { index: elemIdx, tokenIdx, elemIdx,
12              runeId: t.runeId, element: t.element, w: t.w,
13              e100: adjacency.runes[elemIdx].e100,
14              c:    adjacency.runes[elemIdx].c,
15              modifiers: pending,               # 书写序（order 升序）
16              isCoda: false, pulls: null, pulledBy: [], reactionMarks: [] }
17      segments.append(seg); pending = []
18  assert(pending.length == 0 && modifierCost == lineVerdict.modifierCost)   # S1 已拦 E-03
19  n = segments.length                             # n ≥ 1（S1 已拦 E-02）
20  for i in 0..n−1: segments[i].isCoda = (i == n−1)
21  pullEdges = []
22  for i in 0..n−1:
23      if hasModifier(segments[i], MOD_PULL) && i < n−1:
24          segments[i].pulls = i+1
25          segments[i+1].pulledBy.append(i)
26          pullEdges.append({from:i, to:i+1})
27  for b in adjacency.boundaries:                   # 相激标记 → 段
28      if b.generateTag != null:
29          segments[b.nextElemIdx].reactionMarks.append(
30              {kind:"GENERATE", tag:b.generateTag, formId:TAG_TO_FORM_ID[b.generateTag], boundaryIdx:b.boundaryIdx, sink:"ON_TARGET"})
31      if b.relation == CLASH:
32          segments[b.nextElemIdx].reactionMarks.append(
33              {kind:"CLASH", tag:b.clashTag, formId:TAG_TO_FORM_ID[b.clashTag], boundaryIdx:b.boundaryIdx, sink:"EVENT"})
34  return SegmentList{ segments, codaIdx: n−1, codaMultiplierPpm: 1200,
35                      modifierCost, pullEdges, hasCoda: true }
```

- **复杂度** `O(#tokens)`；无除法、无浮点；纯函数。
- **段数 == 元素爻数**；**修饰不进 `e100`**（只搬运 S3 的值）。

### 5.2 `hasModifier(segment, id)` / `modifierChain(segment)`

```
hasModifier(seg, id) = any(m.modifierId == id for m in seg.modifiers)
modifierChain(seg)   = seg.modifiers sorted by order ascending         # 已是书写序
```

### 5.3 与 S7 的执行约定（**契约，非实现**）

| 项 | S4 给什么 | S7 怎么做 |
|---|---|---|
| 段强度底 | `segments[i].e100`、`w` | `base = e100/100 × scale.multPpm/1000` |
| 结 | `isCoda` + `codaMultiplierPpm` | 在修饰链之后 `× codaMultiplierPpm/1000` |
| 修饰链 | `modifiers[]` 按 `order` | 按序应用（叠乘）各 `params` |
| 相激 | `reactionMarks[]` | `GENERATE` → 后段落点效果（如焦土）；`CLASH` → 触发 1 次对撞（`clashTag`） |
| 引 | `pulls` / `pulledBy` | 命中后立即触发 `pulls` 段（时序 `[占位]`） |
| 念费 | `modifierCost`（= S1 已算） | 不重算 |

---

## 6. 边界情形（逐条给结果）

| # | 输入（线） | 结果 | 依据 |
|---|---|---|---|
| 1 | `[裂]`（只有修饰） | S1 `E-02`（不进入 S4） | S1 §4.3 |
| 2 | `[火1][裂]`（修饰在末尾） | S1 `E-03`（UI 不允许放下）；S4 断言不可达 | S1 §4.3 |
| 3 | `[裂][火3][火3][火1]`（修饰在最前） | 裂附 `seg0`（火3）；段数 3；`isCoda` 在 `seg2`；`modifierCost=2` | Ex13A |
| 4 | `[火1][裂][土1]`（修饰在中间） | 裂附 `seg1`（土1）；`[火1][土1]` 的 `E100` 不变（100/125）；段数 2 | §4.1 |
| 5 | `[裂][延][火3]` | `seg0.modifiers = [裂(order0), 延(order1)]`；**异种正交 → 行为同 #6**（v0.3 · C2-9） | §4.2 |
| 6 | `[延][裂][火3]` | `seg0.modifiers = [延(order0), 裂(order1)]`；**数据层序不同、行为与 #5 相同**（异种正交；同种才叠乘） | §4.2（v0.3） |
| 7 | `[裂][火1][穿][火2]` | `seg0.modifiers=[裂]`、`seg1.modifiers=[穿]` | §4.1 |
| 8 | `[裂][延][穿][火3]` | 单段、3 修饰链（order 0/1/2）；`W=3` 势 术；`modifierCost=4`；`totalCost=7`；`cooldownMs=1750`；不过载 | §4.3 |
| 9 | `[爆][火3][火3][火1][土1]` | `W=8` 势 **宗**；`modifierCost=2`；`totalCost=10` → **过载 = true**、`cooldownMs=2500` | S1 U7 |
| 10 | `[爆][火3][火3][火3][火2]` | `totalCost = 2 + 11 = 13` → S1 `E-04`（不可进入） | S1 |
| 11 | `[引][火1][火1]` | `seg0.pulls=1`；`seg1.pulledBy=[0]`；`seg1.isCoda=true`（仍吃结）；`pullEdges=[{0,1}]` | §4.5 |
| 12 | `[引][火1][引][火1]` | `seg0.pulls=1`；`seg1.pulls=null`（末段无目标）；`seg1.pulledBy=[0]` | §4.5 |
| 13 | `[延][火1]` | 单段，`modifiers=[延]`，`isCoda=true`；`W=1` 势 术；`totalCost=2` | §4.4 |
| 14 | `[火3]`（无修饰） | `modifiers=[]`；`isCoda=true`（末段即首段）；`modifierCost=0` | §4.4 |
| 15 | 虚爻 + 修饰：`[裂][虚2][火2]` | 裂附 虚段（虚也是元素爻）；虚段 `e100=200`；`乱` 边界无相激标记 | §4.1 |
| 16 | 全虚 + 修饰：`[裂][虚2][虚2]` | 两段；裂附段0；无边界相激 | §4.1 |
| 17 | MVP 构建引用 `[引]` / `[返]` / `[爆]` / `[镇]` | S1 `E-09`（`MODIFIER_NOT_IN_SCOPE`） | S1 §4.3 |
| 18 | 6 元素爻 + 0 修饰（`W=12`） | 6 段，`isCoda` 在段5；`modifierCost=0` | — |
| 19 | 6 元素爻 + 修饰 → `totalCost > 12` | S1 `E-04`（先于 S4） | S1 |
| 20 | `[火2][裂][虚2][火1]`：裂附着 虚2 | 修饰附"其后最近爻"（虚 也是爻）→ 附 `虚2`；`p` 不变 | §4.1 |
| 21 | 相激标记锚点 | `生 tag`（如 火→土 焦土）→ 后段 `sink=ON_TARGET`；`激`（如 蒸爆）→ 后段 `sink=EVENT`，同边界的 `clashEvents` 仍在 `adjacency` | §5.1 |
| 22 | `引` + `延` 同在 1 段 | 链序（书写序）；`pulls` 仍 `i+1`；行为（提前触发 + 延迟）由 S7 组合 `[占位]` | §4.2/§4.5 |

---

## 7. 接口契约

### 7.1 输入

| 来源 | 字段 | 备注 |
|---|---|---|
| S1 `LineVerdict` | `tokens[]`（`kind`/`runeId`/`modifierId`）、`ok`、`modifierCost`、`totalCost`、`W`、`scale`、`casting` | 只读；`tokens` 顺序 = 书写序 |
| S3 `AdjacencyResult` | `runes[i].e100`、`runes[i].c`、`boundaries[]`（`generateTag`/`relation`/`clashTag`） | 只读 |
| `ModifierCatalog` | `ModifierDef[]`（`cost`、`scope`、`params`） | 数据表 |
| `flags.scope` | `MVP` / `V1` | 范围门 |

### 7.2 输出

| 消费方 | 取什么 | 用途 |
|---|---|---|
| **S7** | `segments[]`（全字段）、`codaMultiplierPpm`、`pullEdges` | 段执行顺序、修饰叠乘、结、对撞、`引` |
| **S6** | `segments[].modifiers`（链序）、`isCoda`、`pulls/pulledBy`、每段 `modifierCost` 贡献 | 列表 UI：修饰徽标、结标记、引箭头、"总念费 = W + 修饰" 拆解 |
| **S5** | `modifierId` 列表与顺序 | 判定说明文本（"段1 裂 ×3×40%"） |
| **S8** | `segments[]` 中的 `MOD_QUENCH` 实例 | 1.0 泄熵 |
| **S14** | `segments[]` + §3.3 `params` | 效果预算表落值、命中期望回归 |

### 7.3 不变量（跨系统）

- `segments.length == lineVerdict.elementCount`；
- `Σ segments[i].modifiers.length` == 该线修饰 token 数；
- `modifierCost == Σ catalog[m].cost == lineVerdict.modifierCost`；
- 恰 1 段 `isCoda == true`（`index == n−1`）；
- `segments[i].e100 == adjacency.runes[i].e100`（**逐值相等**，修饰不改权重）；
- `pullEdges` 中每条 `to == from + 1`，且 `to < n`。

### 7.4 性能

- `O(#tokens)`；纯函数；预览每次编辑同一调用（与 S1/S3/S2 同帧）。
- 与 S7 的边界：**S4 不做任何弹道/伤害/物理**；`params` 只是数据。

---

## 8. 验收标准（可自动化）

### 8.1 断言清单

| ID | 断言 | 类型 |
|---|---|---|
| **S4-A01** | 目录完备：`ModifierCatalog` 7 条（`SPLIT/DELAY/PIERCE/PULL/RETURN/BURST/QUENCH`）；MVP 门 = `{SPLIT, DELAY, PIERCE}`；每条 `cost ∈ {1,2}` 且 `attachRule == FOLLOWING_ELEMENT` | 数据 |
| **S4-A02** | 附着：`[裂][火3]` → 裂在 `seg0`；`[火1][裂][土1]` → 裂在 `seg1`；`[裂][火1][穿][火2]` → 裂在 `seg0`、穿在 `seg1` | 用例 |
| **S4-A03** | 保序：`[裂][延][火3]` 的 `modifiers[].order == [0,1]` 且 id 序 `[SPLIT, DELAY]`；`[延][裂][火3]` 为 `[DELAY, SPLIT]`；两者 **数组 `!=`（数据层）但 S7 行为相同（异种正交，v0.3 · C2-9）** | 用例 |
| **S4-A04** | 段数 = 元素爻数；`[火1][裂][土1]` → 2 段（裂不生段）；无修饰 → `modifiers == []` | 用例 |
| **S4-A05** | 结：恰 1 段 `isCoda`；`codaIdx == n−1`；`[裂][火3][火3][火1]` → `seg2.isCoda`；`[引][火1][火1]` → `seg1.isCoda` 仍 true | 用例 |
| **S4-A06** | 引：`[引][火1][火1]` → `seg0.pulls=1`、`seg1.pulledBy=[0]`、`pullEdges=[{0,1}]`；`[引][火1][引][火1]` → `seg1.pulls=null` | 用例 |
| **S4-A07** | 念费：`modifierCost == Σcost == S1.modifierCost`；`[裂][火3][火3][火1]` → 2、totalCost 9、cooldown 2250、overloaded false；`[爆][火3][火3][火1][土1]` → 2、totalCost 10、overloaded true、cooldown 2500 | 用例 |
| **S4-A08** | **不改权重/修正**：对同一条线加/删任一修饰，`adjacency` 与 `effective`（`A/T/p/tier/seats/mainState/spellName`）**逐字段相等**（深度 diff 为空） | 用例 + 不变性 |
| **S4-A09** | 势不变：`[裂][火3][火3][火1]` 的 `scale == 宗`（W=7）——与 `[火3][火3][火1]` 相同；`[爆][火3][火3][火1][土1]` 的 `scale == 宗`（W=8）尽管 `totalCost=10` 过载 | 用例 |
| **S4-A10** | 边界（相激标记）：`[火1][土1]` → `seg1.reactionMarks = [{GENERATE, "焦土", formId:"GEN_FIRE_EARTH", sink:ON_TARGET}]`；`[水1][火1]` → `seg1.reactionMarks = [{CLASH, "蒸爆", formId:"CLASH_WATER_FIRE", sink:EVENT}]`；无 激/生 → `reactionMarks == []`；**每条 `formId` 与 S5 §4.5.4 名→`formId` 表逐字一致（v0.3 · R-03）** | 用例 |
| **S4-A11** | 范围门：`flags.scope == MVP` 时 `[引]`/`[返]`/`[爆]`/`[镇]` 被 S1 拒（`E-09`）；`V1` 时合法 | 用例 |
| **S4-A12** | 纯函数/确定性：同输入两次 `compileSegments` 结果逐字段相等；`O(#tokens)` 无全局态 | 穷举/回归 |
| **S4-A13** | 效果预算骨架完整：§4.6 表列齐全（`覆盖/时机/命中数/控制/熵管理` 四维 + 估值方法 + 目标档），且 S14 锚点表**不含**"修饰 ↔ E"换算（U5） | 契约 |
| **S4-A14** | 不变量：§7.3 五条，任意合法线恒成立 | 穷举 |
| **S4-A15** | **`reactionMarks.formId` 覆盖（v0.3 · R-03）**：10 条 tag 全部可映射（`蒸爆/熔断/伐/破土/截流/焦土/薪火/矿脉/凝露/抽枝` → 10 个 `formId`）；任意合法线的每条 `reactionMark` 都有非空 `formId`；`formId` 与 `S7` 的 `fx.clash.*` / `fx.gen.*` 取值域一致（S7 §3.6）；未知名 → 断言 fail（不静默）| 用例 + 穷举 |

### 8.2 可执行用例（输入 → 期望）

| # | 线 `tokens` | 期望（关键字段） |
|---|---|---|
| U1 | `[裂][火3][火3][火1]` | 3 段；`seg0.modifiers=[{SPLIT,order0}]`；`e100=[300,375,125]`；`seg2.isCoda=true`；`modifierCost=2`；`totalCost=9`；`cooldownMs=2250`；`overloaded=false`；`scale=宗`（Ex13A） |
| U2 | `[火3][火3][火3][火3]` | 4 段；`modifiers=[]`；`e100=[300,375,375,375]`；`seg3.isCoda`；`modifierCost=0`；`totalCost=12`；`overloaded=true`；`scale=禁`（Ex13B） |
| U3 | `[火1][裂][土1]` | 2 段；`seg0.modifiers=[]`、`seg1.modifiers=[SPLIT]`；`e100=[100,125]`；`seg1.isCoda=true` |
| U4 | `[裂][延][火3][火1]` | 2 段；`seg0.modifiers=[{SPLIT,0},{DELAY,1}]`；`e100=[300,125]`；`modifierCost=3`；`totalCost=7`；`W=4` 势 法；`cooldownMs=1750` |
| U5 | `[延][裂][火3][火1]` | 同 U4 的字段值，但 `seg0.modifiers=[{DELAY,0},{SPLIT,1}]`（**数据层序不同；行为同 U4** —— 异种正交，v0.3 · C2-9） |
| U6 | `[爆][火3][火3][火1][土1]` | 4 段；`seg0.modifiers=[BURST]`；`W=8` 势 **宗**；`modifierCost=2`；`totalCost=10`；`overloaded=true`；`cooldownMs=2500`；`e100=[300,375,125,125]` |
| U7 | `[引][火1][火1]` | 2 段；`seg0.pulls=1`；`seg1.pulledBy=[0]`；`seg1.isCoda=true`；`pullEdges=[{0,1}]`；`modifierCost=1`；`totalCost=3` |
| U8 | `[引][火1][引][火1]` | `seg0.pulls=1`、`seg1.pulls=null`；`seg1.pulledBy=[0]`；`modifierCost=2` |
| U9 | `[裂][火1][穿][火2]` | `seg0.modifiers=[SPLIT]`、`seg1.modifiers=[PIERCE]`；`modifierCost=3`；`W=3` 势 术；`totalCost=6` |
| U10 | `[裂][延][穿][火3]` | 1 段；`modifiers` 3 项 order 0/1/2；`isCoda=true`；`modifierCost=4`；`totalCost=7`；`W=3` 术 |
| U11 | `[爆][火3][火3][火3][火2]` | S1 `E-04`（`totalCost=13`）→ **不进入 S4** |
| U12 | `[火1][裂]` | S1 `E-03` → 不进入 S4 |
| U13 | `[裂][虚2][火2]` | 2 段；`seg0` 虚（`e100=200`，`modifiers=[SPLIT]`）；`seg1` 火（`e100=200`）；`reactionMarks` 全空（乱 边界无相激） |
| U14 | `[火1][土1]` vs `[火1][裂][土1]` | 两者 `e100`、`p`、`tier`、`mainState`、`spellName` 逐字段相等；仅 `segments`/`modifierCost`/`totalCost` 不同（S4-A08 的样板） |

### 8.3 占位数值清单（S4）

| 项 | 当前值 `[占位]` | 校准 |
|---|---|---|
| 修饰念费 `裂2 / 延1 / 穿1 / 引1 / 返2 / 爆2`、`镇 [占位]` | `[占位]` | S14（念费 = G2 预算闸的旋钮） |
| 效果参数 `裂 3×40% / 延 0.5s / 穿 +2 / 返 50% / 爆 半径2格` | `[占位]` | S7/S14 |
| 结式 `+20%`（`codaMultiplierPpm=1200`） | `[占位]` | S14 |
| 修饰「命中/生存」估值列 | `[占位]` | S14（效果预算表落值） |
| `镇` 泄熵量 `entropyRelief` / 多枚上限 `stackCap` | **`20` / `3`**（`[占位·待 S14]`；**v0.3 由 S8 落值** = GDD-S8 `QUENCH_VENT` / `QUENCH_STACK_CAP`）；`cost [占位]` 仍归 S1/S4 | S14（锚点表）；1.0 是否给独立修饰位由 S8/S14 |

---

## 附录 A · 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| v0.1 | 2026-12-22 | 首版；按 CN-002 v2.0 §4.3/§6.5/§13.1 建立 7 修饰目录、附着、叠乘、结（归层= S4 标记 + S7 结算）、段列表 `Segment[]`、`引` 提前触发、效果预算表骨架；14 条断言、14 条用例 |
| v0.3 | 2026-12-23 | **AR-002 回修 3 条（R-03 / C2-9 / S8 C-5）+ 不改任何规则数值 / 用例向量**：**R-03** `reactionMarks` 加 `formId`（`TAG_TO_FORM_ID` 10 行**只读 S5 §4.5.4**；§3.4 schema + 字段表 + §3.5 常量 + §5.1 步 30/33）；**C2-9** §4.2 改写为「**同种叠乘（书写序）、异种正交**」（`裂` 同种 `3^k` / `400^k`，截 `SPLIT_STACK_MAX_SHOTS 9` 归 S7；`延`/`穿` 加算）；§6 #5/#6 与 U5 措辞同步（数据层序不同、行为同）；**S8 附录 C-5** `MOD_QUENCH.params = {entropyRelief: 20}` + `stackCap: 3`（`[占位·待 S14]`；`cost` 仍 `[占位]` 归 S1/S4；MVP 不实现）；新增 **S4-A15**；S4-A03 / A10 措辞对齐 |
| v0.2 | 2026-12-22 | **AR-001 R-16 回修（仅头信息）**：上游引用 `CN-002 v2.0` → **v2.1**（含数值约定串、附录 B 表头）；附录 B 加一行「v2.1 三项裁定（D1 效率带口径 / D2 虚显·逆法 / D3 命名文法·措辞·笔误）对 S4 **无规则影响**」。**正文规则、常量、断言（S4-A01..A14）与用例（U1–U14）一字未改** |

## 附录 B · 与 CN-002 v2.1 的条款对照

| 本 GDD | CN-002 v2.1 | 状态 |
|---|---|---|
| 全文规则 | **§15.1 D1 / D2 / D3**（v2.1 三项裁定：效率带口径 / 虚显·逆法 / 命名文法·未成措辞·笔误） | **无规则影响**：三项只落在 S2/S3/CN-002；S4 的附着、叠乘、结、引、念费均未被触及（AR-001 R-16 复核实测） |
| §3.3 6 修饰表 | §4.3 表 | 逐字一致（念费/作用句法逐项） |
| §3.1 +§3.3 镇 | §9.4 秘传「镇」（1.0，消耗念，泄熵） | 一致（参数 `[占位]`） |
| §4.1 附着 | §4.3 注「作用于其后最近的元素爻」、§5.3 Step 0「修饰后必须至少 1 爻」 | 一致 |
| §4.3 不改权重、占念费 | §4.3 注、§5.3 Step 0、§6.6 | 一致（补断言 S4-A08/09） |
| §4.4 结 | §6.5「结：最后一段 +20%」 | 一致；**归层**为本 GDD 决定（S4 标记 / S7 乘算） |
| §4.5 引 / 延 | §6.5、§4.3 | 一致 |
| §4.6 效果预算 | §8.2「修饰 不计入 量锚（U5）；走效果预算表」 | 一致（表骨架 + 4 维） |
| §4.7 范围 | §13.1（裂/延/穿）、§13.3（1.0 全 6） | 一致 |

## 附录 C · 口径登记（CN-002 未写死处，本 GDD 定口径）

| # | 位置 | 现象 | 本 GDD 口径 |
|---|---|---|---|
| C-1 | §6.5「「结」：最后一段 `+20%`」 | "最后一段" 是指**线序末段**还是**执行序末段**（`引` 会提前牵出）？未写死 | 取**线序末段**（`index == n−1`），`引` 不改变 `isCoda`；`[占位]` |
| C-2 | §6.5「「引」…其后最近的一段（提前触发）」 | 引 在末段（其后无段）行为；多个 引 指向同一段 | 末段 `引` → `pulls=null`（无效果、非非法）；多 `引` 各指 `i+1`（每段只有 1 个"其后最近"），行为由 S7 组合 `[占位]` |
| C-3 | §4.3「修饰…作用于其后最近的元素爻」 | 与 §6.5「段强度 ∝ E」的交叠：结/修饰 的相对次序（先乘哪个） | S7 口径：`强度 = E/100 × 势倍率 × (isCoda?1.2:1) × 修饰链`（结在链后）；若 S14 改次序只改 S7 一处 |
| C-4 | §9.4「镇（1.0，消耗念，泄熵）」 | 镇 是否占修饰位、念费、泄熵量 | 登记为 `MOD_QUENCH`（`scope=V1`，`cost [占位]`，`implementer=S8`）；**v0.3（S8 C-5）**：`entropyRelief = 20`（= S8 `QUENCH_VENT`）、`stackCap = 3`（多枚加算上限）、`cost` 仍 `[占位]` → **此项关闭**（`entropyRelief` 数值待 S14 标定） |
| C-5 | §4.3 表「修饰 1–2 念」 | 修饰在 `势` 的归属（`W` 是否含修饰念费） | **不含**：势读 `W`（元素念费）；冷却/过载读 `totalCost`（含修饰）——与 S1 §4.2、Ex13A 一致 |
