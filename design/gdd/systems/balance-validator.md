# 《织咒》GDD-S14 平衡与校验管线（Balance & Validator）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S14** |
| 系统编号 | **S14**（照 CN-002 §16.1） |
| 版本 | **v0.2**（下一波第 5 份 · **横切**；**v0.2 = 用户 2026-12-24 确认 INITIAL 锚点与 `--release` 门；关闭附录 C 的 C-1 / C-2 / C-10**（CN-002 v2.5 量锚口径回写；`TTK_PROXY_HP_MILLISU = 80000` 与 `DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` 已由 GDD-S9 v0.1 给值）；v0.1 首版；**S14 是「数值 / 断言 / 门限」的唯一所有者**——只读 S1–S8，只产出 **① 数值覆盖文件** + **② 违规 / 健康度报告**；首版含 `AnchorTable` 三层锚（量锚 `perPointExpectation` / 形锚 档位分布目标 / 效果预算 100%）、`CalibrationState` 四态、4 套枚举集与规范化哈希、**穷举断言管线**（S2 E1–E8 / S3 紧界 3 条 / S5 e1..e6 / S6 X1–X6 / S7 X1–X6 / S8 X1–X5 = 34 条 + 自有 12 条）、`Simulation`（1.0 起）、`HealthReport` 硬/软门、标定顺序 47 → 9 → 11（`DISTORT_SELF_DMG_BASIS` 交 S9）、`S14-A01..A12` + 16 用例 + B-01..B-16；**`S14_KEY_SET = ∅`**（无玩家文本，附录 D）） |
| 变更记录 | 见 **附录 A**（**v0.2：用户确认 INITIAL + 关 C-1/C-2/C-10**；v0.1 首版） |
| 上游 | **CN-002 v2.5**（§2 **P4 ②「每点念期望强度」锚点表：超 ±20% 即违规** `[占位]` / §8.1 G6 / **§8.2 两层锚（量锚 `perPointExpectation` 定义 + 4 势 8 / 10 / 12 / 14.4 M µSU/念 INITIAL 基线 + `familyPpm` INITIAL 提案；形锚 有效占比落档分布）** + 三层效率口径 + 「修饰不计入量锚（U5）」 / **§4.6 抗性（v2.5）** / **§4.4 失真（v2.5：自伤基数 = 最大生命、不致死）** / §9.4 秘传 / §13.1 MVP（11 爻符、只 1 层、MVP 只自伤 8%）/ §13.3 **1.0 含「平衡锚点表 + 模拟器（S14）」** / §16.1 **S14 行是 P0（最小）/ P1（全）** / §7 示例）；**GDD-S1 v0.3**（§3.3 爻符 18、§3.5 `W/W/totalCost ≤12`、§3.7 势 4 档、§5.1 穷举域 = 合法线全集）；**GDD-S2 v0.5**（§3.1 九档 8 阈值、§3.4 系数、§4.9 冷却叠加、§8.2 21 行向量、**§8.5 E1–E8**、§8.6 占位）；**GDD-S3 v0.4**（**§8.1 紧界 S3-A06/A07/A08**、§4.4/§4.5 两属性域实测、S3-A12 确定性）；**GDD-S4 v0.3**（§4.6 效果预算表骨架 4 维、§3.3 修饰数据表、`MOD_QUENCH.cost` 占位）；**GDD-S5 v0.3**（**§3.1.1 `params` 字段字典** + **§4.7.7 47 条逐条落值 `[占位·待 S14 标定]`**、§8.3 47 条清单、**§8.4 e1..e6**）；**GDD-S6 v0.2**（§8.3 占位、**§8.4 X1–X6**、§8.5 `S6_KEY_SET` 14 键）；**GDD-S7 v0.2**（§4.3 段强度合成式、§4.5 通道表、§8.3 **9 项**占位、**§8.4 X1–X6**、§4.10 冷却/硬直只读、§1.4 零副作用）；**GDD-S8 v0.2**（§8.3 **11 项**占位（第 11 项已回填 `MAX_HP_PCT`）、**§8.4 X1–X5**、§4.5 `distortInRuns`、§4.6 `virtualFactorPpm`）；**本索引 v1.3**（§9.1 第 4 项 + 3 行锚点注；v1.4 已登记 S10 v0.1）；**ART-001 v0.9**（只读，不定义校验） |
| 依赖 | **S1–S8 全部只读**（经 façade 纯函数：`validateLine → adjacencyOf → resolveRatio → compileSegments → resolveFormView`，执行侧 `beginCast → tick → finishCast`；以及 S8 纯函数 `distortInRuns` / `virtualFactorPpm`）；枚举输入 = **S1 爻符表**（不手写爻符串）；判定 = S2 / S3；段与修饰 = S4；效果数值唯一源 = **S5 `params`**；报告断言只读 S6 / S7 / S8 的既有断言口径 |
| 被依赖 | **CI 管线**（每次提交跑 `dev` 门）、**工程**（读 `res://data/balance/*.tres` 覆盖文件；`release` 门）、**S9 / S10**（读数值锚点做敌人数值 / 层曲线——S14 **不替它们排曲线**）、**S11**（元进度经济只读锚点）、**S12 / S13**（`anchorsVersionHash` 入档 / 复现） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-23 |
| 状态 | 下一波产出 **v0.2**（v0.1 首版 + **用户 2026-12-24 确认 INITIAL 锚点与 `--release` 门**；规则 / 断言 / 用例不变，只回写状态与锚点标号），待 engineering-lead 可实现性评审、用户审阅 |
| 数值约定 | **S14 不重算任何判定**：档位 / 席位 / 主态 / 名 / 冷却 / `entropyDelta` / `chargeModPct` / 段强度 全读 S1–S8。S14 只拥有 ① **锚点表**（`AnchorTable`：量锚 / 形锚 / 效果预算）② **校验器**（`Validator`：枚举 + 断言 + 哈希 + 定位）③ **模拟器**（`Simulation`，1.0）④ **健康度报告**（`HealthReport` + 门限）⑤ **标定态**（`CalibrationState`）。**`perPointExpectation` 的「期望总效果量」口径由本文件定义（附录 C-1）**；所有非字面锚提案一律标 **`[初始锚点·待试玩标定]`**，不编精确平衡数 |
| 主题口径 | **工程 / CI 面向的内部文档**（无玩家界面）：玩家词不进字段名 / 断言名 / 报告键；**建筑 / 地点专名（墨夜经阁 / 织机楼阁 等）不得进任何键、断言名、报告字段**（照 GDD-S5 §2.4 `BANNED_TERMS`）；玩家侧只读本表产出的数值，不读本文措辞 |
| 语言 | **中文（内部报告）**；**0 条玩家文案**——`S14_KEY_SET = ∅`（附录 D）；报告输出 **Markdown + JSON 摘要**（英文键名、中文值域说明） |
| 可访问性 | **N/A**（无玩家界面）；报告为纯文本 + 结构化 JSON，阅读器可读（标题层级 + 表格 + 不依赖颜色单独表意：判定一律写字 `PASS / CONCERNS / FAIL` 而非只用色块） |

> **怎么读这份 GDD**：S1–S8 说的是「规则是什么」，S14 说的是「**这些规则跑出来的数，在不在设计要的那条线上；并且每次提交都自动查一遍**」。S14 **一个判定都不做**——它只做四件事：**① 按 S1 的爻符表枚举出全部合法线**（4 套集合，见 §4.2）；**② 拿这些线去调 façade 的只读管道**，把 S2/S3/S4/S5/S6/S7/S8 已经写下的 34 条穷举断言真跑一遍（§4.3）；**③ 把跑出来的实测值对到锚点表上**——量锚（每点念期望强度，±20% 违规线）、形锚（档位分布目标）、效果预算（100% 份额）；**④ 出一份健康度报告**（`PASS / CONCERNS / FAIL`，§4.7），并把该改的数交回**覆盖文件**（只写值、不写规则）。**S14 不改任何规则字段 / 判定 / 契约**：它唯一的写出物是 `res://data/balance/` 下的覆盖文件与报告目录。发现上游口径问题只登记（附录 C），不擅改。**「未标定即发布」被门限禁止**（§4.7 硬门 ⑤ / S14-A10）。

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**枚举全部合法咒线、只读调用 S1–S8 的纯函数把 34 条上游穷举断言真跑一遍、把实测值对到三层锚点表（每点念期望强度 / 档位分布目标 / 效果预算）上、按硬/软门判 `PASS / CONCERNS / FAIL`，并把标定后的数值写成只读覆盖文件。**

### 1.2 本系统负责（in scope）

| # | 职责 | 依据 |
|---|---|---|
| 1 | **`AnchorTable`（锚点表）**：三层锚 —— ① **量锚** `perPointExpectation`（每点念期望强度，按 势 4 行 × 术式家族 6 行，±20% 违规线）；② **形锚** `shapeTargets`（随机合法线 / 典型构筑 的 9 档占比、主态占比、`虚显` 率、逆法触发率、警告率、平均 `ΣE/W`、平均 `entropyDelta`）；③ **效果预算** `budget`（100% 份额表 + 单效果上限 + 修饰 4 维表） | CN-002 §2 P4 ②、§8.2；§3.1–§3.4 |
| 2 | **枚举集与规范化哈希**：4 套枚举集（MVP 11 爻符 **1,224,561** / 5 属性 15 爻符 **7,544,865** / 1.0 权重 2 集 16 爻符 **11,102,666** / 6 属性 18 爻符 **22,132,782**）的生成、**有序 token 串 → 规范化字节流 → 摘要（sha256）**、缓存与稳定性 | §4.2 / §4.4 / §5.1–§5.3 |
| 3 | **`Validator`（校验器）**：把 S2 E1–E8、S3 紧界 3 条、S5 e1..e6、S6 X1–X6、S7 X1–X6、S8 X1–X5（**34 条**）按矩阵接到正确的集合上跑；加自有断言 `S14-A01..A12`；失败**定位到 `(setId, ordinal, tokenStr, assertionId, expected, actual)`** | §4.3 / §4.5 / §8.1 |
| 4 | **`Simulation`（模拟器，1.0 / P1 为主；MVP 用 E8 的 10 万随机线统计替代）**：构筑分布生成（均匀随机 / 典型构筑库 / 手选）→ headless 桩世界驱动 S7 纯函数 → 每家族每点念均值、DPS/TTK 代理、档位分布、法相名覆盖、`虚显`/逆法率、熵累积与失真率、警告/悬崖率、构建时间 | §4.6 / §5.6 |
| 5 | **`HealthReport`（健康度报告）**：字段 schema、**硬门 / 软门**、`PASS / CONCERNS / FAIL` 判定、Top 违规清单、Markdown + JSON 摘要 | §3.6 / §4.7 / §5.7 |
| 6 | **`CalibrationState`（标定态）与覆盖规则**：`占位 → 初值 → 试玩 → 冻结` 四态单向推进；覆盖文件 `.tres` **只读**（运行时不写）+ 版本哈希；`reopen` 需理由 | §3.5 / §4.1 |
| 7 | **数值标定顺序与共识**：S5 47 条 `params` → S7 9 项（`UNMAKE_HIT_MILLISU` 仅 fallback、**不再单独标定**）→ S8 11 项（第 11 项 `DISTORT_SELF_DMG_BASIS` **交 S9**）；附 S4 `MOD_QUENCH.cost` 1 项；每项 owner / 初始方向 / 改后必重跑 | §4.8 |
| 8 | **单源约束**：S5 改数 → S7 `segScales` 不变（S7-A18）；`params` 是全系统效果数值唯一源（S5 §3.1.1）；未知键 lint fail | §4.8 / I6–I7 |
| 9 | **只读护栏**：静态调用白名单 + 写句柄白名单 + 运行前后上游 `.tres`/源码 hash 不变（S14-A12） | §7.3 / §8.1 |
| 10 | **确定性**：纯整数（统计量定点 `µSU / ‰ / pp`）、无浮点、无 `rand()`（模拟种子显式传入）、排序全序 → 同输入重跑 byte-equal（S14-A11） | §5 / §7.4 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不做 | 归属 | 说明 |
|---|---|---|
| 档位 / 席位 / 主态 / 法相 / 命名的**判定** | **S2**（§4 / §5） | S14 只调 `resolveRatio` 拿结果、只复算比对（`N = 1 + (10·A虚 div T)` 等独立式仅用于 E5 对照） |
| 相邻关系 / `C` / `E100` 的判定 | **S3**（§4 / §5） | S14 只调 `adjacencyOf`；紧界统计只回填回归基线 |
| 修饰目录 / 段表 / 结 | **S4**（§3 / §4） | S14 只读 `segments[]` 与 `MOD_QUENCH.cost`（1 项待标） |
| 效果数值表的**定义**（键、单位、字段字典） | **S5**（§3.1.1 / §4.7.7） | S14 只给**值**（覆盖文件），**不加键、不删键、不改单位**；未知键 lint fail（S5-A16） |
| 编辑器 / 预览 / 警告摆放（G12 配额） | **S6**（§4.3 / §4.4） | S14 只跑 S6 的 X 系断言，不改配额 |
| 帧级执行 / 命中 / 冷却 | **S7**（§4 / §5） | 模拟器只调 S7 纯函数 + headless 桩；**不写 `CastRuntime`**（S7-A01 的「零副作用」对 S14 同样成立） |
| 熵 / 失真 / 虚性种子 | **S8**（§4.3–§4.7） | 只读 `entropyDelta` / `distortInRuns` / `virtualFactorPpm` |
| 敌人 HP / 抗性 / 层词条；层数、房数、掉落、Boss；元进度经济 | **S9 / S10 / S11** | S14 **只给数值锚点**（目标 DPS / TTK 代理 / 熵累积率），**不排关卡难度曲线、不定掉落表、不定解锁价** |
| 关卡曲线 / 掉落表 / 敌人数值 | **S9 / S10** | 见上；`TTK_PROXY_HP_MILLISU` 由 S9 给（本文件只留键 `[占位]`） |
| 在线平衡服务、遥测回流、A/B、云配置 | — | **明确不做**：S14 是**离线 CI + 本地确定性模拟**；试玩数据靠人工/本地样本指纹登记（§3.5） |
| 美术 / 音频 / 本地化 / 排版 | ART / 音频 / S6 / S11 | 报告非玩家文本（附录 D） |
| CI 基础设施选型（引擎版本、runner 规格） | **工程** | S14 只给脚本契约与落点**建议**（§7.5） |

### 1.4 入参契约（**只读三对**）

| # | 对什么 | 不成立时 | 说明 |
|---|---|---|---|
| **R1** | **上游规则数据只读**：`res://data/config/*.tres`、`res://data/catalogs/*.tres` 与 S1–S8 源码在 S14 运行前后 hash 不变 | 变化 → `HealthReport.verdict = FAIL`（`reason = UPSTREAM_MUTATED`），记录差异文件 | S14 的**唯一写出物** = `res://data/balance/{anchors,overrides}.tres` + 报告目录（§7.5）；写句柄白名单（S14-A12） |
| **R2** | **枚举输入来自 S1 爻符表**：爻符（属性, 权重）从 `rune_catalog.tres` 读 → S14 **不手写** `[木1]` 之类字面串；`scope ∈ {MVP, V1}` 只读 `S2.MVP_AVAILABLE_LAWS` / `V1_AVAILABLE_LAWS` | catalog 缺行 / 权重不在 `{1,2,3}` → `FAIL(DATA)`，**不猜** | 4 套集合的爻符集固定（§4.2 表），但**符号从 catalog 生成**，catalog 变 → 集合规模断言（S14-A01）当面 fail |
| **R3** | **效果数值唯一源 = S5 `params`**（S7 只读）：模拟器与锚点判定读到的 `hitBaseMilliSU / tickMilliSU / …` 一律经 `FormView.entries[].params` 取，**不写死、不自抄** | 键缺失 / 未知键 / MVP 条目含 V1 键 → lint fail（接 S5-A16 / A17） | S14 覆盖文件只给「**值**」（按 `formId + 字段名` 定位），不给「键」「单位」「语义」；`params` 语义归 S5 §3.1.1 |

