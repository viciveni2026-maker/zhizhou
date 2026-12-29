# AR-003 · Phase 2 第 3 波 GDD 可实现性评审（wave3）

| 字段 | 内容 |
|---|---|
| 文档编号 | **AR-003** |
| 版本 | **v0.1**（主理人代评，见下方「落版说明」） |
| 日期 | 2026-12-24 |
| 评审对象 | `design/gdd/systems/void-chaos.md` **v0.2**（1268 行）、`balance-validator.md` **v0.2**（978 行）、`enemies-modifiers.md` **v0.1**（1653 行）；**旁证**：`run-structure.md` **v0.1**（765 行，T30 同期落盘）、`game-concept.md` **v2.5**、`systems-index.md` **v1.4**、`art-bible.md` **v0.9** |
| 参照 | AR-001 v0.1（16 findings）/ AR-002 v0.1（25 findings）的评审格式与严重度口径；CN-002 v2.5 §16；索引 §9.2 三项工程答复（floor `fdiv` / façade 单向依赖 / 排序全序） |
| 结论 | **S8 v0.2：PASS（带 2 条低）** · **S14 v0.2：CONCERNS（1 中 + 2 低）** · **S9 v0.1：PASS（带 2 条低）** · **交叉面（S9 ↔ S10）：CONCERNS（2 高 + 2 中 + 1 低）** |
| findings | **12 条：高 2 / 中 5 / 低 5**（R-01..R-12）；**已在本次回合同步回修 10 条**，余 2 条登记待工程 / 后续波次 |

> **落版说明（必须读）**：T31 原派 **engineering-lead（程基岩）**，该成员本轮执行 4m32s 后因 **429「使用量已超出频率限制」（重置时间 2026-12-24 21:30:57 UTC+8）** 失败，未产出任何评审内容；**同期 design-strategist 也以同一 429 失败**（T29 只落盘了 CN-002 v2.5 与 S14 v0.2 的头部/正文部分）。**本文件不是该成员的评审产出**，而是**主理人按既定 T31 核对清单、逐份读落盘文件后自行代评**；S10 v0.1 与索引 v1.4 亦由主理人代笔落盘。**建议额度重置后由 engineering-lead 独立复核一遍本文的高 / 中 findings**，再进入下一波 S11。本文不虚构任何成员的结论或签名。

---

## 1. 评审范围与方法

| 项 | 口径 |
|---|---|
| 只读 | 本评审**不改规则数值 / 档位 / 命名文法**；只查「契约是否自洽、跨文档是否同源、断言是否可测、调用序是否唯一、版本引用是否对齐」 |
| 方法 | ① 头表 / 附录 A / 附录 C 三处版本与关闭状态交叉；② 关键常量与调用点在 S8 / S9 / S10 / S14 / 索引 §7 之间逐值比对；③ 对新增的 S10 调用序做「谁调谁、同帧几次」的算术复算；④ 键集不相交与文本 lint 口径核对 |
| 严重度 | **高** = 会产生错误运行结果（双份结算 / 编号错位）；**中** = 契约歧义或声称关闭但正文未同步；**低** = 版本串 / 措辞 / 登记类，不阻塞实现 |

### 1.1 逐份结论

| 文档 | 结论 | 主要依据 |
|---|---|---|
| **S8 v0.2**（void-chaos） | **PASS**（2 低） | C-2 / C-6 / C-7 三条关闭均已落到附录 C 正文，§4.4 / §4.4.7 / §8.3 第 11 项三处「基数未定」已改；16 断言 / 18 用例 / 11 占位 / 5 穷举不变；`S8_KEY_SET` 4 键不变 |
| **S14 v0.2**（balance-validator） | **CONCERNS**（1 中 + 2 低） | 头表声称「关 C-1 / C-2 / C-10」且 §3.5 / §4.8 已写 `INITIAL` 确认，但**附录 A 缺 v0.2 行、附录 C 三条仍写「待用户确认 / 交 S9 / 只留键」**（R-05）；上游版本串滞后（R-07）；§4.8 ③ 第 11 项口径未跟 S8 v0.2 同步（R-11） |
| **S9 v0.1**（enemies-modifiers） | **PASS**（2 低） | 16 断言 / 20 用例 / 12 方法 `CombatWorld` / 19 键自洽；`TTK_PROXY_HP_MILLISU 80000`、`DISTORT_SELF_DMG_BASIS` 已回填；头表与 §7.1 的上游版本串滞后（R-06）、附录 C-5 可关闭（R-06 附） |
| **交叉面 S9 ↔ S10** | **CONCERNS**（2 高 + 2 中 + 1 低） | 主理人代笔的 S10 v0.1 与 S9 v0.1 之间：`roomSeq` 语义冲突（R-02）、清房双份回复（R-01）、Boss 房预算口径（R-03）、同名事件（R-04）、结算伤害字段无 owner（R-09 附） |

