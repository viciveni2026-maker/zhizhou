# Phase 3 架构评审 · v0.1（含 AR-003 独立复核 + Spike 计划）

| 字段 | 内容 |
|---|---|
| 文档编号 | **ARCH-REVIEW-001** |
| 版本 | **v0.1** |
| 日期 | 2026-12-24 |
| 评审人 | 程基岩（engineering-lead） |
| 评审对象 | `2026-12-24-phase3-architecture.md` v0.1 + `adr/ADR-001..004`；上游只读：14 份系统 GDD / CN-002 v2.5 / SYS-INDEX v1.5 / ART-001 v0.9 / AR-001·AR-002·AR-003 / `design/art/2026-12-24-accessibility-crosscheck.md`（ART-A11Y-002 v0.1）/ `design/art/accessibility-tier-matrix.md` v0.1 |
| **判定** | **CONCERNS**（不阻塞 Phase 3 开工；**阻塞 Phase 4 预制作门**） |
| 一句话 | 分层 / 映射 / 调用序 / 持久化 / 预算五面自洽且与 14 份 GDD 单源契约一致，但存在 **2 处会被实现直接打回的口径矛盾**、**1 处引擎路径不合法**、**1 项标定承接未落地**、以及 **3 项 Spike 未实测**，故不能判 PASS |

---

## 1. 判定与阻塞项

### 1.1 判定理由

| 面 | 结论 | 依据 |
|---|---|---|
| 分层与依赖方向 | ✅ | façade 单向依赖（AR-001 §2.2 / SYS-INDEX §9.2）；UI 不持有状态（引擎初评 §5.3）；core 纯 `RefCounted` 不 `extends Node` |
| 14 系统 → Godot 映射 | ✅ | 逐份对齐 GDD §5.3 / §7.5 文件落点建议 + S7 §3.7 `CombatWorld` 12 方法占位由 S9 实现 |
| 调用序 | ✅（带 2 处残留） | S10 §4.2 唯一权威；R-01/R-02 回修已落；但 **S10-A03 与 P08 有回修残留**（N-3 / N-4） |
| 持久化边界 | ⚠️ | S13 原子写 / 双槽 / 云冲突 5 类 / `anchorsVersionHash` 入档齐全；**`res://user/` 路径不合法**（B-2） |
| 性能预算 | ⚠️ | 分片预算自洽（≈7.75 ms 上界 < 16.67 ms），但 3 项 Spike 均未实测，S14 60 s 门在 GDScript 下风险最高 |
| 确定性与单源 | ✅（带 1 处实现侧矛盾） | ADR-003 覆盖三处同值 / `virtualSeedFor` / `mix32` / `--release` / 夹具重放；但 **S12 位宽算术自相矛盾 → 自产码自拒**（N-1） |
| ADR 完备性 | ✅ | 4 条基础层 ADR 均含「决策 / 备选方案 / 后果 / 验证方式」；条件项已明示 |

### 1.2 阻塞项（**进入 Phase 4 前必须闭环**）

| # | 级别 | 阻塞项 | 归属 | 处置建议 |
|---|---|---|---|---|
| **B-1** | **高** | **S12 §4.2 位宽口径与 §5.1 / §3.4 / S12-A02 矛盾**：81/82 bit → 17 字符 vs 83 bit → 18 字符；按 §4.2 实现会产出 17 字符码，`decodeLine` 的 `CODE_LEN(18)` 判 `CODE_BAD_LENGTH` → **自产码自拒** | S12 / 工程（不擅改上游） | 架构与 ADR-003 暂按 **§5.1 的 83 bit → 18 字符**为实现口径；建议由 design-strategist 回修 §4.2 四处数字（不属于本次授权范围） |
| **B-2** | **高** | **持久化路径 `res://user/...` 在 Godot 导出后不可写**（S13 §4.2 / S11 §5.3 / S12 §5.3） | 工程 / 上游登记 | 架构统一映射 `user://`；上游口径差只登记，不改 GDD |
| **B-3** | **中** | **R-03「交 S14 v0.2 标定」未落地**：S14 v0.2 已落盘，但全文无 `deniedPpm` 3 指标、无 Boss 预算 ×1.4 标定项（S9 附录 C-8 / S10 附录 C-9 仍指向 v0.2） | S14 / 用户 | 需 S14 v0.3 或用户裁定「Boss 房按 `roomIdx=4` 还是 `0` 判预算」；见 §2 R-03 复核 |
| **B-4** | **中** | **引擎小版本未钉 / Steam 绑定覆盖度未核实 / Forward+ vs Compatibility 未实测**（ADR-001 的 3 个 `[需核实]`） | 工程 / 用户 | Spike ② 与 Steam 集成 Spike 先做；结论写回 ADR-001 变更记录 |
| **B-5** | **中** | **T34 B-3：188 张 PNG 上限与 24px 描边下限**未实测；描边保护与 ART-001 v0.9 原文「纸白 1px」有口径差 | 工程 / art-director / 用户 | 已纳入 ADR-002 D5 + V4/V5；M0 抽样 47 张 + 包体/显存实测后裁定（**不改 ART-001**） |
| **B-6** | **中** | **3 项工程 Spike 未执行**：池化/UI 控件树、`world.query` 预算、S14 穷举 60 s | 工程 | §6 给计划与阈值；实测结果回填 ADR-004 与本报告 |