- **三对全部只读**：S14 源码不得出现 `tierOf` / `detectMainState` / `allocateSeats` / `buildName` / `scaleOf` 的**复写**（只允许调用）；不得出现档位阈值字面量 `40 / 35 / …`（从 `.tres` 读）。
- **被拒 / 非法线不进枚举**：枚举只生成 **S1 `validateLine` 通过**的线（`E-01..E-09` 全过）；非法线另跑「非法样本表」只验 S1 的拒绝行为（不属本管线 34 条，见 §4.2 注）。
- **不写回**：S14 不写 `ResolvedSpell`、`LineState`（S6）、`CastRuntime`（S7）、`RunState`（S8）；模拟器每次施放**新建**一个 `RunState` 快照（只读 S8 §5.10 的 `serializeRun` 字段口径）。

---

## 2. 设计目标与体验映射

> S14 没有玩家界面；本节把「支柱」翻译成**校验目标**（玩家感受到的公平/可见/有代价，最终靠这些门守）。

### 2.1 支柱映射（CN-002 §2 的 P1–P6）

| 支柱 | S14 的落点 | 说明 |
|---|---|---|
| **P1 比例即法** | **E1 零空结果**（任意合法线必可解析）+ **A01 集合规模**：**穷举不是抽样**——1,224,561（MVP）/ 7,544,865（5 属性）/ 11,102,666（1.0w2）/ 22,132,782（6 属性）条**全跑** | CN-002 §2 P1 ①「CI 穷举 全部权重分配 × 排列 断言」 |
| **P2 顺序不是装饰** | **A03 紧界**：定理界 `ΣE/W ∈ [0.60,1.25]`、排列比 `≥0.48` 为**硬断言**；实测紧界（`[0.625,1.2292]` / 0.5111）作**回归基线**；`[0.85,1.25]` 与 `≥0.70` **只作统计目标**（不得写成硬断言，S3-A08 明文） | 用户 2026-12-22 裁定口径（本索引 §9.3）；S14-A03 锁定 |
| **P3 深度来自规则交互** | **A02 / A04 / A06**：E7 句法正则、e4 名重建、S7 X2 七主态分支一一对应 → 「规则生成法相」这件事**每提交都被证明一遍**，不是口头承诺 | §4.3 断言来源表 |
| **P4 强必有代价，且代价当场可见** | **量锚 ±20% 违规线**（本系统存在的直接理由）+ **A08 / A09 / A10**：超 ±20% → 违规；报告三态；**未标定即发布被硬门拦下** | CN-002 §2 P4 ②；§4.1 / §4.7 |
| **P5 探索即内容** | **形锚**里的「法相名覆盖」（唯一 `spellName` 数 / 样本，1.0 目标「每局 4–6 次初现」的全局上界口径 `[初始锚点·待试玩标定]`）；S11 的解锁价只读锚点 | S14 不定义图鉴，只给覆盖率基线 |
| **P6 每次按键都能看到** | **性能预算**（S14-A11 的确定性 + S6 X5 的 10 万次 op P50/P99 回归）：「当场可见」的底线是预览 ≤16 ms / P99 ≤33 ms（S6）、S7 无 GC 热路径（工程阈值，不交 S14 标定） | §4.6 指标 9 |

### 2.2 设计目标（可验证）

| # | 目标 | 可验证 |
|---|---|---|
| **G1** | **一切可复现**：同 `overridesHash` + 同 `setId` + 同 `simSeed` → 枚举 digest、断言结果、锚点表、报告 JSON 逐字段相等 | S14-A11（换 worker 数 / 遍历起点仍相等） |
| **G2** | **穷举即全部**：4 套集合规模**精确**等于封闭式计数（按线长拆分见 §4.2）；不存在「抽样冒充穷举」 | S14-A01；`n` 与 enumerate 计数一致 |
| **G3** | **锚点可判**：每家族每点念偏差 `|dev| ≤ 200‰`（±20%）为通过；判定用整数交叉相乘、无除法误差 | S14-A08（4 个边界值） |
| **G4** | **门限可判**：硬门任一破 → `FAIL`；硬门全过 + 软门有破 → `CONCERNS`；全过 → `PASS` | S14-A09（三态 + `--release` 差异） |
| **G5** | **不带着占位发布**：`--release` 跑出 `placeholderCount > 0` 或 `state != FROZEN` → `FAIL` 并列出 `pendingFamilies[]` | S14-A10 |
| **G6** | **只读**：运行后 S1–S8 的 `.tres` 与源码 hash 不变；调用/写句柄都在白名单内 | S14-A12 |
| **G7** | **失败可定位**：任一条失败给出 `setId / ordinal / tokenStr / assertionId / expected / actual` 六元组，且可单条重放 | §4.5；§5.4 |

### 2.3 范围分层（MVP / 1.0 / 愿景）

| 项 | **MVP（P0 最小）** | **1.0（P1 全）** | 愿景 |
|---|---|---|---|
| **枚举集** | MVP 11 爻符 **1,224,561** + 5 属性 15 爻符 **7,544,865** | + 1.0 权重 2 集 **11,102,666** + 6 属性 **22,132,782** | 每日种子抽样 |
| **断言** | **S2 E1–E8 + S3 紧界 3 + S5 e1..e6**（17 条） | + **S6 X1–X6 + S7 X1–X6 + S8 X1–X5**（17 条）→ 34 条全开 | 反例库 / 模糊测试 / 变异测试 |
| **锚点表** | **量锚**（4 势 × 6 家族 + 4 例外行）+ **3 条锚点注**（§3.4）+ 最小形锚（随机线 1 套） | + **形锚 2 套目标**（随机 / 典型构筑）+ **效果预算全表**（100% 份额 + 修饰 4 维） | 自动重标定建议 |
| **模拟器** | **不跑**（用 E8 的 10 万随机线统计替代，指标子集） | **上**：3 种构筑分布 × 10 项指标 × 样本量门 | 长线分布 / 元进度经济模拟 |
| **报告** | 最小：`enumeration / assertions / anchors / gates / verdict` | + `shape / budget / calibration / pendingFamilies / topViolations` | 历史趋势看板 / PR 注释 |
| **标定** | **47 条 `params`** 的 占位→初值→试玩→冻结 流程 | + **S7 9 项** + **S8 11 项**（第 11 项 → S9） | 试玩遥测（离线）回流 |

### 2.4 口径对照（玩家词 ↔ 规则键）与禁用词

| 玩家会听到的 | 规则 / 报告键（本文件用） | 备注 |
|---|---|---|
| 「每点念期望强度」 | `perPointExpectation` / `anchorMicroSU`（µSU/念） | 玩家文案不归 S14（CN-002 §2 P4 ② 只给口径） |
| 「一套线能打多痛」 | `expectedOutputMilliSU = damageMilliSU + dotMilliSU + backfireMilliSU`（S7 `CastResult` 三字段，互斥相加） | 见 §3.2；三项**互斥**、不双算（§4.1 D-2） |
| 「9 档 / 主次痕染未成」 | `tierShare`（S2 `Tier` 9 值） | 枚举值照 S2 §3.1 |
| 「熵 / 失真」 | `entropyDelta` / `distortCount` / `DISTORT_TRIGGER.kind`（S8） | 只读；失真率指标名 `distortRatePerRoomPpm` 是本文件报告键（报告内定义，非 S8 字段） |
| 「警告多不多」 | `warnRate{red, yellow, info}` | 码与配对照 S2 §3.7 / S6 §4.4 |
| 「标定」 | `CalibrationState` / `overrides` / `anchorsVersionHash` | 内部词 |
| **禁用词** | 墨夜经阁 / 织机楼阁 等建筑、地点专名 → **不进**字段名 / 断言名 / 报告键 / 报告标题 | 照 S5 §2.4 `BANNED_TERMS` |

---

## 3. 数据契约

### 3.1 `AnchorTable`（顶层 schema）

```
AnchorTable {
  schemaVersion: int            // = 1（本文件 v0.1）
  tableId: String               // "anchors.default"
  scope: enum {MVP, V1}         // 该表适用的规则域（S2 §4.7 availableLaws）
  calibrationState: CalibrationState   // §3.5
  anchorsVersionHash: String    // = sha256(canonicalBytes(AnchorTable 去掉本字段))，见 §4.4
  quant: QuantAnchor            // 量锚，§3.2
  shape: ShapeAnchor            // 形锚，§3.3
  budget: BudgetAnchor          // 效果预算，§3.4
  notes: AnchorNote[]           // 锚点注（§3.4 的三条固定注 + 追加）
}
```

| 字段 | 类型 | 语义 | MVP | 1.0 |
|---|---|---|---|---|
| `scope` | `MVP / V1` | 该锚点表适用的 `availableLaws` 域 | `MVP`（只 `LAW_FIRE`） | `V1`（5 条） |
| `calibrationState` | 枚举 0..3 | §3.5；`FROZEN` 才能 `--release` PASS | `[占位]` | 同 |
| `anchorsVersionHash` | hex(64) | 锚点表内容指纹；进 `HealthReport`、进存档/篆码（S13/S12 只读） | — | — |
| `quant` | 结构 | **量锚**：每点念期望强度（按 势 × 家族） | ✅ 4 势 + 家族系数 | 同（数值试玩标定） |
| `shape` | 结构 | **形锚**：档位分布目标（随机 / 典型构筑 两套） | ✅ 只随机套 | ✅ 两套 |
| `budget` | 结构 | **效果预算**：100% 份额 + 单效果上限 + 修饰 4 维 | ✅ 份额（提案） | ✅ + 修饰 4 维 |
| `notes` | 数组 | 固定 3 条锚点注（§3.4 末） | ✅ | ✅ |

> **不可为空**：`quant.rows` 缺 `势` 行、或家族行缺 → **锚点缺失**（B-03 / A08 附例），直接 `FAIL`，**不得默认 0**。

### 3.2 量锚 `QuantAnchor`（`perPointExpectation`：每点念期望强度）

**口径（本文件定义，附录 C-1）**：

```
expectedOutputMilliSU(cast) = damageMilliSU + dotMilliSU + backfireMilliSU   // S7 CastResult 三字段，互斥
perPointMicroSU(cast)       = (expectedOutputMilliSU × 1000) div totalCost    // 单位 µSU/念（1 SU = 1,000,000 µSU）
included(cast) ⇔ modifierCost == 0 && mainState ∉ {PURE_PAN, PERFECT, VOID_ONLY}   // 见 D-1
```

- **`totalCost`** 取自 `resolved.base.totalCost`（= `W + modifierCost`，S1 §3.5）。**量锚只判定无修饰线**（`modifierCost == 0`，见 D-1，尊重 S4 U5「修饰不计入量锚」）；带修饰线只作 `informationalOnly` 记录。
- **三项互斥相加**（D-2）：S7 §3.3 `CastResult.damageMilliSU` 的注释明写「直击 + 一次性命中合计（**不含 DOT / 延迟爆发**）」，`backfireMilliSU = pool` 恰为**延迟爆发**（逆燃）的总量，`dotMilliSU` 为 DOT 理论值 → 三者**不重叠**，相加即「本次施放期望总效果量」。**S14 抽检**：逆燃线 `backfireMilliSU > 0` 时 `damageMilliSU` 不含该 pool（例 Ex7：`backfireMilliSU 1201`、`damageMilliSU` 不含 1201）→ 不满足说明 S7 改了口径 → 走附录 C 登记，**不擅自改公式**。
- **`dotMilliSU` 按 S7 理论值**（跳数 × 每跳，S7 §4.5 CH-1），**不按实际 tick 到账**：量锚量的是「设计期望」，不是「战斗日志」。
- **分 势 4 行（字面锚，来自 CN-002 §8.2「1 点有效权重 E = 8 期望伤害 × 势倍率」）**：`anchorMicroSU(势) = ANCHOR_BASE_MICROSU × multPpm(势) div 1000`，`ANCHOR_BASE_MICROSU = 8,000,000`（= 8 SU/念）。

| 势 `Scale` | 条件（S1 §3.7） | `multPpm`（S2 `scale.multPpm`） | `anchorMicroSU(势)`（µSU/念） | 状态 |
|---|---|---|---|---|
| `SHU` 术 | `W ≤ 3` | 1000 | **8,000,000** | 字面锚（CN-002 §8.2 换算） |
| `FA` 法 | `W 4–6` | 1250 | **10,000,000** | 字面锚（换算） |
| `ZONG` 宗 | `W 7–9` | 1500 | **12,000,000** | 字面锚（换算） |
| `JIN` 禁 | `W ≥ 10` | 1800 | **14,400,000** | 字面锚（换算）；含过载代价，**不折减** |

> **（v0.2 · 用户 2026-12-24 确认）** 上表 4 势锚值、以及下方 6 家族 `familyPpm` 提案 = **`[INITIAL 基线·用户确认]`**：作为 `AnchorTable` 的 **INITIAL** 起步值落盘；**仍 non-FROZEN（`calibrationState = INITIAL`）、试玩可调**，`--release` 仍要求 `FROZEN`（§3.5 / 硬门 ⑤ / S14-A10）。

- **分家族 6 行（提案系数 `familyPpm[势]` 一致，即家族系数不随势变）**：`familyAnchorMicroSU(家族, 势) = anchorMicroSU(势) × familyPpm[家族] div 1000`。

| 家族 | `formId` 前缀 | `familyPpm` 提案 | 方向说明 | 状态 |
|---|---|---|---|---|
| 木 | `TECH_WOOD` | **1000** | 纯输出（8 跳 + 域 + 束缚） | `[初始锚点·待试玩标定]` |
| 火 | `TECH_FIRE` | **1000** | 直击 + 灼烧 6 跳 | `[初始锚点·待试玩标定]` |
| 金 | `TECH_METAL` | **1000** | 2 段 + 穿透 1 | `[初始锚点·待试玩标定]` |
| 土 | `TECH_EARTH` | **850** | 差额 150‰ 记 `WARD / KNOCKBACK` 预算（不进 `damage+dot`） | `[初始锚点·待试玩标定]` |
| 水 | `TECH_WATER` | **700** | 差额 300‰ 记 `BOUNCE / SLOW` 预算 | `[初始锚点·待试玩标定]` |
| 虚 | `TECH_VOID` | **1000** | 无相直击（`PHASELESS`）；**仅 `VOID_ONLY` 时单列、且不入判定**（见下） | `[初始锚点·待试玩标定]` |

- **判定行 vs 回归行**：

| 行类 | 纳入 | 判定 |
|---|---|---|
| **判定行（硬 · ±20%）** | 无修饰线、`mainState ∈ {SINGLE_MAIN, DUAL_MAIN, VOID_MAIN, PAN}` 的 6 家族 × 4 势（`technique != null`）均值 | `|dev| ≤ 200‰` 通过；否则 `ANCHOR_DEVIATION`（硬） |
| **回归行（只记不判）** | `PURE_PAN` / `PERFECT` / `VOID_ONLY` / 并主 / 代主 / 带修饰线 / `virtualVisible == false` 样本 | 写进 `anchors[].informationalOnly = true`，**不产生违规**（B-07 / B-08 / B-15） |
| **例外行（固定 4 行，`[初始锚点·待试玩标定]`）** | `PERFECT`（裸击 + 五行轮）、`VOID_ONLY`（`TECH_VOID` 直击）、`DUAL_MAIN`（两段各 `coeffPpm 500`）、`PURE_PAN`（无术式） | 只作回归基线：`PERFECT` / `PURE_PAN` 记 1 行，`VOID_ONLY` 记 1 行（注：全虚冷却随 `totalCost` 变，§3.4 锚点注 ③），`DUAL_MAIN` 记 1 行（**期望与单主同锚**：两段 50/50 之和不变 → 若实测明显低，说明合体漏算，作为**结构回归**） |

- **±20% 整数判定式（无除法）**：设某行聚合 `numSum = Σ(expectedOutputMilliSU × 1000)`、`denSum = Σ totalCost`、锚 `A = familyAnchorMicroSU`：