---

## 2. Findings（R-01..R-12）

### 2.1 高（2 条）

**R-01（高）· 清房 `+5%` 回复被调两次 → 双份回复**

- **位置**：`run-structure.md` v0.1 §4.2 硬序 2 第 3 步、§4.5 表第 3 步、§8.2 P08；对照 `enemies-modifiers.md` v0.1 **§5.2 `tickEnemies` 第 6 步（L1044）**。
- **证据**：S9 在清房判定同刻已执行 `healPlayer(player.hpMaxMilliSU × HEAL_ROOM_CLEAR_PCT(5) div 100, ROOM_CLEAR)`（「清房 +5%（同刻自动，§4.5）」），并同时发 `ROOM_CLEARED{roomSeq: state.roomSeq}`；S10 接到 `ROOM_CLEARED` 后又调一次 `S9.healPlayer(+HEAL_ROOM_CLEAR_PCT 5%)`。
- **影响**：每房回复 **10%** 而非 5%（`hpMax 100,000` → 10,000 而非 5,000），`MODF_ANTIHEAL` 下 5,000 而非 2,500；直接破坏 P4「强必有代价」与 S9 §4.5 的回复来源表、S9-A06 / S9 P08。
- **回修**：S10 §4.2 删第 3 步的 `healPlayer` 调用，改为「S9 已在 `ROOM_CLEARED` 同刻自动执行 +5%，S10 只记 `HEAL_APPLIED` 事件（读 S9 结果）」；§4.5 表第 3 步同步；§8.2 P08 的期望值保持 80,000 → 85,000（**一次**）；**硬序 2 改为「先 S8 `onRoomClear`，再 `rollDrop`」**。
- **状态**：✅ 本次回合已修（S10 v0.1 内，不改规则体系）。

**R-02（高）· `roomSeq` 两套语义：S9 层内 0..4 vs S10 全局 0..14**

- **位置**：`enemies-modifiers.md` §3.2 L248（`roomSeq: int, # 由 S10 传入（本层第几房，0 基）`）、§3.6 `DropResult{roomSeq}`、§5.1 `beginRoom` 第 1 步 `state.roomSeq = roomIdx`、§7.6 签名 `rollDrop(..., roomSeq: int, ...)`；对照 `run-structure.md` §3.3 `roomSeq = layerIdx×5 + roomIdx`、§4.2 第 4 步 `rollDrop(node.dropTableId, node.dropSeed, node.roomSeq, ...)`。
- **影响**：`DropResult.roomSeq` 与 `EnemyDirectorState.roomSeq` 不同源 → 掉落日志、保底 `roomsSinceModifier` 记账、S11 `FirstSeenRow.roomSeq` 会按两种编号混写；`state.roomSeq` 若被 S10 写成 14 会让 S9 的清房事件载荷与 `waveBudget` 的 `roomIdx` 脱节。
- **回修**：**S10 传给 S9 的一律用 `node.roomIdx`（层内 0..4）**：`beginRoom(..., node.roomIdx, ...)`、`rollDrop(..., node.roomIdx, ...)`；**全局 `roomSeq` 只留在 S10 自有字段**（`RunStructureState.roomSeq` / `nodes[].roomSeq` / `DropRecord.roomSeq` / `FirstSeenRow.roomSeq` / `Settlement.roomSeqEnd`），不进 S9 调用参数。S10 §3.3 的 `buildNodes` / §4.2 / §4.5 / §8.1 A08 / A09 / P08 / P10 / P11 同步加 1 句口径注。
- **状态**：✅ 本次回合已修（S10 v0.1 内）。

### 2.2 中（5 条）

**R-03（中）· Boss 房 `waveBudget` 口径被放大 1.4 倍**