### 1.3 登记（不阻塞，不影响判定）

- **T34 B-1（P0，主理人另行裁定）**：`design/accessibility-requirements.md` **不存在**，却被 ART-001 §2.5 / S5 §4.9 / S6 §4.12 / S7 §4.13 / 多份 GDD 头部 / SYS-INDEX §9.5 L468 反复引用。**本架构文档未把它当现存文件引用**；A11Y 相关条款一律直接引 ART-001 v0.9 / 各 GDD 原文。补建由主理人裁定。
- **T34 R-3**：G12 同级排序与「≤1 行」逻辑/物理口径 → 已纳入 Spike ①（§6.1），口径本身只登记、不擅改 ART/GDD。
- **T34 B-3 / R-3 已纳入**：ADR-002 D5（图标命名 `/_<size>.png`、188 张上限、描边下限、IoU/对比度判据、M0 实测裁定）与 §6.1 Spike ① 验证项。
- **S9 附录 C-13**：`spawnArea / grantBuff / hasBlocker` 语义 S7 未细化，S9 只「转发/只读」；BLOCKER 区由谁存未定（N-6）。
- **S12 C-1**：码长 18 字符 vs CN-002 §9.5「约 8–12 字符」目标；只登记，交用户 / 试玩裁定（不改上游）。
- **S11 C-2**：图标 96/48/24px 〔待验证〕→ 与 B-5 同一实测闭环。

---

## 2. AR-003 的 2 高 + 5 中 · 独立复核意见

> 方法：不看 AR-003 的回修说明，先独立读落盘后的 S9 v0.1 / S10 v0.1 / S14 v0.2 正文与断言，逐条复算 / 比对，再看 AR-003 的判定与回修是否仍在文件里成立。**复算脚本**：本轮 inline Python（`mix32` / `virtualSeedFor` / `virtualFactorPpm` / `distortInRuns` / `waveBudget` / `drawLayerModifiers` / 枚举 DP 计数 / ±20% 边界 / TTK 5 行），结论见 §5。

### 2.1 高（2 条）

**R-01 · 清房 `+5%` 回复被调两次 → 双份回复 → 【同意】**

- 独立证据：`enemies-modifiers.md` **§5.2 第 6 步 L1044** 在发 `ROOM_CLEARED{roomSeq}` 同刻执行 `healPlayer(hpMax × 5 div 100, ROOM_CLEAR)`；`hpMax 100,000 → 5,000`；`MODF_ANTIHEAL` → 2,500。S10 若再调一次即 10,000（5,000×2），确实破坏 S9 §4.5 回复来源表与 S9-A06 / P08。
- 回修核验：S10 **§4.2 第 3 步（L362–363）** 已改为注释「S10 不再调 healPlayer，只读结果记 `HEAL_APPLIED`」；§4.2 硬序 2（L388）、§4.5 表第 1 步（L431）、§8.2 P08（L660）期望值 `hp 80000 → 85000` **一次**，三处一致。
- **但需补证据（回修残留，见 N-3）**：S10 **A03（L635）** 仍写「清房先 S8 后 **heal** 后 roll」，与实际「S9 heal 在 `ROOM_CLEARED` 同刻**先于** S10 的 `S8.onRoomClear`」相矛盾。结论本身同意，回修**未完全干净**。

**R-02 · `roomSeq` 两套语义（S9 层内 0..4 vs S10 全局 0..14）→ 【同意】**

- 独立证据：S9 **§3.2 L248**「`roomSeq` 由 S10 传入（本层第几房，0 基）」、**§5.1 L989** `state.roomSeq = roomIdx`、**§7.6 签名** `rollDrop(..., roomSeq: int, ...)`；S10 **§3.3** `roomSeq = layerIdx×5 + roomIdx`（`RoomNode.roomSeq` / `RunStructureState.roomSeq` / `DropRecord.roomSeq` / `FirstSeenRow.roomSeq` / `Settlement.roomSeqEnd` 全局 0..14）。两者若混写，`DropResult.roomSeq`、`drop.lastPityRoomSeq`、S11 `FirstSeenRow.roomSeq` 会编号错位，`waveBudget` 的 `roomIdx` 语义也会脱节。
- 回修核验：S10 **§4.2 第 4 步（L364–365）**、**§4.5（L431 / L441）**、**A08（L640）**、**A09（L641）**、**D-4（L726）** 已统一「传 `node.roomIdx`，全局 `roomSeq` 只留 S10 自有字段」，与 S9 §3.2 / §5.1 自洽。
- **但需补证据（回修残留，见 N-4）**：S10 **P08（L660）** 写 `rollDrop(DT_TRASH_A, dropSeed, 4, ...)` —— `4` 既不是 `DT_TRASH_A` 对应的普通房层内房序（`roomIdx=4 ⇔ BOSS`，Boss 恒 `DT_BOSS`），也不是全局编号下的合理值；疑为回修前的全局 `roomSeq=4` 残留。结论同意，回修**未完全干净**。

