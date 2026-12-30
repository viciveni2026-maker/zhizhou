# 《织咒》GDD-S5 法相库与命名（Form Registry & Naming）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S5** |
| 系统编号 | **S5**（照 CN-002 §16.1） |
| 版本 | **v0.5**（**v0.5 = 用例与上限两处自洽修正：DEF-05 §8.2 Ex10 改 6 爻顶格线（原 7 爻超 S1 `MAX_ELEMENT_RUNES=6`）、DEF-06 `NAME_MAX_EN` 28 → 34（22 万线扫线实测最坏 33）**；v0.4 = 补 §4.8.6 `form.<FORM>.desc` 47 条落值，宿量 146/189 首次实证；v0.3 = 下一波第 1 份；Phase 2 · 玩家可见层第一件；题材口径「织法」+ 双语文本 + 4 个生 tag 命名落定；**v0.3 = AR-002 高 1 R-01（`params` 字段字典 + 47 条逐条落值）+ R-13（C-10 全虚 4 处改对）+ R-24（念点 = `totalCost`）+ S8 C-1（同 C-10）+ C2-7（`TECH_VOID` 两字段）+ R-03 后半（`entries[].boundaryIdx`）**；v0.2 = 关闭 C-1/C-2/C-3） |
| 变更记录 | 见 **附录 A**（**v0.5：DEF-05 §8.2 Ex10 由 7 爻改 6 爻 `[木1][火1][土1][金2][水2][虚3]`、期望值按 S2 实跑重写；DEF-06 `NAME_MAX_EN` 28 → 34（§3.5 / §4.6 长度实测 / §8.4 验收表）**；v0.4：§4.8.6 补 47 条 desc 落值（此前只定义行类型，`TEXT_ROW_ZH` 实缺 47 行）**；v0.3：`params` schema + 47 条落值、全虚 4 处改对、`boundaryIdx`、断言 18 条**；v0.1 首版：47 条法相条目、146 条文本行 + 43 条英译词、15 条断言、23 组冒烟用例、C-1..C-6 登记；**v0.2：C-1 / C-2 / C-3 → 已关闭（S2 v0.4 `CONC_STEP_PPM=20` + §4.12 `Warning.args` 冻结；S3 v0.4 / CN-002 v2.3 生 tag 5 名回写）+ §8.2 系数列改 1100 系（16 例）**） |
| 上游 | **CN-002 v2.3**（§2 支柱 / §4.1 五基础属性与术式家族 / §4.4 逆法 / §5.3 Step 7–8 / §6.2 相邻关系与生 tag 5 名 / §6.4 并主泛相 / §7 示例 / §9.3 预览 / §17.6 命名文法）；**GDD-S1 v0.3**（§3.1 属性表与三套字表 / §3.2 相生相克序）；**GDD-S2 v0.4**（§3.4 系数与字表 / §3.5 逆法表 / §3.6 `ResolvedSpell` / §4.5 法相组装 / §4.6 浓度（`20×k`）/ §4.7 逆法 / §4.8 命名文法 / §4.11 `verdictTrace` 9 key / §4.12 `Warning.args` 8 码 / §3.7 警告码）；**GDD-S3 v0.4**（§3.3 对撞名 5 + 生 tag 5 名（已命名））；**GDD-S4 v0.2**（§3.3 修饰表 / §3.5 常量，仅效果表引用） |
| 依赖 | S1（属性/字表，读）、S2（判定结果，只读）、S3（相激名，只读）、S4（修饰 id，只读） |
| 被依赖 | **S6**（预览/编辑器文案、判定说明、警告渲染）、**S7**（施法/战斗执行：读效果数值表）、**S11**（图鉴：条目/未发现态/双语）、**S14**（锚点与穷举：读表与文本 lint） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-23 |
| 状态 | 首波之外 · **下一波产出 v0.3**（**AR-002 回修：R-01 `params` schema（新 §3.1.1 + §4.7.7 47 条落值）/ R-13 全虚 `虚显` 4 处 / R-24 念点 / R-03 `boundaryIdx` / C2-7 `TECH_VOID`**；断言 15 → 18；规则数值 / 47 条 / 146·189 文本不变），待用户审阅 |
| 数值约定 | 全部数值为**概念期占位**（`[占位·待 S14 标定]`），用于说明"量级与口径"；**规则（查表、归属、文案键、只读边界）是定稿内容**。单位：‰/Ppm 详见 §3.5；时长 ms；占比 %（判定用整数交叉相乘，照 S2） |
| 主题口径 | **「织法」**：以「织」为核心意象 —— 咒线 = 丝线 / 经纬；五行 = 五色丝；虚 = 断线；法相 = 织成的纹样；势 = 织幅等第。**具体建筑/地点专名（"墨夜经阁 / 织机楼阁"等）一律不进规则名、`formId`、`textKey`、`iconKey`、断言名**；场景与意象留给美术（ART-001） |
| 语言 | **中英双语**：法相名 / 术式 / tag / 效果名 / 逆法名 / 文案模板 均为 `textKey` + `zh` + `en`（英文为**工作译文**，可读、可被 UI 直接取；可在 S6/S11 排版层断行/缩写，但不得改词义） |
| 可访问性 | **Standard 起步**（照 `design/accessibility-requirements.md`）；**最低规格 = Steam Deck 1280×800**；本文件只在 §4.9 写**文案约束**，不做布局（布局归 S6） |

> **怎么读这份 GDD**：S5 是**只读注册表 + 文本层**。它 **不判定、不定档、不拼名字、不算系数**——这些全是 S2（`ResolvedSpell.form` / `nameSlots` / `spellName` / `warnings` / `verdictTrace`）的活。S5 只做三件事：① 把 S2/S3 的**输出键**映射到**条目**（47 条 `FormEntry`，闭合可查）；② 给每条条目**效果数值表**（S7 执行口径 + S14 标定入口）；③ 给每个可见字符串**双语 `textKey`**（含判定说明 9 key、警告 8 码的模板）。**发现上游口径问题只登记（附录 C），不擅改。**

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**把 `ResolvedSpell` 的 `form` / `nameSlots` / `spellName` / `warnings` / `verdictTrace`（以及 S3 的 `clashTag` / `generateTag`）翻译成「玩家看得懂的纹样」：可查的法相条目 + 效果数值表 + 中英双语文案；全程只读、不重算。**

### 1.2 本系统负责（in scope）

| # | 职责 | 说明 | 交付物 |
|---|---|---|---|
| 1 | **法相条目注册** | 47 条 `FormEntry`（术式 6 / 合体 10 / 附性 5 / 痕味 5 / 微相 5 / 逆法 6 / 对撞 5 / 生 tag 5），每条形如 `TECH_FIRE` | §3.1–§3.3 |
| 2 | **系数与效果的只读映射** | 条目系数**来自 S2 字段**（`coeffPpm`）或常量（`500` 等）；S5 只登记"该条目对应哪个 S2 字段/常量"，**不合成、不重算** | §3.4、§4.2–§4.6 |
| 3 | **效果数值表（MVP 基准）** | 每术式/附性/痕味/微相/逆法/对撞/生 tag：单位、触发、数值、持续、作用域 → 供 S7 执行与 S14 标定 | §4.7 |
| 4 | **相激与生 tag 名册** | 5 对撞名（蒸爆/熔断/伐/破土/截流）沿用；**4 个待命名生 tag 本文件定名**（薪火/矿脉/凝露/抽枝）+ 已有 焦土 | §4.5、附录 D |
| 5 | **双语文本** | 146 条文本行（zh+en）+ 43 条英译词（en）：条目名/描述（94）、名字 en 拼字表（30）、判定说明 9 key 模板（9）、警告 8 码模板（8）、杂项 5（`stain`/`pan.balance`/`hud.cooling`/`hud.entropy`/`codex.unknown`）| §3.6、§4.8 |
| 6 | **文案只读校验** | `verifyName(nameSlots, spellName)`（只用于断言，**不用于产出**）、`coeffPpm` 值域校验、文本 lint（长度 / 缺漏 / 禁用词 / 占位符） | §5.6–§5.7、§8.1 |
| 7 | **文案约束** | 可访问性 Standard、最低视口 1280×800 下的字串预算（行宽 / 长度上界），不写布局 | §4.9 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不做什么 | 归谁 | 依据 |
|---|---|---|
| 判定 / 定档 / 主态 / 席位 / 浓度 / 逆法**选哪条** | **S2** | S2 §4.4–§4.7、S2-A12（下游不得再算） |
| **拼名字**（`spellName`）与 `nameSlots` 生成 | **S2** `buildName`（§4.8） | CN-002 §5.3 Step 7；S2-A07/A08 |
| 阈值 / 系数 / 夹紧 / 警告判定 | **S2 / S3** | S2-A11/A12 |
| 名与文本的**数值之外**语义（如"逆法反哪条规则"的规则裁决） | **S8**（虚）与 **S7**（执行） | CN-002 §4.4；S2 §3.5 |
| 效果**执行**（伤害、状态、对撞、投射物、段序） | **S7** | S2 §7.2；S4 §5.3 |
| 熵 / 虚性种子 / 简化失真 | **S8**（+S12 种子） | CN-002 §4.4；S2 §4.7 |
| 修饰的附着/叠乘/段表 | **S4** | S4 §4.1–§4.6 |
| UI 布局、交互、配色、图标绘制 | **S6**（布局/交互）、**ART-001**（视觉） | CN-002 §9.3；ART-001 |
| 数值标定（把 `[占位]` 变实数） | **S14** | CN-002 §8.2；S2 §8.6 |
| **场景 / 建筑 / 地点专名**（墨夜经阁、织机楼阁…） | **ART-001**（美术） | 本轮用户裁定：题材 = 织法，但建筑专名不进规则 |

---

## 2. 设计目标与体验映射

### 2.1 支柱映射（CN-002 §2 的 P1–P6）

| 支柱 | S5 承担的部分 | 怎么验证 |
|---|---|---|
| **P1 比例即法** | 每个"法"都有名字、图、效果、数值 —— 比例读出来的是**可读的纹样** | S5-A01（闭合）、S5-A14（23 组冒烟） |
| **P3 深度来自规则交互** | 同一套 47 条条目被 7 主态 / 9 档 / 6 关系复用；玩家看到的是"组合出来的名与效果"，不是手写条目 | S5-A04（系数只读）、S5-A05（名只读） |
| **P4 强必有代价** | 效果表写清"这条效果值多少、代价在哪（熵/过载/席位）" —— 文案层**只陈述、不承诺** | S5-A13（无禁用词："必选/最强/无敌"等） |
| **P5 探索即内容** | 图鉴未发现态「未见之相」只给区间/条件（不泄答案）；条目 + 双语供图鉴与铭刻 | §4.8.3；S5-A09/A13 |
| **P6 每次按键都能看到** | 判定说明 9 key 的模板（一句人话讲清"为什么是禁·炎垒·锐"），每次编辑可重渲 | §4.8.1；S5-A10 |
| **P2 顺序不是装饰** | 间接：名/系数/微相随顺序变化（S2 给结果，S5 只翻译） | S5-A05（同料异序 → 名不同） |

### 2.2 设计目标（可验证）

1. **闭合**：对任意合法线，`ResolvedSpell.form` 中出现的每个分量（术式/合体/附性/痕味/微相/逆法）与 `clashTag`/`generateTag` 都能在 47 条里查到**恰好 1 条** `FormEntry`。（S5-A01）
2. **同源**：名、效果、说明都挂在同一个 `formId` 上；S5 **不产出**第二套判定。（S5-A03）
3. **双语完整**：189 条英文文本行 + 146 条中文文本行，零空串、零缺键、零占位符泄漏到成品。（S5-A09、S5-A12）
4. **名字只读一致**：`verifyName` 对 14 组 Ex + 13 组边界 + STV 全过；名的英文版由 en 字表按同一槽位拼出（槽空不补字）。（S5-A05）
5. **数值可标定**：每条效果数值都带"单位 / 触发 / 基准 / 持续"四要素，且都标 `[占位·待 S14 标定]` —— S14 改表即可，不用改规则。（§8.3、§8.4）

### 2.3 范围分层（MVP / 目标 / 愿景）

| 层 | 内容 | 条目数 |
|---|---|---|
| **MVP（`scope=MVP`）** | 术式 5 + 虚主 1、合体 10、附性 5、痕味 5、微相 5、逆法 1（逆燃）、对撞 5、生 tag 5 | **42** |
| **目标 1.0（`scope=V1`）** | 逆法 4 条（凝滞/折锋/瞬生/崩解）+ `LAW_FULL_HEX` 全逆·六合 | **5** |
| **合计** | —— | **47** |
| 愿景 | 扩展新属性/新修饰时只**加表行**（不改规则、不改函数）；新增语言 = 加 locale 列 | —— |

> `scope` 门：MVP 构建下 S2 的 `ctx.availableLaws = [LAW_FIRE]`（S2 §3.4 `MVP_AVAILABLE_LAWS`），故 4 条 V1 逆法与 `FULL_HEX` 在 MVP **不可达**（S5-A07）。生 tag 5 条**名字 MVP 可用**；其中 4 条新命名的**地面效果**在 MVP 可留空（效果执行归 S7，S3 §3.3 注）。

### 2.4 题材口径「织法」（展示用；不改规则键）

| 玩家概念 | 织法说法（文案层可用） | 规则键（**不改**，仍是代码键） |
|---|---|---|
| 咒线 | 丝线 / 经纬 | `Line`、`tokens[]` |
| 五行属性 | 五色丝 | `ElementType`（木火土金水） |
| 虚 | 断线（无彩·无相） | `VOID`（`idx=5`） |
| 相邻关系 | 接线（生=顺接 / 承=回缠 / 激=绞断 / 役=压线 / 叠=并股 / 乱=断头） | `Relation`（`STACK/GENERATE/RECEIVE/CLASH/OPPRESS/CHAOS`） |
| 有效权重 | 丝的分量 | `E100` |
| 法相 | 织成的纹样 | `form`、`spellName` |
| 势 | 织幅等第（术/法/宗/禁） | `Scale`（`SHU/FA/ZONG/JIN`） |
| 修饰 | 织法（裂/延/穿/引/返/爆/镇） | `ModifierId`（S4） |
| 相激 | 接线炸点 / 落纹 | `clashTag` / `generateTag`（S3） |

**禁用词表（构建期 lint，S5-A13）**：`墨夜经阁`、`织机楼阁`、`经阁`、`楼阁`、`墨夜`、`阁`、`楼`、以及任何"地名 + 建筑"式专有名词，**不得出现在** `formId` / `textKey` / `iconKey` / 常量键 / zh 或 en 文案里。文案层允许用「织 / 接线 / 断线 / 五色丝 / 纹样」这类**动词/普通名词**。**lint 范围 = 数据侧**（47 条 `.tres` 的 `formId` / `textKey` / `iconKey` / 常量键 / 全部 zh 与 en 文案值）；本 GDD 正文与 §1.3、§2.4 的说明文字里出现这些词是为了**写清禁令本身**，不计入。

---

## 3. 数据契约

### 3.1 `FormEntry`（法相库条目 schema）

```
FormEntry {
  formId: string,            # 主键，全局唯一；见 §3.2 文法
  kind: FormKind,            # TECH | COMBINE | AFF | TRACE | STAIN | LAW | CLASH | GEN
  attrs: ElementType[],      # 参与属性：1 个（术式/附性/痕味/微相）或 2 个（合体/对撞/生）；升序 idx
  scope: Scope,              # MVP | V1（§2.3）
  coeffMode: "CONST" | "S2_FIELD",
  coeffPpm: int | null,      # CONST 时的固定系数（‰）；S2_FIELD 时为 null
  coeffField: string | null, # S2_FIELD 时指向 S2 字段（如 "form.technique.coeffPpm"）
  params: Dictionary,        # 效果数值：**键集 = §3.1.1 字段字典（按 kind）**；值 = §4.7.7 逐条落值；全部 [占位·待 S14 标定]
  textKey: string,           # 根键 = "form." + formId（派生 .name / .desc）
  iconKey: string,           # "icon.form." + formId（非美术规格；ART-001 出图）
  schemaVersion: int,        # = 1
}
```

| 字段 | 类型 | 单位 | 取值 / 约束 | 默认 | 说明 |
|---|---|---|---|---|---|
| `formId` | string | — | `^[A-Z][A-Z0-9_]{2,31}$`；见 §3.2 | — | 唯一主键（47 条） |
| `kind` | enum | — | 8 值（§3.7） | — | 决定查表通道与文案组 |
| `attrs` | `ElementType[]` | — | 长度 1 或 2；升序、不重复；**不含虚**（除 `TECH_VOID`） | — | 与 S1 §3.1 的 `idx` 对齐（木 0…水 4，虚 5） |
| `scope` | enum | — | `MVP` / `V1` | — | 范围门 |
| `coeffMode` | enum | — | `CONST` / `S2_FIELD` | — | `CONST`：微相 500 等固定值；`S2_FIELD`：系数由 S2 给 |
| `coeffPpm` | int \| null | ‰ | `CONST` 时必填；`S2_FIELD` 时为 null | null | 固定系数（`τ` 见 §3.5） |
| `coeffField` | string \| null | — | `S2_FIELD` 时必填，**只允许** S2 §3.6 的 `form.*` 路径 | null | 只读 |
| `params` | Dictionary | 见 §3.1.1 / §4.7.7 | **键集按 kind 固定**（§3.1.1 字段字典；必需键同组恒等）；值全部 `[占位·待 S14 标定]`（§4.7.7）；**未知键 / 缺必需键 = 构建期 lint fail**（S5-A16 / A17） | `{}`（仅 `COMBINE_*` 与 `LAW_FULL_HEX`） | **S7 只读 `params.<键>`**（不散读 §4.7 散文表）；不得出现阈值/系数/名 |
| `textKey` | string | — | `form.<formId>`（派生 `.name`、`.desc`） | — | 见 §3.6 |
| `iconKey` | string | — | `icon.form.<formId>` | — | 键名由 S5 定；图由 ART-001 出 |
| `schemaVersion` | int | — | 当前 `1` | 1 | 迁移用 |

### 3.1.1 `params` 字段字典（**v0.3 · R-01**；按 `kind` 分组）

> 背景：v0.2 的 `params` 只有 §4.7 的**散文表**（无字段名 / 单位 / 取值）；S7 读不到键名 → 只能把 §4.7 的数字抄进代码（会破 S7 的 I12「数值只有两类来源」与 S7-A18）。**v0.3 把 §4.7 逐条落成可读的键值对象**（§4.7.7 全 47 条），**S7 只读 `params.<键>`**。

**通用约定（5 组共用）**
1. **单位**：`*MilliSU` = `SU × 1000`（整数，如 `0.35 SU → 350`）；`*Ppm` = ‰（`300` = 30%）；`*Tenths` = 格 × 10（`10` = 1.0 格）；`*Ms` = ms；其余为 int 计数 / bool / 枚举串。
2. **布尔** `true/false`；**枚举**全大写蛇形字符串（下「枚举值域」）。
3. **0 = 不适用**（该条目没有这项效果时填 `0` / `false`，**不省略键**）→ **同 kind 的必需键集恒等**（S5-A17）。
4. **未知键 = 构建期 lint fail**（S5-A16）；**缺必需键 = fail**；**`[占位·待 S14 标定]` 只落在 §4.7.7 的数值上、不进文案**（§5.7 行 6 / S5-A12）。
5. **scope 门**：`scope == MVP` 的条目**不得出现 V1 专属键**（例：`LAW_*` 的 `durMs` / `foldbackScalePpm` 等只在 V1 组出现；MVP 的 `TECH/AFF/TRACE/STAIN/CLASH/GEN` 不含 `LAW` 键）。`params` **不得**出现阈值 / 系数 / 名 / 文本键（S5-A03 `OUT` 清单）。