- **证据**：S9 §4.9.1 的模板约束例写「1.0 `WAVE_V1_BOSS_WEAVER 1,125,000 = budget(1)`、`WAVE_V1_BOSS_FINAL 1,350,000 = budget(2)`」即 Boss 按 `(layerIdx, 0, true)` 约束；S10 §4.1 让 Boss 房 `roomIdx = 4` 并经 `beginRoom` 传给 `waveBudget(layerIdx, 4, true)`：层 0 → **1,260,000**、层 1 → **1,575,000**、层 2 → **1,890,000**（`×(1000 + 4×100) div 1000`）。
- **影响**：模板仍不超预算（`checkTemplate.ok` 恒 true），但 Boss 房压力比 S9 的标定意图低 ~40%；S14 的 `Simulation` 节奏指标会偏。
- **回修**：S10 §4.1 加「Boss 房的 `roomIdx` 传 4 给 `beginRoom` 作层内房序（S9 的 `state.roomSeq`），但 `checkTemplate` 的预算判定按 S9 §4.9.1 的 Boss 行 `(layerIdx, 0, true)` 复核」；**或**由 S9 明确「Boss 房 `roomIdx=4` 的预算为 ×1.4」。**主理人处置**：不改 S9、不新增规则，S10 在 §4.1 / 附录 C 登记为**预算口径差异**，交 S14 v0.2 标定（登记，不阻塞）。
- **状态**：✅ 已登记（S10 附录 C 新增 C-9；S9 未改）。

**R-04（中）· S10 自有事件与 S9 / S8 同名、载荷不同**

- **证据**：`S10Evt` 的 `ROOM_CLEARED{roomSeq, elapsedMs, targetMs}` / `DROP_ROLLED{roomSeq, draws[], pityTriggered}` / `ENTROPY_VENTED{roomSeq, src, delta}` 与 S9 `ROOM_CLEARED{roomSeq}` / S9 `DROP_ROLLED{roomSeq, draws[], pityTriggered}`、S8 `ENTROPY_VENT{src, delta}` 同名；S10 附录 C-4 只登记了 `LAYER_MODS_DRAWN` ↔ `LAYER_MODS_REVEALED` 这一对。
- **影响**：工程若用单一事件总线按名分发，会出现重复消费 / 载荷字段缺失。
- **回修**：S10 §3.5 表加「**S10 事件一律加 `s10.` 前缀或在实现层用不同 enum**（`S10_ROOM_CLEARED` / `S10_DROP_ROLLED` / `S10_ENTROPY_VENTED`）」的注；S10 附录 C-4 扩为登记全部 3 对同名事件。
- **状态**：✅ 已登记并加注（S10 内）。

**R-05（中）· S14 v0.2 头表声称「关 C-1 / C-2 / C-10」，附录 A / C 未同步**

- **证据**：S14 v0.2 L7 / L8 / L13 已写「用户 2026-12-24 确认 INITIAL 锚点与 `--release` 门；关闭附录 C 的 C-1 / C-2 / C-10」；但 **附录 A 只有 v0.1 行**（L929），**附录 C 的 C-1（L955）仍写「CN-002 未回写，待用户确认后可由 CN-002 v2.5 补 1 段」**（CN-002 v2.5 已落盘）、**C-2（L956）仍写「自伤基数未定 / 交 S9」**（S9 v0.1 已定）、**C-10（L964）仍写「S9 填值后 S14 不改结构」**（`TTK_PROXY_HP_MILLISU = 80000` 已回填）。
- **影响**：评审 / 索引按附录 C 读会得到「3 条仍未决」的错误结论；S14-A10 的 `pendingFamilies` 口径也会被误读。
- **回修**：补 **附录 A v0.2 行**；附录 C 的 C-1 / C-2 / C-10 三条改「已关闭」并写落点（CN-002 v2.5 §8.2 / S9 v0.1 §4.4·§4.10 / S14 v0.2 §4.8 ③）；§4.8 ③ 的第 11 项注同步（见 R-11）。
- **状态**：✅ 本次回合已修（S14 v0.2 内，只改状态与登记，不改规则 / 断言 / 用例）。

**R-06（中）· S9 v0.1 头表与 §7.1 的上游版本串滞后**

- **证据**：S9 L9 上游写 `CN-002 v2.4` / `GDD-S8 v0.1.1` / `GDD-S14 v0.1` / `本索引 v1.1` / `ART-001 v0.8`；§7.1 输入表同样写 `S8 v0.1.1` / `S14 v0.1` / `CN-002 v2.4`；附录 C-5 写「ART-001 v0.9 未落 → 按 v0.8 引」。落盘实际值 = **CN-002 v2.5 / S8 v0.2 / S14 v0.2 / 索引 v1.4 / ART-001 v0.9**。
- **影响**：实现方按旧版号找条款号会错位（ART-001 v0.9 只改引用串 + 图标预算，条款号未变，故无实质画法冲突）。
- **回修**：S9 头表上游 / §7.1 两处版本串同步；附录 C-5 标「v0.9 已落（T26），条款号复核无冲突 → 已关闭」。**S9 正文规则 / 16 断言 / 20 用例不改**。
- **状态**：✅ 本次回合已修（S9 v0.1 内仅引用串）。