### 2.2 中（5 条）

| # | 结论 | 独立理由与复算 |
|---|---|---|
| **R-03** Boss 房 `waveBudget` 口径被放大 ×1.4 | **同意（问题真实），但「交 S14 v0.2 标定」需补证据 / 未闭环** | 独立复算 `waveBudget(l,4,true)` = 900,000 × `[1000,1250,1500]/1000` × 1.4 → **1,260,000 / 1,575,000 / 1,890,000**；S9 §4.9.1 模板约束例按 `(l,0,true)` = 900,000 / 1,125,000 / 1,350,000，比值恰 **1.4**，`checkTemplate.ok` 恒 true 成立。S10 §4.1 L328 与附录 C-9 已登记。**但 S14 v0.2 全文 grep 无 `deniedPpm` / `denyLayers` / `hasAlternative` / Boss 预算 / `×1.4`，§4.8 ③ 是 S8 11 项（实标 10 + S9 1）** → 回修指向的标定承接方**并未接住**（S9 附录 C-8 的 3 指标同样未落 S14 v0.2）。→ B-3 阻塞项，需用户拍板或 S14 v0.3。 |
| **R-04** S10 自有事件与 S9 / S8 同名、载荷不同 | **同意** | S10 **§3.5 L265** 已加「同名事件隔离」注并钉 `S10_` 前缀枚举；§4.2 第 5 步（L367）伪代码按 `S10_ENTROPY_VENTED` / `S10_DROP_ROLLED` 写；附录 **C-4（L743）** 已扩为三对同名事件。架构 §3.4 按 owner 前缀分通道，与 GDD 一致。工程侧仍需一条「事件命名 lint」保证短名不回潮（已列控制清单 C-7）。 |
| **R-05** S14 v0.2 头表声称关 C-1/C-2/C-10，附录 A/C 未同步 | **同意（回修已闭环）** | 独立核验：附录 **A（L929）已有 v0.2 行**；附录 **C-1（L956）/ C-2（L957）/ C-10（L965）** 均标「已关闭」并写落点（CN-002 v2.5 §8.2 / S9 v0.1 §4.4·§4.10 / S9 `TTK_PROXY_HP_MILLISU 80000`）；**§4.8 ③（L599）** 第 11 项注已改「已由 S9 回填、不再进 `pendingFamilies`」。AR-003 的三处证据均已消除。 |
| **R-06** S9 v0.1 头表与 §7.1 上游版本串滞后 | **同意（回修已闭环）** | S9 **L9** 现为 `CN-002 v2.5` / `GDD-S8 v0.2` / `GDD-S14 v0.2` / `本索引 v1.4` / `ART-001 v0.9`；**§7.1（L1370–1372）** 同步为 `S8 v0.2` / `S14 v0.2` / `CN-002 v2.5`；附录 **C-5（L1603）** 标「v0.9 已落（T26，864 行），条款号复核无冲突 → 已关闭」。正文规则 / 16 断言 / 20 用例未动，符合「仅引用串」的处置边界。（注：索引现为 v1.5，属后续登记，不构成 R-06 回归。） |
| **R-07** S14 v0.2 上游版本串与附录 B 标题滞后 | **同意（回修已闭环）** | S14 **L9** 现 `CN-002 v2.5` / `GDD-S8 v0.2` / `本索引 v1.3（v1.4 已登记 S10 v0.1）` / `ART-001 v0.9`；**L895** 常量表 `ANCHOR_BASE_MICROSU / ANCHOR_TOL_PPM` → `CN-002 v2.5 §8.2`；**L934** 附录 B 标题改「与 CN-002 **v2.5** 的条款对照」；**L778** 索引 v1.3/v1.4 注；附录 A v0.2 行（L929）⑤ 明确登记本次对齐（AR-003 R-07）。锚点 / 断言 / 报告 schema 未动。 |

**汇总**：2 高 **均同意**（各带 1 处回修残留 → N-3 / N-4）；5 中 **4 同意且已闭环**、**1 同意但承接未闭环**（R-03 → B-3）；**0 条不同意**。AR-003 的严重度口径与事实判断成立，回修方向正确；主要遗留是**「登记指向的下游版本已落盘但未接住」**这一类流程性缺口。

---

## 3. 新发现（本轮独立复核追加，编号 N-01..N-08）