| kind 组 | 必需键（**同组恒等**） | 可选白名单（该组允许；缺省可省） |
|---|---|---|
| `TECH_*`（6） | `hitBaseMilliSU` · `tickMilliSU` · `tickCount` · `tickIntervalMs` · `durationMs` · `radiusTenths` · `appliesFamilyEffects` | `bindMs` · `wardPerCostMilliSU` · `knockbackTenths` · `pierceAdd` · `bounceCount` · `bounceRangeTenths` · `multiHitCount` · `multiHitGapMs` · `slowPpm` · `slowMs` · `rangeTenths` |
| `COMBINE_*`（10） | **无**（`params == {}`；不新增数值行，S7 按 `coeffPpm 500` 各取两原型行，§4.7.2） | — |
| `AFF_*`（5）· `TRACE_*`（5）· `STAIN_*`（5） | `mode` · `value` · `durationMs` | `tickCount` · `tickIntervalMs` · `radiusTenths` · `extraMode` · `extraValue` |
| `CLASH_*`（5）· `GEN_*`（5） | `hitMilliSU` · `durationMs` · `radiusTenths` | `tickMilliSU` · `tickCount` · `tickIntervalMs` · `slowPpm` · `debuffPpm` · `knockbackTenths` · `pierceAdd` · `bounceAdd` · `jumpAdd` · `blockShots` |
| `LAW_*`（5；`LAW_FULL_HEX` 例外） | `delayMs` · `radiusTenths` | `durMs` · `durabilityMilliSU` · `poolScalePpm` · `foldbackScalePpm` · `foldbackWindowMs` · `releaseScalePpm` · `sunderPpm` · `sunderMs` · `slowPpm` |

**枚举值域**
- `mode`（`AFF/TRACE/STAIN` 的效果类型）：`BIND_MS`（束缚，`value` = ms）· `ADD_MILLISU`（每跳加算 mSU）· `PER_COST_MILLISU`（每念点 mSU）· `ADD_PPM`（某通道 +‰）· `SLOW_PPM`（减速 ‰）。**`TRACE_*` / `STAIN_*` 恒 `ADD_PPM`**。
- `extraMode`：`NONE` · `RADIUS_ADD_TENTHS`（爆炸半径 +`extraValue` tenths）· `KNOCKBACK_ADD_TENTHS` · `PIERCE_ADD` · `VULN_PPM`（易伤 +‰）。
- `appliesFamilyEffects`：只 `TECH_VOID` 为 `false`（虚段 = 无相直击、不吃五行家族行；S7 D-1）；其余 `TECH_*` 为 `true`。

**「念点」定义（v0.3 · R-24）**：凡 `*PerCost*`（`wardPerCostMilliSU`、`mode == PER_COST_MILLISU`）的「念点」= **该线 `totalCost`**（含修饰；与 S7 D-4 同口径）。S5 只登记口径、**不计算**。

### 3.2 `formId` 命名规范（文法）

```
formId := KIND "_" CODE
KIND   := TECH | COMBINE | AFF | TRACE | STAIN | LAW | CLASH | GEN
CODE   := <ELEM>                      # 单属性：WOOD | FIRE | EARTH | METAL | WATER | VOID（仅 TECH_VOID）
        | <ELEM> "_" <ELEM>           # 双属性：两属性升序（"木火"→WOOD_FIRE）；合体用「unordered」，对撞/生 tag 用「前→后」
        | "FULL_HEX"                  # 仅 LAW
```

- **单属性组**（按 S1 `idx`）：`WOOD`(0) `FIRE`(1) `EARTH`(2) `METAL`(3) `WATER`(4) `VOID`(5)。
- **双属性组**：`COMBINE` 用 **unordered**（升序 `WOOD_FIRE`…`METAL_WATER`）；`CLASH` / `GEN` 用**有向**（`前 _ 后`，如 `CLASH_WATER_FIRE` = 水→火 蒸爆；`GEN_WOOD_FIRE` = 木→火 薪火）。
- **禁用**：建筑/地点专名、`-`、小写、拼音、中文（除 `textKey` 的文案值允许中文）。
- 例：`TECH_FIRE`、`TECH_VOID`、`COMBINE_FIRE_WATER`（沸）、`AFF_METAL`、`TRACE_WOOD`、`STAIN_EARTH`、`LAW_FIRE`、`LAW_FULL_HEX`、`CLASH_EARTH_WATER`、`GEN_WATER_WOOD`。

### 3.3 法相条目清单（47 条；zh 名 + en 工作译文）

**（a）术式 6（`kind=TECH`；`coeffMode=S2_FIELD` → `form.technique.coeffPpm`）**

| `formId` | 中文名 | en（工作译文） | `attrs` | scope | 原型（一句） |
|---|---|---|---|---|---|
| `TECH_WOOD` | 生 | Sprout | 木 | MVP | 持续生长、藤蔓束缚、区域蔓延 |
| `TECH_FIRE` | 爆 | Blast | 火 | MVP | 范围爆发、灼烧 |
| `TECH_EARTH` | 垒 | Rampart | 土 | MVP | 重击、震地、护体、击退 |
| `TECH_METAL` | 锋 | Lance | 金 | MVP | 直线/单体/多段高伤，偏穿透 |
| `TECH_WATER` | 流 | Stream | 水 | MVP | 弹射、回旋、位移、减速 |
| `TECH_VOID` | 妄 | Unmake | 虚 | MVP | 虚主专属：反规则（段属性由虚性种子定，S8） |

**（b）合体 10（`kind=COMBINE`；**并主专属**；`coeffMode=S2_FIELD` → `form.technique.coeffPpm`（= `500`）；无独立数值，效果 = 两术式 50/50）**

| `formId`（unordered） | 中文名 | en | 两属性 |
|---|---|---|---|
| `COMBINE_WOOD_FIRE` | 炽 | Blaze | 木 + 火 |
| `COMBINE_WOOD_EARTH` | 芽 | Sproutling | 木 + 土 |
| `COMBINE_WOOD_WATER` | 滋 | Nourish | 木 + 水 |
| `COMBINE_FIRE_EARTH` | 焦 | Scorch | 火 + 土 |
| `COMBINE_FIRE_METAL` | 熔 | Molten | 火 + 金 |
| `COMBINE_FIRE_WATER` | 沸 | Boil | 火 + 水 |
| `COMBINE_EARTH_METAL` | 矿 | Ore | 土 + 金 |
| `COMBINE_EARTH_WATER` | 泥 | Mire | 土 + 水 |
| `COMBINE_METAL_WATER` | 淬 | Quench | 金 + 水 |
| `COMBINE_WOOD_METAL` | 伐 | Fell | 木 + 金 |

**（c）附性 5（`kind=AFF`；`coeffMode=S2_FIELD` → `form.affinities[].coeffPpm`；**不进法相名**）**

| `formId` | 中文名 | en | `attrs` | 原型 |
|---|---|---|---|---|
| `AFF_WOOD` | 缠 | Coil | 木 | 命中附束缚/持续 |
| `AFF_FIRE` | 烈 | Kindle | 火 | 爆炸半径/灼烧 |
| `AFF_EARTH` | 厚 | Ward | 土 | 护体/击退/减免 |
| `AFF_METAL` | 锐 | Rive | 金 | 破甲、再穿透 1 个目标 |
| `AFF_WATER` | 润 | Soak | 水 | 减速/易伤 |

**（d）痕味 5（`kind=TRACE`；`coeffMode=S2_FIELD` → `form.traces[].coeffPpm`；同字不同功能）**

| `formId` | 中文名（=痕字） | en | `attrs` | 原型（数值小词条） |
|---|---|---|---|---|
| `TRACE_WOOD` | 缠 | Coils | 木 | 持续 +8% |
| `TRACE_FIRE` | 烈 | Embers | 火 | 灼烧 +8% |
| `TRACE_EARTH` | 厚 | Bulwark | 土 | 护体 +6% |
| `TRACE_METAL` | 锐 | Shard | 金 | 破甲 +6% |
| `TRACE_WATER` | 润 | Mist | 水 | 减速 +8% |

**（e）微相 5（`kind=STAIN`；`coeffMode=CONST` → `coeffPpm = 500`；`form.stain.coeffPpm`；**永不入名、不占成分**）**

| `formId` | 中文名（UI「染 X」） | en | `attrs` | 原型（= 痕味 ×0.5） |
|---|---|---|---|---|
| `STAIN_WOOD` | 染缠 | Coil-tinged | 木 | 持续 +4% |
| `STAIN_FIRE` | 染烈 | Ember-tinged | 火 | 灼烧 +4% |
| `STAIN_EARTH` | 染厚 | Bulwark-tinged | 土 | 护体 +3% |
| `STAIN_METAL` | 染锐 | Shard-tinged | 金 | 破甲 +3% |
| `STAIN_WATER` | 染润 | Mist-tinged | 水 | 减速 +4% |

**（f）逆法 6（`kind=LAW`；`coeffMode=S2_FIELD` → `form.inverseLaws[].lawId`）；`attrs` = 同显基础属性**

| `formId` | `lawId` | 中文名 | en | `attrs` | scope |
|---|---|---|---|---|---|
| `LAW_FIRE` | `LAW_FIRE` | 逆燃 | Backfire | 火 | **MVP** |
| `LAW_WATER` | `LAW_WATER` | 凝滞 | Stasis | 水 | V1 |
| `LAW_METAL` | `LAW_METAL` | 折锋 | Folded Edge | 金 | V1 |
| `LAW_WOOD` | `LAW_WOOD` | 瞬生 | Instant Bloom | 木 | V1 |
| `LAW_EARTH` | `LAW_EARTH` | 崩解 | Sunder | 土 | V1 |
| `LAW_FULL_HEX` | `FULL_HEX` | 全逆·六合 | Full Reversal: Sixfold | 五基础全 | V1 |

**（g）对撞 5（`kind=CLASH`；`coeffMode=CONST` → `coeffPpm = null`；有向，`前 → 后`；**名逐字照 S3 §3.3**）**

| `formId` | 中文名 | en | 前 → 后 | scope |
|---|---|---|---|---|
| `CLASH_WATER_FIRE` | 蒸爆 | Steam Burst | 水 → 火 | MVP |
| `CLASH_FIRE_METAL` | 熔断 | Meltdown | 火 → 金 | MVP |
| `CLASH_METAL_WOOD` | 伐 | Felling | 金 → 木 | MVP |
| `CLASH_WOOD_EARTH` | 破土 | Earthbreak | 木 → 土 | MVP |
| `CLASH_EARTH_WATER` | 截流 | Cutwater | 土 → 水 | MVP |

**（h）生 tag 5（`kind=GEN`；`coeffMode=CONST` → `coeffPpm = null`；有向，`前 → 后`；**★ 4 条为本文件新定名**，见 §4.5 / 附录 D）**

| `formId` | 中文名 | en | 前 → 后 | scope | 状态 |
|---|---|---|---|---|---|
| `GEN_FIRE_EARTH` | 焦土 | Scorched Earth | 火 → 土 | MVP | 沿用（CN-002 §6.2、S3 §3.3） |
| `GEN_WOOD_FIRE` | **薪火** | Kindling | 木 → 火 | MVP（名） | **★ 新定名（S5）** |
| `GEN_EARTH_METAL` | **矿脉** | Ore Vein | 土 → 金 | MVP（名） | **★ 新定名（S5）** |
| `GEN_METAL_WATER` | **凝露** | Dewfall | 金 → 水 | MVP（名） | **★ 新定名（S5）** |
| `GEN_WATER_WOOD` | **抽枝** | Budding | 水 → 木 | MVP（名） | **★ 新定名（S5）** |

**条目计数自检**：6 + 10 + 5 + 5 + 5 + 6 + 5 + 5 = **47**；`scope=MVP` 42、`scope=V1` 5。

### 3.4 与 `ResolvedSpell` 逐字段对齐（S5 **只读**；不重定义 S2 已裁结果）

| S2 字段（GDD-S2 §3.6） | 形状 | S5 怎么用 | 查表键（S5） | 查不到时 |
|---|---|---|---|---|
| `spellName` | string | **只显示**；不重拼（另给 `verifyName` 作断言用） | — | — |
| `form.nameSlots` | `{mainSlot, nextSlot, traceSlot, voidSuffix}` | 只读：给 `nameEn` 拼 en 名 + 断言 `verifyName` | `name.*`（§4.6） | 断言 fail |
| `form.technique` | `{kind, attrs[], label, coeffPpm, concPpm}` \| null | `kind/attrs` → `TECH_*` 或 `COMBINE_*`；`coeffPpm` 原样展示/缩放 | `attrs` 升序拼 `formId` | **RegistryMiss（断言 fail）** |
| `form.affinities[]` | `{attr, tier, label, coeffPpm}` | `attr` → `AFF_<ELEM>`；`tier` 只用于判定说明（`trace.affinity` 已带） | `AFF_<ELEM>` | 同上 |
| `form.traces[]` | `{attr, tier, label, coeffPpm}` | `attr` → `TRACE_<ELEM>` | `TRACE_<ELEM>` | 同上 |
| `form.stain` | `{attr, label, coeffPpm:500}` \| null | `attr` → `STAIN_<ELEM>`；**恒非虚**（S2-A03/A16） | `STAIN_<ELEM>` | 同上 |
| `form.inverseLaws[]` | `[{lawId, name, baseAttr}]` | `lawId` → `LAW_*`（`FULL_HEX` → `LAW_FULL_HEX`） | `lawId` | 同上 |
| `form.fullHex` | bool | 只读：`true` ⇒ 必有 `LAW_FULL_HEX`（S5-A08） | — | — |
| `form.panBalancePpm` | int（100/0） | 只读：泛相/纯泛/圆满 → 全段 +10% 的展示标记 | `pan.balance`（模板） | — |
| `adjacency.boundaries[].clashTag` | string \| null | 字符串 → `CLASH_*`（**按名反查**，S3 给的是中文名） | `CLASH_<前>_<后>` | 断言 fail |
| `adjacency.boundaries[].generateTag` | string \| null | 字符串 → `GEN_*`（**null = 无 tag**，不查表、不显示） | `GEN_<前>_<后>` | 断言 fail（非 null 时） |
| `effective.tier[]` / `seats.*` | S2 | **只读**：给字段条件（如"哪席有货"）与断言；S5 **不**重定档 | — | — |
| `effective.dropped[]` | S2 | 只读：给「被舍」文案（`trace.seatFull`） | — | — |
| `warnings[].code` / `.messageKey` / `.args[]` | S2 | **只读**：`code` → 模板（9 码，§4.8.4）；`args` 按下标填 | `template.warn.<CODE>` | 断言 fail |
| `verdictTrace[]` | `{key, args[]}`（9 key 冻结） | **只读**：`key` → 模板（§4.8.1）；`args` 按下标填 + 英译词表（§4.8.2） | `template.trace.<key>` | 断言 fail |
| `casting.finalCooldownMs` | int | 只读展示（S6/S5 模板：三行数字的"冷却"） | `template.hud.cooling` | — |
| `ext.entropyDelta` | int | 只读展示（`trace.void` 的 args[4] 已带；另有 HUD 模板） | `template.hud.entropy` | — |

> **只读红线**：S5 的函数签名**不接收**阈值 / `A_attr` / `T` / `C` / `E100`，只接收 `ResolvedSpell`、`SegmentList`（可选）与文本表。**任何"再算一遍"的实现都是缺陷**（S5-A03；对照 S2-A12）。

### 3.5 常量表（S5 拥有；`[占位]` 处标注）

| 常量 | 值 | 说明 |
|---|---|---|
| `SCHEMA_VERSION` | `1` | 条目/文本表版本 |
| `FORM_ENTRY_COUNT` | `47` | 条目总数（MVP 42 + V1 5）；断言 S5-A01 |
| `TEXT_LOCALES` | `["zh", "en"]` | 语言（**双语**；zh 为源、en 为工作译文） |
| `DEFAULT_LOCALE` | `"zh"` | 运行期不做 fallback（缺失 = 构建期 fail） |
| `TEXT_ROW_ZH` | `146` | 中文必填行（条目 47×2=94 + `name.*` 30 + 模板 22 = 146） |
| `TEXT_ROW_EN` | `189` | 英文必填行（146 + `arg.*` 43 = 189） |
| `TRACE_TEMPLATE_COUNT` | `9` | `TRACE_KEY_SET` 9 key 各 1 模板（S2 §4.11） |
| `WARN_TEMPLATE_COUNT` | `8` | 7 个 `WARN_*` 码 + `INFO_LAW_NOT_PRESENT` 各 1 模板（S2 §3.7；`messageKey = "template.warn." + code`） |
| `MISC_TEMPLATE_COUNT` | `5` | `template.stain`、`template.pan.balance`、`template.hud.cooling`、`template.hud.entropy`、`template.codex.unknown` |
| `NAME_EN_SEP` | `"·"` | en 名的分隔符（与 zh 一致） |
| `STAIN_PREFIX_ZH` | `"染"` | 微相 UI 前缀（`template.stain` 已含，二者一致） |
| `SEAT_LABEL_COUNT` | `5` | 席位类名 en：主/次/痕/染/舍（`trace.seatFull` 用） |
| `LAW_EN_PASSTHROUGH` | `"—"` | `trace.void.args[3]` 为空时原样透传（S2 给的 `"—"`） |
| `NAME_MAX_ZH` | `12` | 中文名上限（含「势·」与后缀；最长实见 = 6 字（含两个 `·`）：`禁·炎垒·锐` / `禁·泛炎·妄` / `宗·无相·妄`） |
| `NAME_MAX_EN` | `34` | 英文名上限（字符）。**v0.5 · DEF-06**：原 `28` 与 §4.6 拼法冲突 —— 22 万线扫线有 780 条（0.35%）超 28，最长 `Canon·RampartVerdant·Ember·Unmade` = 33（宗 + 主+次 + 痕 + 虚显后缀）；上限随实测提到 `34`，UI 侧按 `34` 预留并加省略号兜底 |
| `DESC_MAX_ZH` | `28` | 中文单句描述上限（字） |
| `DESC_MAX_EN` | `72` | 英文单句描述上限（字符） |
| `LINE_WRAP_VIEWPORT` | `"1280×800"` | 最低规格（Steam Deck）；**只作字串预算依据**（§4.9），不做布局 |
| `A11Y_BASELINE` | `"Standard"` | 可访问性起步档（照 `design/accessibility-requirements.md`）；S5 只管文案 |
| `BANNED_TERMS` | 见 §2.4 | 构建期 lint 黑名单（建筑/地点专名） |
| `COEFF_VALID_PPM` | 见 §4.2–§4.4 | `coeffPpm` 合法值域（断言 S5-A04；**由 S2 定义，S5 只校验**） |

> **单位提醒（读上游时必看）**：`coeffPpm` 为 **‰ 平面**（`1100` = ×1.1、`500` = ×0.5）。**v0.2：C-1 已关闭** —— S2 v0.4 已把 `CONC_STEP_PPM` 从 `200` 改为 **`20`**（‰ = +2%/5%），`concPpm = 20×k`（`k=0..12`）、`technique.coeffPpm = 1000 + 20×k`（Ex3 = `1100`、Ex6a = `1200`、Ex1 = `1240`），与本文件 §8.2 系数列同值。S5 的做法**不变**：**只读 S2 的 `technique.coeffPpm`，绝不自己合成 `concPpm`**（S5-A04）。

### 3.6 `textKey` 文法与键集

```
textKey := "form." <formId> "." ("name" | "desc")          # 条目名 / 条目描述（47×2 = 94）
         | "name."  <组> "." <码>                          # 名字的 en 拼字表（见 §4.6；30 行）
         | "template.trace." <key>                         # 9 个 verdictTrace key（§4.8.1）
         | "template.warn."  <CODE>                        # 8 个警告码（§4.8.4；7 WARN_* + INFO_LAW_NOT_PRESENT）
         | "template." ("pan.balance" | "hud.cooling" | "hud.entropy")   # 3 条杂项模板
         | "arg." <dim> "." <zh词>                         # en 英译词表（43 行；仅 en 必填）
```