```
deviation ⇔ 5 × abs(numSum − A × denSum) > A × denSum       // 用 int64；相等（恰 20.0%）属带内 → 通过
```

  `deviationPpm` 仅用于**显示**：先 `mean = numSum div denSum`（单位 µSU/点，与 `A = familyAnchorMicroSU` 同量纲），再 `(mean − A) × 1000 div A`（`denSum > 0` 守卫，B-09）。`ANCHOR_TOL_PPM = 200`（±20%，**规则字面，不是占位**）。
  **〔2026-12-31 修正 DEF-01〕** 原写法 `((numSum × 1000 div denSum) − A) × 1000 div A` 多乘了一次 `1000`（`numSum` 已是 µSU = mSU×1000），与 `numSum` / `A` 的量纲不自洽；**只改显示式，判定式 `5·abs(numSum − A·denSum)` 一字未动**（实现自 2026-12-30 起即取 `(mean − A)×1000 div A`）。

- `QuantAnchor` 字段 schema：

```
QuantAnchor {
  baseMicroSU: int              // 8,000,000（8 SU/念，字面锚）
  tolPpm: int                   // 200（±20%，字面锚）
  rows: [{ scale: SHU|FA|ZONG|JIN, multPpm: int, anchorMicroSU: int }]              // 4 行
  familyRows: [{ family: 枚举 6, familyPpm: int, familyAnchorMicroSU[4]: int }]     // 6 行
  exceptionRows: [{ kind: PERFECT|VOID_ONLY|DUAL_MAIN|PURE_PAN, noteKey: String }]  // 4 行，仅回归
  minSamplesPerRow: int         // 判定行最少样本 [占位]（MVP: E8 的 10 万随机线；不足 → SKIP + CONCERNS）
}
```

### 3.3 形锚 `ShapeAnchor`（档位分布目标）

```
ShapeAnchor {
  targets: [{
    kind: RANDOM_LEGAL | TYPICAL_BUILD,
    scope: enum {MVP, V1},
    sampleN: int,                    // [初始锚点·待试玩标定]
    tol: { ppTol: int, ppmTol: int },// 偏差容差（软门）；ppTol [初始锚点·待试玩标定]
    fields: ShapeTargetField[]
  }]
}
ShapeTargetField {
  key: String        // 见下表
  targetPpm / targetTenthsPp: int   // 目标值（Ppm 或 0.1pp）
  tolTenthsPp: int                  // 容差
  source: BASELINE | PROPOSAL       // BASELINE = 已有实测（E8 / S3）；PROPOSAL = [初始锚点·待试玩标定]
}
```

| # | 形锚字段 `key` | 口径（只读来源） | 已知基线 / 提案 |
|---|---|---|---|
| 1 | `mainStateSharePpm[7]` | S2 `mainState` 7 值占比（随机合法线） | 基线由 **E8** 首轮录入（`source = BASELINE`）；目标 `[初始锚点·待试玩标定]` |
| 2 | `tierSharePpm[9]` | S2 `tier` 9 档占比（按 5 / 6 属性两套） | 基线由 E8 录入（9 档全数出现）；目标 `[初始锚点·待试玩标定]` |
| 3 | `sigmaEOverWPpm` | `ΣE/W` 均值 | **已实测**：5 属性 1.0219（±0.002）、6 属性 1.0146（S3-A07）；**回归基线，不作硬断言** |
| 4 | `below085SharePpm` | `ΣE/W < 0.85` 占比 | 5 属性 5.84%（±0.5pp）、6 属性 3.99% → **仅回归基线**（`[0.85,1.25]` 不是硬断言，S3-A08 明文） |
| 5 | `virtualVisibleRatePpm` | `virtualVisible == true` 的线占比 | 提案 `[初始锚点·待试玩标定]`（标准权重下「虚在场即显」→ 结构上接近「含虚线占比」） |
| 6 | `inverseLawPresentRatePpm` | MVP：含火且 `inverseLaws == [LAW_FIRE]` 占比；`INFO_LAW_NOT_PRESENT` 占比 | 提案 `[初始锚点·待试玩标定]`（两者互补 + 虚缺席） |
| 7 | `warnRatePpm{red, yellow, info}` | S2 `warnings[]`（G12 配额不超） | 提案 `[初始锚点·待试玩标定]` |
| 8 | `cliffDropRatePpm` | `WARN_CLIFF_DROP` 出现率 | 提案 `[初始锚点·待试玩标定]` |
| 9 | `avgEntropyDeltaPpm` | 每次施放的 `ext.entropyDelta` 均值（只含含虚线 / 全量两列） | 提案 `[初始锚点·待试玩标定]` |
| 10 | `formNameCoveragePpm` | 唯一 `spellName` 数 ÷ 样本（1.0 上界口径）；MVP 只记基线 | 提案 `[初始锚点·待试玩标定]` |
| 11 | `avgDpsProxyMilliSUPerSec` / `avgTtkProxyMs` | 见 §4.6 指标 2–3 | 仅 1.0（进入 `TYPICAL_BUILD` 套） |

> 形锚是**软门**（破 → `CONCERNS`，不 `FAIL`）；`source = BASELINE` 的字段只做 **diff 报警**（值变即写进 `topViolations`，提示「有意改数须显式写 `baselineChangeNote`」——照 S2 E8「变动须显式 diff」）。

### 3.4 效果预算 `BudgetAnchor`

**① 100% 份额表（提案；`U5`：修饰不计量锚 → 本表只含「会进 `damage + dot + 状态/护体」的机制」）**：

| # | 预算项 | 轴 / 进入哪个通道（S7 §4.5） | 份额提案（‰） | 状态 |
|---|---|---|---|---|
| 1 | 术式基础输出（6 家族合计） | `HIT / TICK / BURN / …` | **560** | `[初始锚点·待试玩标定]` |
| 2 | 附性 `AFF_*` | `DOT_PCT / BURN_PCT / WARD_PCT / SHRED_PCT / SLOW_PCT / VULN_PCT` | **100** | `[初始锚点·待试玩标定]` |
| 3 | 痕味 `TRACE_*` | 同上（百分比词条） | **80** | `[初始锚点·待试玩标定]` |
| 4 | 微相 `STAIN_*`（= 痕味 × 0.5，S2/S5 固定） | 同上 | **40** | `[初始锚点·待试玩标定]` |
| 5 | 逆法 `LAW_*`（含逆燃 `pool`） | `HIT`（延迟/折返/转伤） | **80** | `[初始锚点·待试玩标定]` |
| 6 | 对撞 `CLASH_*`（5） | `HIT` + 附带 | **50** | `[初始锚点·待试玩标定]` |
| 7 | 生 tag `GEN_*`（5） | 地面效果 | **30** | `[初始锚点·待试玩标定]` |
| 8 | 浓度 `CONC_STEP_PPM` | `coeffPpm`（线性小量） | **30** | `[初始锚点·待试玩标定]` |
| 9 | 结 `codaMultiplierPpm 1200` | 末段 ×1.2（线性小量） | **20** | `[初始锚点·待试玩标定]` |
| 10 | 余量（不可分配） | — | **10** | 固定，不参与标定 |
| — | **合计** | — | **1000** | — |

- **单效果上限**：`singleEffectCapPpm = 150`（任一机制项 ≤ 15%）；`familyCapPpm = 120`（任一术式家族 ≤ 12%）`[初始锚点·待试玩标定]`。
- 份额在 MVP 下按 **E8 的 10 万随机线 + 3 条家族代表线**的解析贡献估计；1.0 起由模拟器实测 `budgetActualPpm` 反查（只报偏差，不改份额）。

**② 修饰 4 维效果预算表（不计入 100% —— U5；数值 `[初始锚点·待试玩标定]`；骨架 = S4 §4.6 / §3.3）**：

| 修饰 | `cost`（S4 固定） | 覆盖 | 时机 | 命中数 | 控制 | 预算定性 |
|---|---|---|---|---|---|---|
| `MOD_SPLIT` 裂 | 2 | 宽（扇射） | — | `shotsTotal × 3`（截断 9） | — | 中–高（`[初始锚点·待试玩标定]`） |
| `MOD_DELAY` 延 | 1 | — | +500 ms | — | — | 中（节奏） |
| `MOD_PIERCE` 穿 | 1 | — | — | 每 1 念 ≈ +0.8 命中 | — | 中–高 |
| `MOD_PULL` 引 | 1 | — | 提前触发 | — | — | 中–高 |
| `MOD_RETURN` 返 | 2 | — | 回程 | 多段 | — | 中 |
| `MOD_BURST` 爆 | 2 | 半径 2 格 | — | — | — | 中 |
| `MOD_QUENCH` 镇（1.0） | `[占位]`（S4，待标 1 项） | — | — | — | 泄熵 `entropyRelief 20` | 中（泄熵手段） |

**③ 三条固定锚点注（`notes[]`，逐条落盘，来自本索引 §9.1 第 4 项）**：

| 注 | 内容 | 落点 |
|---|---|---|
| **注 ①** `anchor.purepan` | **`PURE_PAN`（纯泛）锚点行**：**MVP 集 0 命中（1,224,561 条）**；**1.0 权重 2 集 990 例（11,102,666 条）**（例 `[木2][水2][金2][土2][火2][虚2]` → 禁·泛·妄）。S6 **保留实现 + 夹具 `S6-A18`**；S14 **不改 CN-002 读表注**；本表记 **1 行**（回归行，不入判定） | `quant.exceptionRows[PURE_PAN]` + 本注 |
| **注 ②** `anchor.cn7nine` | **CN-002 §7 的 14 组示例，MVP 编辑器只能逐字复现 9 组**（Ex1 ≡ Ex13B / Ex4a / Ex4b / Ex6b-1 / Ex6b-2 / Ex12B / Ex13A / W7 / Ex13B；S6 附录 C-5）。**S14 读例只读这 9 组**；规则层以 S2 §8.2 全 21 行为准 | `notes[]` + §4.2 注 |
| **注 ③** `anchor.fullvoidcd` | **全虚冷却随 `totalCost` 变、不固定**：`[虚3][虚3][虚2][虚1]`（`totalCost 9`）→ **1575**；`[虚3]×4`（`totalCost 12`）→ **2700**（`finalCooldownMs` 属 S2，S14 只读，**不产冷却**） | `notes[]` + §3.2 例外行 |

### 3.5 `CalibrationState`（标定态）与覆盖规则

| 值 | 名 | 语义 | 覆盖文件 `overrides` 状态 | 允许谁写 |
|---|---|---|---|---|
| 0 | `PLACEHOLDER` | 全部 `[占位]`（未标定） | 空（无值） | 初始态，S14 不写 |
| 1 | `INITIAL` | **初始锚点提案已填**（`[初始锚点·待试玩标定]`） | 有值、无试玩样本 | S14（`--calibrate init`） |
| 2 | `PLAYTEST` | 试玩数据在回流，正在调 | 有值 + `playtestSampleFingerprint` | S14（`--calibrate playtest`） |
| 3 | `FROZEN` | 冻结；`--release` 可 PASS | 有值 + `frozenAtRunId` | S14（`--calibrate freeze`）；冻结后**禁写**（须 `reopen`） |

- **（v0.2）用户 2026-12-24 确认**：**INITIAL 已由用户确认**（量锚 4 势 / 6 家族 `familyPpm` / 形锚目标 / 效果预算份额）→ 作起步基线；`--release` 门照旧 = **`state == FROZEN` 且 `placeholderCount == 0`**（硬门 ⑤ / S14-A12 之外的 A10）；**INITIAL 仍 non-FROZEN、试玩可调**；
- **推进规则**：只允许 `0 → 1 → 2 → 3` **单向**；跳级 → `FAIL(STATE_SKIP)`；`reopen`（`3 → 2`）必须带 `reason` + 记入 `calibrationLog[]`；
- **一致性**：`state == PLACEHOLDER` ⇒ `overrides` 必须为空；`state ≥ INITIAL` ⇒ `overrides` 非空；不一致 → `FAIL(STATE_INCONSISTENT)`（B-12）；
- **覆盖文件位置与只读**：`res://data/balance/anchors.tres`（`AnchorTable`）+ `res://data/balance/overrides.tres`（`{ formId: { field: value } }`，只含**值**）；两者加载为 `Resource` 且 `read_only = true`（运行时 / CI 不写）；**唯一写入者** = 离线 authoring 工具 `res://src/tools/balance/authoring.gd`（人工/脚本调 `--calibrate`），写后重算 `anchorsVersionHash`；
- **CI 校验**：`anchorsVersionHash == sha256(canonicalBytes(AnchorTable 去 hash))`；与报告里的 `anchorsVersionHash` 不一致 → `FAIL(HASH_MISMATCH)`（B-02）；
- **溢出 / 越界**：`overrides` 的值必须落在该字段的声明域内（S5 §3.1.1 单位 / 布尔 / 枚举），越界 → lint fail（接 S5-A16）；**未知键 → harness FAIL**（B-04；`lintParams` 取 S5-A16 同一表）。

### 3.6 `HealthReport`（健康度报告）

```
HealthReport {
  runId: String, generatedAtMs: int, mode: enum {DEV, RELEASE},
  schemaVersion: int, scope: enum {MVP, V1},
  anchorsVersionHash: String, overridesHash: String, simSeed: int?,
  enumeration: [{ setId, n, digest, elapsedMs }],
  assertions: { total, passed, failed, skipped,
                failures: [{ assertionId, setId, ordinal, tokenStr, expected, actual }] },
  anchors: [{ scale, family, n, numSum, denSum, meanMicroSU, anchorMicroSU,
              deviationPpm, withinTol: bool, informationalOnly: bool }],
  shape: [{ key, target, actual, devTenthsPp, withinTol: bool }],
  budget: { sharesDeclared[10], sharesActual[10]?, singleEffectMaxPpm? },
  calibration: { state, placeholderCount, pendingFamilies[], pendingKeys[] },
  topViolations: [{ rank, severity: HARD|SOFT, kind, messageKey, args }],  // ≤ 20，硬→软、|dev| 降序
  gates: { hard: [{ gateId, ok, detail }], soft: [{ gateId, ok, detail }] },
  verdict: enum {PASS, CONCERNS, FAIL}, verdictReasons: [String]
}
```

- `messageKey` 是**内部报告键**（`report.<category>.<id>` 形态，**不进 `textKey`**；`S14_KEY_SET = ∅`）。`topViolations[]` 排序键 = `(severity, −abs(dev), kind, rowIndex)` 全序（确定性，§5.7）。
- 输出格式：**`production/reports/balance/<runId>.md`（人读）+ `<runId>.json`（机读摘要）**——**路径只建议**（§7.5），工程可改；两份内容必须同源（JSON 由同一 `HealthReport` 序列化）。

### 3.7 `Validator` / `Simulation` 接口

```
Validator = {
  enumerate(setId, scope) -> EnumSet                    // §5.1
  digestOf(setId, scope) -> { n, digest }               // §5.2–5.3（带缓存）
  validateSet(setId, scope, assertionIds) -> AssertResult[]           // §5.4
  validateAll(opts) -> AssertResult[]                   // 34 条 + A01..A12
  checkAnchors(casts, anchorTable) -> AnchorRow[]       // §5.5
  lintParams(scope) -> LintIssue[]                      // 接 S5-A16 / A17
  judge(report) -> verdict                              // §5.7
}
Simulation = {
  generateBuilds(mode: UNIFORM_RANDOM|TYPICAL_LIB|MANUAL, n, opts) -> tokens[]     // 1.0
  runCast(tokens, scope, simSeed) -> CastResult         // headless 桩世界，§4.6
  run(buildSet, opts) -> Metrics                        // §4.6 10 项指标
  budgetActual(buildSet) -> sharesActual[10]
}
```

### 3.8 常量表（S14 自持；**只有 3 个是字面规则，其余 `[占位]`**）