| # | 级别 | 位置 | 问题 | 建议 | 归属 |
|---|---|---|---|---|---|
| **N-1** | **高** | `share-code-seed.md` §4.2 L220/L222/L241 vs §5.1 L316 / §3.4 / S12-A02 L427 | 位宽算术矛盾：§4.2「定长 81 bit」「82 bit → 17 字符」「`CODE_LEN = ceil(81/5)+1 = 17`」，§5.1「`ver(3)+setId(2)+lineId(1)+ord(25)+vseed(32)+tag(20)` = **83 bit → 17 组 + 1 校验 = 18 字符**」，A02/P01 亦 18。**实现按 §4.2 会自产码自拒** | 实现取 §5.1（83 bit / 18 字符）；建议 design-strategist 回修 §4.2 四处；架构 ADR-003 D8 已加临时口径 | S12 / 工程 |
| **N-2** | **高** | `save-platform.md` §4.2 L241、S11 §5.3 L377、S12 §5.3 L336 | `res://user/...` 在 Godot 导出后 `res://` 只读 → 原子写 / 双槽 / 云冲突全部落不了地 | 统一 `user://`（主架构 §4 / ADR-002 D6）；上游只登记不改 | 工程 / 上游 |
| **N-3** | 中 | `run-structure.md` **A03 L635** vs §4.2 L362 / S9 §5.2 L1044 | A03 断言「清房先 S8 后 **heal** 后 roll」，实际 heal 在 S9 发 `ROOM_CLEARED` 同刻**先于** S10 的 `S8.onRoomClear`；按 A03 写测试会得到错误时序期望 | 实现按 §4.2 硬序（heal 同刻 → S8.onRoomClear → rollDrop），A03 措辞待上游回修 | S10 / 工程 |
| **N-4** | 中 | `run-structure.md` **P08 L660** | `rollDrop(DT_TRASH_A, dropSeed, 4, ...)` 第三参 `4` 与「层内 `roomIdx` 0..4 + `roomIdx=4 ⇔ BOSS` 恒 `DT_BOSS`」冲突，疑为全局 `roomSeq` 残留 | P08 夹具改具体普通房 `roomIdx ∈ 0..3`，或注明该 `4` 的语义 | S10 / 工程 |
| **N-5** | 中 | `enemies-modifiers.md` §4.11 L891–916 vs §5.7 L1255–1291 | **`rollDrop` 两份伪码不一致**：§4.11 的 `resolve(e, seed, roomSeq, eligible, ...)` 带 `roomSeq`，§5.7 的 `resolve(e, seed, eligible, ...)` 不带；§4.11 无 `rest`/`totalWeightPpm` 空池守卫、§5.7 有；必出条目与抽数循环写法也不同 | 架构钉 **§5.7 为实现权威**（与 §7.6 签名、B-23/B-24、I11 一致）；§4.11 作规则说明 | S9 / 工程 |
| **N-6** | 中 | `enemies-modifiers.md` 附录 C-13 / S7 §3.7 | `spawnArea` / `grantBuff` / `hasBlocker` 语义 S7 未细化；S7 不建 BLOCKER 区，「`hasBlocker(at)` 查谁存的数据」无 owner | 工程在 `CombatWorld` 内建 `AreaSpec` 表（区域/增益生命周期），S7 只调接口；写一条实现侧 D-记录，不改上游 | 工程 / S7 |
| **N-7** | 低 | `balance-validator.md` §7.5 L825 / §7.6 L833 | CI 退出码 `PASS 0 / CONCERNS 0 / FAIL 1`：`CONCERNS` 返 0，发布流水线只看退出码会放过软门破 / dev 占位 | 发布门 = `--mode release` + 报告 JSON `verdict == "PASS"` 双重判定（ADR-003 D7 已落） | 工程 / CI |
| **N-8** | 低 | `run-structure.md` §8.3 / S9 附录 C-8 / S14 v0.2 §4.8 | 「交 S14 标定」的 3 组遗留（S10 C-1/C-2/C-8、S9 C-8 的 3 指标、Boss 预算 ×1.4）在 S14 v0.2 中均无对应标定项；**登记指向的版本已落盘，缺口却没进变更记录** | 建立「缺口登记 → 承接版本 → 落盘核验」三段式台账；本轮由评审 B-3 承接 | 主理人 / S14 |

---

## 4. 控制清单（一页规则 · 程序员可立即执行）