| 组 | 键数 | 示例 | 行类型 |
|---|---|---|---|
| `form.*.name` / `form.*.desc` | 94 | `form.TECH_FIRE.name` = 爆 / Blast；`form.LAW_FIRE.desc` | zh + en |
| `name.*`（en 拼字表） | 30 | `name.scale.JIN` = 禁 / Ban；`name.char.main.FIRE` = 炎 / Flame；`name.char.combine.FIRE_WATER` = 沸 / Boil；`name.suffix.VOID` = ·妄 / ·Unmade | zh + en |
| `template.trace.*` | 9 | `template.trace.scale`、`template.trace.tier`、`template.trace.mainState` …（9 key 全覆盖，§4.8.1） | zh + en |
| `template.warn.*` | 8 | `template.warn.WARN_CLIFF_DROP`、`template.warn.INFO_LAW_NOT_PRESENT` | zh + en |
| `template.*`（杂项） | 5 | `template.stain`、`template.pan.balance`、`template.hud.cooling`、`template.hud.entropy`、`template.codex.unknown` | zh + en |
| `arg.*`（英译词） | 43 | `arg.tier.主` = 主 / Main；`arg.rel.激` = 激 / Clash | **仅 en** |

**宿量划分**：`arg.*` 为 en 专用（中文侧 S2/S6 直接用原中文词），所以 zh 必填 146 行、en 必填 189 行（= 146 + 43）。

**`name.*` 30 行的明细**：`name.scale.*` 4（术/法/宗/禁）；`name.char.main.*` 6（木/火/土/金/水/虚）；`name.char.trace.*` 5（缠/烈/厚/锐/润）；`name.char.combine.*` 10（10 组合体字，unordered 键）；`name.suffix.VOID` 1；`name.core.*` 4（虚主 `虚妄`/泛 `泛`/圆满 `圆满`/全虚 `无相`）= 4 + 6 + 5 + 10 + 1 + 4 = **30**。

### 3.7 枚举

| 枚举 | 值 | 说明 |
|---|---|---|
| `FormKind` | `TECH` / `COMBINE` / `AFF` / `TRACE` / `STAIN` / `LAW` / `CLASH` / `GEN` | 8 值；与 `formId` 前缀 1:1 |
| `Scope` | `MVP` / `V1` | 范围门（与 S4 §3.5 `MVP_MODIFIERS`/`V1_MODIFIERS` 同风格） |
| `CoeffMode` | `CONST` / `S2_FIELD` | 系数来源 |
| `Locale` | `zh` / `en` | 语言（`en` = 工作译文） |
| `WarnLevel`（**只读自 S2**） | `red` / `yellow` / `info` | S5 不改 level；只映射到文案的 `levelToken`（§4.8.5） |

---

## 4. 规则与效果表（查表 · 系数读法 · 数值基准 · 展示文案）

### 4.1 查表规则（`resolveEntry`；只读、闭合）

**三条铁律**

- **只读**：输入只有 `ResolvedSpell` 与 `locale`。S5 的函数签名**不接收** `A_attr` / `T` / `C` / `E100` / 阈值表（S5-A03）。
- **闭合**：`form` 与 `adjacency.boundaries` 中出现的每个分量，在 47 条里**恰命中 1 条**；0 命中 = `RegistryMiss`（断言失败，记入 `miss[]`，**不静默跳过、不造替代条目**）（S5-A01）。
- **不递补**：只按 S2/S3 给的索引与字面键查；`nameSlots` 的空槽**不补字**；`clashTag` / `generateTag` 为 `null` 时**不查表、不显示**。

**十二路查表（逐字段）**

| # | 来源字段（只读） | 取键（S2/S3 已给） | 得到 `formId` | 每次行数 |
|---|---|---|---|---|
| 1 | `form.technique`，`kind == 主` | `attrs[0]`（单一基础属性） | `TECH_<ELEM>` | 0 或 1 |
| 2 | `form.technique`，`kind == 合体` | `attrs[0]`、`attrs[1]`（升序） | `COMBINE_<低>_<高>` | 0 或 1 |
| 3 | `form.technique`，`kind == 代主` | `attrs[0]`（代主属性） | `TECH_<ELEM>` | 0 或 1 |
| 4 | `form.technique`，`kind == 虚主` | 无（固定） | `TECH_VOID` | 0 或 1 |
| 5 | `form.technique == null`（纯泛 / 圆满 / 全虚） | — | **不查表**（无术式条目） | 0 |
| 6 | `form.affinities[k].attr` | `attr` | `AFF_<ELEM>` | 0..2 |
| 7 | `form.traces[k].attr` | `attr` | `TRACE_<ELEM>` | 0..2 |
| 8 | `form.stain`（非 null） | `attr`（恒非虚） | `STAIN_<ELEM>` | 0 或 1 |
| 9 | `form.inverseLaws[k].lawId` | `lawId`（`FULL_HEX` 特例） | `LAW_<…>` / `LAW_FULL_HEX` | 0..6 |
| 10 | `adjacency.boundaries[k].clashTag` | **按名反查**（§4.5.4 表） | `CLASH_<前>_<后>` | 每条边界 0 或 1 |
| 11 | `adjacency.boundaries[k].generateTag` | **按名反查**（§4.5.4 表） | `GEN_<前>_<后>` | 每条边界 0 或 1 |
| 12 | `form.fullHex == true` | 无（布尔） | 断言 `inverseLaws` 含 `LAW_FULL_HEX`（S5-A08） | — |

> **`effective.seats.*` / `tier[]` / `dropped[]` 不查表**：席位是容量，不是条目。S5 只把它们**原样**用于渲染（`trace.seatFull` 的行由 S2 的 `verdictTrace` 给出，S5 不重排、不重算 `dropped`）。
> **反查表只用于 `clashTag` / `generateTag`**（S3 给的是中文字符串）；`technique` **永远走 `kind + attrs` 构造，不按名反查** → 因此「伐」的歧义（§4.5.4 / C-5）在规则上被消解。

### 4.2 术式家族（`TECH_*` 6 条 + `COMBINE_*` 10 条；系数只读）

| 主态 | `form.technique.kind` | 命中条目 | `coeffPpm`（**只读 S2 `technique.coeffPpm`**） | 效果口径 |
|---|---|---|---|---|
| 单主 `SINGLE_MAIN` | 主 | `TECH_<主属性>` | `1000 + concPpm`（S2 §4.6 给） | 该术式原型 × `coeffPpm` |
| 并主 `DUAL_MAIN` | 合体 | `COMBINE_<两主>` | `500` | **两术式各 50%**（不新增数值行） |
| 泛相 `PAN` | 代主 | `TECH_<代主>` | `500` | 该术式原型 × 50%（附性/痕味再 `//2`） |
| 虚主 `VOID_MAIN` | 虚主 | `TECH_VOID` | `1000 + concPpm` | 虚术式（反规则；段属性由虚性种子，S8）〔C-4〕 |
| 纯泛 `PURE_PAN` | —（`null`） | **无** | — | 无术式（`WARN_PURE_PAN` 文案见 §4.8.4） |
| 五行圆满 `PERFECT` | —（`null`） | **无** | — | 无术式（全段 +10%，`panBalancePpm = 100`） |
| 全虚 `VOID_ONLY` | —（`null`） | **无** | — | 无术式、无逆法；**`虚显 = true`**（S2 §4.9 / §6-#8；v0.3 · R-13）→ `inverseLaws == []` 仍发 `INFO_LAW_NOT_PRESENT`；`trace.void` 有 1 行、`N` 出 `"—"`（S2 v0.5 R-14）；名 `势·无相·妄` |

- **浓度（`+20‰/5%`，v0.2 起 = S2 `CONC_STEP_PPM = 20`）S5 不合成**：`concPpm = 20×k`、`k` 全在 S2（§4.6）；S5 只显示 `technique.coeffPpm`（读；`= 1000 + 20×k`）。显示格式见 §4.8.5 `formatCoeff`。
- **`OUT`：`coeffPpm` 必须原样来自 S2**（`technique.coeffPpm`、`affinities[].coeffPpm`、`traces[].coeffPpm`、`stain.coeffPpm`）；S5 **不得**按 `1100 / 1000 / 1300 / 500` 等常量重算一遍——常量表只作 `COEFF_VALID_PPM` 的**值域校验**（S5-A04）。
- **C-1 已关闭（v0.2；S2 v0.4 已修）**：原 S2 的 `CONC_STEP_PPM = 200` 与 `+2%` 自相矛盾（200‰ = 20%），已改为 **`20`**（+2%/5%）：`concPpm = 20×k`、`technique.coeffPpm = 1000 + 20×k`（`k = (100×A − 40×T) div (5T)`）；Ex3 68.1% → `k=5` → **`1100`**（×1.10）、Ex6a 94.3% → `k=10` → **`1200`**、Ex1 100% → `k=12` → **`1240`**。**S5 的处置不变**：只读 S2 的 `technique.coeffPpm` 原样显示（S5-A04）；§8.2 系数列按修后值复核（附录 C-1）。

### 4.3 附性（`AFF_*` 5 条）与痕味（`TRACE_*` 5 条）

| 席 | `tier`（阈值 %） | 常态 `coeffPpm` | 泛相 / 纯泛（`×50 div 100`） | 条目 | 入名？ |
|---|---|---|---|---|---|
| 次一 | `T_NEXT1`（≥35） | `1100` | `550` | `AFF_<ELEM>` | ❌ 附性名**不进名** |
| 次二 | `T_NEXT2`（≥30） | `1000` | `500` | `AFF_<ELEM>` | ❌ |
| 次三 | `T_NEXT3`（≥25） | `900` | `450` | `AFF_<ELEM>` | ❌ |
| 次四 | `T_NEXT4`（≥20） | `800` | `400` | `AFF_<ELEM>` | ❌ |
| 痕一 | `T_TRACE1`（≥15） | `1300` | `650` | `TRACE_<ELEM>` | ✅ 痕字**进名** |
| 痕二 | `T_TRACE2`（≥10） | `1000` | `500` | `TRACE_<ELEM>` | ✅ 痕字**进名** |

- 上表两列系数是 **S2 §3.4 常量的回显**（`AFFINITY_COEFF` / `TRACE_COEFF`，`PAN_HALF = 50`）；**实参一律读 `form.affinities[].coeffPpm` / `form.traces[].coeffPpm`**（S5-A04）。
- **虚占 NEXT / TRACE 席 → 无该条**（S2 §4.5「占席不产出」）：`form.affinities` / `form.traces` 里根本没有这一项 → 查表为 0 行，**不是** 0 行 + 空条目。所以「痕椅被虚占了，名里 痕槽空」这种情形在 S5 不需要特判（名是 S2 拼的）。
- **附性名 5 与痕字 5 同字不同职能**（缠/烈/厚/锐/润）：`AFF_*.name` 用于效果表与判定说明；`TRACE_*.name` 用于名与痕味。二者 `textKey` 不同（`form.AFF_WOOD.name` 对 `form.TRACE_WOOD.name`），`en` 也不同（`Coil` 对 `Coils`）。

### 4.4 微相（`STAIN_*` 5 条；500‰；永不入名）

- 仅 5 条，**`attrs` 恒为非虚**（`STAIN_WOOD/FIRE/EARTH/METAL/WATER`，无 `STAIN_VOID`）→ `seats.stain` 恒非虚（S2-A03 / A16 + R-03）；S5-A11 校验：**表内不得存在 `STAIN_VOID`**，且运行时 `form.stain.attr != 5`。
- `coeffPpm = 500`（S2 `STAIN_COEFF`，恒读 `form.stain.coeffPpm`）；**不因泛相再减半**（S2 §6-#22 已裁；故 §4.3 的 `×50 div 100` **不施于微相**）。
- **永不入名、不计成分**：不参与 `spellName`、不占 `nameSlots` 的任何槽（S2 §4.8）。
- 展示 = 痕味同属性 × 0.5：`STAIN_<E>` 的描述与 `TRACE_<E>` 同族（续 +4% / 灼 +4% / 护 +3% / 破 +3% / 慢 +4%，§4.7.4）。
- UI 串：`template.stain`（zh `染{0}` / en `{0}-tinged`）或直接用 `form.STAIN_<E>.name`（`染缠` / `Coil-tinged`，二者一致）→ 见 §4.8.5。

### 4.5 相激名册（对撞 `CLASH_*` 5 条 + 生 tag `GEN_*` 5 条）

#### 4.5.1 对撞 5（`relation == 激` 的边界；S3 §3.3 逐字沿用）

| `formId` | 名 | en | 前 → 后 | 效果标签（照 S3，文本层） | scope |
|---|---|---|---|---|---|
| `CLASH_WATER_FIRE` | 蒸爆 | Steam Burst | 水 → 火 | 范围炸 + 短暂遮蔽 | MVP |
| `CLASH_FIRE_METAL` | 熔断 | Meltdown | 火 → 金 | 破甲 + 击退 | MVP |
| `CLASH_METAL_WOOD` | 伐 | Felling | 金 → 木 | 破护体 | MVP |
| `CLASH_WOOD_EARTH` | 破土 | Earthbreak | 木 → 土 | 根须贯地 → 落点 2×2「裂地」坑（减速 + 削土系护体，短暂） | MVP |
| `CLASH_EARTH_WATER` | 截流 | Cutwater | 土 → 水 | 落点垒 1 段「土堤」（短时阻弹/阻冲，水段被截停） | MVP |

#### 4.5.2 生 tag 5（`relation == 生` 的边界；**4 条 ★ 本文件新定名**，回写待办 C-3 / 附录 D）

| `formId` | 名 | en | 前 → 后 | 效果标签 | scope | 状态 |
|---|---|---|---|---|---|---|
| `GEN_FIRE_EARTH` | 焦土 | Scorched Earth | 火 → 土 | 后段留燃地 | MVP | 沿用（CN-002 §6.2、S3 §3.3） |
| `GEN_WOOD_FIRE` | **薪火** | Kindling | 木 → 火 | 木段余势续燃：后段火系伤害 +扩散 1 格 | MVP（名） | ★ 新定名（S5） |
| `GEN_EARTH_METAL` | **矿脉** | Ore Vein | 土 → 金 | 落点留 1 段「矿脉」：护体转下一次金段穿透 | MVP（名） | ★ 新定名（S5） |
| `GEN_METAL_WATER` | **凝露** | Dewfall | 金 → 水 | 金段命中点挂「露」：下一水段弹射 +1 次 | MVP（名） | ★ 新定名（S5） |
| `GEN_WATER_WOOD` | **抽枝** | Budding | 水 → 木 | 水段通过处生 1 格「枝」：木段在该格 +1 跳 | MVP（名） | ★ 新定名（S5） |

#### 4.5.3 四条新名的取名依据（织法口径）

| 对 | 名 | 为什么是这个名 |
|---|---|---|
| 木 → 火 | **薪火** | 木为薪、火为焰：木段织出的线头 == 下一段的柴 —— 「薪尽火传」，与 `焦土` 同一构词法（后属性字「火」在词中） |
| 土 → 金 | **矿脉** | 土里藏金、脉脉成线：土段垫出的地脉就是金段的矿；**与合体字「矿」（土+金 并主）同源，沿用 `焦土` 对 `焦` 的既有先例**（后属性词同为 2 字，名 ≠ 合体字，字串不撞） |
| 金 → 水 | **凝露** | 金性肃收，寒金凝露；金线收束成珠 → 水丝成形（「金生水」的具象） |
| 水 → 木 | **抽枝** | 水过处抽枝：水生木，枝是水线绣出的下一笔 |

- 校验：5 条新名（含 焦土）均**不撞**已定的主字/次字（苍炎垒锋渊妄）、痕字（缠烈厚锐润）、合体字（炽芽滋焦熔沸矿泥淬伐）、术式名（生爆垒锋流妄）、对撞名（蒸爆熔断伐破土截流）、逆法名（逆燃凝滞折锋瞬生崩解），且**均非建筑/地点专名**（`BANNED_TERMS` 0 命中，S5-A13）。

#### 4.5.4 反查表（名 → `formId`，**只给 `clashTag` / `generateTag` 用**，共 10 行）

| 字符串（S3 给的中文名） | `formId` | kind |
|---|---|---|
| 蒸爆 | `CLASH_WATER_FIRE` | CLASH |
| 熔断 | `CLASH_FIRE_METAL` | CLASH |
| 伐 | `CLASH_METAL_WOOD` | CLASH |
| 破土 | `CLASH_WOOD_EARTH` | CLASH |
| 截流 | `CLASH_EARTH_WATER` | CLASH |
| 焦土 | `GEN_FIRE_EARTH` | GEN |
| 薪火 | `GEN_WOOD_FIRE` | GEN |
| 矿脉 | `GEN_EARTH_METAL` | GEN |
| 凝露 | `GEN_METAL_WATER` | GEN |
| 抽枝 | `GEN_WATER_WOOD` | GEN |

- **「伐」的歧义处理（C-5）**：`伐` 同时是 `COMBINE_WOOD_METAL` 的名与 `CLASH_METAL_WOOD` 的名（S2 合体字表 + S3 对撞名表，上游既有）。S5 的规则化解：**反查表只含上表 10 行，且只对 `clashTag` / `generateTag` 调用**；`technique` 的条目由 `kind + attrs` 构造（合体 → `COMBINE_WOOD_METAL`）→ 永不按名查 → 同字不同 `formId`，**不冲突**。S6 渲染时按「来源字段」区分标签（名=`伐`，en 一为 `Fell` 一为 `Felling`）。
- 反查 0 命中 → `RegistryMiss`（断言失败）；`null` → 不查（正常，无相激）。

### 4.6 名字的英文拼字表（`name.*`，30 行）

**拼法（与 zh 同一槽位、同一分隔符 `·`）**：`nameEn = scale + "·" + mainSlot + nextSlot + traceSlotPart + voidSuffixPart`。`·` 的位置与 zh **完全同构**（`禁·炎垒·锐` ↔ `Ban·FlameRampart·Shard`）；**槽空不补字**；`nextSlot` 空时 `traceSlot` **前面不加 `·`**（`宗·炎厚` ↔ `Canon·FlameBulwark`）。

| 组 | 键 | zh | en | 备注 |
|---|---|---|---|---|
| 势（4） | `name.scale.SHU` | 术 | Art | `Scale` |
| | `name.scale.FA` | 法 | Craft | |
| | `name.scale.ZONG` | 宗 | Canon | |
| | `name.scale.JIN` | 禁 | Ban | |
| 主/次字（6） | `name.char.main.WOOD` | 苍 | Verdant | `MAIN_CHAR` 木 |
| | `name.char.main.FIRE` | 炎 | Flame | |
| | `name.char.main.EARTH` | 垒 | Rampart | |
| | `name.char.main.METAL` | 锋 | Lance | |
| | `name.char.main.WATER` | 渊 | Abyss | |
| | `name.char.main.VOID` | 妄 | Unmake | 仅 `TECH_VOID` 用；名走 `core.VOID_MAIN` |
| 痕字（5） | `name.char.trace.WOOD` | 缠 | Coil | `TRACE_CHAR` 木 |
| | `name.char.trace.FIRE` | 烈 | Ember | |
| | `name.char.trace.EARTH` | 厚 | Bulwark | |
| | `name.char.trace.METAL` | 锐 | Shard | |
| | `name.char.trace.WATER` | 润 | Mist | |
| 合体字（10） | `name.char.combine.WOOD_FIRE` | 炽 | Blaze | 键 = unordered pair |
| | `name.char.combine.WOOD_EARTH` | 芽 | Sproutling | |
| | `name.char.combine.WOOD_WATER` | 滋 | Nourish | |
| | `name.char.combine.FIRE_EARTH` | 焦 | Scorch | |
| | `name.char.combine.FIRE_METAL` | 熔 | Molten | |
| | `name.char.combine.FIRE_WATER` | 沸 | Boil | |
| | `name.char.combine.EARTH_METAL` | 矿 | Ore | |
| | `name.char.combine.EARTH_WATER` | 泥 | Mire | |
| | `name.char.combine.METAL_WATER` | 淬 | Quench | 与 S4 `MOD_QUENCH`（镇）同 en 词 → C-5 |
| | `name.char.combine.WOOD_METAL` | 伐 | Fell | 与对撞名 `伐`（Felling）区分 → C-5 |
| 后缀（1） | `name.suffix.VOID` | ·妄 | ·Unmade | 虚显且非虚主时追加，只追加一次 |
| 整词（4） | `name.core.VOID_MAIN` | 虚妄 | Unwoven | 虚主固定合写（不再拼次/痕字、不再加 `·妄`） |
| | `name.core.PAN` | 泛 | All | 泛相/纯泛的前缀字（`泛炎` → `AllFlame`） |
| | `name.core.PERFECT` | 圆满 | Perfection | 五行圆满 |
| | `name.core.VOID_ONLY` | 无相 | Formless | 全虚 |