| 常量 | 值 | 性质 | 说明 |
|---|---|---|---|
| `ANCHOR_BASE_MICROSU` | **8,000,000** | **字面规则** | = 8 SU/念（CN-002 §8.2「1 点有效权重 E = 8 期望伤害 × 势倍率」换算） |
| `ANCHOR_TOL_PPM` | **200** | **字面规则** | ±20% 违规线（CN-002 §2 P4 ②） |
| `SCALE_MULT_PPM[4]` | `1000 / 1250 / 1500 / 1800` | **只读 S2** | `scale.multPpm`，**不在此重定义**（列此仅为引用） |
| `ENUM_MVP_N` | **1,224,561** | 字面（封闭计数） | 11 爻符（`[1,3]×5 + [2]`） |
| `ENUM_5ATTR_N` | **7,544,865** | 字面（封闭计数） | 15 爻符（`[1,2,3]×5`） |
| `ENUM_V1W2_N` | **11,102,666** | 字面（封闭计数） | 16 爻符（`[1,2,3]×5 + [2]`） |
| `ENUM_6ATTR_N` | **22,132,782** | 字面（封闭计数） | 18 爻符（`[1,2,3]×6`） |
| `HASH_ALGO` | `sha256`（hex 小写 64） | 字面 | §4.4 |
| `MAX_LINE_LEN` | 6 | 只读 S1/S2 | 枚举线长 1..6 |
| `MAX_TOTAL_COST` | 12 | 只读 S1 | `totalCost ≤ 12` |
| `SHAPE_PP_TOL` | `[占位]`（提案 30 = ±3.0pp） | `[初始锚点·待试玩标定]` | 形锚软门容差 |
| `SIM_SAMPLE_N_MIN` | `[占位]`（提案 10,000） | `[初始锚点·待试玩标定]` | 统计行最少样本 |
| `SIM_SAMPLE_N_TYPICAL` | `[占位]`（提案 100,000） | `[初始锚点·待试玩标定]` | 典型构筑库样本 |
| `SIM_RUN_DEFAULT` | `[占位]`（提案 10 房 × 3 层） | `[初始锚点·待试玩标定]` | 熵累积率 / 失真率/局的假设 |
| `TTK_PROXY_HP_MILLISU` | `[占位]`（**S9 给**） | 跨系统占位 | TTK 代理的目标 HP |
| `CI_BUDGET_MS[setId]` | `[占位]`（§5.8 预算表） | `[占位·待工程实测]` | 超预算 → 软门 |
| `AUTHORING_TOOL` | `res://src/tools/balance/authoring.gd` | 建议落点 | 唯一写入者（§7.5） |

### 3.9 枚举

```
CalibrationState ∈ { PLACEHOLDER=0, INITIAL=1, PLAYTEST=2, FROZEN=3 }
SetId            ∈ { ENUM_MVP_11, ENUM_5ATTR_15, ENUM_V1W2_16, ENUM_6ATTR_18 }
Scope            ∈ { MVP, V1 }
AnchorAxis       ∈ { QUANT(量锚), SHAPE(形锚), BUDGET(效果预算) }
ViolationKind    ∈ { ANCHOR_DEVIATION, SHAPE_DRIFT, BUDGET_OVER_CAP, ASSERT_FAIL,
                     HASH_MISMATCH, ANCHOR_MISSING, PARAM_LINT, STATE_GATE,
                     TIMEOUT, UPSTREAM_MUTATED, BASELINE_DIFF }
GateLevel        ∈ { HARD, SOFT }
ReportVerdict    ∈ { PASS, CONCERNS, FAIL }
Severity         ∈ { HARD, SOFT }
SimMode          ∈ { UNIFORM_RANDOM, TYPICAL_LIB, MANUAL }
```

---

## 4. 规则与判定细则

### 4.1 三层锚点判定口径

| # | 锚 | 判什么 | 门 | 口径 |
|---|---|---|---|---|
| **1** | **量锚** `perPointExpectation` | 每家族每点念均值 vs 锚（§3.2） | **硬（±20%）** | 整数交叉相乘（§3.2 末）：`5·abs(numSum − A·denSum) > A·denSum` → 违规；判定行只含**无修饰线**且 `mainState ∈ {SINGLE_MAIN, DUAL_MAIN, VOID_MAIN, PAN}` |
| **2** | **形锚** `shapeTargets` | 9 档 / 主态 / `虚显` / 逆法 / 警告 / 均值 vs 目标 | **软** | `|actual − target| > tol` → `SHAPE_DRIFT`（CONCERNS）；`source = BASELINE` 只做 diff |
| **3** | **效果预算** `budget` | 份额合计 = 1000；单效果 ≤ `singleEffectCapPpm`；家族 ≤ `familyCapPpm` | **硬（结构）** | 合计 ≠ 1000 → `BUDGET_OVER_CAP`（FAIL）；实测份额只报（`sharesActual`） |

**三项设计决定（D-1 / D-2 / D-3，均为本 GDD 口径，不动上游）**：

- **D-1：量锚只判无修饰线**。理由：S4 U5 已定「修饰不计入量锚」；`totalCost = W + modifierCost`，若把 `modifierCost` 做分母，带修饰线会被系统性判低（分母膨胀、`damage+dot` 不增）→ 大量误报，且与 U5 冲突。修饰的价值走 **效果预算表 4 维**（§3.4 ②）。带修饰线记 `informationalOnly = true`（B-15）。
- **D-2：`expectedOutputMilliSU = damageMilliSU + dotMilliSU + backfireMilliSU`**（三项互斥：S7 §3.3 `damageMilliSU` 注释「不含 DOT / 延迟爆发」、`backfireMilliSU = pool`、`dotMilliSU` 理论值 → 不双算）。抽检：逆燃线（Ex7）`backfireMilliSU = 1201` 与 `damageMilliSU` 不重叠。
- **D-3：±20% 判定对象是「聚合均值」，不是「单条线」**。单条线的 `ΣE/W ∈ [0.625, 1.2292]`（S3-A07），相对名义 1.0 的 −37.5% 是**设计允许**（G6 修正界）→ 个体不判；只有**家族 × 势的均值**才与锚比。单条线偏差只进 `shape` / `informational`。

> **为什么 4 势锚值成阶梯（8 → 10 → 12 → 14.4 M）却仍是一种锚**：CN-002 §8.2 的量锚字面是 `1 E = 8 × 势倍率`，势倍率本身就随 `W` 走（术 1.00 / 法 1.25 / 宗 1.50 / 禁 1.80）；长线每点念更贵由冷却（`totalCost × 250 ms`）与过载（≥10）来平衡（CN-002 §6.6 / §9.3），**S14 不折减**。

### 4.2 枚举集（4 套）与断言矩阵

**封闭计数（线长 1..6，`totalCost ≤ 12`，逐线长拆分 — 本轮回算并锁定）**：

| setId | 爻符集 | 符号数 | 1 | 2 | 3 | 4 | 5 | 6 | **合计** |
|---|---|---|---|---|---|---|---|---|---|
| `ENUM_MVP_11` | `[1,3]×5 属性 + [2] 虚` | 11 | 11 | 121 | 1,331 | 14,641 | 137,926 | 1,070,531 | **1,224,561** |
| `ENUM_5ATTR_15` | `[1,2,3]×5` | 15 | 15 | 225 | 3,375 | 50,625 | 693,750 | 6,796,875 | **7,544,865** |
| `ENUM_V1W2_16` | `[1,2,3]×5 + [2] 虚` | 16 | 16 | 256 | 4,096 | 65,536 | 966,076 | 10,066,686 | **11,102,666** |
| `ENUM_6ATTR_18` | `[1,2,3]×6（含虚）` | 18 | 18 | 324 | 5,832 | 104,976 | 1,726,272 | 20,295,360 | **22,132,782** |

- 计数式（与 §5.1 伪码一致）：`n(L) = #{ 序列 ∈ 符号集^L : Σw ≤ 12 }`，`n = Σ_{L=1..6} n(L)`。**不满足 `Σw ≤ 12` 的被排除**（如 5 长全重 3 = 15 > 12）。
- **`scope`**：`ENUM_MVP_11` / `ENUM_5ATTR_15` 用 `scope = MVP`（`availableLaws = [LAW_FIRE]`）跑；`ENUM_V1W2_16` / `ENUM_6ATTR_18` 用 `scope = V1`（5 条逆法）跑；**同一线在不同 scope 下结果可不同**（逆法数、`INFO_LAW_NOT_PRESENT`）→ 报告必须标 `scope`，**不得跨 scope 交叉比对**（B-01）。
- **注（CN-002 §7 九组）**：读示例向量只用 §3.4 注 ② 的 9 组；其余 12 行以 S2 §8.2 为准，**不当作 MVP 夹具**。
- **非法样本表（不进 34 条）**：`E-01..E-09` 各 1 条代表线（如 `[火1]×7 + [裂]` → `E-05`；`[镇][火3][虚2]`（`scope=MVP`）→ `E-09`），只验 S1 拒绝行为，**不进枚举**。

**断言 × 集合 矩阵（S14 定义谁跑哪套，`✅` = 全量跑，`抽样` = 固定小样本/专项，`—` = 不跑）**：

| 断言组（条数） | `ENUM_MVP_11` | `ENUM_5ATTR_15` | `ENUM_V1W2_16` | `ENUM_6ATTR_18` | 备注 |
|---|---|---|---|---|---|
| **S2 E1–E8（8）** | ✅ | ✅ | ✅ | ✅ | E8 为 10 万随机线基线（分 5/6 属性两套，S2 §8.5） |
| **S3-A06 定理界 / A07 紧界 / A08 排列差（3）** | ✅（A06） | ✅（A06 + A07 逐值 + A08 min `0.5111`） | A06 ✅；**A07 / A08 —**（无该集实测基线，不套 5 属性数） | ✅（A06 + A07 回归 + A08 min `0.5085`；6 属性 `<0.85` 为 `3.99%`，非 `5.84%`） | A06 硬断言；A07 / A08 只回归 |
| **S5 e1（miss 对账）（1）** | ✅ | ✅ | ✅ | ✅ | 5+6 属性两套原文口径 |
| **S5 e2–e6（5）** | ✅ | ✅ | ✅ | ✅ | 文本 / 47 条四要素 / 名重建 / 反查双射 / 枚举锁：**与集合规模无关**，跑一次即可（按 set 去重） |
| **S6 X1–X6（6）** | 抽样 | 抽样 | 抽样 | 抽样 | 与 S6 §8.4 一致（随机漫游 / 缓存 / 调用计数 / 分区 / 性能 / 文本穷举） |
| **S7 X1（scalePpm 全量）（1）** | ✅ | — | — | — | S7 X1 的口径就是「权重 {1,3} × 5 属性 + 虚」= 本 MVP 集 |
| **S7 X2–X6（5）** | 抽样 | 抽样 | 抽样 | 抽样 | 分支一一对应 / 修饰组合 / 36 对相激 / `pool == Σ hit` / 10⁵ 步 |
| **S8 X1（entropyDelta 全量）（1）** | ✅ | ✅ | ✅ | ✅ | 只读不重算（`delta == ceil(30·A虚/T)` 为 S2 的） |
| **S8 X2–X5（4）** | 抽样 | 抽样 | 抽样 | 抽样 | 10⁵ 步熵 / 120,000 因子点 / `virtualSeedFor` / 1.0 逆法组合 |
| **S14 自有 A01–A12（12）** | 单次 / 专项（A01 覆盖 4 集） | | | | §8.1 |

**运行模式（`--suite`）**：

| 模式 | 集合 | 断言 | 预算 `[占位·待工程实测]` |
|---|---|---|---|
| `mvp`（默认 CI） | `ENUM_MVP_11` | E1–E8 + S3 三 + e1–e6 + A01–A12 | ≤ 60 s（8 核） |
| `full`（夜间 / 发版前） | 4 集全 | 34 条全 | ≤ 25 min |
| `anchor`（标定） | `ENUM_MVP_11` + `ENUM_5ATTR_15` | 量锚 + 形锚 + A08 | ≤ 6 min |
| `sim`（1.0） | 模拟样本 | §4.6 指标 | ≤ 5 min |

### 4.3 穷举断言管线（34 条外部 + S14 自有）

**S2 §8.5（E1–E8，8 条）**：

| # | 断言（S2 原文口径） | S14 怎么跑 |
|---|---|---|
| E1 | **零空结果**：任意合法线 → `spellName` 非空、`mainState ∈ 7 值`、每属性 `tier` 有定义 | 全集合逐条；失败定位 `tokenStr` |
| E2 | **九档互斥完备**：`Σ 属性 p = 100%`（有理数意义）；8 阈值两侧各 1 例落相邻档 | 全集合 + 8 个边界夹具（`p×1000` 交叉乘） |
| E3 | **席位上限**：`|main| ≤ 1`（并主 `== 2` 且两名 `tier == T_MAIN`）、`|next| ≤ 2`（并主 1）、`|trace| ≤ 2`、`|stain| ≤ 1`（且恒非虚）、`compositionCount ≤ 5` | 全集合计数断言 |
| E4 | **无冗余锁死**：`PERFECT` 全空席、`PURE_PAN` 无 `technique`、`VOID_ONLY` 无 `inverseLaws` | 全集合；`PURE_PAN` 在 MVP 0 例（空跑=通过，注 ①） |
| E5 | **逆法界（分 scope 两套）**：MVP `inverseLaws ⊆ {LAW_FIRE}` 且「`虚显` 且 `inverseLaws == []` ⇔ 出 `INFO_LAW_NOT_PRESENT`」；1.0 `1 ≤ N ≤ 同显基础数`、`虚主 ⇒ N == 同显基础数`、`N` 用 `1 + (10·A虚 div T)` **独立复算** | 按 scope 各跑对应集合 |
| E6 | **警告同源**：只由 `staticWarnings` + `diffWarnings` 产出；`rank` 不变不出 `CLIFF_DROP`；**升档不产黄**；`(before, after)` 取**单步变异邻域**（删/加 1 爻、改 1 权重、加/删 1 修饰），**不做笛卡尔积** | 变异邻域由 S14 生成（每线 ≤ 12 邻）→ 只对 `ENUM_MVP_11` 的确定样本 + 5 属性随机 1 万线 |
| E7 | **句法**：`spellName` 匹配 §4.8 文法（正则 + 字表）；`势·虚妄` 不含 `·妄·`；泛相/纯泛/圆满不拼次/痕字；`·妄` 仅 `虚显 且 非虚主`；痕字前无次字不加 `·` | 全集合正则 |
| E8 | **基线统计**：随机 10 万合法线 → 主态 / 单主 / 并主 / 泛相 / 圆满 / `虚显` 率 / 平均 `entropyDelta` 记回归基线（**分 5 / 6 属性两套**） | 随机线由**固定 simSeed** 生成（可复现）；变动须显式 diff（写 `baselineChangeNote`） |

**S3 §8.1 紧界（3 条）**：

| # | 断言 | S14 怎么跑 |
|---|---|---|
| **S3-A06** | 定理界 `ΣE ∈ [0.60W, 1.25W]`、`E_attr ≤ 1.25 S_attr`、`ΣE ≤ 1.25W` — **硬断言** | 全集合，0 违反 |
| **S3-A07** | 紧界回归：5 属性（7,544,865）min `0.625`（`[火1][金1][木3][土3][水3][火1]`）、max `1.2292`（`[火1][火3][土3][金3][水2]`）、均值 `1.0219 ± 0.002`、中位 `1.0278`、`<0.85` `5.84% ± 0.5pp`；6 属性（22,132,782）均值 `1.0146`、中位 `1.0227`、`<0.85` `3.99%` | 只回归：逐值比对，容差内通过 |
| **S3-A08** | 排列差：定理下界 `≥ 0.48`；穷举最小 `0.5111`（5 属性）/ `0.5085`（6 属性）；**禁把 `≥ 0.70` 写硬断言** | 静态 lint：断言表不得出现 `0.70` 门槛 |

**S5 §8.4（e1–e6，6 条）**：