| # | 规则 |
|---|---|
| **C-1** | **单源**：`Resolve()` 只经 façade；S5 `params` 只读不改；`mix32` / `virtualSeedFor` / `canonicalBytes` / `--release` 门各只有一份实现；不许抄第二份常量表 |
| **C-2** | **整数**：`div` 走 `fdiv(a,b)`（assert `a≥0, b>0`）；不写裸 `/`；比较用交叉相乘；聚合 int64；规则路径 0 浮点 / 0 `rand` / 0 墙钟 |
| **C-3** | **全序**：排序键含唯一分量；禁 `Dictionary` 遍历序 / `sort_custom` 稳定性依赖 / 裸 `Array.sort()` 排属性下标；并行结果按 `(assertionId, ordinal)` 归并 |
| **C-4** | **调用序**：S10 §4.2 唯一权威；层起先 `S8.onLayerStart` 后 `S9.beginLayer`；清房 = S9 同刻 `healPlayer(5%)` → `S8.onRoomClear` → `rollDrop(node.roomIdx)`；`RUN_END` 后无 `LAYER_START`；**S10 不得再调 `healPlayer`** |
| **C-5** | **编号**：传 S9 的 `beginRoom` / `rollDrop` / `waveBudget` 一律 `node.roomIdx`（层内 0..4）；全局 `roomSeq = layerIdx×5+roomIdx`（0..14）只留 S10 自有字段 |
| **C-6** | **只读**：`res://data/**` 与 `src/core/**` 运行时 / CI `read_only`；唯一写者 `authoring.gd`（`data/balance/`）与 `save_s13.gd`（`user://`）；`upstreamHash` 前后比对进 CI |
| **C-7** | **事件**：owner 前缀分通道（`S10_` 前缀必带）；事件对象带 `owner + seq`；`events[]` 不序列化；短名 lint 0 命中 |
| **C-8** | **UI**：控件树只建一次，改动只做字段 diff；G12 配额静态分槽；不持有游戏状态、不重算判定 |
| **C-9** | **池 / 预算**：`Shot` ≤18（单 cast ≤12）/ 敌池 32 / 活跃 24 / 敌弹 128；`world.query` 单次 ≤0.2 ms × ≤18/帧；三条分配代理全 0；超限发 `SPAWN_DENIED` 不静默丢 |
| **C-10** | **持久化**：`tmp → fsync → rename` + 双槽 + 读回校验；云冲突 5 类一律等玩家选；`anchorsVersionHash` 入档只标注不重算；路径一律 `user://` |
| **C-11** | **文本 / 键集**：10 组键集组名互不相交、组内键数逐值相等；`textKey + zh + en`；串内无数字字面量；zh ≤16 字 / en ≤40 字符；秒串走 `formatSec7` |
| **C-12** | **发布门**：`run_balance --suite mvp --mode release` + 报告 `verdict == "PASS"`；`state == FROZEN && placeholderCount == 0 && pendingFamilies == []`；`CONCERNS` 不得当 PASS 放行 |
| **C-13** | **口径登记**：发现上游矛盾只在评审文档 / 附录 C 登记，不改 `design/` 与 ART-001 一字；实现侧临时口径必须写明「取哪一条、为什么」 |

---

## 5. 独立复算结论（本轮，供核对）

| # | 复算项 | 结果 |
|---|---|---|
| 1 | S8 `virtualSeedFor(20261223, A/B)` | `2287170060 (0x8853720C)` / `4038475290 (0xF0B63E1A)`，与 §4.6.1 夹具**逐值相同** |
| 2 | S8 `virtualFactorPpm` 6 组夹具（seed 1 / A / B / 1029 / 1165 / 0） | **全部逐值相同**（含 `0 → 1000`、边界 `600` / `1400`）；120,000 样本均值 **999.90**，落在 S14-A07 的 `1000.10 ± 5` 带内 |
| 3 | S8 失真抽取（`runSeed 20261223`，前 6 次） | `raw mod 4 = [2,2,1,2,2,0]`；`DISTORT_NO_REPEAT` 后 `[2,3,1,2,3,0]`，与 §4.4 夹具**相同** |
| 4 | S8 `distortInRuns` 14 行 | **14/14 全对**（含 `(0,0)→null`、`(100,5)→0`） |
| 5 | S9 §4.10 TTK 5 行 | `dpsProxy 32,000 / 40,000 / 48,000 / 34,285 / 57,142` → `ttkProxyMs 2,500 / 2,000 / 1,666 / 2,333 / 1,400` **全对**；`2500×120 div 100 = 3000`、`1500×70 div 100 = 1050` 冷却式亦对 |
| 6 | S9 `waveBudget` 7 组 × 2（普通/Boss） | **14/14 全对**；Boss 房 `(l,4,true)` = 1,260,000 / 1,575,000 / 1,890,000，与 `(l,0,true)` 恰差 **×1.4**（R-03 数字成立） |
| 7 | S9 `drawLayerModifiers` 夹具 A（3 seeds × 3 层）+ 夹具 B（MVP 3 seeds） | **逐条相同**，含 `VULN{木,火}` / `RESIST{水,木}` / `RESIST{金}` 等 `attrs` 派生（复用 S8 `mix32`） |
| 8 | S14 4 套枚举规模（DP 计数，线长 1..6、Σw ≤12） | 按线长拆分 6 行与 4 个总数 **1,224,561 / 7,544,865 / 11,102,666 / 22,132,782 全对**（与 S14-A01、SYS-INDEX §7 一致） |
| 9 | S14 ±20% 整数式 `5×|num − A·den| > A·den`（A = 8,000,000） | `8,000,000` 带内、`9,600,000` 带内（`>` 才违规）、`9,608,000` 违规、`6,400,000` 带内、`6,392,000` 违规 → 与 S14-A08 / P07 **一致** |
| 10 | 读法 A 房数 / 节奏 | `3×(4+1) = 15` 间；`4×60000+90000+30000 = 360,000 ms = 6.0 min`；`3×360,000 = 1,080,000 = 18.0 min` ∈ [15,20] min ✅ |