- **en 词不重复**（30 词两两不同；`Unmake` ≠ `Unmade` ≠ `Unwoven`，`Coil` ≠ `Coils`，`Ore` ≠ `Ore Vein`）；见 §8.1 S5-A09 的 `EN_UNIQUE` 检查。
- **长度实测**：zh 最长实见 = 6 字（`禁·炎垒·锐` / `禁·泛炎·妄` / `宗·无相·妄`）；en 最长实见 = 22 字符（`Ban·FlameRampart·Shard`）；**22 万线全量扫线的最坏构造** = `Canon·RampartVerdant·Ember·Unmade` = 33（`s5_verify` e4 实测，780 条超旧上限 28）→ **v0.5 · DEF-06：`NAME_MAX_EN` 提至 34**。
- `name.char.main.VOID`（妄 `Unmake`）**只在 `TECH_VOID`（虚主）与泛相代主为虚（`TECH_VOID` 500 代主，见 §8.2 Ex10）的名上出现**；任何**书写的名**都不含 `name.char.main.VOID` 的单字形式（虚主的整词是 `name.core.VOID_MAIN`）。

### 4.7 效果数值表（MVP 基准；**全部 `[占位·待 S14 标定]`**）

> **读法**：`SU` = 术式强度单位（`1.00 SU` = 单主术式在 `coeffPpm = 1000` 下的 1 次基准命中，定义归 S14 锚点表）。**「念点」= 该线 `totalCost`（含修饰）**（v0.3 · R-24）。**本节的散文表是「人读版」；机器可读的唯一来源 = §4.7.7 的 `params` 落值（S7 只读键）**。附表数值**全部是量级占位**（`[占位·待 S14 标定]`），S5 只负责「有这一行、四要素齐全」，**不主张平衡**。S7 是执行方：实际 = 基准 × `coeffPpm div 1000`（整数；`coeffPpm` 读 S2）。

#### 4.7.1 术式 6（`TECH_*`）

| 条目 | 触发 | 数值（基准，`SU`） | 持续 | 形状 / 作用域 | 备注 |
|---|---|---|---|---|---|
| `TECH_WOOD` 生 | 命中落点即生 | 每跳 `0.35` × 8 跳 | 4.0 s（每 0.5 s 1 跳） | 半径 2 格地面域，留场 | 命中的目标附「束缚」0.6 s；`[占位·待 S14 标定]` |
| `TECH_FIRE` 爆 | 命中即爆 | 即时 `1.00` + 灼烧 `0.10`/跳 × 6 跳 | 灼烧 3.0 s（每 0.5 s 1 跳） | 半径 1.5 格 | `[占位·待 S14 标定]` |
| `TECH_EARTH` 垒 | 命中即震 | 即时 `0.80` + 护体 `0.20 × 念点` | 护体 3.0 s | 前方 1.0 格，击退 1.0 格 | `[占位·待 S14 标定]` |
| `TECH_METAL` 锋 | 命中直线 | `1.00` × 2 段 | 段间 0.25 s | 射程 5 格；单体优先，穿透 1 | `[占位·待 S14 标定]` |
| `TECH_WATER` 流 | 命中弹射 | `0.60` × 3 次 | 减速 2.0 s（30%） | 弹射 3 格/次 | `[占位·待 S14 标定]` |
| `TECH_VOID` 妄 | 施法即起 | `1.00`（`hitBaseMilliSU 1000`） | —（瞬时） | 段属性由虚性种子定（S8） | **v0.3（C2-7 / C-4 关闭）**：原型 = **无相直击**（S7 D-1）；`params` 补 **`hitBaseMilliSU: 1000` · `appliesFamilyEffects: false`**（§4.7.7）；S7 的 `UNMAKE_HIT_MILLISU` 降为 fallback `[占位·待 S14 标定]` |

#### 4.7.2 合体 10（`COMBINE_*`；**不新增数值行**）

- 并主 = **两术式各 50%**（`coeffPpm = 500`）：`COMBINE_<A>_<B>` → `0.50 × TECH_A 原型 + 0.50 × TECH_B 原型`（取 §4.7.1 对应两行，数值 × 0.5）。
- 叠加次序、范围合并、段序归 **S7**（S5 只登记「50/50」这一事实 + 合体字名）。
- 例：`COMBINE_WOOD_FIRE` 炽 = `TECH_WOOD` 生 ×0.5 + `TECH_FIRE` 爆 ×0.5；`COMBINE_FIRE_WATER` 沸 = 爆 ×0.5 + 流 ×0.5。

#### 4.7.3 附性 5（`AFF_*`；数值按 `coeffPpm = 1000` 记，实际 × `coeffPpm div 1000`）

| 条目 | 触发 | 数值（基准） | 持续 | 作用域 | 备注 |
|---|---|---|---|---|---|
| `AFF_WOOD` 缠 | 命中附着 | 束缚 `0.4 s`（+0.4/1000 系数） | 0.4 s | 命中目标 | `[占位·待 S14 标定]` |
| `AFF_FIRE` 烈 | 命中附着 | 灼烧 `0.06 SU`/跳 × 4 跳；爆炸半径 +0.5 格 | 2.0 s | 命中点半径 1 格 | `[占位·待 S14 标定]` |
| `AFF_EARTH` 厚 | 命中附着 | 护体 `0.10 × 念点`；击退 +0.5 格 | 2.0 s | 自身 | `[占位·待 S14 标定]` |
| `AFF_METAL` 锐 | 命中附着 | 破甲 +10%；再穿透 1 个目标 | 2.0 s | 命中目标 | `[占位·待 S14 标定]` |
| `AFF_WATER` 润 | 命中附着 | 减速 +20%；易伤 +5% | 2.0 s | 命中目标 | `[占位·待 S14 标定]` |

#### 4.7.4 痕味 5（`TRACE_*`）与微相 5（`STAIN_*` = 痕味 × 0.5）

| 条目 | 痕味基准（`coeffPpm = 1000` 时） | 对应 `STAIN_*` | 微相（恒 `500‰`） | 入名 |
|---|---|---|---|---|
| `TRACE_WOOD` 缠 / `STAIN_WOOD` 染缠 | 持续伤害 +8% | `STAIN_WOOD` | 持续 +4% | 痕味 ✅ / 微相 ❌ |
| `TRACE_FIRE` 烈 / `STAIN_FIRE` 染烈 | 灼烧 +8% | `STAIN_FIRE` | 灼烧 +4% | ✅ / ❌ |
| `TRACE_EARTH` 厚 / `STAIN_EARTH` 染厚 | 护体 +6% | `STAIN_EARTH` | 护体 +3% | ✅ / ❌ |
| `TRACE_METAL` 锐 / `STAIN_METAL` 染锐 | 破甲 +6% | `STAIN_METAL` | 破甲 +3% | ✅ / ❌ |
| `TRACE_WATER` 润 / `STAIN_WATER` 染润 | 减速 +8% | `STAIN_WATER` | 减速 +4% | ✅ / ❌ |

> 四要素补充（同一行）：触发 = **命中附着**；作用域 = **命中目标**；持续 = 痕味 3.0 s / 微相 2.0 s；`[占位·待 S14 标定]`。

#### 4.7.5 逆法 6（`LAW_*`；反哪条规则 + 量级）

| `lawId` | 名 / en | 反哪条规则 | 触发 | 数值（基准，`[占位·待 S14 标定]`） | 持续 | scope |
|---|---|---|---|---|---|---|
| `LAW_FIRE` | 逆燃 Backfire | 反「即时结算」 | 命中不结算，延迟后爆发 | 延迟 1.2 s 后**按累计全额**（`1.00 SU × 段数累计`）爆发，半径 1.0 格 | 1.2 s | **MVP** |
| `LAW_WATER` | 凝滞 Stasis | 反「流动 / 弹射」 | 弹道停驻 | 成障碍/陷阱：耐久 `0.5 SU`，触者减速 30% | 1.5 s | V1 |
| `LAW_METAL` | 折锋 Folded Edge | 反「穿透 / 直行」 | 命中后折返 | 折返二次命中 `0.50 SU×` | 瞬时（0.2 s 内） | V1 |
| `LAW_WOOD` | 瞬生 Instant Bloom | 反「持续 / 生长」 | 持续合并瞬发 | 持续总和的 `1.00` 一次放出 | 瞬时 | V1 |
| `LAW_EARTH` | 崩解 Sunder | 反「护体 / 垒」 | 护体值转伤 | 护体 × `1.0` 等值转伤害输出 | 3.0 s | V1 |
| `LAW_FULL_HEX` | 全逆·六合 Full Reversal: Sixfold | 5 条全开 | `fullHex == true`（虚主 + 五基础全同显） | 上表 5 条并开（1.0 全量） | 同各条 | V1 |

- **MVP 门**：`MVP_AVAILABLE_LAWS = [LAW_FIRE]`（S2 §3.4 常量；引用，不重定义）→ MVP 构建下 `form.inverseLaws` 最多 1 条（逆燃）；`inverseLaws == []` 且 `虚显` → `INFO_LAW_NOT_PRESENT`（§4.8.4）。**V1 的 4 条 + `LAW_FULL_HEX` 在 MVP 不可达**（S5-A07）。
- **全虚（`VOID_ONLY`）**（**v0.3 · R-13 / S8 C-1 改对**）：`A[VOID] == T` → `虚显 == true`（S2 §4.9：`A[虚]×100 = 100·T ≥ 5·T`）→ **`chargeModPct −30`、`entropyDelta 30`**；`inverseLaws == []`（无同显基础）→ **`INFO_LAW_NOT_PRESENT(info)` 仍由 S2 emit**（S2 §5.8 行 6）；**不渲染逆法印**（无逆法名可渲）；`trace.void` 仍有 1 行、`N` 出 `"—"`（S2 v0.5 · R-14）；名 `势·无相·妄`。**S2 是唯一判定源**（主理人 2026-12-23 定向）；v0.2 的「虚显 == false」是误记（且与本文件 §6-#10 自相矛盾） |
- 逆法印（HUD/图鉴）：`lawId` → `form.LAW_*.name`（zh）与 `form.LAW_*.name` 的 en（`LAW_FULL_HEX` 走 `form.LAW_FULL_HEX.name`）→ **不另立第二套 `lawName.*` 键**。

#### 4.7.6 对撞 5（`CLASH_*`）与生 tag 5（`GEN_*`）

| `formId` | 触发（边界） | 数值（基准，`[占位·待 S14 标定]`） | 持续 | 作用域 |
|---|---|---|---|---|
| `CLASH_WATER_FIRE` 蒸爆 | `relation==激` 水→火 | 即时 `0.60 SU`；遮蔽 0.8 s | 0.8 s | 落点半径 1.5 格 |
| `CLASH_FIRE_METAL` 熔断 | `relation==激` 火→金 | 破甲 15%；击退 1.0 格 | 2.0 s | 命中目标 |
| `CLASH_METAL_WOOD` 伐 | `relation==激` 金→木 | 护体 −30%（削掉） | 瞬时 | 命中目标 |
| `CLASH_WOOD_EARTH` 破土 | `relation==激` 木→土 | 2×2「裂地」坑；减速 20%；削土系护体 20% | 2.5 s | 落点 2×2 格 |
| `CLASH_EARTH_WATER` 截流 | `relation==激` 土→水 | 「土堤」1 段，阻弹/阻冲；水段被截停 | 2.0 s | 落点 1 格 |
| `GEN_FIRE_EARTH` 焦土 | `relation==生` 火→土 | 燃地：每 0.5 s `0.05 SU` × 4 跳 | 2.0 s | 后段落点 1 格 |
| `GEN_WOOD_FIRE` 薪火 | `relation==生` 木→火 | 火段伤害 +10%，扩散 +1 格 | 1.5 s | 后段 |
| `GEN_EARTH_METAL` 矿脉 | `relation==生` 土→金 | 下一次金段穿透 +1（护体转穿） | 3.0 s 或至下次金段 | 落点 1 格 |
| `GEN_METAL_WATER` 凝露 | `relation==生` 金→水 | 下一水段弹射 +1 次 | 2.0 s 或至下次水段 | 金段命中点 |
| `GEN_WATER_WOOD` 抽枝 | `relation==生` 水→木 | 木段在该格 +1 跳 | 2.0 s | 水段经过的 1 格 |

> 4 条新命名（薪火/矿脉/凝露/抽枝）的**数值全部为 `[占位·待 S14 标定]`**；MVP 可留空（S3 §3.3：`generateTag = null` → `+25` 照给、名字 MVP 可用、地面效果可延后至 S7）。**名册已定名**，不阻塞。

#### 4.7.7 `params` 落值表（**47 条逐条**；`[占位·待 S14 标定]`；键集 = §3.1.1）

> **唯一机器可读源**：S7 只读本表落值的 `params.<键>`（**不散读 §4.7.1–§4.7.6 的散文表**）。散文表 = 人读版，两者逐条同值；构建期 lint 按 §3.1.1 检键集 / 类型 / 枚举（S5-A16 / A17）。**标定入口 = 只改数值、不改键集**（S14 锚点表）。

**术式 6（`TECH_*`；必需 7 键 + 可选白名单）**

| `formId` | `params` |
|---|---|
| `TECH_WOOD` | `{hitBaseMilliSU: 0, tickMilliSU: 350, tickCount: 8, tickIntervalMs: 500, durationMs: 4000, radiusTenths: 20, appliesFamilyEffects: true, bindMs: 600}` |
| `TECH_FIRE` | `{hitBaseMilliSU: 1000, tickMilliSU: 100, tickCount: 6, tickIntervalMs: 500, durationMs: 3000, radiusTenths: 15, appliesFamilyEffects: true}` |
| `TECH_EARTH` | `{hitBaseMilliSU: 800, tickMilliSU: 0, tickCount: 0, tickIntervalMs: 0, durationMs: 3000, radiusTenths: 0, appliesFamilyEffects: true, wardPerCostMilliSU: 200, knockbackTenths: 10, rangeTenths: 10}` |
| `TECH_METAL` | `{hitBaseMilliSU: 1000, tickMilliSU: 0, tickCount: 0, tickIntervalMs: 0, durationMs: 0, radiusTenths: 0, appliesFamilyEffects: true, rangeTenths: 50, multiHitCount: 2, multiHitGapMs: 250, pierceAdd: 1}` |
| `TECH_WATER` | `{hitBaseMilliSU: 600, tickMilliSU: 0, tickCount: 0, tickIntervalMs: 0, durationMs: 2000, radiusTenths: 0, appliesFamilyEffects: true, bounceCount: 3, bounceRangeTenths: 30, slowPpm: 300, slowMs: 2000}` |
| `TECH_VOID` | `{hitBaseMilliSU: 1000, tickMilliSU: 0, tickCount: 0, tickIntervalMs: 0, durationMs: 0, radiusTenths: 0, appliesFamilyEffects: false}` |

**合体 10（`COMBINE_*`）**：`params == {}`（**逐条同**；不新增数值行 —— S7 按 `coeffPpm 500` 各取两原型行：`COMBINE_<A>_<B>` → `0.5 × TECH_A + 0.5 × TECH_B`，§4.7.2）。**不列 10 行**（S5-A16 的豁免项，同 `LAW_FULL_HEX`）。

**附性 5（`AFF_*`）· 痕味 5（`TRACE_*`）· 微相 5（`STAIN_*`）**（必需 3 键：`mode` · `value` · `durationMs`）

| `formId` | `params` |
|---|---|
| `AFF_WOOD` | `{mode: "BIND_MS", value: 400, durationMs: 400}` |
| `AFF_FIRE` | `{mode: "ADD_MILLISU", value: 60, durationMs: 2000, tickCount: 4, tickIntervalMs: 500, radiusTenths: 10, extraMode: "RADIUS_ADD_TENTHS", extraValue: 5}` |
| `AFF_EARTH` | `{mode: "PER_COST_MILLISU", value: 100, durationMs: 2000, extraMode: "KNOCKBACK_ADD_TENTHS", extraValue: 5}` |
| `AFF_METAL` | `{mode: "ADD_PPM", value: 100, durationMs: 2000, extraMode: "PIERCE_ADD", extraValue: 1}` |
| `AFF_WATER` | `{mode: "SLOW_PPM", value: 200, durationMs: 2000, extraMode: "VULN_PPM", extraValue: 50}` |
| `TRACE_WOOD` | `{mode: "ADD_PPM", value: 80, durationMs: 3000}` |
| `TRACE_FIRE` | `{mode: "ADD_PPM", value: 80, durationMs: 3000}` |
| `TRACE_EARTH` | `{mode: "ADD_PPM", value: 60, durationMs: 3000}` |
| `TRACE_METAL` | `{mode: "ADD_PPM", value: 60, durationMs: 3000}` |
| `TRACE_WATER` | `{mode: "ADD_PPM", value: 80, durationMs: 3000}` |
| `STAIN_WOOD` | `{mode: "ADD_PPM", value: 40, durationMs: 2000}` |
| `STAIN_FIRE` | `{mode: "ADD_PPM", value: 40, durationMs: 2000}` |
| `STAIN_EARTH` | `{mode: "ADD_PPM", value: 30, durationMs: 2000}` |
| `STAIN_METAL` | `{mode: "ADD_PPM", value: 30, durationMs: 2000}` |
| `STAIN_WATER` | `{mode: "ADD_PPM", value: 40, durationMs: 2000}` |

**对撞 5（`CLASH_*`）· 生 tag 5（`GEN_*`）**（必需 3 键：`hitMilliSU` · `durationMs` · `radiusTenths`）

| `formId` | `params` |
|---|---|
| `CLASH_WATER_FIRE` | `{hitMilliSU: 600, durationMs: 800, radiusTenths: 15}` |
| `CLASH_FIRE_METAL` | `{hitMilliSU: 0, durationMs: 2000, radiusTenths: 0, debuffPpm: 150, knockbackTenths: 10}` |
| `CLASH_METAL_WOOD` | `{hitMilliSU: 0, durationMs: 0, radiusTenths: 0, debuffPpm: 300}` |
| `CLASH_WOOD_EARTH` | `{hitMilliSU: 0, durationMs: 2500, radiusTenths: 10, slowPpm: 200, debuffPpm: 200}` |
| `CLASH_EARTH_WATER` | `{hitMilliSU: 0, durationMs: 2000, radiusTenths: 10, blockShots: true}` |
| `GEN_FIRE_EARTH` | `{hitMilliSU: 0, durationMs: 2000, radiusTenths: 10, tickMilliSU: 50, tickCount: 4, tickIntervalMs: 500}` |
| `GEN_WOOD_FIRE` | `{hitMilliSU: 0, durationMs: 1500, radiusTenths: 10, debuffPpm: 100}` |
| `GEN_EARTH_METAL` | `{hitMilliSU: 0, durationMs: 3000, radiusTenths: 10, pierceAdd: 1}` |
| `GEN_METAL_WATER` | `{hitMilliSU: 0, durationMs: 2000, radiusTenths: 0, bounceAdd: 1}` |
| `GEN_WATER_WOOD` | `{hitMilliSU: 0, durationMs: 2000, radiusTenths: 0, jumpAdd: 1}` |

**逆法 6（`LAW_*`；必需 2 键：`delayMs` · `radiusTenths`；`LAW_FULL_HEX` 例外）**

| `formId` | `params` |
|---|---|
| `LAW_FIRE` | `{delayMs: 1200, radiusTenths: 10, poolScalePpm: 1000}` |
| `LAW_WATER` | `{delayMs: 0, radiusTenths: 0, durMs: 1500, durabilityMilliSU: 500, slowPpm: 300}` |
| `LAW_METAL` | `{delayMs: 0, radiusTenths: 0, foldbackScalePpm: 500, foldbackWindowMs: 200}` |
| `LAW_WOOD` | `{delayMs: 0, radiusTenths: 0, releaseScalePpm: 1000}` |
| `LAW_EARTH` | `{delayMs: 0, radiusTenths: 0, sunderPpm: 1000, sunderMs: 3000}` |
| `LAW_FULL_HEX` | `{}`（**合成标记**，无独立数值：= 上 5 条并开；S7 按 `expandedLaws = LAW_STACK_ORDER` 执行，见 GDD-S8 §4.2.3） |