| # | 断言 | S14 怎么跑 |
|---|---|---|
| e1 | 穷举 5 属性 + 6 属性 → `miss == []`、`entries` 与 `form` 逐字段对账 | `ENUM_5ATTR_15` + `ENUM_6ATTR_18`（+ MVP 集） |
| e2 | `textLint()` 0 error（146 / 189 宿量、无野键、占位符、禁用词、长度） | 单次（与 set 无关） |
| e3 | 47 条 `params` 四要素齐全（`TECH_VOID` 豁免已关闭：v0.3 已落 2 字段） | 单次 |
| e4 | `verifyName` / `verifyNameEn` 全过、`nameEn ≤ 28` | 全集合 |
| e5 | 反查表 10 行 ↔ 47 条中 `CLASH_*` / `GEN_*` 的 `name` 双射 | 单次 |
| e6 | 枚举锁：`scope=V1` 的 5 条在 MVP 构建下永不出现于 `entries` | 单次（MVP scope 扫描） |

**S6 §8.4（X1–X6）**、**S7 §8.4（X1–X6）**、**S8 §8.4（X1–X5）**：各 6 / 6 / 5 条，口径照原 GDD（不重述、只登记「在哪跑」）：

| 组 | 条数 | 断言 ID 摘要 | 跑法 |
|---|---|---|---|
| **S6** | 6 | X1 千步随机漫游不变量 / X2 缓存无脏读 / X3 调用计数（被拒 op → S2 +0）/ X4 分区完整性 / X5 性能回归（10 万 op P50·P99）/ X6 文本穷举（14 键 × 2 locale） | 抽样 + 专项（S6 §8.4 原文） |
| **S7** | 6 | X1 `scalePpm` 全量（上界 `1500×1800 div 1000 = 2700 → ×1240 div 1000 = 3348` int32 安全）/ X2 七主态分支一一对应 / X3 修饰组合（`shotsTotal ∈ {1,3,9}`、`chainPpm ∈ {1000,400,160}`）/ X4 36 有序对相激标记（每激恰 1 CLASH、每生恰 1 GEN）/ X5 含 `LAW_FIRE` 线 `pool == Σ hit` / X6 10⁵ 步 op 不变量 | X1 在 `ENUM_MVP_11` 全量；其余专项 |
| **S8** | 5 | X1 `entropyDelta ∈ [0,30]`、`delta > 0 ⇔ chargeModPct == −30`、`delta == ceil(30·A虚/T)` / X2 10⁵ 步熵不变量 / X3 120,000 点因子（均值 1000.10 ± 5、端点 600/1400 各 144/132 次）/ X4 `virtualSeedFor` 性质 / X5 1.0 逆法组合穷举 | X1 在 4 集全量；其余专项 |

> **合计**：8 + 3 + 6 + 6 + 6 + 5 = **34 条**；加 S14 自有 **12 条**（§8.1）→ **46 条**。全部走同一 `AssertResult` 结构：`{ assertionId, setId, scope, n, passed, failed, firstFailure{ ordinal, tokenStr, expected, actual }, skipped?, reason? }`。

### 4.4 规范化字节流与哈希

**三步**（纯整数 / 无浮点 / 无 `Dictionary` 遍历序依赖）：

1. **有序 token 串**（人读定位用）：`tokenStr(line) = "[" + 名 + 权 + "]" ...`，修饰写作 `[裂]`（无权重）；`tokenStr` 只用于定位与日志，**不参与哈希**（名字多语言风险，见附录 C-9）。
2. **规范化字节流** `canonicalBytes(line)`：按**爻位**顺序写定长记录，每条 = `u16 attrIdx` `u8 weight` `u8 modCount` `u8[modCount] modifierIdx`（升序），线末 `0xFF` 分隔；整集 = 线按 **`(len, ordinal)` 全序** 拼；**长度 = Σ(4 + modCount) + 1 每条**。字节流不依赖 locale / 名字 / 字典顺序。
   - **`attrIdx` 编号来源（v0.2 注 · 2026-12-30 定案）**：取 **S1 §3.1 属性表序号（唯一定义处）：木 `0` / 火 `1` / 土 `2` / 金 `3` / 水 `4` / 虚 `5`**。早期 `spike5_enumerator` 自取「火0 金1 木2 土3 水4 虚5」，与本条不符 → **编号切换时必须重算 `enumDigest` 并同步 CI 基线**（切换前两者不可跨实现比对）；S2/S5/S7 一律按 S1 §3.1 顺序取 `attrIdx`。
3. **摘要** `digest = sha256(canonicalBytes) → hex64`；另有 **断言结果 digest**（`assertSig`）= `sha256( 按 (assertionId, setId, ordinal) 全序 的 "id:pass/fail;" 串 )`，用于 A11 的「两次运行 byte-equal」。

| 对象 | 摘要 | 用途 |
|---|---|---|
| 枚举集 | `enumDigest[setId]` | A01：4 集规模 + digest 稳定；缓存键 |
| 断言结果 | `assertSig` | A11：重跑一致；PR 比对 |
| 锚点表 | `anchorsVersionHash`（= sha256(AnchorTable 去本字段的 canonical JSON)） | 进报告 / 存档 / 篆码；A11 / B-02 |
| 覆盖文件 | `overridesHash` | 报告头；标定态一致性 |
| 上游规则数据 | `upstreamHash`（运行前后各算一次） | A12 只读护栏；不一致 → `UPSTREAM_MUTATED` |

- **缓存**：`res://.cache/balance/{setId}.{enumDigest}.bin`（只存字节流，**不存结果**；结果每次重算，避免「缓存脏读」）；缓存命中条件 = `enumDigest` 相同且 `schemaVersion` 相同；缓存**可删**，删后重建必然同 digest（A11）。
- **不许**：`Dictionary` 遍历决定字节序、locale 排序、浮点序列化、`rand()` 生成序。遍历起点测试（`[5,4,3,2,1,0]` 属性序）结果必须 byte-equal（照 S3 §9.2 答复口径并入 A11）。

### 4.5 失败定位格式

```
FAIL { assertionId } set={ setId } scope={ scope } ordinal={ n } line="{ tokenStr }"
     expected={ … } actual={ … } replay="--set {setId} --assert {assertionId} --ordinal {n}"
```

- `ordinal` = 该线在**全序（线长升序、同长按字典序）**中的 0 基下标；给定 `(setId, ordinal)` 可由 `decodeOrdinal` 重建 `tokenStr`（双向）。**只报第一条失败**（`firstFailure`），`failed` 计数照跑完。
- 多失败时报告 `topViolations[]` 记前 20（按 `severity` → `|dev|` → `kind` → `rowIndex`）。
- `expected/actual` 一律**同量纲**打印（`E100` 打印 `e100`；`p` 打 `x‰`；`µSU/念` 打 0.001 精度整数；`‰` 与 `pp` 分开标）。

### 4.6 模拟器（`Simulation`，**1.0 / P1 为主**）

| 项 | 规格 |
|---|---|
| **构筑分布生成** | ① `UNIFORM_RANDOM`：按 S1 爻符表均匀抽符号、均匀抽线长 1..6（固定 `simSeed` 的 `mix32` 流，**不用 `rand()`**）；② `TYPICAL_LIB`：人工维护的典型构筑库（`res://data/balance/typical_builds.tres`，`[初始锚点·待试玩标定]`，MVP 起 ≥ 24 条：6 家族 × 4 势）；③ `MANUAL`：手选 `tokens[]` |
| **施放（只读驱动）** | 每样本：`validateLine → adjacencyOf → resolveRatio → compileSegments → resolveFormView` → `beginCast(request, stubWorld, 0)` → `tick(rt, 20 ms)` 直到 `DONE` → `finishCast` → `CastResult`（`SIM_STEP_MS` = S7 常量，只读） |
| **桩世界 `stubWorld`** | 1 个木桩目标（`hp = TTK_PROXY_HP_MILLISU`、0 抗性、0 护体、固定命中点、`GROUND_RING` 可用）；**只用 S7 §4.9 的 `CombatWorld` 抽象**（不锁物理）；木桩不反击、不退场 |
| **每局（run）口径** | 每样本按 `SIM_RUN_DEFAULT`（10 房 × 3 层）循环施放，房间切换调 S8 `onRoomClear` / `onLayerStart` 只读；`entropy` 用 S8 纯函数演算（**不写 `RunState` 实体**，只在本地 `RunState` 副本上调） |

**输出指标（10 项）**：

| # | 指标 | 式 / 口径 | 用途 |
|---|---|---|---|
| 1 | `perPointMicroSU`（每家族 × 势） | §3.2 | 量锚 ±20% |
| 2 | `dpsProxyMilliSUPerSec` | `expectedOutputMilliSU × 1000 div cycleMs`，`cycleMs = finalCooldownMs + overloadStunMs`（只读 S2/S1 字段；`max(durationMs, …)` 不另算） | 强度代理 |
| 3 | `ttkProxyMs` | `TTK_PROXY_HP_MILLISU × 1000 div max(1, dpsProxyMilliSUPerSec)` | 击杀时间代理（HP 由 **S9**） |
| 4 | `tierSharePpm[9]` | 每次施放各档计数 ÷ 施放数 | 形锚 ② |
| 5 | `formNameCoveragePpm` | 唯一 `spellName` 数 ÷ 施放数（×1000） | 形锚 ⑩ |
| 6 | `virtualVisibleRatePpm` / `inverseLawPresentRatePpm` | 含 `virtualVisible` / `inverseLaws != []` 的施放占比 | 形锚 ⑤⑥ |
| 7 | `avgEntropyDeltaPpm` / `distortRatePerRoomPpm` / `avgDistortsPerRun` | `entropyDelta` 均值；`distortCount ÷ 房数`；每局失真次数 | 形锚 ⑨；S8 / S9 参考 |
| 8 | `warnRatePpm{red, yellow, info}` / `cliffDropRatePpm` | `warnings[]` 按 `level` 计数 ÷ 施放数 | 形锚 ⑦⑧ |
| 9 | `buildTimeMs`（均值 / P99） | 单次「读入 tokens → 可释放」的耗时（工程计时，纯整数 µs 累计） | P6 预算回归 |
| 10 | `budgetActualPpm[10]` | 按通道归因的贡献份额（只读通道表），对 §3.4 ① | 预算反查 |

- **样本量与置信区间**：`SIM_SAMPLE_N_MIN = 10,000`（比例类 pp 半宽 ≤ ±1.0pp 量级）、`SIM_SAMPLE_N_TYPICAL = 100,000`，**均 `[初始锚点·待试玩标定]`**；**不跑浮点 CI**——需要区间时用整数表或直接按「样本量门槛 + 定点偏差」判（样本不足 → 该行 `SKIPPED` → 软门破 → `CONCERNS`，B-06）。
- **与效果数值表一致性**：模拟器**零数值字面量**——所有 `params` 值经 `FormView.entries[].params`（S5）读，节奏/命中常量经 S7 §3.9/§8.3 的 `.tres` 读；改 `params` → 模拟器结果变、`segScales` 不变（I7）。静态 lint：`Simulation` 源码不得出现 3 位以上整数字面量（白名单 = 0/1/2/1000 等）。
- **不驱动实时**：模拟器**不**进玩家循环、**不**读输入、**不**写 `CastRuntime`（`beginCast` 后即丢，`finishCast` 只取 `CastResult`）。

### 4.7 健康度门限（硬 / 软）与 `PASS / CONCERNS / FAIL`

| 门 | # | 条件 | 破 → |
|---|---|---|---|
| **硬** | H1 | **穷举断言 0 失败**（该模式跑的 34 条中所有已启用项；`skipped` 不算失败） | FAIL |
| **硬** | H2 | **量锚判定行全部 `|dev| ≤ 200‰`**（`5·abs(numSum − A·denSum) ≤ A·denSum`） | FAIL |
| **硬** | H3 | **规则不变式**：`upstreamHash` 前后不变（R1）；`overrides` 值域合法（R3）；`budget` 份额合计 = 1000 且单效果 ≤ 上限 | FAIL |
| **硬** | H4 | **哈希一致**：`anchorsVersionHash` 自校验通过；`overridesHash` 匹配（B-02） | FAIL |
| **硬** | H5 | **标定门（仅 `--release`）**：`calibrationState == FROZEN && placeholderCount == 0 && pendingFamilies == []`；**`dev` 模式下 H5 记 `SOFT`（破 → CONCERNS）** | FAIL（release） |
| **硬** | H6 | **锚点完整**：`quant.rows` 4 行 + `familyRows` 6 行 + `exceptionRows` 4 行齐备（缺 → `ANCHOR_MISSING`，不默认 0） | FAIL |
| **软** | S1 | **形锚偏差**：任一 `|actual − target| > tol`（`source = PROPOSAL` 的字段） | CONCERNS |
| **软** | S2 | **基线 diff**：`source = BASELINE` 的字段变了且无 `baselineChangeNote` | CONCERNS |
| **软** | S3 | **样本量**：判定行 `n < minSamplesPerRow` 或 `sampleN == 0` → `SKIPPED` | CONCERNS |
| **软** | S4 | **性能预算**：任一 `elapsedMs > CI_BUDGET_MS[setId] × 120 div 100` | CONCERNS |
| **软** | S5 | **`dev` 模式的占位门**：`placeholderCount > 0` 或 `state != FROZEN`（同 H5 条件） | CONCERNS |
| **软** | S6 | 预算实测份额超上限（`budgetActualPpm > cap`） | CONCERNS |

**判定算法（§5.7）**：任一硬门破 → `FAIL`；硬门全过且软门全过 → `PASS`；硬门全过且有软门破 → `CONCERNS`。

| 场景样例 | 期望 |
|---|---|
| `mvp` 模式，34 条（启用项）全过，量锚在带内，`state = PLAYTEST`、`placeholderCount = 0` | **PASS**（软件门全过） |
| 同上但 `placeholderCount = 47`（未标定） | `dev` → **CONCERNS**；`--release` → **FAIL**（H5） |
| 某家族量锚 `dev = +23.1%` | **FAIL**（H2） |
| 断言 E5 失败 1 条 | **FAIL**（H1） |
| 锚点表被手改（hash 不匹配） | **FAIL**（H4） |
| 样本量不足（`n = 0`）导致形锚跳过 | **CONCERNS**（S3） |
| `upstreamHash` 变了（有人在 S14 里改写了 `.tres`） | **FAIL**（H3 / `UPSTREAM_MUTATED`） |

### 4.8 数值标定顺序与共识（**47 → 9 → 11**）

**顺序（严格，后一段依赖前一段冻结）**：

| 阶段 | 对象 | 项数 | owner（数据） | 读取方 | 初始值方向（**高风险先低后高**） | 改后必重跑 |
|---|---|---|---|---|---|---|
| **①** | **S5 §8.3 / §4.7.7 的 47 条 `params`** | **47**（37 条自带数值 + 10 条合体 50/50 确认） | **S14**（值）；S5 持 schema | **S7**（`params`）、S14 | **伤害/量级类先取区间下端（先低后高）**；家族等期望对齐 §3.2 `familyPpm` | S5 e1–e6 + S7 X1–X6 + 量锚 A08 |
| **②** | **S7 §8.3 的 9 项**（`SEG_GAP_MS` / `SPLIT_FAN_MILLIRAD` / `SHOT_SPEED_CELLS_PER_S` / `SPLIT_STACK_MAX_SHOTS` / `PAN_WHEEL_CYCLE` / `PAN_WHEEL_TICK_MILLISU` / `PAN_WHEEL_RADIUS_TENTHS` / `BARE_HIT_MILLISU` / **`UNMAKE_HIT_MILLISU` = fallback，不再单独标定**） | **9（实标 8）** | **S14**（值）；S7 持常量 | **S7** | 节奏类中值起步；**`SPLIT_STACK_MAX_SHOTS` 先低后高**（防爆量） | S7 X1–X3 + X6 + S6 X5（性能） |
| **③** | **S8 §8.3（v0.2）的 11 项**（第 11 项已由 S9 回填；S14 实标 10 项）（`ENTROPY_ROOM_CLEAR` / `ENTROPY_LAYER_START` / `DISTORT_SELF_DMG_PCT_MVP` / `_V1` / `DISTORT_DISORDER_MS` / `DISTORT_TURBULENCE_MS` / `DISTORT_ENEMY_BUFF_MS` / `QUENCH_VENT` / `VIRTUAL_FACTOR_MIN·MAX` / 1.0 策略项（`DISTORT_NO_REPEAT` / `QUENCH_STACK_CAP`） / **`DISTORT_SELF_DMG_BASIS` → S9**） | **11（S14 标 10 + 交 S9 1）** | **S14**（值）；S8 持常量；**第 11 项 S9** | **S8** | **惩罚类先低后高**（自伤 8%→…、泄熵先大后小：先易后难） | S8 X1–X5 + 熵累积指标 |
| **附** | **S4 `MOD_QUENCH.cost`**（V1） | 1 | **S4 / S14** | S1 / S4 | 先高后低（先贵，防滥用） | S4 断言 + §4.6 预算表 |