> 复算未发现数值层错误；**所有问题都在「口径 / 时序 / 版本承接 / 引擎路径」层**，与 AR-003 的严重度口径一致。

---

## 6. 工程 Spike 计划（**只写计划与通过阈值，不实现**）

> 三项均 1–2 天，共用 `tests/perf_arena/`（60–120 弹 + 24 敌 + 相激号令）与 `production/spike_results/` 归档；结果回填 ADR-004 与本评审。

### 6.1 Spike ① · GDScript 池化 / UI 控件树重建（含 T34 R-3 两项 G12 口径）

| 项 | 内容 |
|---|---|
| **验证方法** | ① 用钉定版本建 perf arena，跑 1,224,561 条 MVP 集抽样子集（固定 `simSeed` 的 `mix32` 流）+ 120 弹 / 24 敌 10 分钟；Profiler 记录帧内容器扩容 / 新建对象 / string 拼接三条代理与稳态内存曲线；② 织台在 **150% 文本缩放 + 中英双语（英文 ×1.35）** 下连做 1000 次 `EditOp`，记录控件实例创建 / 销毁次数与 `previewFor` → S2 调用计数；③ **G12 同级排序**：构造同红 / 同黄多警告夹具，比对 S2 `warnings[]` 按 `a` 升序与 G12 ⑤「掉档幅度大 / 距阈值近」两种取法的展示结果；④ **G12「≤1 行」**：构造 1 条逻辑警告在 150% + 英文 ×1.35 下换行为 2 个物理行的截图，同时按「1 条逻辑」与「1 个物理行」两种解释跑 `placeWarnings`。 |
| **度量口径** | 三条代理计数（扩容 / 新建对象 / string 拼接）；稳态内存增量（MB/10 min）；控件树 `queue_free` / `add_child` 次数；UI 数据层 ms（P95）；S6 X3 调用计数；G12 两口径下的 `banner` / `ringMarks` / `rowTags` 配额命中数与 M0 截图。 |
| **通过阈值** | ① 三条代理 **全 0**，稳态内存增量 ≤1 MB/10 min，`S7.tick` ≤1.0 ms；② 控件树重建 **0 次**，数据层 ≤2 ms（P95），被拒 op → S2 **+0**、切 scope → S2 **+1**；③ **口径只登记不擅改**：推荐沿用历史裁定「不改 S2、不排序，同级按属性序（S6 P15 锁定）」与「按 **1 条逻辑警告**解释」，两项均需 M0 实机截图确认并登记到权威分级文件（T34 B-1 补建后回写）；若两种解释导致配额差异 >0 例，升级为用户拍板项。 |

### 6.2 Spike ② · `world.query` 预算（含引擎小版本 / 渲染管线核实）

| 项 | 内容 |
|---|---|
| **验证方法** | ① 钉定小版本后跑 `int/int` 负数 / `%` 符号 / `sort_custom` 稳定性夹具（ADR-001 V1）；② `CombatWorld.query` 微基准：5 形状 `RAY/RECT/CIRCLE/CELLS/GROUND_RING` × 24 敌 × 18 次/帧，扫活跃敌空间网格；③ perf arena 对比 Forward+ 与 Compatibility 的 glow / 实例化支持与帧率；④ Steam 集成 Spike：成就解锁 + 云存档读/写最小闭环，`isAvailable()==false` 时本地续玩。 |
| **度量口径** | 单次 `query` p99 / max（ms）；每帧查询计数；返回数组升序与 alive-only 合规率；Forward+ vs Compatibility 稳态 fps（Deck 1280×800）；材质数 / 全屏 pass 数 / overdraw；Steam 两特性通过率与 `isAvailable()` 降级行为。 |
| **通过阈值** | `query` 单次 p99 **≤0.2 ms**、每帧 **≤18 次**（合计 ≤3.6 ms）；升序 + alive-only **100%**；`fdiv` 与索引 §9.2 三项答复一致（不一致 → 写 ADR 变更）；Deck ≥60 fps 或明确记录降级依据；≤3 材质 / overdraw ≤3 / ≤1 全屏 pass；Steam 两特性在 Windows 与 Deck 各通过 1 次，离线降级不阻断。 |

### 6.3 Spike ③ · S14 穷举 60 s 预算