> **计数**：6（TECH）+ 10（COMBINE，空）+ 5（AFF）+ 5（TRACE）+ 5（STAIN）+ 5（CLASH）+ 5（GEN）+ 6（LAW）= **47** ✓（S5-A02 的 47 条全覆盖；`formId` 与 §3.3 逐字一致）。
> **S7 的读法（v0.3 · R-01）**：① 一切量级只从 `params.<键>` 取；② 找不到键 = 构建期 lint fail（不在运行时兜底）；③ `coeffPpm` 仍从 `entries[].coeffPpm` 取（S2 回显），**不得**用 `params` 里的数去乘 `coeffPpm` 以外的东西；④ 虚段 `TECH_VOID`：`hitBaseMilliSU 1000 × scalePpm div 1000`、`appliesFamilyEffects == false` → 不吃五行家族行（S7 D-1）。

### 4.8 展示文案（全部 `textKey` + zh + en；en 为工作译文）

#### 4.8.1 `template.trace.*`（9 key；**下标 = S2 §4.11 冻结的 `args` 顺序**，S5 只做代入）

| key | args 下标（只读） | zh 模板 | en 模板 | 渲出示例 |
|---|---|---|---|---|
| `template.trace.scale` | 0 势名 · 1 `W` · 2 总念费 · 3 强度（`multPpm/10`） | `势「{0}」· W {1} · 总念费 {2} · 强度 {3}%` | `Scale "{0}" · W {1} · Cost {2} · Power {3}%` | `势「禁」· W 10 · 总念费 10 · 强度 180%` |
| `template.trace.tier` | 0 档名 · 1 属性名 · 2 `p` · 3 阈值 | `{1}：{2}% → {0}（阈值 {3}%）` | `{1}: {2}% → {0} (threshold {3}%)` | `火：68.1% → 主（阈值 40%）` |
| `template.trace.affinity` | 0 属性名 · 1 附性名 · 2 `coeffPpm` | `附性「{1}」（{0}）· 系数 {2}‰` | `Affinity "{1}" ({0}) · coeff {2}‰` | `附性「厚」（土）· 系数 800‰` |
| `template.trace.trace` | 0 属性名 · 1 痕字 · 2 `coeffPpm` | `痕味「{1}」（{0}）· 系数 {2}‰` | `Trace "{1}" ({0}) · coeff {2}‰` | `痕味「锐」（金）· 系数 1000‰` |
| `template.trace.stain` | 0 属性名 · 1 痕字 · 2 `coeffPpm` | `微相「染{1}」（{0}）· {2}‰ · 不入名` | `Stain: {1}-tinged ({0}) · {2}‰ · not in name` | `微相「染锐」（金）· 500‰ · 不入名` |
| `template.trace.correction` | 0 前属性名 · 1 关系名 · 2 `cPrev` · 3 `cNext` | `{0}·{1}：前 {2} / 后 {3}` | `{0} {1}: prev {2} / next {3}` | `火·叠：前 0 / 后 +25` |
| `template.trace.mainState` | **变长，按 §4.8.1-A 七行** | 见下 | 见下 | `并主：火 + 水 → 合体字「沸」` |
| `template.trace.void` | 0 虚显 · 1 `p虚` · 2 `N` · 3 逆法名串 · 4 熵 | `{0} {1}% · N={2} · 逆法：{3} · 熵 +{4}` | `{0} {1}% · N={2} · Laws: {3} · Entropy +{4}` | `虚显 18.6% · N=2 · 逆法：逆燃+凝滞 · 熵 +6` |
| `template.trace.seatFull` | 0 席位类名 · 1 容量 · 2 属性名 · 3 `p` | `{0}席已满（{1} 席）：{2}（{3}%）被舍` | `{0} seats full ({1}): {2} ({3}%) dropped` | `痕席已满（2 席）：金（11.6%）被舍` |

**4.8.1-A `template.trace.mainState`（`args[0]` 定长 7 行；照 S2 §4.11 表）**

| `args[0]` | zh 模板 | en 模板 | 示例 |
|---|---|---|---|
| 单主 | `单主：{1}` | `Single: {1}` | `单主：火` |
| 并主 | `并主：{1} + {2} → 合体字「{3}」` | `Dual: {1} + {2} → combine char "{3}"` | `并主：火 + 水 → 合体字「沸」` |
| 虚主 | `虚主：虚（同显主 {1}）` | `Void-Main: Void (co-main {1})` | `虚主：虚（同显主 火）` |
| 泛相 | `泛相：代主 {1}` | `Pan: proxy {1}` | `泛相：代主 火` |
| 纯泛 | `纯泛：无术式` | `Pure Pan: no technique` | `纯泛：无术式` |
| 五行圆满 | `五行圆满：无术式（全段 +10%）` | `Fivefold: no technique (all segments +10%)` | `五行圆满：无术式（全段 +10%）` |
| 全虚 | `全虚：无术式` | `Void-Only: no technique` | `全虚：无术式` |

- **`args[3]`（逆法名串）的 en 侧**：S2 给的是 zh 名串（`逆燃+凝滞` 或 `—`）；en 渲染前按 `form.LAW_*.name` 的 en **逐名替换**（`+` 保留、`—` 原样透传 `LAW_EN_PASSTHROUGH`）→ 例：`逆燃+凝滞` → `Backfire+Stasis`；空 → `—`。
- **`args[0]` = `虚显`** → en 侧走 `arg.void.虚显` = `Void shown`（这是唯一一处「模板里出现中文常量」的 args，已由词表覆盖）。
- **不许**在模板里做算术：`p`、`coeffPpm`、`N`、`熵` 都已是 S2 给的字符串；S5 仅做**字符串拼接**与**查表换词**（S5-A03）。

#### 4.8.2 `arg.*` 英译词表（**43 行，仅 en 必填**；zh 侧直接用原词）

| 维度 | 键数 | 词表（zh → en） |
|---|---|---|
| `arg.tier.*` | 9 | 主→Main · 次一→Next I · 次二→Next II · 次三→Next III · 次四→Next IV · 痕一→Trace I · 痕二→Trace II · 染→Stain · 未成→None |
| `arg.attr.*` | 6 | 木→Wood · 火→Fire · 土→Earth · 金→Metal · 水→Water · 虚→Void |
| `arg.rel.*` | 6 | 叠→Stack · 生→Generate · 承→Receive · 激→Clash · 役→Oppress · 乱→Chaos |
| `arg.root.*` | 5 | 缠→Coil · 烈→Ember · 厚→Bulwark · 锐→Shard · 润→Mist |
| `arg.seat.*` | 5 | 主→Main · 次→Next · 痕→Trace · 染→Stain · 舍→Dropped |
| `arg.state.*` | 7 | 单主→Single · 并主→Dual · 虚主→Void-Main · 泛相→Pan · 纯泛→Pure Pan · 五行圆满→Fivefold · 全虚→Void-Only |
| `arg.void.*` | 1 | 虚显→Void shown |
| `arg.scale.*` | 4 | 术→Art · 法→Craft · 宗→Canon · 禁→Ban |
| **合计** | **43** | 9+6+6+5+5+7+1+4 = 43 |

> `arg.*` 与 `name.*` 的 4 个势词（Art/Craft/Canon/Ban）**取值相同**（同一概念两处用：名用 `name.scale.*`，判定说明 args 用 `arg.scale.*`）；构建期断言两表 4 词一致。
> 归属规则：`arg.*` 的键 = S2 `args[]` 里**出现的中文 token**；S2 未列入本表的新 token → 构建期 lint 失败（S5-A10）。

#### 4.8.3 图鉴未发现态（`template.codex.unknown`）

| `textKey` | zh | en | 说明 |
|---|---|---|---|
| `template.codex.unknown` | 未见之相 | Unseen Form | 图鉴/典藏中未发现的法相占位串（0 args）。**不给数值、不给条件提示**（P5：不泄答案）；已发现后才显示 `form.<formId>.name` + `.desc` + 效果表 |
| `form.<FORM>.desc` | 一句话（≤28 字） | 一句话（≤72 字符） | 条目简述（图鉴/预览/判定面板共用；长释文归 S8/S11 内容生产，不在本文件）；**47 条落值见 §4.8.6** |

- **未发现态的「区间」文案**（如「区间 20–25%」）**不属 S5**：那需要读 `nextTierGap` / 档位，归 S6/S11；S5 只给「未见之相」这个串。
- 已发现但未命名（`generateTag == null`）→ 不显示 tag 名，**不显示「未命名」占位**（就是没有这一项）。

#### 4.8.4 `template.warn.*`（**8 个**：7 个 `WARN_*` + `INFO_LAW_NOT_PRESENT`；`messageKey = "template.warn." + code`）

| `code` | `level` | `args` 下标（S5 定的顺序） | zh 模板 | en 模板 | 样例（按 S2 用例） |
|---|---|---|---|---|---|
| `WARN_CLIFF_DROP` | red | 0 属性 · 1 `thresholdPct` · 2 `pBefore` · 3 `pAfter` | `{0} 失去 ≥{1}% 档（{2}% → {3}%）` | `{0} lost the ≥{1}% tier ({2}% → {3}%)` | `火 失去 ≥40% 档（48.9% → 39.0%）`（W1） |
| `WARN_VOID_LOST` | red | 0 属性 | `{0} 不再显：逆法全失、充能 −30% 失效` | `{0} no longer shown: all inverse laws lost, −30% charge bonus gone` | `虚 不再显：逆法全失、充能 −30% 失效`（W5） |
| `WARN_NEAR_UP` | yellow | 0 属性 · 1 `thresholdPct` · 2 `gapText` | `{0} 距 ≥{1}% 还差 {2} 个百分点（可挽回）` | `{0} is {2}pp short of ≥{1}% (recoverable)` | `火 距 ≥40% 还差 0.5 个百分点（可挽回）`（W2） |
| `WARN_NEAR_DOWN` | yellow | 0 属性 · 1 `gapText` | `{0} 距本档下界仅差 {1} 个百分点（可挽回）` | `{0} is only {1}pp above its tier floor (recoverable)` | `土 距本档下界仅差 0.8 个百分点（可挽回）` |
| `WARN_SEAT_FULL` | info | 0 席位类名 · 1 容量 · 2 属性 · 3 `p` | `{0}席已满（{1} 席）：{2}（{3}%）被舍` | `{0} seats full ({1}): {2} ({3}%) dropped` | `次席已满（2 席）：火（20.0%）被舍`（W6） |
| `WARN_OVERLOAD` | info | 0 总念费 · 1 `overloadStunMs` | `总念费 {0}：施法后硬直 {1} ms（过载）` | `Total cost {0}: {1} ms stagger (overloaded)` | `总念费 10：施法后硬直 1200 ms（过载）` |
| `WARN_PURE_PAN` | info | （0 个） | `最高档未到次四：无术式（纯泛）` | `No tier reached Next IV: no technique (Pure Pan)` | `最高档未到次四：无术式（纯泛）` |
| `INFO_LAW_NOT_PRESENT` | info | （0 个） | `逆法未现（需 虚 + 火 同显）` | `No inverse law (needs Void + Fire co-shown)` | `逆法未现（需 虚 + 火 同显）`（W7） |