- **`UNMAKE_HIT_MILLISU` 不再单独标定**：S7 v0.2 起 `TECH_VOID` 真值读 `S5.TECH_VOID.params.hitBaseMilliSU`（= 1000，S5 v0.3 §4.7.7），`UNMAKE_HIT_MILLISU` 仅缺键 fallback → 本表第 ② 阶段实标 8 项（S7 §8.3 第 9 行原话照录）。
- **`DISTORT_SELF_DMG_BASIS`（第 11 项）已交付（v0.2 / AR-003 R-11）**：基数 = **最大生命**（`MAX_HP_PCT`）、**不致死**（`LETHAL = false`）、**护体先吸收**，由 **S9 v0.1 §4.4 / §4.10** 定、**CN-002 v2.5 §4.4** 回写、**S8 v0.2 §8.3 第 11 项**标「已回填」；S8 只传 `amount = 8 / 15`、`ms = 0`。**S14 ③ 实标 10 项**，第 11 项不再进 `pendingFamilies`（C-2 已关闭）。
- **单源约束（S7-A18）**：**S5 改数 → S7 的 `segScales` 不变、`hit` 变**；`params` 是效果数值唯一源（I6/I7）。S14 **只改 S5 `params` 的值**、不改键、不改 S7 常量表（除阶段 ② 自持项）。
- **改数流程**：`authoring --set formId.field=value` → 重算 `overridesHash` / `anchorsVersionHash` → 自动跑 `anchor` + `mvp` 套 → 报告 diff 追加到 `calibrationLog[]` → `state` 才允许 `→ PLAYTEST`；**回滚** = `overrides` 复原 + hash 重算（`reopen` 需 `reason`）。
- **任一数改动后的必跑清单**（写进报告 `verdictReasons`）：凡改 S5 / S7 / S8 任一值 → 至少 `anchor` + `mvp` 两套；改 S5 → 另加 `e1` 与 S7 X1；改 S7 常量 → 另加 S6 X5（性能）；改 S8 → 另加 S8 X2/X3。

---

## 5. 算法与流程（伪代码，全整数）

### 5.1 `generateEnumerationSet(setId, scope)`（生成 + 计数）

```
fn enumerate(setId) -> tokens[]:
  symbols = S1.runeCatalog 中该 set 的 (attrIdx, weight) 列表（排序：attrIdx 升序，weight 升序）
  out = []
  for L in 1..6:
    dfs(pos=0, cost=0, buf=[]):
      if pos == L: if cost <= 12: out.append(buf.copy()); return
      for (a,w) in symbols:
        if cost + w <= 12:            # 剪枝：超 12 不再展开
          buf.push({a, w, mods: []}); dfs(pos+1, cost+w, buf); buf.pop()
  assert out.size == EXPECTED_N[setId]          # 1,224,561 / 7,544,865 / 11,102,666 / 22,132,782
  return out                                     # 顺序即 ordinal（线长升序 → 字典序，全序）
```

- **计数断言**：`n(1..6)` 逐项比对 §4.2 表（`11/121/1331/14641/137926/1070531` 等）；不符 → `FAIL(ENUM_COUNT)`。
- **修饰不进枚举**：枚举线**只含元素爻**（无修饰）——修饰不存在于「加修饰前」的合法线集合里；修饰变体由 S6 / S7 的 X 系与 §3.4 ② 单独抽样（`[裂]` 等）。
- 复杂度：`O(n)`，`n ≤ 22,132,782`；内存用**流式生成**（`for` 回调），不一次物化 22M 条（预算见 §5.8）。

### 5.2 `canonicalBytes(tokens)` 与 `digestOf`

```
fn canonicalBytes(line) -> PackedByteArray:
  b = PackedByteArray()
  for t in line.tokens:
    b.append_u16(t.attrIdx); b.append_u8(t.w)
    mods = t.mods.sorted(by=modifierIdx)         # 升序全序
    b.append_u8(mods.size()); for m in mods: b.append_u8(m.idx)
  b.append_u8(0xFF)                              # 线分隔
  return b

fn enumDigest(setId) -> String:
  h = SHA256.new()
  for line in enumerateStream(setId):            # 顺序 = ordinal 全序
    h.update(canonicalBytes(line))
  return h.hex()                                  # 64 hex 小写
  # 缓存：res://.cache/balance/{setId}.{digest}.bin；命中条件 digest 一致 + schemaVersion 一致
```

### 5.3 `runAssertions`（跑一条断言 / 一套）

```
fn validateSet(setId, scope, ids) -> AssertResult[]:
  res = {}
  for id in ids: res[id] = {passed:0, failed:0, firstFailure:null}
  for line in enumerateStream(setId):                       # ordinal 递增
    r = facade.resolveRatio(facade.adjacencyOf(line), line, scope)   # 只读；含 S4 compileSegments
    v = facade.resolveFormView(r, "zh", scope)                       # 只读
    for id in ids:
      if not CHECK[id](line, r, v, ctx):                    # 每条断言一个纯谓词
        res[id].failed += 1
        if res[id].firstFailure == null:
          res[id].firstFailure = {ordinal, tokenStr(line), expected: EXP[id], actual: ACT[id]}
  return res
```

- `CHECK[id]` 一律**先断言再计数**（不求值顺序影响）；`ctx` 只含只读常量与 `before/after`（E6 的变异邻域）。
- **E6 变异邻域**（不做笛卡尔积）：对每条线只生成 ≤ 12 个单步变异（删 1 爻 / 加 1 爻 / 改 1 权重 / 加修饰 / 删修饰）；E6 在「变异对样本」上检查 `rank` 与黄标规则，**不遍历 `(before, after)` 全组合**（S2 §8.5 E6 明文）。
- **E8 基线**：固定 `simSeed = E8_SEED`（字面常量 `[占位]`，锁定后不改）生成 10 万随机合法线（拒采法：随机抽符号 + 线长直到 `validateLine` 通过且 `Σw ≤ 12`）→ 统计 → 与锚形基线比对；`diff` 需 `baselineChangeNote`。

### 5.4 `checkAnchor(casts, table)`（±20% 判定）

```
fn checkAnchor(rows) -> AnchorRow[]:
  for row in table.quant.判定行 + 回归行:
    numSum = 0 (int64); denSum = 0 (int64); n = 0
    for c in casts where row.match(c):                   # match: scale==row.scale && family==row.family
      if not c.included: continue                        # D-1：无修饰且 mainState 在判定集
      numSum += (c.damageMilliSU + c.dotMilliSU + c.backfireMilliSU) * 1000  # 单位 µSU
      denSum += c.totalCost; n += 1
    if n == 0: row.verdict = SKIPPED (SOFT, 样本=0 → B-06)
    if denSum <= 0: row.verdict = FAIL(DIV0_GUARD)       # B-09，不抛异常
    A = row.anchorMicroSU
    dev = 5 * abs(numSum - A*denSum) > A*denSum          # int64 交叉乘
    row.withinTol = not dev
    row.deviationPpm = ((numSum div denSum) - A) * 1000 div A          # 仅显示；mean 与 A 同为 µSU（DEF-01 修正）
    row.informationalOnly = not row.判定行
```

- 单条入参 `totalCost == 0` / `denSum == 0` **不可能**在合法枚举里出现（S1 `validateLine` 已拒）→ 只作守卫（B-09）。
- **溢出**：`numSum` 上界 ≈ 3×10⁴ mSU × 1000 × 10⁶ 样本 → 用 **int64**；`A × denSum ≤ 14.4×10⁶ × 12 × 10⁶ = 1.7×10¹⁴` 在 int64 内（B-10）。

### 5.5 `simulate`（1.0）

```
fn runCast(tokens, scope, simSeed) -> CastResult:
  line = S1.validateLine(tokens)                # 合法
  adj  = S3.adjacencyOf(line)
  rs   = S2.resolveRatio(adj, line, scope)
  rs.segments = S4.compileSegments(rs, adj)     # façade 回填
  fv   = S5.resolveFormView(rs, "zh", scope)
  w    = stubWorld(TTK_PROXY_HP_MILLISU)        # 木桩：0 抗性 / 0 护体 / 固定点
  rt   = S7.beginCast(castRequestOf(rs, tokens), w, 0)
  while rt.phase != DONE: S7.tick(rt, 20, w)    # SIM_STEP_MS 只读
  return S7.finishCast(rt)                      # 只取 CastResult，不写回

fn simulate(mode, n, simSeed) -> Metrics:
  builds = generateBuilds(mode, n, simSeed)     # UNIFORM_RANDOM 用 mix32 流
  casts  = [runCast(b, scope, simSeed) for b in builds]
  return aggregate(casts, metrics = 1..10)      # 全整数：µSU / ‰ / 0.1pp
```

### 5.6 `judge(report)`（门限判定）

```
fn judge(report, mode) -> verdict:
  hard = [H1 assertFailed==0, H2 allAnchorWithinTol, H3 invariants, H4 hashOk,
          H6 anchorComplete] + (mode==RELEASE ? [H5 calibrated] : [])
  soft = [S1 shapeDrift, S2 baselineDiff, S3 sampleOk, S4 perfOk,
          S5 (mode==DEV ? calibrated : true), S6 budgetCaps]
  if any(!g for g in hard): return FAIL      (verdictReasons = 破的硬门)
  if any(!g for g in soft): return CONCERNS
  return PASS
```

### 5.7 `topViolations` 排序（全序，确定性）

`sortKey(v) = (severity==HARD ? 0 : 1, −abs(deviationPpm or devTenthsPp), kindIdx, rowIndex)` → 取前 20；无 `dev` 的项用 `0`。**禁止**用 `Dictionary` 遍历序 / `sort_custom` 稳定性（照 S3 §9.2 口径：键含唯一 `rowIndex` → 全序）。

### 5.8 复杂度与预算

| 套 | 条数 | 单条成本 | 预算 `[占位·待工程实测]` | 备注 |
|---|---|---|---|---|
| `ENUM_MVP_11` | 1,224,561 | 解析一次 + 若干纯谓词 | ≤ 60 s（8 核） | 默认 CI 门 |
| `ENUM_5ATTR_15` | 7,544,865 | 同上 | ≤ 4 min | 5 属性紧界 |
| `ENUM_V1W2_16` | 11,102,666 | 同上 + 5 条逆法 | ≤ 6 min | 1.0 |
| `ENUM_6ATTR_18` | 22,132,782 | 同上 | ≤ 12 min | 6 属性（只 `full`） |
| `sim`（1.0） | 10⁴–10⁵ 施放 | `tick` 到 `DONE`（≤ 6 s 战斗内时） | ≤ 5 min | headless |
| 内存 | — | 流式，不物化全集 | ≤ 512 MB | 字节流只在 digest 时流式喂 hash |

---

## 6. 边界情形（B-01..B-16）

| # | 情形 | 结果 |
|---|---|---|
| **B-01** | **MVP 集与全量集结果不同**（如 `PURE_PAN`：MVP 0 例 / 1.0w2 990 例；`VOID_MAIN` / 并主 只在不同权重集出现） | 报告**必须**标 `setId + scope`；锚点 / 统计**不得跨集比对**（不同 `setId` 的 `perPointMicroSU` 各自对各自集合的锚）；跨集比较 → `FAIL(WRONG_SET)`（结构校验：`assertion.setId == report.setId`） |
| **B-02** | **哈希碰撞 / 版本漂移**（锚点表被手改 / 覆盖文件被改 / `schemaVersion` 变） | `anchorsVersionHash` 自校验失败 → `FAIL(HASH_MISMATCH)`；warn 列出 diff 字段；**不自动重算**（须走 `authoring`） |
| **B-03** | **锚点缺失**（`quant.rows` 缺 势 行 / `familyRows` 缺家族 / `tolPpm` 缺） | `FAIL(ANCHOR_MISSING)`，列 `missingKeys[]`；**不默认 0**、不跳门 |
| **B-04** | **`params` 未知键 / MVP 条目含 V1 键 / 缺键** | `lintParams` 报 `PARAM_LINT` → 硬门 H3 破（`FAIL`）；键表只读 S5 §3.1.1（S5-A16/A17 同表）；`overrides` 出现未知 `formId` / 未知字段 → 同 |
| **B-05** | **超时**（`elapsedMs > CI_BUDGET_MS` 的硬上限，或进程被外部 `kill`） | `verdict = FAIL(TIMEOUT)`（**不判 PASS**）；已完成的断言结果**保留**并写 `partial = true`；下轮可续跑（按 `setId + ordinal` 断点，结果不缓存） |
| **B-06** | **0 样本**（`n == 0` / `denSum == 0` / 该家族无样本） | 该行 `SKIPPED`（**不计失败**）；软门 S3 破 → `CONCERNS`；`deviationPpm = null`（不打印 0 冒充） |
| **B-07** | **全虚边界**（`VOID_ONLY`） | 量锚**不入判定**（回归行）；锚点注 ③：冷却随 `totalCost` 变——9 念 **1575**、12 念 **2700**；`entropyDelta = 30`、`chargeModPct = −30`、`args[2] = "—"`（S2 v0.5）；S14 只读 |
| **B-08** | **纯泛边界**（`PURE_PAN`） | 无术式 → 量锚**豁免**（`technique == null` 不入判定）；锚点注 ①：MVP 0 例（1,224,561 条空跑通过）/ 1.0w2 990 例；夹具 `S6-A18` 保留 |
| **B-09** | **除零 / 非法线混入** | 枚举只产生 S1 通过的线 → `totalCost ≥ 1`、`T ≥ 100`；若仍出现 `denSum == 0` → `FAIL(DIV0_GUARD)`（**不抛**、不静默）；非法样本表只验 S1 拒绝 |
| **B-10** | **整数溢出** | 聚合用 **int64**；已知上界：`A·denSum ≤ 14.4×10⁶ × 12 × 10⁶ ≈ 1.7×10¹⁴`、`5×|Δ| ≈ 8.6×10¹⁴` → int64 内；S7 X1 的 `scalePpm` 上界 `3348` 在 int32 内 |
| **B-11** | **浮点污染** | 禁用浮点：均值用 `numSum/denSum` 整数除（带守卫），`deviationPpm` 只显示；`pp` 用 `0.1pp`（tenths）整数；静态 lint 禁 `float` 进入锚点 / 统计路径 |
| **B-12** | **标定态不一致 / 未标定即发布** | `state == PLACEHOLDER` 且 `overrides` 非空 → `FAIL(STATE_INCONSISTENT)`；`--release` 且（`placeholderCount > 0` 或 `state != FROZEN`）→ `FAIL(STATE_GATE)` 并列 `pendingFamilies[]`（`dev` 模式同条件 → `CONCERNS`） |
| **B-13** | **分布退化**（随机生成器返回 0 合法线 / 线长全堆在 6） | `n == 0` → 同 B-06；分布异常（某势占比 0）→ 软门 S3 破；`generateBuilds` 有最大重试次数 `[占位]`，超限 → `FAIL(GEN_DEGENERATE)` |
| **B-14** | **遍历序 / worker 数导致结果不齐** | 字节流与排序键**全序**（`ordinal`、`rowIndex`）；worker 并行时结果按 `(assertionId, ordinal)` 归并 → 与串行 byte-equal（A11）；**禁止** `Dictionary` 序 / 不稳定排序 |
| **B-15** | **带修饰线** | `modifierCost > 0` → `included = false`（D-1）→ 只作 `informationalOnly`；不得据此判违规；`S7` 不因 S14 改变任何 `shotsTotal` / `chainPpm` |
| **B-16** | **上游在跑的过程中被改**（并行 PR 改了 S2 的 `.tres`） | 运行前后 `upstreamHash` 不一致 → `FAIL(UPSTREAM_MUTATED)`，附变化文件清单；**不自动重跑**（由 CI 重触发） |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 约束 |
|---|---|---|
| **S1** | `runeCatalog`（属性 / 权重 / 爻符 ID）、`validateLine`、`totalCost`、`scale.multPpm` | 只读；不调 `validateLine` 之外的重算 |
| **S2** | `resolveRatio`、`MVP_AVAILABLE_LAWS` / `V1_AVAILABLE_LAWS`、阈值 `.tres` | 只读；不复写阈值 / tier / 席位 |
| **S3** | `adjacencyOf`、紧界口径（常量从 `.tres`） | 只读 |
| **S4** | `compileSegments`、`MOD_QUENCH.cost`（待标 1 项） | 只读；不改 `cost` / 目录 |
| **S5** | `FormView.entries[].params`（值 + 键表）、`textLint`、`verifyName` | 只读；`params` 为值唯一源 |
| **S6** | X 系口径（常量只读：`S6_KEY_SET`、性能基线） | 只读；不改配额 |
| **S7** | `beginCast` / `tick` / `finishCast`、`CastResult`、`SIM_STEP_MS` 等常量 | 只读；不写 `CastRuntime` |
| **S8** | `entropyDelta`、`distortInRuns`、`virtualFactorPpm`、`virtualSeedFor` | 只读；不写 `RunState` |
| **索引 v1.3 / v1.4** | 3 条锚点注（§9.1 第 4 项）+ T29/T30 登记 | 只读 |