| 项 | 内容 |
|---|---|
| **验证方法** | `godot --headless --script tests/balance/run_balance.gd -- --suite mvp --mode dev`（8 核），跑 46 条断言矩阵在 `ENUM_MVP_11` 上的投影；对比 1 / 8 worker 与属性遍历起点正/反序；再跑 `--suite anchor`（≤6 min）与 `--suite full` 的 `ENUM_6ATTR_18`（≤12 min）抽样；必要时测 C# / GDExtension 下沉内环的耗时比。 |
| **度量口径** | wall-clock（s）、峰值 RSS（MB）、`enumDigest` 与报告 JSON 的 byte-equal、断言 `failed` 数、`partial` 标志、`CI_BUDGET_MS` 命中；缓存删后重建 digest 一致性。 |
| **通过阈值** | `ENUM_MVP_11` **≤60 s**（8 核）、`5ATTR ≤4 min`、`V1W2 ≤6 min`、`6ATTR ≤12 min`、`sim ≤5 min`；内存 **≤512 MB**；1 vs 8 worker / 正反遍历序 `enumDigest` + 报告 JSON **byte-equal**（S14-A01/A11）；`failed == 0`；超 1.2× → 软门 S4 `CONCERNS`、超硬上限 → B-05 `FAIL(TIMEOUT)` 且 `partial = true`。**不达标时的处置顺序**：流式/手写插入排序 → 减断言矩阵投影 → C#/GDExtension 下沉内环 → 最后才考虑抽样（需用户批准，因抽样会削弱 H1 硬门）。 |

### 6.4 回填结果（2026-12-31 · 实测）

> 本节只把**实测结果**登记回本评审，阈值与处置顺序**一字未改**（阈值仍在 §6.1–§6.3 原文，决策记录在 `adr/ADR-004.md` §5.1，本评审 v1.2）。

**判定口径**：只用 **release** 构建；尾延迟门按「**单套静置 + 3 轮多数**」，批量连跑批的数字不采信（`release_3r` 里 `spike2` 0/3 已查明为紧跟 spike4 满 CPU 连跑所致）。数据源：`production/spike_results/_p4_spike1`、`_p4_spike2`、`release_3r`。

| Spike | 通过阈值（§6.1–6.3 原文） | 实测（release 中位） | 判定 |
|---|---|---|---|
| **① 池化 / UI / 事件预算 / 池上限 / S8 常驻** | 三条代理全 0；稳态内存 ≤1 MB/10 min；`S7.tick` ≤1.0 ms；控件树重建 0、数据层 ≤2 ms P95；G12 两项口径需 M0 截图确认 | `tick` p99 **0.272 / 0.356 / 0.599 ms**（3/3 PASS）；三条代理 **0/0/0**；内存外推 **0.0 MB/10 min**；`ui_tree_builds 1`、`ui_child_adds_after_build 0`、`ui_edit_p95` **0.001 ms**；**新增实测**：单 cast `fx 76 ≤96` / `sfx 34 ≤48` / 事件环 128 overflow 0、`acquire 180 == release 180 == shotsSpawned 180`、池满 4 成/4 拒、S9 三类上限 `spawnDeniedCount 3`、S8 常驻 **1792 B 声明**（editor 追踪 3354 B/run） | **过门**（G12 两项**未测**：需 M0 实机截图，仍挂在 T34 B-1） |
| **② `world.query`（含引擎/渲染/Steam）** | 单次 p99 ≤0.2 ms、每帧 ≤18 次（≤3.6 ms）；升序 + alive-only 100%；Deck ≥60 fps；≤3 材质 / ≤1 全屏 pass；Steam 两特性 Win+Deck 各 1 次 | 受控复测 **3/3 PASS**：单次 p99 **CELLS 57 / CIRCLE 55 / GROUND_RING 111 / RAY 111 / RECT 71 µs**；18 次/帧 p99 **1.078 ms**；`order_violations 0`、`dead_leaks 0`；引擎钉 **4.7.2-stable** 已验 | **`query` 与引擎语义过门**；**渲染管线 / Deck / Steam 未测**（无环境，挂 B-4） |
| **③ S14 穷举 60 s** | ≤60 s（8 核）、≤512 MB、1 vs 8 worker 与正反序 byte-equal、`failed == 0` | 真实枚举 **3/3 PASS**：4 套规模精确复现（`1,224,561 / 7,544,865 / 11,102,666 / 22,132,782`）、`digest e3ee3ff…8766` 与 Python 逐位同；8 worker **1.058 s** + 46 条保守可加 **9.6 s**（门 60 s）；峰值 RSS **71.4 MB**；1 vs 8 **43/43 PASS** | **过门** |

**回填时新登记的口径缺口（C-20）**：§6.1「事件预算」按 GDD-S7 §3.6 的 `sfxEvent ≤ 48` 占位执行时发现与「每次命中都配音」的 3-hit 口径算不平——严格界 = `cast.start/finish/stun/cooldown.end`（4）+ 12 `spawn` + 36 命中 + 相激 6 = **58 > 48**。本轮按表内**可达模板 34** 过门，严格界单独记 `sfx_events_strict_bound`，已登记到 GDD-S7 附录 C 与 `s7_verify` GAPS，**待 design 裁定**（① 上界改 64；② 给 `sfx.shot.hit` 加 200 ms 合并闸）。

**结论**：三项 Spike 的**实现侧阈值全部过门**，ADR-004 升 v1.2、V1–V6 全 `CLOSED`，阻塞项 **B-6 关闭**。剩余未测项都属外部依赖（M0 截图 / 渲染管线 / Steam / Deck），不属实现缺陷。