- **`gapText` = `formatTenths(gapTenths)`**：`gapTenths div 10` + `"."` + `gapTenths mod 10`（纯位值换算，**不重算阈值**）→ `5` → `0.5`、`7` → `0.7`。
- **`messageKey` 与 `args` 顺序已由 S2 冻结（v0.2；C-2 已关闭）**：S2 v0.4 新增 **§4.12**「`Warning.args[]` 与 `messageKey` 冻结」——8 码的 `args` 长度/下标/**本文件同序同长**（4/1/3/2/4/2/0/0），`messageKey = "template.warn." + code`（断言 S2-A19）。**S2 emit 时即按此表填 `args[]`** → S6 只按 `messageKey` 取模板、按下标代入，**不再补位、不再自行判阈值**（S2-A12）。若某构建的 `args` 为空（未按 S2 v0.4 实现）→ **构建期 lint fail**（§6-#12），运行期只填 `?` 不重算。
- **level token（§4.8.5）**：`red → LEVEL_RED`、`yellow → LEVEL_YELLOW`、`info → LEVEL_INFO`；配色/图标由 ART-001 + S6 渲染，S5 只给 token。
- **不承诺**：模板里只有「已达 / 未达 / 可挽回 / 被舍 / 未现」这类**陈述性**措辞；不得出现「必选、必须、最强、无敌、稳赚、不亏」等（S5-A13 的第二段词表）。

#### 4.8.5 杂项模板（5 条）+ 前缀/格式化助手

| `textKey` | args | zh | en | 用在哪 |
|---|---|---|---|---|
| `template.stain` | 0 痕字 | `染{0}` | `{0}-tinged` | 微相 UI（= `form.STAIN_*.name`，二者一致） |
| `template.pan.balance` | （0 个） | `泛相均衡：全段 +10%` | `Pan balance: all segments +10%` | `form.panBalancePpm == 100` 时 |
| `template.hud.cooling` | 0 `finalCooldownMs` · 1 `cooldownMs` | `冷却 {0} ms（基准 {1} ms）` | `Cooldown {0} ms (base {1} ms)` | 三行数字的「冷却」 |
| `template.hud.entropy` | 0 `entropyDelta` | `熵 +{0}` | `Entropy +{0}` | HUD 熵 |
| `template.codex.unknown` | （0 个） | `未见之相` | `Unseen Form` | 图鉴未发现态 |

**格式化助手（纯字符串，无算术判定）**

| 助手 | 定义 | 例 |
|---|---|---|
| `formatCoeff(coeffPpm)` | `(coeffPpm div 100)` + `"."` + 两位（`coeffPpm mod 100`） | `1100`→`1.10`；`850`→`0.85`；`500`→`0.50`；`500`→`×0.50` |
| `formatTenths(t)` | `(t div 10)` + `"."` + `(t mod 10)` | `5`→`0.5`；`10`→`1.0`；`0`→`0.0` |
| `levelToken(level)` | `red/yellow/info` → `LEVEL_RED / LEVEL_YELLOW / LEVEL_INFO` | — |
| `subst(tpl, args)` / `mapArgs(key, args)` | `subst` 逐 `{n}` 替换；`mapArgs` 仅 en 侧按 `arg.*` 换词（数字原样、`+` 连接串逐名换） | — |

#### 4.8.6 `form.<FORM>.desc` 落值表（47 条；zh ≤28 字 / en ≤72 字符）

> **v0.4 新增**：§4.8.3 只定义过 `form.<FORM>.desc` 的行类型，47 条实际文案此前未落，导致 `TEXT_ROW_ZH 146` 实际只有 99 行（缺口恒 47 行，S5-A06 / e2 无法通过）。本节补齐 47 条值，机械对账见 `code/rule_kernel/s5_verify.py`。**写法纪律**：只陈述「做什么 + 量级 + 持续 + 范围」，量级与 §4.7.7 的 `params` 同值；不承诺、不诱导（S5-A13）；每句 ≤28 字 / ≤72 字符（§4.9）。

| `textKey` | zh（≤28 字） | en（≤72 字符） |
|---|---|---|
| `form.TECH_WOOD.desc` | 落点生藤：8 跳各 0.35 SU，束缚 0.6 s | Vines at the point: 8 ticks of 0.5 s; on-hit bind 0.6 s |
| `form.TECH_FIRE.desc` | 命中即爆 1.00 SU，灼烧 6 跳，半径 1.5 格 | Instant burst 1.00 SU, then 6 burn ticks; radius 1.5 tiles |
| `form.TECH_EARTH.desc` | 震地 0.80 SU，护体按念点计，击退 1 格 | Ground slam 0.80 SU; ward by cost; 1-tile knockback |
| `form.TECH_METAL.desc` | 直线两段各 1.00 SU，射程 5 格，穿透 1 | Straight line, two 1.00 SU hits; 5-tile range; pierces 1 |
| `form.TECH_WATER.desc` | 弹射 3 次各 0.60 SU，命中减速 30% | Bounces 3 times at 0.60 SU; hits slow 30% for 2 s |
| `form.TECH_VOID.desc` | 无相直击 1.00 SU，不吃五行家族行 | Void direct hit 1.00 SU; ignores elemental family rows |
| `form.COMBINE_WOOD_FIRE.desc` | 生与爆各半：木火并主，系数 500‰ | Sprout and Blast half each; Wood-Fire dual; coefficient 500‰ |
| `form.COMBINE_WOOD_EARTH.desc` | 生与垒各半：木土并主，系数 500‰ | Sprout and Rampart half each; Wood-Earth dual; coefficient 500‰ |
| `form.COMBINE_WOOD_WATER.desc` | 生与流各半：木水并主，系数 500‰ | Sprout and Stream half each; Wood-Water dual; coefficient 500‰ |
| `form.COMBINE_FIRE_EARTH.desc` | 爆与垒各半：火土并主，系数 500‰ | Blast and Rampart half each; Fire-Earth dual; coefficient 500‰ |
| `form.COMBINE_FIRE_METAL.desc` | 爆与锋各半：火金并主，系数 500‰ | Blast and Lance half each; Fire-Metal dual; coefficient 500‰ |
| `form.COMBINE_FIRE_WATER.desc` | 爆与流各半：火水并主，系数 500‰ | Blast and Stream half each; Fire-Water dual; coefficient 500‰ |
| `form.COMBINE_EARTH_METAL.desc` | 垒与锋各半：土金并主，系数 500‰ | Rampart and Lance half each; Earth-Metal dual; coefficient 500‰ |
| `form.COMBINE_EARTH_WATER.desc` | 垒与流各半：土水并主，系数 500‰ | Rampart and Stream half each; Earth-Water dual; coefficient 500‰ |
| `form.COMBINE_METAL_WATER.desc` | 锋与流各半：金水并主，系数 500‰ | Lance and Stream half each; Metal-Water dual; coefficient 500‰ |
| `form.COMBINE_WOOD_METAL.desc` | 生与锋各半：木金并主，系数 500‰ | Sprout and Lance half each; Wood-Metal dual; coefficient 500‰ |
| `form.AFF_WOOD.desc` | 命中附束缚 0.4 s，系数每满千再加 0.4 s | On hit, binds for 0.4 s; +0.4 s per full 1000 coefficient |
| `form.AFF_FIRE.desc` | 命中点火 4 跳，爆炸半径 +0.5 格 | On hit, ignites 4 ticks; blast radius +0.5 tile |
| `form.AFF_EARTH.desc` | 命中给护体，按念点计，击退 +0.5 格 | On hit, grants ward by cost; knockback +0.5 tile |
| `form.AFF_METAL.desc` | 命中破甲 +10%，再穿透 1 个目标 | On hit, armor break +10%; pierces one more target |
| `form.AFF_WATER.desc` | 命中减速 +20%，易伤 +5%，均 2 s | On hit, slow +20% and vulnerability +5%, both 2 s |
| `form.TRACE_WOOD.desc` | 痕味：持续伤害 +8%，3 s，入名 | Trace: damage over time +8%, 3 s, in name |
| `form.TRACE_FIRE.desc` | 痕味：灼烧 +8%，3 s，入名 | Trace: burn +8%, 3 s, in name |
| `form.TRACE_EARTH.desc` | 痕味：护体 +6%，3 s，入名 | Trace: ward +6%, 3 s, in name |
| `form.TRACE_METAL.desc` | 痕味：破甲 +6%，3 s，入名 | Trace: armor break +6%, 3 s, in name |
| `form.TRACE_WATER.desc` | 痕味：减速 +8%，3 s，入名 | Trace: slow +8%, 3 s, in name |
| `form.STAIN_WOOD.desc` | 微相：持续伤害 +4%，2 s，不入名 | Stain: damage over time +4%, 2 s, not in name |
| `form.STAIN_FIRE.desc` | 微相：灼烧 +4%，2 s，不入名 | Stain: burn +4%, 2 s, not in name |
| `form.STAIN_EARTH.desc` | 微相：护体 +3%，2 s，不入名 | Stain: ward +3%, 2 s, not in name |
| `form.STAIN_METAL.desc` | 微相：破甲 +3%，2 s，不入名 | Stain: armor break +3%, 2 s, not in name |
| `form.STAIN_WATER.desc` | 微相：减速 +4%，2 s，不入名 | Stain: slow +4%, 2 s, not in name |
| `form.LAW_FIRE.desc` | 命中不结算，延迟 1.2 s 后全额爆，半径 1 格 | No instant settle; full burst after 1.2 s; 1-tile radius |
| `form.LAW_WATER.desc` | 弹道停驻成障碍，耐久 0.5 SU，触者减速 30% | Shot halts into an obstacle; 0.5 SU durability; slows 30% |
| `form.LAW_METAL.desc` | 命中后折返，二次命中 50% 伤害，0.2 s 内 | Folds back on hit for 50% damage within 0.2 s |
| `form.LAW_WOOD.desc` | 持续合并瞬发，总和 1.00 一次放出 | Ongoing damage merged and released at once, full 1.00 |
| `form.LAW_EARTH.desc` | 护体等值转为伤害，3 s | Ward converts to damage at equal value, 3 s |
| `form.LAW_FULL_HEX.desc` | 五条逆法并开，全量 1.0 | All five reversals open together at full scale |
| `form.CLASH_WATER_FIRE.desc` | 水→火：即时 0.60 SU，遮蔽 0.8 s | Water into Fire: 0.60 SU instant; 0.8 s shroud; 1.5 tiles |
| `form.CLASH_FIRE_METAL.desc` | 火→金：破甲 15%，击退 1 格，持续 2 s | Fire into Metal: armor break 15%; 1-tile knockback; 2 s |
| `form.CLASH_METAL_WOOD.desc` | 金→木：削护体 30%，瞬时 | Metal into Wood: strips 30% ward; instant |
| `form.CLASH_WOOD_EARTH.desc` | 木→土：裂地 2×2，减速 20%，削土护体 20% | Wood into Earth: 2x2 rift; slow 20%; strips 20% Earth ward |
| `form.CLASH_EARTH_WATER.desc` | 土→水：土堤 1 段，阻弹阻冲，2 s | Earth into Water: one dike; blocks shots and charges; 2 s |
| `form.GEN_FIRE_EARTH.desc` | 火→土：燃地 4 跳各 0.05 SU，2 s | Fire into Earth: burning ground, 4 ticks of 0.05 SU; 2 s |
| `form.GEN_WOOD_FIRE.desc` | 木→火：火段 +10%，扩散 +1 格，1.5 s | Wood into Fire: Fire segment +10%, spread +1 tile; 1.5 s |
| `form.GEN_EARTH_METAL.desc` | 土→金：下次金段穿透 +1，3 s | Earth into Metal: next Metal segment pierces +1; 3 s |
| `form.GEN_METAL_WATER.desc` | 金→水：下次水段弹射 +1，2 s | Metal into Water: next Water segment bounces +1; 2 s |
| `form.GEN_WATER_WOOD.desc` | 水→木：木段在该格 +1 跳，2 s | Water into Wood: Wood segment +1 tick on that tile; 2 s |

> **宿量**：本节 47 × 2 = 94 行 → `TEXT_ROW_ZH` 99 + 47 = **146** ✓、`TEXT_ROW_EN` 142 + 47 = **189** ✓（§3.5 常量与实测一致）。

### 4.9 文案约束（**Standard 起步；最低规格 = Steam Deck 1280×800**）

| 约束 | 值 | 说明 |
|---|---|---|
| 名 zh 上限 | 12 字（实见 ≤6） | `NAME_MAX_ZH`；含「势·」与后缀 |
| 名 en 上限 | 34 字符（实见 ≤22，最坏 33） | `NAME_MAX_EN`；**v0.5 · DEF-06** 由 28 提至 34（22 万线扫线实测） |
| 条目 desc zh / en | ≤28 字 / ≤72 字符 | `DESC_MAX_ZH / DESC_MAX_EN`；一句话 |
| 判定说明单行 | zh ≤ 34 全角字 · en ≤ 68 字符 | 超出由 **S6** 断行（布局归 S6）；S5 **不在字符串里放换行** |
| 判定说明总行数 | ≤ 9 key 展开后 ≤ 25 行（Ex 实测 ≤ 15） | 1280×800 面板预算；超限由 S6 折叠（S5 只登记） |
| 警告单行 | zh ≤ 22 字 · en ≤ 52 字符 | 同断行归 S6 |
| 标点 | zh：`：（）「」·`；en：ASCII + `·` | **`·` 只作名内分隔与 zh 同位语**，一句最多 2 个 `·` |
| 数字 | `coeffPpm` 一律 `‰`；`p` 一位小数带 `%`；`gap` 一位小数 + 「个百分点」；ms 带 `ms` | 数字与单位间 1 个半角空格（en 同） |
| 无 emoji / 无颜文字 / 无网络语 | — | 可访问性 Standard：不依赖图标颜色传意（`levelToken` 文本语义可读） |
| ① 不自造第二套计算 | `p` / 阈值 / `N` / `熵` 全来自 S2 | S5-A03 |
| ② 不承诺 / 不诱导 | 见 §4.8.4 末注 | S5-A13 |
| ③ 不泄未发现答案 | `template.codex.unknown` 无数字 | §4.8.3 |

---

## 5. 算法与流程（只读、纯函数、**无除法、无阈值比较**）

### 5.1 主流程 `resolveFormView(resolved, locale, ctx) → FormView`

```
 1  out = []; miss = []
 2  t = resolved.form.technique
 3  if t != null:
 4      if t.kind == 主:    id = "TECH_" + ELEM[t.attrs[0]]
 5      elif t.kind == 合体: id = "COMBINE_" + ELEM[min(t.attrs)] + "_" + ELEM[max(t.attrs)]   # 升序
 6      elif t.kind == 代主: id = "TECH_" + ELEM[t.attrs[0]]
 7      elif t.kind == 虚主: id = "TECH_VOID"
 8      else: id = null                                   # 未知 kind → miss
 9      if id != null: out.append(lookup(id) or miss.append(id))
10  for af in resolved.form.affinities:  out.append(lookup("AFF_" + ELEM[af.attr]) or miss.append(...))
11  for tr in resolved.form.traces:      out.append(lookup("TRACE_" + ELEM[tr.attr]) or ...)
12  st = resolved.form.stain
13  if st != null:
14      assert st.attr != 5                                # S5-A11（R-03）
15      out.append(lookup("STAIN_" + ELEM[st.attr]) or ...)
16  for lw in resolved.form.inverseLaws:
17      id = "LAW_FULL_HEX" if lw.lawId == "FULL_HEX" else ("LAW_" + lw.lawId)
18      out.append(lookup(id) or miss.append(id))
19  for b in resolved.adjacency.boundaries:
20      if b.clashTag != null:    out.append(withB(REV_CLASH[b.clashTag], b.boundaryIdx))
21      if b.generateTag != null: out.append(withB(REV_GEN[b.generateTag], b.boundaryIdx))
22  assert miss == []                                     # S5-A01（闭合）
23  lines = renderTrace(resolved.verdictTrace, locale)   # §5.3
24  warns = renderWarnings(resolved.warnings, resolved, locale)   # §5.4
25  nameEn = renderNameEn(resolved.form.nameSlots)       # §5.5
26  assert verifyName(resolved.form.nameSlots, resolved.spellName)   # §5.6
27  assert verifyNameEn(resolved.form.nameSlots, nameEn)            # §5.6
28  hud = { cooling: subst(template.hud.cooling, [resolved.casting.finalCooldownMs, resolved.casting.cooldownMs]),
29          entropy: subst(template.hud.entropy, [resolved.ext.entropyDelta]),
30          panBalance: (resolved.form.panBalancePpm == 100) ? template.pan.balance : null }
31  return { entries: out, miss: miss, nameZh: resolved.spellName, nameEn,
32           traceLines: lines, warnLines: warns, hud, codexUnknown: template.codex.unknown }
```

- **`entries` 允许同一 `formId` 出现多次**（如两条边界同为 `蒸爆`、或 2 条边界同为 焦土 生 tag）→ 渲染按**出现序**各占一行，**不去重**（用例 Ex2a 的 `GEN` ×4 即此形）。
- `entries` 的追加顺序固定 = 上表步 2–21（术式 → 附性 → 痕味 → 微相 → 逆法 → 逐边界 `clashTag` → 同边界 `generateTag`）→ 输出确定（§7.3 byte-level）。
- **`boundaryIdx`（v0.3 · R-03）**：步 20/21 的 `withB(entry, k)` = 取条目副本并写 `boundaryIdx = k`（= S3 `boundaries[k].boundaryIdx`，同边界的 `CLASH` 行先于 `GEN` 行）；**其余条目 `boundaryIdx = −1`**；`entries` 是视图对象，**不改** `FormEntry` 本体（`params` 亦为只读引用）。

### 5.2 查表助手

```
lookup(formId):  FORMS[formId] or null            # FORMS: Dictionary，47 条，O(1)
REV_CLASH: Dictionary（5 行：蒸爆→CLASH_WATER_FIRE …）   # §4.5.4
REV_GEN:   Dictionary（5 行：焦土→GEN_FIRE_EARTH …）
ELEM: ["WOOD","FIRE","EARTH","METAL","WATER","VOID"]
```

- 两张反查表**只含相激 10 行**，与 47 条 `FormEntry` 分开存放 → 结构上就杜绝「按名查到合体字」（C-5）。
- 表查找 O(1)、无遍历、无排序、无随机。

### 5.3 `renderTrace(verdictTrace, locale)`（纯代入）

```
 1  out = []
 2  for row in verdictTrace:                       # 顺序 = S2 给的顺序（不重排）
 3      tpl = TEMPLATES["template." + row.key]     # 必存在（9 key 全覆盖，S5-A10）
 4      a = row.args                              # 只读
 5      assert len(a) == ARGLEN[row.key]（定长键）或 a[0] ∈ 7 主态名（trace.mainState）
 6      if locale == "en": a2 = mapArgs(row.key, a)   # 只按 arg.* 换词；不改数字
 7      else:               a2 = a
 8      out.append(subst(tpl[locale], a2))            # 只做 {n} 替换
 9  return out
```

- `mapArgs` 只在 **token 命中 `arg.*` 键**时换词；数字串原样；`trace.void` 的 `args[3]` 特殊处理：按 `+` 切开逐名替换（§4.8.1 末注）。
- **参数缺位**：`subst` 遇到 `{n}` 而 `n ≥ len(a)` → 构建期 lint 已 fail（S5-A10）；运行期以 `?` 填并 `push_warning`，**不抛异常、不改任何 S2 值**。

### 5.4 `renderWarnings(warnings, resolved, locale)`

```
 1  out = []
 2  for w in warnings:                            # 顺序 = S2 终表顺序（static 在前 + diff 追加）
 3      key = w.messageKey                        # = "template.warn." + w.code
 4      a = w.args 非空 ? w.args : fallbackArgs(w, resolved)   # §4.8.4 注（只读补位）
 5      out.append({ code: w.code, token: levelToken(w.level),
                     text: subst(TEMPLATES[key][locale], mapArgs(key, a)) })
 6  return out
```

- `fallbackArgs` **只读** `resolved` 的既有字段（`base.totalCost`、`casting.overloadStunMs`、`dropped[]`、`w.*`），**不做任何判定**。
- 不排序、不去重、不合并（S2 顺序即渲染顺序）。

### 5.5 `renderNameEn(nameSlots)`

```
 1  assert nameSlots.mainSlot != null
 2  out = "" + enChar(nameSlots.mainSlot)                      # 主槽（含合体字/泛/虚妄/圆满/无相 整词）
 3  if nameSlots.nextSlot != null:  out += enChar(nameSlots.nextSlot)
 4  if nameSlots.traceSlot != null:
 5      if nameSlots.nextSlot != null: out += "·"               # 有次字才加 ·
 6      out += enChar(nameSlots.traceSlot)
 7  if nameSlots.voidSuffix != null: out += "·" + enChar(nameSlots.voidSuffix)   # ·妄 → ·Unmade（去前导 · ）
 8  assert len(out) <= NAME_MAX_EN
 9  return out
```

- `enChar(z)`：在 `name.*` 的 30 行里按 **zh 字面**查 en（`炎`→`Flame`、`垒`→`Rampart`、`·妄`→`·Unmade` 去掉 `·` 后查 `妄`→`Unmade`、整词 `泛炎`→`AllFlame`、`虚妄`→`Unwoven` …）。查不到即 `enCharMiss`（断言失败，S5-A05）。
- 整词键映射：`虚妄`→`name.core.VOID_MAIN`、`圆满`→`name.core.PERFECT`、`无相`→`name.core.VOID_ONLY`、首字为 `泛`→ `name.core.PAN` + 余字按 `name.char.main.*`。

### 5.6 `verifyName(nameSlots, spellName)` / `verifyNameEn`（**仅断言用，不产出**）

```
 1  scale = scalePrefix(spellName)                 # 取首个 "·" 前；须 ∈ {术,法,宗,禁} → 查 name.scale.*
 2  rest  = spellName 去掉 "势·" 前缀
 3  expect = nameSlots.mainSlot
 4           + (nameSlots.nextSlot ?? "")
 5           + (nameSlots.traceSlot != null ? ((nameSlots.nextSlot != null ? "·" : "") + nameSlots.traceSlot) : "")
 6           + (nameSlots.voidSuffix ?? "")
 7  assert rest == expect                         # 逐槽对账（凭空字不得出现）
 8  assert len(spellName) <= NAME_MAX_ZH
```

- 对 en 版：`verifyNameEn = (renderNameEn(nameSlots) == nameEn)` 且 `renderNameEn` 的每个槽都来自 `name.*` 表。
- **只用于构建期 lint 与 CI**；运行期 S5 **不调用** `verifyName` 去改 `spellName`（名是 S2 的，S5 只读）。

### 5.7 `textLint()`（构建期，交 CI）

```
 1  for k in ZH_REQUIRED:  assert k in TEXT and TEXT[k].zh != ""
 2  for k in EN_REQUIRED:  assert k in TEXT and TEXT[k].en != ""
 3  assert keys(TEXT) == ZH_REQUIRED ∪ (EN_REQUIRED \ ZH_REQUIRED)      # 无野键、无缺键
 4  assert len(ZH_REQUIRED) == 146  and len(EN_REQUIRED) == 189          # 宿量断言（S5-A09）
 5  for each 模板: 对每个 {n} 断言 n < 该 key 的 args 上界（ARGMAX）
 6  assert ∀ 模板值: 不含 "[占位"（占位只在 params，不进文案，S5-A12）
 7  assert ∀ 文案值: BANNED_TERMS 0 命中 且 无承诺词（S5-A13）
 8  assert ∀ 名: len ≤ NAME_MAX；∀ desc: len ≤ DESC_MAX
 9  assert en 词表 30 个 name 词两两不同；4 个势词 name/arg 一致
10  return { errors, warnings }      # errors > 0 → 构建失败
```

---

## 6. 边界情形（逐条给结果）

| # | 情形 | 结果 | 依据 |
|---|---|---|---|
| 1 | `form.technique == null`（纯泛 / 圆满 / 全虚） | **不查术式**；`entries` 里无 `TECH_*`/`COMBINE_*`；圆满还有 `seats` 全空 → `entries` 为空表 | §4.1 #5；S2 §5.4 |
| 2 | `form.stain == null` | 不渲染微相行（`verdictTrace` 里也没有 `trace.stain`）；`entries` 无 `STAIN_*` | §4.1 #8 |
| 3 | `generateTag == null`（4 条 生 tag 尚未落地的构建） | **不查表、不显示**；`+25` 照给（S3 §3.3）；**不显示「未命名」** | §4.1 铁律 3 |
| 4 | 虚占 NEXT / TRACE 席（`form.affinities` / `traces` 少一条） | 该类条目 0 行（`trace.affinity` 0 行）；名里槽空（S2 已拼）；S5 不特判 | §4.3 注 |
| 5 | `虚显` 且 `inverseLaws == []`（MVP 逆法未现） | 不渲染逆法印；`warnLines` 含 `INFO_LAW_NOT_PRESENT`（`LEVEL_INFO`，0 args）；熵照计（`trace.void` 已在） | §4.7.5；S2 §5.8 |
| 6 | `虚显 == false` 且 `inverseLaws == []`（**无虚线**；**不含全虚**——全虚 `虚显 == true`，见 #10） | 无逆法印、**无** `INFO_LAW_NOT_PRESENT`（S2 只对 虚显 才 emit） | S2 §5.8（v0.3 · R-13 删「含全虚」） |
| 7 | 「伐」出现在 `clashTag` 与 `technique` 两处 | `clashTag=伐` → `CLASH_METAL_WOOD`（Felling）；`technique.kind=合体` → `COMBINE_WOOD_METAL`（Fell）；**两个 `formId`** | §4.5.4；C-5 |
| 8 | `nextSlot == null` 且 `traceSlot != null` | zh 不加 `·`；en 也不加（`Flame`+`Bulwark` → `FlameBulwark`） | §4.6 拼法；S2 §4.8 文法 |
| 9 | `voidSuffix` 存在（`·妄`） | zh 追加 `·妄` 一次；en 追加 `·Unmade` 一次；虚主（`虚妄`）**不含** suffix（S2 不产出该槽） | §5.5 step 7 |
| 10 | 全虚（`VOID_ONLY`） | 条目 0（无术式 / 无逆法 / 无附性痕味）；`verdictTrace` 有 `trace.scale`、`trace.tier`×6（5 基础 未成 + 虚 主）、`trace.mainState`（`全虚`）、`trace.void`（5 args，**`args[2] = "—"`**）；`warnLines` 含 `INFO_LAW_NOT_PRESENT`（`LEVEL_INFO`，0 args）；名 `势·无相·妄` | §4.7.5 末注；S2 §8.3-VO / v0.5 R-14 |
| 11 | 同一对撞名出现 2 条边界（两条边界同 `clashTag`） | `entries` 含同 `formId` 2 次（**允许**）；渲染按边界序各 1 行；**不去重** | §5.1 注 |
| 12 | `warnings` 里 `Warning.args` 为空（未按 S2 v0.4 §4.12 实现） | **构建期** lint 报错（模板缺位）；**运行期** 以 `?` 填占位、不抛异常、不重算（正常构建由 S2 §4.12 填满 → 此分支不该触达） | C-2（已关闭） |
| 13 | `verdictTrace` 的 key 不在 9 key 内 | `TEMPLATES` 查不到 → `RegistryMiss`（断言失败，**不静默渲染原文**） | S5-A10 |
| 14 | `form.inverseLaws` 含 `FULL_HEX` 但 `fullHex == false` | 断言失败（S5-A08） | §4.1 #12 |
| 15 | 玩家切到 `en` 而某 `arg.*` 缺行 | `textLint` 期即 fail（S5-A10）；运行期原 token 透传（不空白、不崩溃） | §4.8.2 注 |
| 16 | `panBalancePpm == 0` | 不渲染 `template.pan.balance`（`PAN/PURE_PAN/PERFECT` 恒 100，其余 0） | S2 §4.5 |
| 17 | `nameSlots` 全槽为 `null`（异常输入） | `assert mainSlot != null` 失败（S2 不变量）；不产出空名 | S2 §4.8 |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 字段 | 来自 | S5 用法 | 不得 |
|---|---|---|---|
| `form.technique` / `.affinities` / `.traces` / `.stain` / `.inverseLaws` / `.fullHex` / `.panBalancePpm` | S2 | 查条目键 + 读 `coeffPpm` | 重算 / 合成 / 改值 |
| `form.nameSlots` | S2 | 拼 en 名 + `verifyName` | 改槽 / 补槽 |
| `spellName` | S2 | 显示（zh）+ 断言 | 重拼 |
| `adjacency.boundaries[].clashTag` / `.generateTag` | S3 | 反查表 | 再造名 |
| `warnings[]`（`code/level/attr/thresholdPct/pBefore/pAfter/gapTenths/messageKey/args`） | S2 | 取模板 + 下标填 | 判阈值 |
| `verdictTrace[]`（`key/args[]`） | S2 | 取模板 + 下标填 | 判阈值 / 改 `args` |
| `casting.finalCooldownMs` / `casting.cooldownMs` / `ext.entropyDelta` | S2 | HUD 模板 args | — |
| `locale` ∈ `zh / en` | 调用方 | 选列 | 运行期 fallback |
| `ctx.scope` ∈ `MVP / V1` | 调用方 | 对照组 `scope` 断言（V1 条目在 MVP 不得命中） | — |

### 7.2 输出 `FormView`（S5 的唯一产出）

```
FormView {
  entries: [ { formId, kind, scope, name: {zh, en}, desc: {zh, en},
               iconKey, coeffPpm?（S2 给的仅回显）, params?（仅 S7/S14；不进 UI）,
               boundaryIdx: int (v0.3 · R-03: 边界条目 = 该边界在 adjacency.boundaries[] 的 boundaryIdx; 非边界条目 = −1) } ],
  nameZh: string, nameEn: string,
  traceLines: [ string ],                       # 已渲染（按 S2 顺序）
  warnLines:  [ { code, token, text } ],        # token ∈ LEVEL_RED/YELLOW/INFO
  hud: { cooling: string, entropy: string, panBalance: string|null },
  codexUnknown: string,                         # "未见之相" / "Unseen Form"
  miss: [ string ]                              # 必须为空（S5-A01）
}
```

| 消费者 | 拿什么 | 备注 |
|---|---|---|
| **S6**（预览 / 编辑器官网） | `entries[].name`、`entries[].boundaryIdx`（取 `tagText`，**v0.3 · R-03**）、`traceLines`、`warnLines`（`token` 定色）、`nameEn`、`hud` | **不显示** `params`；**不自行判阈值** |
| **S7**（施法 / 战斗） | `entries[].params`（**键见 §3.1.1**）+ `coeffPpm`（只读 S2）+ `entries[].boundaryIdx`（与 `segments[].reactionMarks[].boundaryIdx` 对齐） | 执行归 S7；数值 `[占位·待 S14 标定]`；**S7 不再自建 name→formId 反查表**（R-03） |
| **S11**（图鉴 / 元进度） | 47 条 `name/desc/iconKey`、`codexUnknown`、`scope`（V1 条目不显示） | 区间文案归 S11 |
| **S14**（平衡 / 校验） | 47 条 `params` 全表 + `coeffPpm` 回显 + 本文件断言 | 标定入口：改 `params` 即可，规则不动 |

### 7.3 性能 / 确定性

| 项 | 指标 |
|---|---|
| 表规模 | `FORMS` 47 条（`Dictionary`，`formId` 为键）；反查表 5 + 5；模板 22 条（9 + 8 + 5） |
| 单次 `resolveFormView` | O(条目数 + 行数)：≤ 12 次查表 + ≤ 25 行渲染；无遍历全表、无排序、无随机 |
| 确定性 | 同 `ResolvedSpell` + 同 `locale` → **byte-level 相同**（词典顺序不影响，输出按 `verdictTrace` / `warnings` 的给定顺序追加） |
| 资源 | 纯 `RefCounted`/`Resource` 只读；不碰场景树、不读 IO、不写盘；文本表与 47 条 `.tres` 由启动期载入 |
| 除法 | **S5 无除法**（除法只在 S2：`pPermille`/`gapTenths` 等）；S5 只有字符串操作与长度断言 |

---

## 8. 验收标准（可自动化）

### 8.1 断言清单（18 条）

| # | 断言 | 说明 / 检查 |
|---|---|---|
| **S5-A01** | **闭合**：∀ 合法 `ResolvedSpell` 的 `form` 分量与 `clashTag/generateTag`（非 null）→ `miss == []` 且每个分量恰命中 1 条 `FormEntry` | 穷举（S14）+ 23 组用例 |
| **S5-A02** | **表完整**：47 条；`formId` 唯一且符合 §3.2 文法；`kind` ↔ `formId` 前缀 1:1；`attrs` 升序、无重复；`scope` ∈ {MVP,V1} 且 MVP 42 / V1 5 | 构建期 lint |
| **S5-A03** | **只读**：`resolveFormView` 的签名不含 `A_attr/T/C/E100/阈值`；同输入同输出（`resolveRatio` 重跑一次结果不变，S5 输出不变）；全文件**无除法**、无阈值比较 | 代码 lint + 单测 |
| **S5-A04** | **系数只读**：`entries[].coeffPpm` == S2 对应字段（逐字段等值）；`coeffPpm ∈ COEFF_VALID_PPM`（`500/650/800/900/1000/1100/1300` 等表内值 + 泛相半值 + 术式 `1000 + 20×k` 的 `1010…1240` 值域段）；**S5 不出现** `concPpm` 的乘法式 | 对账 23 组（v0.2：术式值 = S2 v0.4 的 `1000+20×k` 系） |
| **S5-A05** | **名只读一致**：23 组（Ex1..Ex14 全 21 行 + W7 + STV）`verifyName` / `verifyNameEn` 全过；名里不出现空槽补字；`nameEn ≤ 28`；`enChar` 无 miss | 反射式（由 slots 重建 == S2 的 `spellName`） |
| **S5-A06** | **键闭合**：`textKey` 全集 == 146（zh）/ 189（en）；无野键无缺键；`form.<F>.name` 与 `desc` 对 47 条全覆盖；`iconKey` 47 条 | `textLint` |
| **S5-A07** | **逆法 scope 门**：MVP 构建下 `inverseLaws ⊆ {逆燃}`；`LAW_WATER/METAL/WOOD/EARTH/FULL_HEX` 只在 `scope=V1`；MVP 命中 V1 条目 = fail | 单测 + lint |
| **S5-A08** | **全逆**：`form.fullHex == true` ⇔ `inverseLaws` 含 `LAW_FULL_HEX`；反向不得出现（`false` 时命中 `LAW_FULL_HEX` = fail） | 单测 |
| **S5-A09** | **双语完整**：146 条 zh + 189 条 en 零空串；`en` 30 个 `name.*` 词两两不同；4 个势词（`name.scale` 与 `arg.scale`）一致；`form.STAIN_*.name` == `template.stain` 代入结果 | `textLint` |
| **S5-A10** | **模板闭合**：9 个 `trace.*` key 全有模板；`trace.mainState` 7 个 `args[0]` 全有；8 个 `messageKey` 全有；每个 `{n}` 有上界；`arg.*` 覆盖了 23 组用例 `args` 里出现的**全部**中文 token | lint + 用例回放 |
| **S5-A11** | **微相非虚**：表内无 `STAIN_VOID`；运行时断言 `form.stain.attr != 5`；`coeffPpm == 500` 恒不随 `panBalancePpm` 变 | lint + 单测 |
| **S5-A12** | **无占位泄漏**：任何玩家可见文案（`name/desc/traceLines/warnLines/hud/codex`）不含 `[占位`、不含 `{n}` 原样、不含 `TODO`；`[占位·待 S14 标定]` 只出现在 `params` 与文档表 | lint |
| **S5-A13** | **禁用词 / 无承诺**：`BANNED_TERMS` 0 命中（含 `formId` / `textKey` / `iconKey` / 常量键 / 全部 zh 与 en 值）；文案与 5 个相激名/4 个新名不含承诺词（必选/最强/无敌/稳赚…） | lint |
| **S5-A14** | **烟测**：23 组用例（Ex1–Ex14 全 21 行 + W7 + STV）查表结果与 §8.2 表逐行一致（`entries` 的 `formId` 序列、名 zh/en、微相/逆法） | 用例 |
| **S5-A15** | **长度上限**：`len(nameZh) ≤ 12`、`len(nameEn) ≤ 28`、`desc` ≤ 28/72、模板渲染后单行 ≤ 34 全角 / 68 半角 | lint |
| **S5-A16** | **`params` schema 完整（v0.3 · R-01）**：47 条逐条满足 §3.1.1 —— 必需键齐全（同组恒等，S5-A17 复验）、**无未知键**（键 ⊆ 必需 ∪ 该组白名单）、值类型合法（int / bool / 枚举串）、`mode` / `extraMode` ∈ 值域；`COMBINE_*`（10）与 `LAW_FULL_HEX` 的 `params == {}`；**未知键 / 缺必需键 → 构建期 lint fail**；`params` 内**无**阈值 / 系数 / 名 / `textKey`；`scope == MVP` 条目**不含 V1 专属键** | lint（构建期） |
| **S5-A17** | **同 kind 键集一致（v0.3 · R-01）**：`TECH_*`（6）的必需键集两两相等（`hitBaseMilliSU/tickMilliSU/tickCount/tickIntervalMs/durationMs/radiusTenths/appliesFamilyEffects`）；`AFF/TRACE/STAIN`（15）的必需键集 = `{mode, value, durationMs}`；`CLASH/GEN`（10）的必需键集 = `{hitMilliSU, durationMs, radiusTenths}`；`LAW_*`（5，除 `LAW_FULL_HEX`）的必需键集 = `{delayMs, radiusTenths}`；**`appliesFamilyEffects == false` ⇔ `formId == "TECH_VOID"`** | lint |
| **S5-A18** | **`boundaryIdx`（v0.3 · R-03）**：`entries[].boundaryIdx` 逐条 = 该条目来源边界的 `boundaryIdx`（`[水1][火1]` → `CLASH_WATER_FIRE` 行 `boundaryIdx == 0`）；**非边界条目（`TECH/COMBINE/AFF/TRACE/STAIN/LAW`）恒 `−1`**；同 `formId` 多次出现时各自 `boundaryIdx` 不同（§6-#11 不去重）；`entries[].params` 与 `FormEntry.params` 同引用（只读） | 用例 |

### 8.2 冒烟用例（**23 组** = S2 §8.2 的 21 行 Ex1–Ex14 + W7 + STV；逐字锁定）

| # | 线（线序） | 查表结果（`entries`，按 §5.1 输出序） | 名 zh / en | 断言点 |
|---|---|---|---|---|
| Ex1 | `[火3][火3][火3][火3]` | `TECH_FIRE`(1240) | 禁·炎 / Ban·Flame | 无 aff / trace / stain；浓度 +24%（只显示，S5 不合成） |
| Ex2a | `[木2][火2][土2][金2][水2]` | 无术式/附性/痕味/微相；`GEN` ×4：薪火 · 焦土 · 矿脉 · 凝露（**S3 v0.4 已回写 5 名 → 4 条全出**；v0.1 时 MVP 只 焦土 → 1 条） | 禁·圆满 / Ban·Perfection | `trace.mainState` = 五行圆满；`panBalancePpm=100`；`seats` 全空 |
| Ex2b | `[金2][木2][水2][火2][土2]` | `GEN` 焦土 · `CLASH` 伐 · `CLASH` 蒸爆 | 禁·圆满 / Ban·Perfection | 反查：伐→`CLASH_METAL_WOOD`、蒸爆→`CLASH_WATER_FIRE`（**不**误查合体字） |
| Ex3 | `[火3][火3][火1][土2][金1]` | `TECH_FIRE`(1100) · `AFF_EARTH`(800) · `TRACE_METAL`(1000) · `GEN` 焦土 · `GEN` 矿脉 | 禁·炎垒·锐 / Ban·FlameRampart·Shard | 与 S2 §4.11 同例（`附性「厚」（土）· 800‰`、`痕味「锐」（金）· 1000‰`）；en 名 22 字符 |
| Ex4a | `[火3][火3][水3][水3]` | `COMBINE_FIRE_WATER`(500) | 禁·沸 / Ban·Boil | 并主：两术式 50/50；无 aff / trace |
| Ex4b | `[火3][水3][火3][水3]` | `TECH_WATER`(1080) · `AFF_FIRE`(1100) · `CLASH` 蒸爆 | 禁·渊炎 / Ban·AbyssFlame | 火 37.5 次一 → `AFF_FIRE`；激 水→火 |
| Ex5 | `[火3][火2][火2][水3][金2]` | `TECH_FIRE`(1060) · `AFF_WATER`(900) · `TRACE_METAL`(1300) | 禁·炎渊·锐 / Ban·FlameAbyss·Shard | 附性 次三 900、痕味 痕一 1300；无相激 |
| Ex6a | `[火3][火3][火3][火2][金1]` | `TECH_FIRE`(1200) · `STAIN_METAL`(500) · `CLASH` 熔断 | 禁·炎 / Ban·Flame | 微相**不入名**（名 2 字）；`template.stain` → 染锐；激 火→金 |
| Ex6b-1 | `[火3][火3][土1]` | `TECH_FIRE`(1160) · `TRACE_EARTH`(1300) · `GEN` 焦土 | 宗·炎厚 / Canon·FlameBulwark | 势 宗（en `Canon`）；痕字前不加 `·`（无次字） |
| Ex6b-2 | `[火3][火3][火3][土1]` | `TECH_FIRE`(1180) · `TRACE_EARTH`(1000) · `GEN` 焦土 | 禁·炎厚 / Ban·FlameBulwark | 痕二 1000 |
| Ex7 | `[火2][火2][水2][木2][金1][虚1]` | `TECH_FIRE`(500 代主) · `AFF_WATER`(400) · `TRACE_WOOD`(650) · `TRACE_METAL`(500) · `LAW_FIRE` · `GEN` 抽枝 | 禁·泛炎·妄 / Ban·AllFlame·Unmade | 泛相减半：aff 400、trace 650/500；逆法 1；无 `STAIN_`（虚 染不入候选） |
| Ex8 | `[火2][火2][虚2][水2][木1][金1]` | `TECH_FIRE`(1000) · `TRACE_WATER`(1300) · `STAIN_WOOD`(500) · `LAW_FIRE` · `GEN` 抽枝 | 禁·炎·妄 / Ban·Flame·Unmade | 痕席 虚占槽 → 只有 水 1 条 trace；虚不入染候选 → 木 得微相（1.0 逆法 2 = 逆燃+凝滞） |
| Ex9 | `[虚3][虚2][火2][水1][金1]` | `TECH_VOID`(1060) · `TRACE_FIRE`(1300) · `TRACE_WATER`(1000) · `LAW_FIRE`（**1.0 全量 3 条**：逆燃+凝滞+折锋） | 宗·虚妄 / Canon·Unwoven | 虚主：无 aff（NEXT 空）；名固定 4 字不含痕字；en 无 `·Unmade`（不重复） |
| Ex10 | `[木1][火1][土1][金2][水2][虚3]` | `TECH_VOID`(500 代主) · `AFF_METAL`(400) · `AFF_WATER`(400) · `TRACE_FIRE`(500) · `TRACE_EARTH`(500) · `STAIN_WOOD`(500) · `LAW_FIRE` · `GEN` 薪火/焦土/矿脉/凝露 | 禁·泛妄·妄 / Ban·AllUnmake·Unmade | **v0.5 · DEF-05：原线 `[火3][火1][水2][木1][金1][土1][虚1]` 有 7 爻，超 S1 §3.6 `MAX_ELEMENT_RUNES=6`（被 E-05 拒放），用例不成立；改 6 爻顶格线，被测意图不变 = 席位全满（代主1+次2+痕2+染1）+ 微相落木 + 虚显最强**；`dropped=[]` |
| Ex11A | `[火3][火2][水2]` | `TECH_FIRE`(1100) · `AFF_WATER`(1000) | 宗·炎渊 / Canon·FlameAbyss | 次二 1000 |
| Ex11B | `[火3][水3][水2]` | `TECH_WATER`(1120) · `AFF_FIRE`(900) | 宗·渊炎 / Canon·AbyssFlame | 次三 900 |
| Ex12A | `[火2][水1][金1]` | `TECH_FIRE`(500 代主) · `AFF_WATER`(500) · `AFF_METAL`(450) | 法·泛炎 / Craft·AllFlame | 泛相：次二 500、次三 450；无 trace |
| Ex12B | `[火3][水1][金1]` | `TECH_FIRE`(1020) · `AFF_WATER`(900) · `AFF_METAL`(800) | 法·炎渊 / Craft·FlameAbyss | 两次席 → 次字取 `A` 高者（水 125 > 金 110）→ 渊 |
| Ex13A | `[裂][火3][火3][火1]` | `TECH_FIRE`(1240) | 宗·炎 / Canon·Flame | 修饰 `裂` **不产条目**（修饰只占念费）；`hud.cooling` = 冷却 2250 ms（基准 2250 ms） |
| Ex13B | `[火3][火3][火3][火3]` | `TECH_FIRE`(1240) | 禁·炎 / Ban·Flame | `hud.cooling` = 3600 ms（基准 3000 ms） |
| Ex14 | `[火3][火3][火3][火2][虚1]` | `TECH_FIRE`(1200) · `LAW_FIRE` | 禁·炎·妄 / Ban·Flame·Unmade | 虚显（染档）→ 逆法 1 = 逆燃；无 `STAIN_` |
| W7 | `[水3][水3][水3][虚2]` | `TECH_WATER`(1160)（**无 trace 条目**：痕席 = 虚） | 禁·渊·妄 / Ban·Abyss·Unmade | `warnLines` 2 条：`WARN_OVERLOAD`（`LEVEL_INFO`，`总念费 11：施法后硬直 1200 ms（过载）`）+ `INFO_LAW_NOT_PRESENT`（`LEVEL_INFO`，`逆法未现（需 虚 + 火 同显）`）；`hud.cooling` = 2475 ms（基准 2750 ms） |
| STV | `[火3][火3][火3][虚1][土1]`（**1.0 scope**） | `TECH_FIRE`(1160) · `STAIN_EARTH`(500) · `LAW_FIRE` | 禁·炎·妄 / Ban·Flame·Unmade | 虚 8.0 染档不入候选 → 土 得微相（`STAIN_EARTH` 染厚）；`hud.cooling` = 2475 ms |

> **用例的两条硬要求**：① `entries` 逐行相等（`formId` 与 `coeffPpm`）；② 名 zh 与 en 逐行相等（由 `nameSlots` 重建）。若 S2 实值与本表不符 → 以 S2 为准修正本表（**S5 不反向改 S2**）。
> **v0.2：本表 `coeffPpm` 列已按 S2 v0.4 修 C-1 后的值复核**（`technique.coeffPpm = 1000 + 20×k`）：受影响的 16 例新值 —— Ex1 1240｜Ex3 1100｜Ex4b 1080｜Ex5 1060｜Ex6a 1200｜Ex6b-1 1160｜Ex6b-2 1180｜Ex9 1060｜Ex11A 1100｜Ex11B 1120｜Ex12B 1020｜Ex13A 1240｜Ex13B 1240｜Ex14 1200｜W7 1160｜STV 1160；不变：Ex8 1000（k=0）｜Ex4a / Ex7 / Ex10 / Ex12A 500｜Ex2a / Ex2b 无术式。`T / p / tier / seats / mainState / spellName / finalCooldownMs` 逐值不变（浓度只改 `technique.coeffPpm` 与 `concPpm`）。

### 8.3 `[占位·待 S14 标定]` 清单（**S14 的标定入口**；改数不改规则）

| 组 | 条数 | 待标定字段 | 占位现状 |
|---|---|---|---|
| 术式 `TECH_*` | 6（含 `TECH_VOID` 待补） | 伤害/跳数/半径/射程/持续/护体系数 | §4.7.1 全列 `[占位·待 S14 标定]`；`TECH_VOID` 仅「`1.00 SU`」+ C-4 |
| 合体 `COMBINE_*` | 10 | **无独立数值**（= 两术式各 50%） | 只需 S14 确认 50/50 权重 |
| 附性 `AFF_*` | 5 | 触发/数值/持续/作用域 | §4.7.3 全列占位 |
| 痕味 `TRACE_*` | 5 | 百分比词条（+8/+8/+6/+6/+8%） | §4.7.4 |
| 微相 `STAIN_*` | 5 | = 痕味 × 0.5（+4/+4/+3/+3/+4%） | §4.7.4 |
| 逆法 `LAW_*` | 6 | 延迟/停驻/折返/合并/转伤 的数值与持续 | §4.7.5（`1.2 s`、`1.5 s`、`0.5 SU` 等全是量级占位） |
| 对撞 `CLASH_*` | 5 | 伤害/破甲/坑/土堤 的数值与持续 | §4.7.6 |
| 生 tag `GEN_*` | 5 | 燃地/续燃/矿脉/凝露/抽枝 的数值与持续 | §4.7.6（4 条新命名的**效果** MVP 可留空） |
| 合计 | **47 条** = 37 条自带数值（术式 6 + 附性 5 + 痕味 5 + 微相 5 + 逆法 6 + 对撞 5 + 生 tag 5）+ **10 条合体（无独立数值 = 两术式 50/50）** | — | 全部 `[占位·待 S14 标定]` |

> **不许在文案里出现占位数字**：数值只走 `params`（S7/S14 读），UI 只显示 `name / desc / 判定说明`（S5-A12）。

### 8.4 穷举 / CI 断言（交 S14 / CI）

| # | 断言 |
|---|---|
| **e1** | 穷举（5 属性 7,544,865 条 + 6 属性 22,132,782 条，口径见 GDD-S3 §4.5）：∀ 合法线 → `resolveFormView` 的 `miss == []`、`entries` 与 `form` 逐字段对账通过 |
| **e2** | `textLint()` 0 error（146 / 189 宿量、无野键、占位符、禁用词、长度） |
| **e3** | 47 条 `params` 四要素齐全（触发/数值/持续/作用域不为空；`TECH_VOID` 记 C-4 豁免） |
| **e4** | 名重建：∀ 线 `verifyName` 与 `verifyNameEn` 全过；`nameEn` 最长 ≤ 28 |
| **e5** | 反查表 10 行与 47 条 `CLASH_*`/`GEN_*` 的 `name` 双射（5 名 ↔ 5 条各 1:1） |
| **e6** | 枚举锁：`scope=V1` 的 5 条在 MVP 构建下**永不出现在 `entries`**（断言式扫描） |

---

## 附录 A · 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| **v0.1** | 2026-12-23 | **首版（下一波第 1 份，玩家可见层起点）**：① 题材口径「织法」（§2.4：咒线=丝线/经纬、五行=五色丝、虚=断线、法相=纹样；**建筑/地点专名不进任何键**）+ 禁用词表 `BANNED_TERMS`；② 语言 = **中英双语**（146 zh + 189 en 文本行；`arg.*` 43 词仅 en）；③ 可访问性 **Standard 起步**、最低规格 **Steam Deck 1280×800**（§4.9 只写文案约束）；④ **47 条 `FormEntry`**（术式 6 / 合体 10 / 附性 5 / 痕味 5 / 微相 5 / 逆法 6 / 对撞 5 / 生 tag 5；MVP 42 + V1 5），`formId` 文法与 `textKey` 键集（§3.2 / §3.6）；⑤ **4 个生 tag 新命名**：木→火 **薪火 Kindling**、土→金 **矿脉 Ore Vein**、金→水 **凝露 Dewfall**、水→木 **抽枝 Budding**（沿用 火→土 焦土；附录 D）；⑥ 效果数值表（§4.7，全部 `[占位·待 S14 标定]`：术式/合体/附性/痕味/微相/逆法/对撞/生 tag 的触发·数值·持续·作用域）；⑦ 展示文案（§4.8：`template.trace.*` 9 key 对照 S2 冻结 args、`template.trace.mainState` 7 行、`arg.*` 43 词、未发现态「未见之相」、`template.stain`「染 X」、8 个 `messageKey` 模板、`LEVEL_*` token）；⑧ 15 条断言（S5-A01..A15）+ 23 组冒烟用例（Ex1–Ex14 全 21 行 + W7 + STV）+ 6 条 CI 穷举断言（e1..e6）；⑨ **登记上游口径缺口 C-1..C-6**（只登记、不擅改）。**未改 CN-002 v2.2 / S1–S4 / ART-001**。 |
| **v0.5** | 2026-12-30 | **用例与上限两处自洽修正（不新增条目、不改 47 条 formId / 文案 / 断言条数）**：① **DEF-05**：§8.2 **Ex10** 原线 `[火3][火1][水2][木1][金1][土1][虚1]` 有 **7 爻**，超 S1 §3.6 `MAX_ELEMENT_RUNES=6` —— 该线按 S1 §4.2 步 16 应被 `E-05 ELEMENT_OVER` **拒放**，作为 S2 用例不成立；改 6 爻顶格线 **`[木1][火1][土1][金2][水2][虚3]`**（W=10），被测意图不变 = **席位全满（代主1 + 次2 + 痕2 + 染1）+ 微相落木 + 虚显最强 + GEN 4 条全出**，期望值按 `code/rule_kernel/s2_resolve.py` 实跑重写（名 `禁·泛妄·妄` / `Ban·AllUnmake·Unmade`；`TECH_VOID` 500 代主 / `AFF_METAL` 400 / `AFF_WATER` 400 / `TRACE_FIRE` 500 / `TRACE_EARTH` 500 / `STAIN_WOOD` 500 / `LAW_FIRE`）。② **DEF-06**：`NAME_MAX_EN` **28 → 34**（§3.5 常量行 + §4.6 长度实测 + §8.4 验收表；`code/rule_kernel/s5_registry.py` 增 `NAME_MAX_ZH/EN` 常量）—— 22 万线全量扫线实测 **780 条（0.35%）** 超 28、最长 **33**（`Canon·RampartVerdant·Ember·Unmade`），28 是 UI 预算估计值而 §4.6 拼法在宗+主次+痕+虚显后缀时必然更长；`NAME_MAX_ZH 12` 不变。**暴露途径**：`s5_replay.py`（23 组回放）与 `s5_verify.py` e1/e4（22 万线扫线，S2 spine 落地后） |
| **v0.4** | 2026-12-30 | **补 `form.<FORM>.desc` 47 条落值（唯一改动）**：① 新增 **§4.8.6** 落值表（47 行 × zh/en；zh ≤28 字 / en ≤72 字符）；② §4.8.3 行类型注指向 §4.8.6。**动机**：v0.3 只定义了 desc 的行类型（「一句话（≤28 字）」），**47 条实际文案从未落值** → `TEXT_ROW_ZH 146` 实测只有 99 行、`TEXT_ROW_EN 189` 实测 142 行，缺口恒 47 行，S5-A06 / 断言 e2 结构上不可能通过（2026-12-30 由 `code/rule_kernel/s5_verify.py` 首次机械暴露，登记为 DEF-03）。**未改**：47 条 `formId` / 名 / `name.*` 30 行 / 8 码模板 / `arg.*` 43 行 / `params` 落值 / 23 用例 / 断言 18 条 |
| **v0.3** | 2026-12-23 | **AR-002 回修（R-01 高 1 / R-13 / R-24 / R-03 后半 / C2-7）+ S8 附录 C-1**：① **R-01**：新增 **§3.1.1 `params` 字段字典**（5 组必需键 + 可选白名单 + 枚举值域 + 单位 + 0 = 不适用 + 未知键 lint fail + MVP 条目不含 V1 键）+ **§4.7.7 47 条逐条落值**（`COMBINE_*` 10 与 `LAW_FULL_HEX` 例外为空对象）；`FormEntry.params` 行改指 §3.1.1；② **R-13 / S8 C-1**：全虚改对 **4 处**——§4.2 表行（`虚显 = true` + 仍发 `INFO_LAW_NOT_PRESENT` + `N` 出「—」）、§4.7.5 末注（「`虚显 == false`」→ **`虚显 == true`**，S2 为唯一判定源）、§6-#6（删「含全虚」）、§6-#10（补 `warns` 含 `INFO_LAW_NOT_PRESENT` 与 `args[2] = —`）；③ **R-24**：§4.7 读法 + §3.1.1 定「**念点 = 该线 `totalCost`（含修饰）**」；④ **R-03 后半**：`FormView.entries[].boundaryIdx`（边界条目 = S3 `boundaryIdx`、非边界 `−1`；§5.1 步 20/21 的 `withB`）；⑤ **C2-7 / C-4 关闭**：`TECH_VOID` 落 `hitBaseMilliSU 1000` · `appliesFamilyEffects false`（S7 `UNMAKE_HIT_MILLISU` 降 fallback）；⑥ 断言 **15 → 18**（新增 S5-A16 `params` schema / A17 同 kind 键集一致 / A18 `boundaryIdx`）。**未改**：47 条 `formId` / 146·189 文本 / 名 / 8 码模板 / 23 用例 |
| **v0.2** | 2026-12-23 | **关闭 C-1 / C-2 / C-3（规则、键集、断言数、用例数均不变）**：① **C-1**：S2 v0.4 修 `CONC_STEP_PPM` `200 → 20`（`concPpm = 20×k`、`coeffPpm = 1000 + 20×k`）→ §3.5 单位提醒、§4.2 浓度 bullet 改写为「已关闭」；**§8.2 系数列 16 例复核**（Ex1 1240 / Ex3 1100 / Ex4b 1080 / Ex5 1060 / Ex6a 1200 / Ex6b-1 1160 / Ex6b-2 1180 / Ex9 1060 / Ex11A 1100 / Ex11B 1120 / Ex12B 1020 / Ex13A 1240 / Ex13B 1240 / Ex14 1200 / W7 1160 / STV 1160；Ex8 1000 与 500 系不变）+ §8.2 注 + S5-A04 注；② **C-2**：S2 v0.4 §4.12 冻结 `Warning.args` 8 码（与 §4.8.4 同序同长）+ `messageKey = "template.warn." + code` → §4.8.4 注、§6-#12 改「已关闭」；③ **C-3**：S3 v0.4 §3.3 / CN-002 v2.3 §6.2 已回写生 tag 5 名 → 附录 B / C / D 标已关闭，§8.2 Ex2a 的 `GEN` ×4 改「4 条全出」；④ 头部：上游 **CN-002 v2.3 / S2 v0.4 / S3 v0.4**，版本/状态/变更记录同步；**C-4 / C-5 / C-6 保留**（C-5「伐」撞名的处理方式不变） |

---

## 附录 B · 与 CN-002 v2.2 的条款对照

| CN-002 v2.2 条款 | 本文件落点 | 口径 |
|---|---|---|
| §2 支柱 P1–P6 | §2.1 映射表 | 一致（S5 承担「看得懂的纹样」+ 文案层） |
| §4.1 五基础属性 / 术式家族 5 | §3.3(a)、§4.2、§4.7.1 | 一致（6 条 `TECH_*`，虚主 `TECH_VOID` 为 S2 口径补的 1 条） |
| §4.4 逆法（5 + 全逆·六合） | §3.3(f)、§4.7.5 | 一致（MVP 只 逆燃；V1 5 条 + `LAW_FULL_HEX`） |
| §4.5 合体字 10 / §5.3 Step 7 命名文法 | §4.6、§5.5、§5.6 | 一致（字表逐字照 S2 §3.4 / S1 §3.1；虚占槽不递补） |
| §5.3 Step 8 `ResolvedSpell` | §3.4 对齐表、§7.1 | 一致（只读；`nameSlots` 拼 en 名） |
| §6.2 相激（对撞 5 名 + 生 tag 5 名） | §3.3(g)(h)、§4.5 | 一致（**v0.2：CN-002 v2.3 已补 5 名 = 焦土 / 薪火 / 矿脉 / 凝露 / 抽枝**；C-3 已关闭） |
| §6.4 并主 / 泛相 减半 | §4.2、§4.3、§4.4 | 一致（并主 50/50；泛相 `//2`；微相不 `//2`） |
| §7 §7 示例 14 组 | §8.2 用例 | 一致（名 zh 与 S2 同表；en 为 S5 新增） |
| §8.2 校验锚点（效果预算） | §4.7、§8.3 | 一致（S5 只登记 `[占位·待 S14 标定]`） |
| §9.3 悬崖/警告文案 | §4.8.4（8 码模板） | 一致（文案示例照 S2 §3.7 / §8.4 的实测例） |
| §13 范围分层（MVP / 1.0） | §2.3、§8.1 S5-A07 | 一致（MVP 42 / V1 5） |
| §17.6 命名文法 | §4.6、§5.5、§5.6 | 一致（槽位与 `·` 规则逐条对照） |

---

## 附录 C · 口径缺口 / 发现登记（v0.1：只登记，不擅改上游；**v0.2：C-1 / C-2 / C-3 已关闭**（S2 v0.4 / S2 v0.4 / S3 v0.4 + CN-002 v2.3）；**v0.3：C-4 已关闭**（`TECH_VOID` 两字段落 `params`，S7 D-1 已定）；C-5 / C-6 仍开；**v0.3 另：R-13 全虚 4 处已改对（原「v0.1 误记」→ 见 §4.7.5 / §4.2 / §6-#6 / §6-#10）**）

| # | 发现 | 位置（上游） | 影响 | 处置（S5 侧） | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | **浓度步长尺度不一致**：`CONC_STEP_PPM = 200`（注「+2%」）与 `technique.coeffPpm = 1000 + concPpm`（‰ 平面）在同字段差 10 倍；Ex3 火 68.1% → `k=5` → 显示「+10%」→ `coeffPpm` 应 `1100`，但字面 = `1000+200×5 = 2000` | S2 §3.4 常量行 + §3.6 字段表 + §4.6 + §8.1 断言 | 系数显示/执行都偏 10 倍 | **✅ 已关闭（v0.2，S2 v0.4）**：`CONC_STEP_PPM` `200 → 20`；`concPpm = 20×k`、`coeffPpm = 1000 + 20×k`（Ex3 1100 / Ex6a 1200 / Ex1 1240）；S5 只读不变 | 已决 → S2 v0.4 §3.4/§4.6/§5.5 + §8.2 v0.4 复核注 |
| **C-2** | **`Warning.args[]` 逐码顺序未定**：S2 §3.7 只给字段名 `messageKey` / `args`，§8.4 只有 W6 一例（`["次","2","火","20.0"]`）；`WARN_OVERLOAD` / `INFO_LAW_NOT_PRESENT` 等 emit 时 `args` 内容/长度未写死 | S2 §3.7 + §5.8 | 模板填位无契约 | **✅ 已关闭（v0.2，S2 v0.4）**：S2 新增 **§4.12** 冻结 8 码 `args`（长度 4/1/3/2/4/2/0/0，**与 §4.8.4 同序同长**）+ `messageKey = "template.warn." + code` + S2-A19；S2 为唯一产出方，S6 只渲染 | 已决 → S2 v0.4 §4.12 + S2-A19 |
| **C-3** | **4 个生 tag 名 + 效果标签仍 `[占位]`**：S3 §3.3（木→火/土→金/金→水/水→木）、CN-002 §6.2 表格未写新名 | S3 §3.3；CN-002 §6.2 | 图鉴/UI 无 tag 名 | **✅ 已关闭（v0.2）**：S3 **v0.4** §3.3 已回写 4 行（薪火 / 矿脉 / 凝露 / 抽枝 + 效果标签）且 `GEN_TAG` 5 行全非空（`+25` 不变）；CN-002 **v2.3** §6.2 已补相生环 5 名 | 已决 → S3 v0.4 §3.3 + CN-002 v2.3 §6.2 |
| **C-4** | **`TECH_VOID` 无效果原型**：CN-002 §4.1 五术式无虚；S2 §3.5 只给逆法；`technique.attrs` 对虚主的取值（`[5]`？）在 S2 表里未明写（§5.5 代码为 `[5]`） | CN-002 §4.1；S2 §5.5 | 虚主术式无「效果」行可给 S7/图鉴 | §4.7.1 只给 `1.00 SU` 量级占位 + `[占位·待 S14 标定]`；`attrs=[5]` 按 S2 §5.5 读 | **S7 / S8**（补原型与段属性口径）+ S14 |
| **C-5** | **同字/同词撞名 3 例**：①「伐」= `COMBINE_WOOD_METAL` 的名 与 `CLASH_METAL_WOOD` 的名（上游既有）；② 附性名 5 = 痕字 5（同字不同职能，S2 既定）；③ en `Quench` = 合体字「淬」与 S4 `MOD_QUENCH`（镇） | S2 §3.4 字表；S3 §3.3；S4 §3.3 | 名/词面上可能被误当作同一条目 | ① **规则消解**：反查表只含相激 10 行、`technique` 走 `kind+attrs`（§4.5.4）；② `textKey` 分开（`form.AFF_*` 对 `form.TRACE_*`）；③ en 加 `Fell` / `Felling` 区分、`淬=Quench` 与 `MOD_QUENCH` 分层 | 仅登记（**S6** 渲染时按来源字段区分标签） |
| **C-6** | **微相显示用「染 + 痕字」还是「染 + 属性名」**：S2 `stain.label = 痕字`（§4.11 `trace.stain` 例 `["金","锐","500"]`），故本文件按 **染+痕字** 命名 `STAIN_*`（染缠/染烈/染厚/染锐/染润）；若 CN-002 期望「染金/染火…」（属性名）需统一 | S2 §3.6 / §4.11；CN-002「染 X」表述 | 微相 UI 串不一致 | 本文件按 **染 + 痕字**（与 S2 同源）；`template.stain` 与条目名一致；`en` 亦按痕字（`Coil-tinged`…） | **S6 / 用户**（若裁定歧义，改本文件 5 行即可，不影响规则） |

---

## 附录 D · 4 个生 tag 新命名详录（**C-3 已关闭（v0.2）**：S3 v0.4 §3.3 与 CN-002 v2.3 §6.2 已回写）

**命名三条原则**：① 与既有 `焦土`（火→土）**同构词法**（后属性成词：焦**土** / 薪**火** / **矿**脉 / 凝**露** / 抽**枝**）；② 意象取自「织法」（丝线/经纬/断线/纹样）且**不含建筑/地点专名**；③ 与已定字表 0 碰撞（主字/痕字/合体字/术式名/对撞名/逆法名）。

| 对（前→后） | 新名 | en | 词法 | 织法意象 | 碰撞检查 | 效果标签（占位） |
|---|---|---|---|---|---|---|
| 木 → 火 | **薪火** | Kindling | 后属性「火」在词尾，同 `焦土` | 木爇成薪、薪尽火传：木段织出的线头就是下一段的柴，火势得以续燃 | `薪/火` 均非字表单字；不撞 `炽`（木火合体字）/`烈`（痕字） | 火段伤害 +10%、扩散 +1 格 `[占位·待 S14 标定]` |
| 土 → 金 | **矿脉** | Ore Vein | 同源先例：`焦`（火土合体字）→ `焦土`；此处 `矿`（土金合体字）→ `矿脉` | 土里藏金、脉脉成线：土段垫出的地脉就是金段的矿 | 名（2 字）≠ 合体字 `矿`（1 字）；`矿脉` 与 `COMBINE_EARTH_METAL` 的 en `Ore` 与 `Ore Vein` 区分 | 金段穿透 +1 `[占位·待 S14 标定]` |
| 金 → 水 | **凝露** | Dewfall | 露从金生（金气凝而为露） | 寒金收束、凝露成珠：金线收紧处滴下水丝 | `凝/露` 非字表字；不撞 `淬`（金水合体字）/`润`（痕字） | 水段弹射 +1 次 `[占位·待 S14 标定]` |
| 水 → 木 | **抽枝** | Budding | 水过枝生 | 水线过处抽枝：木是水绣出的下一笔 | `抽/枝` 非字表字；不撞 `滋`（木水合体字）/`缠`（痕字） | 木段 +1 跳 `[占位·待 S14 标定]` |

**回写结果（v0.2 已关闭 C-3）**：`adjacency-effective-weight.md` **v0.4** §3.3 4 行已填 `薪火 / 矿脉 / 凝露 / 抽枝`（+ 效果标签 + `GEN_TAG` 5 行 + S3-A13）；`game-concept.md` **v2.3** §6.2 已补相生环 5 名（§17.2 / §17.3 同步）；`systems-index.md` **v0.6** §5.3 / §7 / §9.4 同步。

**命名自检**：`BANNED_TERMS` 0 命中；4 名 + 焦土 与全部已定字符串（47 条 `formId` / 30 `name.*` / 5 对撞名 / 5 逆法名 / 6 术式名 / 5 附性名 / 5 痕字 / 10 合体字 / 6 主字）**两两不同**（S5-A13 / e5）。