**R-07（中→低，按影响降级为中）· S14 v0.2 上游版本串与附录 B 标题滞后**

- **证据**：S14 v0.2 L9 上游写 `GDD-S8 v0.1.1` / `本索引 v1.0` / `ART-001 v0.8`；L895 常量表写 `CN-002 v2.4`；L933 附录 B 标题「与 **CN-002 v2.4** 的条款对照」；L778 索引 v1.0 注。
- **回修**：同步为 `S8 v0.2` / `索引 v1.3`（T29 时点）/ `ART-001 v0.9` / `CN-002 v2.5`；附录 B 标题改 v2.5。**不改锚点 / 断言 / 报告 schema**。
- **状态**：✅ 本次回合已修。

### 2.3 低（5 条）

| # | 发现 | 位置 | 处置 |
|---|---|---|---|
| **R-08** | **S8 v0.2 头表仍写「只读 S1–S7」，但新增上游引用了 S9 v0.1 / S14 v0.2** | void-chaos L7 / L9 | 头表改「只读 S1–S7；S9 / S14 仅只读引用（不写、不重算）」；✅ 已修 |
| **R-09** | **`Settlement.damageDealtMilliSU` / `damageTakenMilliSU` 无 owner**：S7 `CastResult` 只给单次施放，S9 `PlayerState` 无累计字段 | run-structure §3.7 对照 S9 §3.7 / S7 §3.3 | S10 §3.7 加注「两字段为**结算记账槽位**，由工程在 `finishCast` / `damagePlayer` 处累加；S10 不自算、S7/S9 不为此改结构」；✅ 已登记 |
| **R-10** | **层→Boss 映射与 `EnemyDef.depthMin/depthMax` 未交叉核对** | run-structure §4.1 对照 S9 §3.1 / 附录 C-10 | S10 附录 C 加 1 行登记：只选 `templateId`，`depthRange` 由 S9 校；若冲突记 S10 附录 C、**不改 S9**；✅ 已登记 |
| **R-11** | **S14 §4.8 ③ 仍把第 11 项当「交 S9 未定」，与 S8 v0.2 §8.3 第 11 项「已回填」不一致** | balance-validator L39 / L111 / L595 / L599 / L909 对照 void-chaos §8.3 第 11 项 | S14 §4.8 ③ 注改为「11 项 = S14 实标 10 项 + 第 11 项 `DISTORT_SELF_DMG_BASIS` 已由 S9 v0.1 回填（`MAX_HP_PCT` / `LETHAL=false`），不再进 `pendingFamilies`」；✅ 已修 |
| **R-12** | **`S10_KEY_SET` 12 键与 S9 `template.layer.banner` 的功能邻近（层进度 vs 词条标题）** | run-structure 附录 D 对照 S9 附录 D | 非键冲突（`template.run.*` vs `template.layer.*` 不相交）；只提示工程 HUD 排版别把两条挤进同一 banner 位；登记，不阻塞 |

---

## 3. 交叉复算（逐值，供核对）

| # | 复算 | 结果 |
|---|---|---|
| 1 | 读法 A 房数：`3 × (4 + 1)` | **15 间**；`roomSeq = layerIdx×5 + roomIdx` → Boss 在 4 / 9 / 14 ✅ |
| 2 | 层目标：`4×60000 + 90000 + 30000` | **360,000 ms = 6.0 min**；3 层 **1,080,000 ms = 18.0 min** ∈ [900,000, 1,200,000] ✅ |
| 3 | Boss 预算（S10 传 `roomIdx=4`）：`900,000 × [1000,1250,1500]/1000 × 1.4` | 层 0/1/2 = **1,260,000 / 1,575,000 / 1,890,000**；S9 模板约束例按 `(l,0,true)` = **900,000 / 1,125,000 / 1,350,000** → 差 ×1.4（R-03 登记） |
| 4 | 清房回复：`100,000 × 5 div 100 = 5,000`（一次）；`MODF_ANTIHEAL` → 2,500 | S9 §5.2 同刻一次；**S10 不得再调**（R-01） |
| 5 | 层首回复：`100,000 × 20 div 100 = 20,000`（S9 `beginLayer` 第 5 步） | S10 `enterLayer` 不另调 ✅ |
| 6 | 泄熵：清房 −12 × 15 次（含 3 Boss）、层起 −20 × 3 次 | Boss 房也 −12（S8 C-7 已关闭）；`RUN_END` 后 0 次 `LAYER_START` ✅ |
| 7 | 全虚冷却：`9 念 → 2250×70 div 100 = 1575`；`12 念 → 3000×90 div 100 = 2700` | S14 v0.2 锚点注 ③ `anchor.fullvoidcd` 双行 ✅（S8 C-2 已关闭） |
| 8 | 自伤：`want = max(1, hpMax×8 div 100)` → `8,000`；`newHp = max(1, hp − want)`，护体先吸收 | S9 v0.1 / CN-002 v2.5 §4.4；S8 C-6 已关闭 ✅ |
| 9 | 枚举集 4 套规模 | 1,224,561 / 7,544,865 / 11,102,666 / 22,132,782（S14 v0.2 未改）✅ |
| 10 | 键集不相交 | S5 22 / S6 14 / S7 8 / S8 4 / S9 19 / S10 12 / S14 ∅ → 两两不交 ✅ |
| 11 | 断言 / 用例数 | S8 16+18 / S14 12+16（+34 外部）/ S9 16+20 / S10 15+16 ✅ |