---

## 7. 需用户 / 主理人拍板事项

| # | 事项 | 选项 | 影响 | **结论（2026-12-31 用户拍板 / 已执行）** |
|---|---|---|---|---|
| 1 | **Boss 房预算口径**（R-03 / B-3） | ① Boss 房按 `roomIdx=4` → 预算 ×1.4（S10 现状）；② 按 `(layerIdx,0,true)`（S9 §4.9.1 标定意图）；③ 交 S14 v0.3 试玩标定 | 影响 Boss 房压力 / S14 节奏指标 / `--release` 门 | **① 定稿**（`D1①`）：`roomIdx=4 → ×1.4` 沿用 S10 现状，`waveBudget(0,4,true)=1260000` 不变；S14 `deniedPpm` 承载行后置 v0.3 试玩标定。落 `run-structure.md` v0.2 + 台账 B-3 `CLOSED` |
| 2 | **S12 码长**（S12 C-1 / N-1） | ① 维持 18 字符、把 CN-002 §9.5「约 8–12」当 `[占位]` 目标登记；② 改码制（去 tag / 变长）压到 8–12；③ 改上游目标值 | 影响篆码 / 复现 / 码常量 `CODE_LEN`，且 **N-1 的 17 vs 18 必须先统一** | **① 定稿**：`game-concept.md` §9.5 已加注「8–12 为占位目标、不是验收硬门，以 `CODE_LEN 18` 为准」；B-1 → `CLOSED` |
| 3 | **图标 188 张 vs 47 张母版 + 引擎缩放**（T34 B-3 / B-5） | ① 188 张（4 尺寸/formId，采纳描边下限）；② M0 实测后减到 47 张；③ 保留 ART 原文「纸白 1px」纯 downscale + 引擎描边 | 影响资产产出量 / 包体 / 显存 / 24px 可读性 | **② 定稿（先冻尺寸、张数待 M0）**（`D2②`）：`A11Y-REQ-001` §4 冻结 96/48/24px + 24px ≥1px 描边 + ≥28px 键位 + 5%·4% 安全边距 + 字号 20/16/14 + 档 100/125/150%；**47 vs 188 待 M0 实机截图 + 美术抽样** |
| 4 | **G12 两项口径**（T34 R-3） | ① 同级按属性序（历史裁定）+「≤1 行」= 1 条逻辑警告（推荐）；② 改 S2 排序 / 按物理行 | 影响多警告优先级与 150% 字号下的 UI 配额 | **仍待定**（依赖 Spike ① / M0 截图佐证，未在本轮拍板范围） |
| 5 | **引擎小版本与 Steam 绑定** | 钉定 `4.x` 具体 stable + GodotSteam（或等价）版本 | ADR-001 条件项解除；影响 CI 镜像 / 导出矩阵 | **引擎侧已定** `Godot 4.7.2-stable`（理由：GodotSteam v4.24 资产含 `g472` 模板线）；**Steam 覆盖度（是否覆盖 4.7.2）仍待环境验证** |
| 6 | **`design/accessibility-requirements.md` 补建**（T34 B-1，主理人裁定） | 补建权威分级文件 / 维持现状并把引用改为 ART-001 直引 | 影响 Standard 档位「质量门依据」能否自称闭合 | **补建**（`D3 B-1①`）：`A11Y-REQ-001` v1.0 已落盘（15 条矩阵 + A6 规则 + 事件↔通道表 + 尺寸冻结 + M0 checklist）；T34 B-1 → `CLOSED` |
| 7 | **N-3 / N-4 / N-5 上游回修授权** | 由 design-strategist 回修 / 工程按控制清单取实现侧口径并长期登记 | 影响 A03 / P08 / `rollDrop` 伪码的可测性 | **一次性授权回修**（`D4①`，限「只改文字/夹具/显示式，不动规则数值」）：N-3（A03 时序措辞）、N-4（P08 第三参 `node.roomIdx`）、N-5 已 `CLOSED`、DEF-04（`ratio-resolver` §4.11）、DEF-01（`balance-validator` 显示式）、S8 C-9（`void-chaos` §5.8）全部已改 |

> **§7 追加说明（2026-12-31）**：第 6/7 项之外另有 §1 的 **⑧ 听觉冗余归属** —— 用户按 `D3 B-2①` 定为 **纳入 Standard**（与本文原推荐的「后置 Comprehensive」相反，已按用户口裁执行，落 `A11Y-REQ-001` §3）。第 1/2/3/6/7 项结论已同步进 `2026-12-31-phase4-预制作门评估.md` 门条 1（7/9 已写回）与 `2026-12-26-阻塞项台账.md`（10 `CLOSED` / 1 `BLOCKED` / 3 `OPEN`）。

---

*本评审只登记、不擅改任何 `design/` 与 ART-001 文件；不实现 `.gd` / `.tscn` / `.tres` 运行资产；产出已落盘至 `docs/architecture/`。*