### 7.2 输出（给谁）

| 输出 | 形态 | 消费者 | 说明 |
|---|---|---|---|
| `AnchorTable` | `res://data/balance/anchors.tres` | 工程 / S9 / S10 / S11 / S12 | 只读加载；含 `anchorsVersionHash` |
| `overrides` | `res://data/balance/overrides.tres` | **S7（经 S5 `params` 取值）**、S14 | 只含**值**；`FormView` 合并时按 `formId.field` 覆写（S5 契约不变） |
| `HealthReport`（md） | `production/reports/balance/<runId>.md` | 人 / PR | 建议路径 |
| `HealthReport`（json） | `production/reports/balance/<runId>.json` | CI / 看板 | 同一 `HealthReport` 序列化 |
| `AssertResult[]` | 内存 → json | CI | `{assertionId, setId, ordinal, tokenStr, expected, actual}` |
| `calibrationLog[]` | 追加进 `anchors.tres`（`notes` / `calibrationLog`） | 审计 | 改数 / reopen 留痕 |

### 7.3 不变量（跨系统）**I1–I12**

| # | 不变量 | 谁验 |
|---|---|---|
| **I1** | **只读**：S14 运行不改变 S1–S8 任何 `ResolvedSpell` / `LineState` / `CastRuntime` / `RunState`；`upstreamHash` 前后相等 | S14-A12 / H3 |
| **I2** | **不重算**：S14 不出现判定式（`tierOf` / `N` 的独立复算**仅**在 E5 对照上下文内，函数名限定 `_verify`） | 架构 lint |
| **I3** | **写出限于** `res://data/balance/` + 报告目录 + `.cache/balance/`；写句柄白名单 | S14-A12 |
| **I4** | **确定性**：同输入同输出（枚举 digest / 断言 / 锚点 / 报告），与 worker 数、遍历起点无关 | S14-A11 |
| **I5** | **枚举完备**：4 集规模精确 = 封闭计数（§4.2），不存在抽样冒充 | S14-A01 |
| **I6** | **单源**：效果数值唯一源 = S5 `params`；S14 覆盖只写值（不改键 / 单位 / 语义） | R3 / S14-A12 / S5-A16 |
| **I7** | **S7-A18**：改 S5 `params` 的值 → `segScales` 不变、`hit` 变（S14 不得要求 S7 改 `segScales` 公式） | 与 S7 联合断言 |
| **I8** | **锚点值域**：`ANCHOR_TOL_PPM = 200` 与 `ANCHOR_BASE_MICROSU = 8,000,000` 是字面规则，**S14 不得自改**（改需 CN-002） | 静态 lint |
| **I9** | **门限单调**：`H1..H6` 全过才可能 `PASS`；任一硬破 → `FAIL`；`CONCERNS` 只从软门来 | S14-A09 |
| **I10** | **占位门**：`--release` 不允许 `placeholderCount > 0` / `state != FROZEN` | S14-A10 |
| **I11** | **报告同源**：`.md` 与 `.json` 来自同一 `HealthReport`；`verdict` / `gates` / `anchors` 两处一致 | 报告 lint（§8.5） |
| **I12** | **锚点注三条**落盘且不被改写（`anchor.purepan` / `anchor.cn7nine` / `anchor.fullvoidcd`） | S14-A12（notes 文本校验） |

### 7.4 性能 / 确定性

- 全整数；`int64` 聚合；均值 / 偏差只显示用除；`mix32` 只用于随机流（S8 §5.3 同款）；
- 流式枚举（不物化 22M）；字节流逐线喂 `SHA256`；
- 并行：按 `lineOrdinal` 分片，结果按 `(assertionId, ordinal)` 归并 → byte-equal；
- 预算见 §5.8；超 1.2× → 软门 S4（`CONCERNS`）；超硬上限 → B-05 `TIMEOUT`；
- 缓存只存字节流（`res://.cache/balance/`），不存断言结果（避免脏读，B-14）。

### 7.5 文件落点建议（**只建议，不强制**）

| 物件 | 建议路径 | 说明 |
|---|---|---|
| 锚点表 | `res://data/balance/anchors.tres` | 手改会被 H4 抓；只经 authoring 写 |
| 覆盖文件 | `res://data/balance/overrides.tres` | `{ formId: { field: value } }` |
| 典型构筑库 | `res://data/balance/typical_builds.tres` | `TYPICAL_LIB`（1.0） |
| 校验器 / 模拟器 | `res://src/tools/balance/{validator.gd, simulation.gd, anchor_check.gd}` | 纯 `RefCounted` / 纯函数；不 `extends Node` |
| authoring（唯一写者） | `res://src/tools/balance/authoring.gd` | CLI `--calibrate init/playtest/freeze/reopen` |
| CI 入口 | `res://tests/balance/run_balance.gd`（`--suite mvp|full|anchor|sim`） | 返回码 = `PASS 0 / CONCERNS 0 / FAIL 1` |
| 报告 | `production/reports/balance/<runId>.{md,json}` | CI 产物 / 归档 |
| 缓存 | `res://.cache/balance/` | 可删 |

### 7.6 接口清单（与下游 / CI）

| 对象 | 接口 | 备注 |
|---|---|---|
| **CI** | `run_balance --suite mvp --mode dev` / `--mode release` | 退出码 + JSON |
| **工程（数据加载）** | 启动时加载 `anchors.tres` + `overrides.tres`（只读）；`overrides` 在 `FormView` 合并阶段应用 | S5 `FormView` 契约不变 |
| **S9 / S10** | 只读 `quant` / `shape` 的基线行（目标 DPS / TTK 代理 / 熵累积） | **S14 不给曲线**；`TTK_PROXY_HP_MILLISU` 由 S9 填 |
| **S11** | 只读 `formNameCoveragePpm` 等基线 | 不定义解锁价 |
| **S12 / S13** | 读 `anchorsVersionHash`（入篆码 / 存档版本） | 不写 S14 数据 |

---

## 8. 验收标准（可自动化）

### 8.1 断言清单（**12 条** `S14-A01..A12`）

| ID | 断言 | 类型 |
|---|---|---|
| **S14-A01** | **集合规模与哈希**：4 套枚举集规模**精确** = `1,224,561 / 7,544,865 / 11,102,666 / 22,132,782` 且按线长拆分 = §4.2 表（`11/121/1331/14641/137926/1070531` 等）；`enumDigest` 在两次运行（1 vs 8 worker、遍历起点 `[0..5]` vs `[5..0]`）相等；缓存删除后重建同 digest | 穷举 |
| **S14-A02** | **S2 E1–E8 全过**：8 条按 §4.2 矩阵在 4 集上跑，`failed == 0`；E5 分 scope 两套断言各按对应集合；E6 仅单步变异邻域（无笛卡尔积）；E8 基线（10 万随机线、分 5/6 属性）逐值对账，变动须有 `baselineChangeNote` | 穷举 / 回归 |
| **S14-A03** | **S3 紧界**：S3-A06 全集合 0 违反；S3-A07 逐值复现（5 属性 min `0.625` 例 `[火1][金1][木3][土3][水3][火1]`、max `1.2292` 例 `[火1][火3][土3][金3][水2]`、均值 `1.0219 ± 0.002`、中位 `1.0278`、`<0.85` `5.84% ± 0.5pp`；6 属性 `1.0146 / 1.0227 / 3.99%`）；S3-A08 穷举最小 `0.5111` / `0.5085` + 下界 `0.48` + **静态 lint 禁 `0.70` 写硬门槛** | 穷举 / 回归 |
| **S14-A04** | **S5 e1–e6 全过**：e1（5+6 属性）`miss == []`；e2 `textLint` 0 error；e3 47 条四要素；e4 名重建全过 `nameEn ≤ 28`；e5 反查 10 行双射；e6 V1 5 条 MVP 构建下永不出现 | 穷举 |
| **S14-A05** | **S6 X1–X6 全过**（抽样集）：千步漫游 / 缓存无脏读 / 调用计数（被拒 op → S2 +0）/ 分区完整性 / 性能回归 / 文本穷举（14 键 × 2 locale） | 抽样 |
| **S14-A06** | **S7 X1–X6 全过**：X1 在 `ENUM_MVP_11` 全量（`scalePpm` 上界 `3348` int32 安全）/ X2 七主态一一对应 / X3 `shotsTotal ∈ {1,3,9}`、`chainPpm ∈ {1000,400,160}` / X4 36 有序对相激 / X5 含 `LAW_FIRE` 线 `pool == Σ hit` / X6 10⁵ 步 | 穷举 / 回归 |
| **S14-A07** | **S8 X1–X5 全过**：X1 4 集全量（`delta ∈ [0,30]`、`delta > 0 ⇔ chargeModPct == −30`、`delta == ceil(30·A虚/T)`）/ X2 10⁵ 步 / X3 120,000 点（均值 `1000.10 ± 5`、端点 600/1400 各 144/132）/ X4 `virtualSeedFor` / X5 1.0 逆法组合 | 穷举 / 回归 |
| **S14-A08** | **锚点 ±20% 判定正确**：给定 `A = 8,000,000`、`den = 1`（或 `num/den` 聚合）——① `measured = 8,000,000`（dev 0）→ 带内；② `max = 9,600,000`（+20.0%）→ 带内（`>` 才违规）；③ `9,608,000`（+20.1%）→ 违规；④ `6,392,000`（−20.1%）→ 违规；⑤ 锚点行缺失 → `ANCHOR_MISSING` 且**不经判定**（H6）；⑥ `n == 0` → `SKIPPED` 不计失败 | 用例 |
| **S14-A09** | **报告判定正确**：硬门全过 + 软门全过 → `PASS`；硬门全过 + 软门 1 破（形锚超容差）→ `CONCERNS`；硬门 1 破（量锚 +23.1%）→ `FAIL`；同一份报告 `dev` vs `release` 因 H5 结论不同（`CONCERNS` vs `FAIL`）；`topViolations` 排序为 `(severity, −|dev|, kind, rowIndex)` 全序 | 用例 |
| **S14-A10** | **占位门**：`--mode release` 且 `placeholderCount > 0` 或 `state != FROZEN` → `FAIL(STATE_GATE)` 且输出 `pendingFamilies[]`、`pendingKeys[]`（MVP 至少含 S5 的 47 条未标定项；1.0 另含 S7 8 项 + S8 10 项 + S4 1 项）；`placeholderCount == 0 && state == FROZEN` → 可 `PASS`；**不允许「未标定即发布」** | 用例 |
| **S14-A11** | **确定性**：同 `overridesHash` + `simSeed` + `setId` 两次完整运行 → `enumDigest`、`assertSig`、`anchors[]`、报告 JSON 逐字节相等；worker 1 vs 8、属性遍历起点正/反序结果相等；`simSeed` 变 → 仅 `E8` 基线/模拟指标变、断言结论不变（`E8` 以 `E8_SEED` 固定） | 回归 |
| **S14-A12** | **只读**：运行前后 S1–S8 的 `.tres` 与源码 `sha256` 不变（`upstreamHash` 相等）；调用白名单只出现 façade 纯函数 + S8 纯函数；写句柄只出现 `res://data/balance/`、报告目录、`.cache/balance/`；`notes[]` 三条锚点注在（I12）；`S14` 源码无判定式 / 无阈值字面量 | 架构 lint |

### 8.2 可执行用例（`P01–P16`）

| # | 输入 | 期望指标 / 判定 |
|---|---|---|
| **P01** | 生成 `ENUM_MVP_11` | `n = 1,224,561`；按线长 `11 / 121 / 1,331 / 14,641 / 137,926 / 1,070,531`；抽查逆燃线（Ex7）`backfireMilliSU = 1201`、`expectedOutput` 三字段互斥相加 |
| **P02** | 生成 `ENUM_5ATTR_15` | `n = 7,544,865`（`15/225/3375/50625/693750/6796875`） |
| **P03** | 生成 `ENUM_V1W2_16` | `n = 11,102,666`（`16/256/4096/65536/966076/10066686`） |
| **P04** | 生成 `ENUM_6ATTR_18` | `n = 22,132,782`（`18/324/5832/104976/1726272/20295360`） |
| **P05** | 量锚 4 势行（读 `multPpm`） | `8,000,000 / 10,000,000 / 12,000,000 / 14,400,000`（µSU/念） |
| **P06** | 家族锚（`familyPpm` 提案） | 木/火/金/虚 = 势锚；土 = ×850‰；水 = ×700‰（例 术：8.00 / 6.80 / 5.60 M） |
| **P07** | `checkAnchor`：A = 8,000,000，聚合 `(num=8,000,000·den)` | dev 0 → 带内；`9,600,000` → 带内；`9,608,000` → 违规；`6,392,000` → 违规；`6,400,000`（−20.0%）→ 带内 |
| **P08** | 报告三态（H 全过+S 全过 / H 全过+S1 破 / H2 破） | `PASS` / `CONCERNS` / `FAIL`；`topViolations[0].severity` 分别 `— / SOFT / HARD` |
| **P09** | `--mode release` 且 `state = PLAYTEST`、`placeholderCount = 47` | `FAIL(STATE_GATE)`；`pendingKeys` 含 47 条；`pendingFamilies` 列 6 家族 |
| **P10** | `PURE_PAN`：MVP 集 / 1.0w2 集 | MVP **0 例**（空跑通过）；1.0w2 **990 例**；例 `[木2][水2][金2][土2][火2][虚2]` → 名 `禁·泛·妄`（S2 判定）；锚点表 `anchor.purepan` 注在；两集结果**不互相比对**（B-01） |
| **P11** | 全虚：`[虚3][虚3][虚2][虚1]` 与 `[虚3]×4` | 冷却读 S2 `finalCooldownMs`：**1575** / **2700**；`anchor.fullvoidcd` 注在；S14 **不产冷却**；量锚 `VOID_ONLY` 只回归 |
| **P12** | 带修饰线 `[火3][裂][火3]` | `modifierCost = 2` → `included = false`（D-1）；只记 `informationalOnly`；不进 ±20%；`Σw = 6` 仍按 S1/S4 口径 |
| **P13** | `params` 注入未知键 `fooBar` / MVP 条目注入 V1 键 | `lintParams` → `PARAM_LINT`（§3.4 / S5-A16）；H3 破 → `FAIL` |
| **P14** | `sampleN = 0` / 某家族 `n = 0` | 该行 `SKIPPED`、`deviationPpm = null`；软门 S3 破 → `CONCERNS`；**不**判 FAIL |
| **P15** | 预算耗尽 / 外部 kill | `verdict = FAIL(TIMEOUT)`，`partial = true`，已完成结果保留；下轮按 `ordinal` 续跑给出同一结果 |
| **P16** | 手改 `anchors.tres` 一个字段 / 运行中改 S2 `.tres` | hash 不匹配 → `FAIL(HASH_MISMATCH)`；`upstreamHash` 变 → `FAIL(UPSTREAM_MUTATED)`；两种都附 diff 清单 |