---

## 4. 回修清单与状态（**本次回合已同步执行**）

| # | 回修文件 | 改动 | 状态 |
|---|---|---|---|
| 1 | `run-structure.md` v0.1 | 删清房重复 `healPlayer`、硬序 2 改两步、`roomSeq` 改传 `node.roomIdx`、Boss 预算口径登记、事件名前缀注、结算伤害字段注、depthRange 登记 | ✅ |
| 2 | `balance-validator.md` v0.2 | 补附录 A v0.2 行、附录 C 的 C-1/C-2/C-10 标已关闭、§4.8 ③ 第 11 项注、上游版本串 + 附录 B 标题 | ✅ |
| 3 | `enemies-modifiers.md` v0.1 | 头表上游 / §7.1 输入表版本串同步、附录 C-5 标已关闭（**仅引用串**） | ✅ |
| 4 | `void-chaos.md` v0.2 | 头表「只读 S1–S7」补 S9/S14 只读引用注 | ✅ |
| 5 | `systems-index.md` v1.4 | 登记 AR-003 与回修结果（§6「AR-003 评审与回修登记」段 / §9.4 两行 / 附录 A v1.4 行） | ✅ 已同步 |

> **未改**：CN-002 v2.5、S1 v0.3 / S2 v0.5 / S3 v0.4 / S4 v0.3 / S5 v0.3 / S6 v0.2 / S7 v0.2、ART-001 v0.9、AR-001 / AR-002 原文。**回修只动状态 / 引用串 / 登记 / 调用序措辞，不动任何规则数值、档位、命名文法、断言编号、用例期望值。**

---

## 5. 遗留与下一步

| # | 遗留 | 归属 |
|---|---|---|
| 1 | **额度重置后由 engineering-lead 独立复核本文高 / 中 findings**（2 高 + 5 中），确认回修未引入新问题 | engineering-lead（21:30:57 后） |
| 2 | **R-03 Boss 预算 ×1.4 口径**：S14 v0.2 标定阶段 ③ 或试玩后决定「Boss 房按 `roomIdx=4` 还是 `0` 判预算」 | S14 / 用户 |
| 3 | **S11 图鉴与元进度**（`codex-meta.md`）：接 `Settlement.codexPayloads[]`、R-21 47 张图标预算（ART-001 v0.9 §8.1）、`ui_form_<formId>.png` 命名与工程核对 | 下一份（按索引 §9.1） |
| 4 | S12 / S13（`share-code-seed.md` / `save-platform.md`） | Phase 2 收尾 |
| 5 | Phase 3 正式引擎架构 ADR（Godot 4.x）+ Spike（GDScript 池化 / UI 控件树重建、`world.query` 预算、S14 穷举 60 s 预算） | engineering-lead |
| 6 | ~~索引下次修订合并 AR-003 回修结果~~ → 已在 v1.4 同回合完成 | 主理人 |

---

## 附录 · 与 AR-001 / AR-002 的口径连续性

- 严重度口径沿用 AR-001（高 1 / 中 5 / 低 10）与 AR-002（高 2 / 中 12 / 低 11）；本波 **12 条（高 2 / 中 5 / 低 5）**。
- 「只登记、不擅改上游」「回修不改 AR 原文」「数值唯一出处」三条红线沿用。
- AR-002 §4.3 的 11/11 复算与 `PURE_PAN` 穷举结论（MVP 0 命中 / 1.0 权重 2 990 例）本波未重开，仍有效。
- 索引 §9.2 的三项工程答复（`fdiv` floor / façade 单向依赖 / 排序全序）本波新增的 S10 全部遵守：S10 不写 S2 判定、不实现第二份 `mix32`、不依赖 `Dictionary` 遍历序或 `sort_custom` 稳定性。