### 8.3 占位数值清单（S14 自持）

| 项 | 现状 | 谁定 |
|---|---|---|
| `familyPpm[6]`（木/火/金/虚 1000、土 850、水 700） | `[初始锚点·待试玩标定]` | S14 + 试玩 |
| `budget.shares[10]`（560/100/80/40/80/50/30/30/20/10） | `[初始锚点·待试玩标定]` | S14 + 试玩 |
| `singleEffectCapPpm = 150` / `familyCapPpm = 120` | `[初始锚点·待试玩标定]` | S14 |
| 形锚 11 个字段的目标值 | `source = BASELINE`（E8 首轮录入）或 `PROPOSAL` | S14 |
| `SHAPE_PP_TOL`（提案 30 = ±3.0pp） | `[初始锚点·待试玩标定]` | S14 |
| `minSamplesPerRow` / `SIM_SAMPLE_N_MIN` / `SIM_SAMPLE_N_TYPICAL`（提案 1 万 / 1 万 / 10 万） | `[初始锚点·待试玩标定]` | S14 |
| `SIM_RUN_DEFAULT`（提案 10 房 × 3 层） | `[初始锚点·待试玩标定]` | S14（S10 可覆盖） |
| `E8_SEED` | 锁定后不改 `[占位]` | S14 |
| `CI_BUDGET_MS[setId]` | `[占位·待工程实测]` | 工程 |
| `TTK_PROXY_HP_MILLISU` | `[占位]` | **S9** |
| `ANCHOR_BASE_MICROSU` / `ANCHOR_TOL_PPM` | **字面规则**（不改） | CN-002 v2.5 §8.2 |

### 8.4 断言来源覆盖自查（14 项 → 落点）

| 来源 | 条数 | 落点 |
|---|---|---|
| CN-002 §2 P4 ②、§8.2（量锚 / 形锚 / 预算 / U5） | — | §3.2 / §3.3 / §3.4 |
| S2 §8.5（E1–E8） | 8 | §4.3 + A02 |
| S3 §8.1（A06 / A07 / A08） | 3 | §4.3 + A03 |
| S5 §8.4（e1–e6） | 6 | §4.3 + A04 |
| S6 §8.4（X1–X6） | 6 | §4.3 + A05 |
| S7 §8.4（X1–X6） | 6 | §4.3 + A06 |
| S8 §8.4（X1–X5） | 5 | §4.3 + A07 |
| 索引 §9.1 第 4 项（3 锚点注 / S2 冻结前须跑通） | 3 注 | §3.4 ③ + §4.2 |
| S5 §8.3（47 条）、S7 §8.3（9 项）、S8 §8.3（11 项）、S4 §3.3（`cost` 1 项） | 47 / 9 / 11 / 1 | §4.8 |
| S5 §3.1.1 `params` 字典（未知键 lint） | — | R3 / B-04 / P13 |

### 8.5 报告 lint（自查，交 CI）

| 检查 | 规则 |
|---|---|
| 同源 | `.md` 与 `.json` 的 `verdict` / `gates` / `anchors[]` / `calibration.state` 逐项一致（I11） |
| 判定可读 | 判定处一律写字 `PASS / CONCERNS / FAIL`，**不只靠色块** |
| 键一致 | 字段名 / 枚举名 = §3.6 与 §3.9 的拼写（大小写一致） |
| 禁用词 | 报告键 / 标题 / `messageKey` 不含建筑 / 地点专名（S5 §2.4）；`messageKey` 一律 `report.*` 前缀，**不占 `textKey`** |
| 数值格式 | 量纲齐（µSU/念 0.001 精度整数、‰、0.1pp 分开标；`null` 不打印 0） |
| 占位可见 | `placeholderCount` / `pendingKeys` 非空时必须在报告首屏出现 |

---

## 附录 A · 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| **v0.2.1** | 2026-12-31 | **D4① 授权回修 · DEF-01 显示式量纲（不动判定式 / 锚点 / 档位 / 用例 / 断言）**：§3.2 与 §5.5 伪代码的 `deviationPpm`（**仅显示**）由 `((numSum × 1000 div denSum) − A) × 1000 div A` 改为 **先 `mean = numSum div denSum`（µSU/点，与 `A = familyAnchorMicroSU` 同量纲）再 `(mean − A) × 1000 div A`**；两处均加〔2026-12-31 修正 DEF-01〕注。**判定式 `5·abs(numSum − A·denSum) > A·denSum` 一字未动**；`NUM` / `A` / 4 势字面锚 / 6 家族 `familyPpm` / 34 条外部断言 / 16 用例均不变 |
| **v0.2** | 2026-12-24 | **用户 2026-12-24 确认的回写（规则 / 断言 / 用例不变）**：① 4 势字面锚与 6 家族 `familyPpm` 提案标 **`[INITIAL 基线·用户确认]`**，`calibrationState = INITIAL`（仍 non-FROZEN、试玩可调）；② **`--release` 门确认** = 硬门 H5 `state == FROZEN && placeholderCount == 0 && pendingFamilies == []`，`dev` 破门记 `SOFT`；③ **关闭附录 C 的 C-1 / C-2 / C-10**（C-1 → CN-002 v2.5 §8.2 已回写量锚定义；C-2 → S9 v0.1 定 `MAX_HP_PCT` / `LETHAL = false` / 护体先吸收；C-10 → S9 v0.1 `TTK_PROXY_HP_MILLISU = 80000` 已回填、S14 不改结构）；④ §3.5 / §4.8 ③ 与附录 C 状态同步；⑤ 上游版本串对齐 **CN-002 v2.5 / S8 v0.2 / 索引 v1.3 / ART-001 v0.9**、附录 B 标题改 v2.5（AR-003 R-07）；⑥ §4.8 ③ 第 11 项注改为「已由 S9 回填、不再进 `pendingFamilies`」（AR-003 R-11）。**未改** S1–S8 / CN-002 / ART-001 原文 |
| **v0.1** | 2026-12-23 | **首版（横切管线；T27）**：① 职责边界（只读 S1–S8、只写 `data/balance/` 覆盖 + 报告；MVP P0 最小 / 1.0 P1 全）；② `AnchorTable` 三层锚：**量锚** `perPointExpectation`（定义 + 单位 µSU/念 + 4 势字面锚 `8,000,000 / 10,000,000 / 12,000,000 / 14,400,000` + 6 家族 `familyPpm` 提案 + 4 例外回归行 + 整数 ±20% 判定式）、**形锚**（11 字段）、**效果预算**（10 项 100% 份额提案 + 单效果上限 + 修饰 4 维 + 3 条固定锚点注）；③ **4 套枚举集**与按线长拆分（**1,224,561 / 7,544,865 / 11,102,666 / 22,132,782**，回算锁定）+ 断言矩阵；④ **34 条外部断言**（S2 E1–E8 / S3 紧界 3 / S5 e1..e6 / S6 X1–X6 / S7 X1–X6 / S8 X1–X5）+ 运行模式 4 套；⑤ 规范化字节流（`u16 attrIdx / u8 weight / u8 modCount / u8[] mods / 0xFF`）+ sha256 digest 体系（枚举 / 断言 / 锚点 / 覆盖 / 上游）；⑥ 失败定位六元组 + `replay`；⑦ `CalibrationState` 四态单向推进 + `.tres` 只读 + `reopen` 需理由；⑧ `HealthReport` schema + **硬门 H1–H6 / 软门 S1–S6** + 三态判定；⑨ `Simulation`（3 种构筑分布 / 桩世界 / 10 项指标 / 样本量门 / 零数值字面量）；⑩ **标定顺序 47 → 9 → 11**（`UNMAKE_HIT_MILLISU` 仅 fallback 不单独标定；`DISTORT_SELF_DMG_BASIS` 交 S9）+ S4 `MOD_QUENCH.cost` 1 项 + S7-A18 单源；⑪ `S14-A01..A12` + 16 用例 + B-01..B-16；⑫ 附录 C 12 条缺口登记；`S14_KEY_SET = ∅`。**未改 CN-002 v2.4 / S1–S8 / ART-001 / 本索引 v1.0** |

---

## 附录 B · 与 CN-002 v2.5 的条款对照

| 本 GDD | CN-002 v2.5 | 状态 |
|---|---|---|
| §3.2 量锚（`1 E = 8 期望伤害 × 势倍率` → 4 势锚值） | §8.2 量锚 | 一致（换算为 µSU/念；家族系数 / 例外行为本文件提案） |
| §3.3 形锚（档位分布目标） | §8.2 形锚 | 一致（字段化；目标值 `[初始锚点·待试玩标定]`） |
| §3.4 预算（100% 份额 + 修饰 4 维） | §8.2「修饰不计入量锚（U5）」；§6.2 | 一致（份额由 S14 立，S4 §4.6 骨架为 4 维来源） |
| §4.1 ±20% 违规线 | §2 P4 ②「超 ±20% 即违规」`[占位]` | 一致（`tolPpm = 200` 字面；判定对象 = 家族 × 势 均值，D-3） |
| §4.1 三层效率口径（硬界 / 统计目标 / 实测） | §8.1 G6、§8.2 | 一致（S3-A06/A07/A08；`[0.85,1.25]` 只统计目标） |
| §4.3 断言来源 34 条 | §16.1 S14 行（穷举断言 4 项） | 一致 + 细化到上游 GDD 的断言 ID |
| §4.7 门限 | §16.1（P0 最小 / P1 全） | 超前（CN-002 未定门限；本文件立 H/S 门） |
| §4.8 标定顺序 47→9→11 | §13.1 / §13.3 | 一致（1.0 含「平衡锚点表 + 模拟器（S14）」） |
| §3.6 报告 | — | 超出（CN-002 只提「健康度报告」；本文件给字段与三态） |
| §5.2 字节流 / 哈希 | — | 超出（本文件自定；CN-002 未涉） |
| `S14_KEY_SET = ∅` | — | 本文件（无玩家文本） |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 位置 | 现象 | 本文件的口径 / 处置 |
|---|---|---|---|
| **C-1** | CN-002 §8.2「每点念期望强度」 | 「期望总效果量 ÷ 总念费」的**分子 / 分母**未定义：是否含 `dot`、`backfire`、是否含 `modifierCost`、是单线还是聚合 | **本文件定义**（§3.2，D-1/D-2/D-3）：`damage + dot + backfire`（S7 三字段互斥）；只判**无修饰线**；判定对象 = **家族 × 势 均值**（非单线）。**〔v0.2：用户 2026-12-24 确认 + CN-002 v2.5 §8.2 已回写量锚可执行定义 → 已关闭〕** |
| **C-2** | S8 §8.3 第 11 项 `DISTORT_SELF_DMG_BASIS` | 自伤基数（最大生命 vs 当前生命）+ 护体吸收未定 | **〔v0.2：S9 v0.1 已定 `MAX_HP_PCT` / `LETHAL = false` / 护体先吸收，CN-002 v2.5 §4.4 已回写；S8 v0.2 §8.3 第 11 项标「已回填」→ 已关闭〕** 原「交 S9」已交付；`pendingFamilies` 不再列它；标定顺序第 ③ 段实标 10 项 |
| **C-3** | S7 §8.3 第 9 项 `UNMAKE_HIT_MILLISU` | 已降为 fallback（真值 = S5 `TECH_VOID.params.hitBaseMilliSU`） | **不再单独标定**（实标 8 项）；若 S5 该键缺 → 回退到 1000 并在报告 warn |
| **C-4** | S7 附录 C-1（`镇` 语义）、C-8（相激落点） | S4 定 `镇` = 1.0 泄熵；相激落点归 S7 | **S14 不裁**：§4.8 附列 `MOD_QUENCH.cost` 1 项待标；相激落点不影响锚点（X4 只验「恰 1 条标记」）；仍登记 |
| **C-5** | S5 §8.3 的 10 条合体（`COMBINE_*`） | 无独立数值（两术式各 50/50） | 预算 ① 的「术式基础输出 560‰」含合体；标定第 ① 段只需**确认 50/50**（e3 不要求合体有值）；不新增键 |
| **C-6** | S5 附录 C-5 / C-6（「伐」撞名、微相命名） | 留裁 | 锚点表用 `formId`（`CLASH_*` / `STAIN_*`）定位，**不依赖中文名** → 改名不动锚点表（仅 `topViolations` 文本跟着变）；`verifyName` 断言用 S5 当前名 |
| **C-7** | 索引 §9.1 第 4 项 ② 「CN-002 §7 只 9 组 MVP 可复现」 | 14 组中 5 组含权重 2 / 虚 1 或虚 3 | 读例只用 9 组；其余以 S2 §8.2 为准；**不改 CN-002 读表注**（锚点注 ② 落盘） |
| **C-8** | 索引 §9.1 第 4 项 ① `PURE_PAN` | MVP 0 命中 / 1.0w2 990 例 | 锚点注 ① 落盘；量锚豁免（`technique == null`）；S6-A18 保留；**保留实现**（C2-11 定向） |
| **C-9** | 本文件 §4.4（哈希输入） | `tokenStr` 用中文名（`木` / `裂`），locale / 改名风险 | **`tokenStr` 不参与哈希**；字节流只用数字索引（`attrIdx` / `modifierIdx`）→ 改名 / 加语言不动 digest（A11） |
| **C-10** | §4.6 模拟器 / `TTK_PROXY_HP_MILLISU` | 目标 HP 属 S9；本文件只留键 | **〔v0.2：S9 v0.1 已回填 `TTK_PROXY_HP_MILLISU = 80000`（= 10 念「术」级量锚）+ 5 行换算 → 已关闭〕** 报告里 `ttkProxyMs` 在该键为空时 `null`（不打印 0）；**S9 填值后 S14 不改结构** |
| **C-11** | 索引 §9.4「`iconKey` 47 张」（R-21） | ART / S11 资产预算 | **S14 不涉**（不读资产、不校验图标）；名单在索引 §9.4 登记 |
| **C-12** | S11 / S12 / S13 未写 | 元进度经济 / 篆码 / 存档 读锚点的接口未定 | S14 只给 `anchorsVersionHash` 与基线行（§7.6）；**不**替 S11 定解锁价、不替 S12 定编码；后续由其回填读法规格 |

---

## 附录 D · `S14_KEY_SET`（**0 键 / 空集**）

| 项 | 结论 |
|---|---|
| `S14_KEY_SET` | **`∅`（0 条）** |
| 理由 | S14 **无玩家可见文本**：显式数值全部经 S1–S8 已冻结的 `textKey`（`template.hud.*` / `template.warn.*` / `template.trace.*` / `template.distort.*`）显示；S14 的 `messageKey` 是**内部报告键**（`report.*`），不进本地化表、不进 `textKey` 命名空间 |
| 互斥校验 | `S14_KEY_SET ∩ S5_KEY_SET = ∅`、`∩ S6_KEY_SET = ∅`、`∩ S7_KEY_SET = ∅`、`∩ S8_KEY_SET = ∅`（空集恒真） |
| 禁用词 | `report.*` 键名 / 报告标题 / `messageKey` 不含建筑、地点专名（S5 §2.4） |
| 若未来要玩家可见报告 | 走玩家侧文案时**必须**新建键集并交 S5 / S11 定名（本版不做） |
