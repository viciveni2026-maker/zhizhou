# 《织咒》项目成果包 · 说明文件

| 字段 | 内容 |
|---|---|
| 快照时间 | 2026-12-25 |
| 来源工作区 | `G:/WorkBuddy/spaces/2026_12_21_19-36-11` |
| 本包路径 | `C:/Users/13654/Desktop/织咒_项目成果_2026-12-25/` |
| 文件总数 | **39** 个（含 33 份 Markdown） |
| 总大小 | 14.82 MB |
| 用途 | 阶段性交付 / 交接 / 后续开发起点 |

> 本包是**成果快照**，不是可运行工程：全部内容为 Markdown 设计文档 + 3 张画风示意图，**没有 Godot 工程、没有 `.gd`/`.tscn`/`.tres` 代码与资源**。

---

## 1. 项目是什么

一款面向 **PC / Steam** 的 2D Roguelite 技能合成游戏，代号《织咒》。核心是**实时咒线构筑 + 释放**：玩家把爻符按五行（金木水火土）+ 隐藏属性「虚」配比编排成咒线，比例决定法相（技能形态），顺序与相邻关系产生修正，施放时按段结算。

**已定稿的关键决策**

| 项 | 结论 |
|---|---|
| 概念方向 | C《织咒》（三方向提案中选定） |
| 题材口径 | 「织法」——咒线=丝线/经纬、五行=五色丝、虚=断线、法相=织成的纹样；建筑/地点专名不进任何规则键 |
| 数值地基 | `E100 = w×(100+C)`，`C = clamp(左+右, −40, +25)`；9 档 8 阈值、每 5% 一档；`cooldownMs = 总念费×250ms`；`finalCooldownMs` 叠加虚显 −30% 与过载 +20% |
| 局结构（读法 A） | 3 层 ×（4 普通房 + 独立 Boss 房）= 15 间；层 6.0 min；整局 ≈18 min |
| 画风 | A 手绘矢量霓虹（主体）+ C 水墨平涂霓虹（场景底）；虚=无彩·无相 |
| 引擎 | **Godot 4.x**（引擎初评 v0.4 加权 4.25 首推；具体 stable 小版本待钉） |
| 平台/规格 | PC / Steam；最低 Steam Deck **1280×800**；键鼠 + 手柄全流程 |
| 语言 | 中英双语 `textKey + zh + en`；英文宽度 ×1.35、2 行 |
| 可访问性 | **Standard 起步** |
| 范围 | MVP 做初现记录 / 最小本地存档；篆码 UI、云存档、Steam 成就、半颗念点等归 1.0 |

## 2. 完成度（三口径，避免误读）

| 口径 | 完成度 | 说明 |
|---|---|---|
| **设计文档** | **100%** | S1–S14 十四份系统 GDD 全齐 + CN-002 + ART-001 + 索引 + 4 份评审 + 主架构 + 4 份 ADR |
| **整体游戏交付** | **约 20–25%** | 按实现 / 资产 / QA / 发布工作量加权；文档阶段基本走完，工程尚未动工 |
| **可玩内容 / 代码** | **0%** | 无原型、无垂直切片、无运行资产、47 张法相图标未产出 |

> 「团队任务已完成」≠「游戏已完成」。本包代表**规则设计基本成型、技术架构刚出首版、工程尚未开始**。

## 3. 目录结构与全量清单

```
织咒_项目成果_2026-12-25/
├── README_项目说明.md          ← 本文件
├── 后续任务指令.md              ← 下一步怎么走（可直接复制执行）
├── design/                     ← 概念、GDD、美术
│   ├── concepts/               （1 份概念方向提案）
│   ├── gdd/                    （CN-002 + 索引 + systems/ 14 份系统 GDD）
│   └── art/                    （ART-001 + 2 份可访问性文档 + style-sketches/ 6 张图）
├── docs/architecture/          ← 引擎初评 + 3 波评审 + 主架构 + 架构评审 + adr/ 4 份 ADR
└── 进度日志/                   ← 3 份工作日志（历史决策与回修记录）
```

### 3.1 核心文档（Markdown，按阅读优先级）

| 文件 | 行数 | 大小 | 说明 |
|---|---:|---:|---|
| `design/art/2026-12-24-accessibility-crosscheck.md` | 181 | 30.3 KB | ART-A11Y-002 v0.1 · 16 份交叉核对 + R-21 图标规格 + 质量门 |
| `design/art/accessibility-tier-matrix.md` | 96 | 20.4 KB | ART-A11Y-001 v0.1 · Basic/Standard/Comprehensive 三级 + 15 条特性矩阵 |
| `design/art/art-bible.md` | 864 | 126.3 KB | ART-001 v0.9 · 美术圣经（画风 A 主体 + C 场景底，R-21 图标预算） |
| `design/concepts/2026-12-21-concept-directions.md` | 584 | 46.2 KB | 概念方向提案（A/B/C 三方向，用户选 C《织咒》） |
| `design/gdd/game-concept.md` | 1025 | 118.7 KB | CN-002 v2.5 · 概念定稿，Phase 2 唯一上游 |
| `design/gdd/systems-index.md` | 531 | 187.5 KB | SYS-INDEX v1.5 · 14 份系统 GDD 索引 / 依赖 / 质量门 / 裁定登记 |
| `docs/architecture/2026-12-21-engine-selection-preliminary.md` | 339 | 36.9 KB | 引擎初评 v0.4（加权 4.25 首推 Godot 4.x） |
| `docs/architecture/2026-12-22-gdd-review-wave1.md` | 396 | 48.8 KB | AR-001 v0.1 · 首波 16 findings 评审 |
| `docs/architecture/2026-12-23-gdd-review-wave2.md` | 278 | 53.8 KB | AR-002 v0.1 · 25 findings 评审 |
| `docs/architecture/2026-12-24-gdd-review-wave3.md` | 153 | 16.7 KB | AR-003 v0.1 · 12 findings（主理人代评） |
| `docs/architecture/2026-12-24-phase3-architecture-review.md` | 181 | 24.8 KB | ARCH-REVIEW-001 v0.1 · 架构评审 + AR-003 独立复核 + N-01..N-08 + Spike 计划（CONCERNS） |
| `docs/architecture/2026-12-24-phase3-architecture.md` | 258 | 24.5 KB | ARCH-001 v0.1 · Phase 3 主架构（Godot 4.x 可实施映射，CONCERNS） |
| `docs/architecture/adr/ADR-001.md` | 71 | 7.3 KB | ADR-001 引擎与版本（Accepted 有条件） |
| `docs/architecture/adr/ADR-002.md` | 82 | 9.8 KB | ADR-002 数据 authoring 与资源格式（Accepted 有条件） |
| `docs/architecture/adr/ADR-003.md` | 71 | 8.4 KB | ADR-003 确定性与复现（Accepted） |
| `docs/architecture/adr/ADR-004.md` | 62 | 7.1 KB | ADR-004 性能与池化（Accepted 有条件） |
| `docs/architecture/adr/ADR-005.md` | 151 | 14.9 KB | ADR-005 S14 穷举的并行化与内环内联（Accepted **v1.2**：D1–D9，含 §5.2 真实枚举器 V4） |

### 3.2 十四份系统 GDD（`design/gdd/systems/`）

| 文件 | 行数 | 大小 | 系统 |
|---|---:|---:|---|
| `adjacency-effective-weight.md` | 463 | 38.1 KB | S3 相邻有效权重 / 生 tag |
| `attribute-weight-model.md` | 490 | 37.6 KB | S1 属性权重 / 念费 / 微爻 |
| `balance-validator.md` | 979 | 97.4 KB | S14 平衡与校验管线（锚点 / 穷举 / --release 门） |
| `cast-combat.md` | 1298 | 125.0 KB | S7 施法与战斗执行 |
| `codex-meta.md` | 610 | 48.6 KB | S11 探索图鉴与元进度 |
| `enemies-modifiers.md` | 1653 | 165.9 KB | S9 敌人 / 抗性 / 词条 / 掉落 |
| `line-editor-preview.md` | 979 | 99.8 KB | S6 咒线编辑器与预览 |
| `modifier-syntax.md` | 453 | 36.5 KB | S4 修饰句法 |
| `ratio-resolver.md` | 926 | 93.0 KB | S2 九档判定 / 命名文法（唯一判定源） |
| `run-structure.md` | 775 | 64.7 KB | S10 局结构与层推进（调用序唯一权威） |
| `save-platform.md` | 575 | 42.9 KB | S13 存档与平台 |
| `share-code-seed.md` | 558 | 44.5 KB | S12 篆码与种子 |
| `spell-form-registry.md` | 1132 | 110.5 KB | S5 法相库 47 条 / params 唯一数值源 |
| `void-chaos.md` | 1267 | 118.0 KB | S8 虚 / 熵 / 失真 / virtualSeedFor |

### 3.3 其余文件

| 文件 | 行数 | 大小 | 说明 |
|---|---|---|---|
| `.github/workflows/ci-l1.yml` | 140 | 4.9 KB | **CI L1 功能门**（GitHub 托管 runner：Python 内核三件 + Godot 功能套件 + gate.py 判定） |
| `.github/workflows/ci-perf.yml` | 146 | 6.8 KB | **CI L2/L3 性能门**（自建 runner，默认现成 Windows 机：环境自检 → 探针 → release N 轮 → L1/L2/L3 → D6 重测） |
| `code/ci/gate.py` | 389 | 17.4 KB | **三层门唯一判定实现**（0 PASS / 1 FAIL / 2 INCONCLUSIVE） |
| `code/ci/measure_d6.py` | 209 | 9.1 KB | **ADR-005 D6 重测**：公式值 vs 实测最优 vs 余量 → KEEP/ADJUST/REOPEN-D7 |
| `code/ci/check_env.ps1` | 132 | 5.4 KB | **环境自检**（Godot / 导出模板 / Python / 产物 / 探针基线 / 电源方案 / CPU），表格 + `-Json` |
| `.gitignore` / `.gitattributes` | 33 / 30 | — | 构建产物不入库；全仓库行尾统一 LF（Windows 本机 + Linux CI 同一套脚本） |
| `design/art/style-sketches/A手绘矢量霓虹.png` | — | 4.51 MB | 画风示意图 / 缩略图（3 套：A/B/C） |
| `design/art/style-sketches/B像素霓虹.png` | — | 3.78 MB | 画风示意图 / 缩略图（3 套：A/B/C） |
| `design/art/style-sketches/C水墨平涂霓虹.png` | — | 4.46 MB | 画风示意图 / 缩略图（3 套：A/B/C） |
| `design/art/style-sketches/_thumbs/A手绘矢量霓虹.jpg` | — | 76.5 KB | 画风示意图 / 缩略图（3 套：A/B/C） |
| `design/art/style-sketches/_thumbs/B像素霓虹.jpg` | — | 95.6 KB | 画风示意图 / 缩略图（3 套：A/B/C） |
| `design/art/style-sketches/_thumbs/C水墨平涂霓虹.jpg` | — | 49.3 KB | 画风示意图 / 缩略图（3 套：A/B/C） |
| `进度日志/2026-12-21.md` | 49 | 9.2 KB | 工作日志（append-only 历史记录） |
| `进度日志/2026-12-23.md` | 20 | 2.9 KB | 工作日志（append-only 历史记录） |
| `进度日志/2026-12-24.md` | 24 | 6.1 KB | 工作日志（append-only 历史记录） |
| `进度日志/2026-12-26.md` | 63 | 15.2 KB | 工作日志 2026-12-26 四段：T0 复核+内核 / Godot+Spike / release 复测 / ADR-005 并行化 |
| `进度日志/2026-12-27.md` | 71 | 6.9 KB | 工作日志 2026-12-27：接真实枚举器（V4）+ D9 + S14 判定核心 + 46 断言注册表 + DEF-01 |
| `docs/architecture/2026-12-26-t0-复核记录.md` | — | — | ARCH-CHECK-001 · T0 落盘复核（确认通过，CONCERNS 维持） |
| `docs/architecture/2026-12-26-阻塞项台账.md` | 122 | 18.4 KB | ARCH-LEDGER-001 · B/N 阻塞项三段式台账 + 9 项拍板清单 + 变更记录 |
| `docs/architecture/2026-12-26-spike-执行手册.md` | 268 | 18.5 KB | SPIKE-RUNBOOK-001 · 工具链、夹具结构、跑法、阈值 vs 实测、计量纪律、§10 spike5 / §11 spike6 |
| `docs/architecture/2026-12-26-release-复测报告.md` | 214 | 14.7 KB | SPIKE-RELEASE-001 v0.3 · editor vs release 3 轮复测 + spike4 并行化 + 热降频态 |
| `docs/architecture/2026-12-27-真实枚举器-spike5报告.md` | 107 | 6.3 KB | **SPIKE-ENUM-001 v0.1 · S14 真实枚举器口径（ADR-005 V4）** |
| `docs/architecture/2026-12-27-S14判定核心与46断言注册表.md` | 116 | 8.1 KB | **S14-JUDGE-001 v0.1 · 判定核心（A08/A09/A10）+ 46 条断言逐条状态 + DEF-01** |
| `docs/architecture/2026-12-27-本机可用性与分层性能门.md` | 96 | 6 KB | **PERF-GATE-001 v0.1 · 本机能判哪些门 + 热态探针 + 基线重建规则** |
| `docs/architecture/2026-12-27-CI-GitHub-Actions-设计.md` | 190 | 9.9 KB | **CI-DESIGN-001 v0.1 · 三层门落点（L1 托管 / L2L3 自建）+ 仓库 bootstrap + runner 注册 + DEF-02** |
| `code/rule_kernel/` | — | — | Python 参考内核 + 94 条黄金向量（86/86 GDD 夹具 PASS）+ `enum_ref.py` 真实枚举 + **`s14_judge.py` 判定核心（37 向量）** |
| `code/godot/` | — | — | Godot 4.7.2 测试工程（golden + spike1..**6**，无 `src/` 运行资产） |
| `production/spike_results/` | — | — | Spike 归档（editor 单轮 + `release_3r/` 逐轮 JSON 与汇总 + `_history/`） |

## 4. 接手必读：五个单源契约

任何实现**不得复制出第二份定义**，只读引用即可：

| 契约 | 唯一所有者 | 含义 |
|---|---|---|
| 判定 / 命名文法 | **S2** `ratio-resolver.md` | 档位、席位、法相名、警告码唯一判定源 |
| 数值 | **S5** `spell-form-registry.md` `params` | 47 条 `FormEntry` 的唯一数值源 |
| 虚性种子 | **S8** `void-chaos.md` `virtualSeedFor` | 唯一派生源；S12 只编码不派生 |
| 调用序 | **S10** `run-structure.md` §4.2 | 层起 / 清房 / 局末硬序唯一权威 |
| 规范化字节流 / 门限 | **S14** `balance-validator.md` | `canonicalBytes` / `(len, ordinal)` / `anchorsVersionHash` / `--release` 门 |

另有：S11 `registerFirstSeen`（初现唯一权威）、S12 篆码、S13 `SaveEnvelope`、S9 `applySelfDamage`。键集 10 组组名互异不相交：S5 22 / S6 14 / S7 8 / S8 4 / S9 19 / S10 12 / S11 16(codex) / S12 12(code) / S13 12(save) / S14 ∅。

## 5. 质量门状态

| 门 | 判定 | 结论 |
|---|---|---|
| AR-001 / AR-002 | PASS（已回修闭环） | 首波 16 findings、第二波 25 findings 全部关闭 |
| AR-003（第三波，主理人代评） | CONCERNS | 12 findings（高 2 / 中 5 / 低 5），已回修 10 条；**独立复核已由架构评审补做** |
| T34 可访问性（ART-A11Y-001/002） | **CONCERNS** | 0 硬冲突、15 条特性 13 条已定可验、4 项专项全过；不阻塞 Phase 3 开工 |
| T33 架构评审（ARCH-REVIEW-001） | **CONCERNS** | 分层/映射/调用序/持久化/预算五面自洽；**不阻塞 Phase 3 开工，但阻塞 Phase 4 预制作门** |

### 5.1 重要状态说明

- **T33 的文件已完整落盘**（主架构 259 行、架构评审 182 行、ADR-001..004 共 290 行），但成员最终回传时遇到 `429 额度已用尽`（需购买加量包），**未经正式回传与跨成员汇编**。文件内容完整、自洽，可直接阅读；后续如额度恢复，建议让 engineering-lead 复核确认一次。
- **T34 已正常回传并完成**（质量门 CONCERNS，含 5 项待用户拍板）。
- 两份 CONCERNS 均属「可开工但有未闭环项」，按 SOP 不能跳过直接进 Phase 4。

## 6. 已知风险与阻塞项（进 Phase 4 前必须闭环）

### 6.1 架构评审 B-1..B-6

| # | 级别 | 阻塞项 | 2026-12-26 现状 |
|---|---|---|---|
| B-1 | 高 | S12 §4.2 位宽口径（81/82 bit → 17 字符）与 §5.1 / S12-A02（83 bit → 18 字符）矛盾，按 §4.2 实现会**自产码自拒** | 实现侧 **CLOSED**（取 18，算术已证明）；上游文本待回修授权 |
| B-2 | 高 | 持久化路径 `res://user/...` 在 Godot 导出后不可写；架构统一映射 `user://`，上游口径差只登记 | 实现侧 **CLOSED**（ADR-002 D6） |
| B-3 | 中 | R-03「交 S14 v0.2 标定」未落地：无 `deniedPpm` 3 指标、无 Boss 预算 ×1.4 标定项 | **OPEN 待拍板** |
| B-4 | 中 | 引擎小版本未钉 / Steam 绑定覆盖度未核实 / Forward+ vs Compatibility 未实测 | 小版本已钉 **4.7.2-stable** + release 导出链路已验；Steam/渲染管线/Deck 仍缺 |
| B-5 | 中 | 188 张 PNG 上限与 24px 描边下限未实测；描边保护与 ART-001 v0.9「纸白 1px」有口径差 | **OPEN 待实测**（需先定 188 vs 47 口径） |
| B-6 | 中 | 3 项工程 Spike 未执行（池化/UI 控件树、`world.query` 预算、S14 穷举 60 s） | 池化 **PASS**、`query` **PASS**、S14 **真实枚举口径 PASS**（真枚举+真序列化+真 sha256，8 worker 1.06 s，与 46 条断言保守可加 9.6 s / 门 60 s / **余量 6.3×**）；46 条断言真谓词待 Phase 4（V4b） |

### 6.2 独立复核新发现 N-01..N-08（摘要）

高：N-1（同 B-1）、N-2（同 B-2）；中：N-3（S10-A03 时序措辞）、N-4（S10 P08 的 `roomIdx=4` 残留）、N-5（`enemies-modifiers.md` 两份 `rollDrop` 伪码不一致，架构钉 §5.7 为实现权威）、N-6（`spawnArea/grantBuff/hasBlocker` 无 owner）；低：N-7（CI 退出码 `CONCERNS` 返 0）、N-8（缺口登记→承接版本→落盘核验缺台账）。详见 `docs/architecture/2026-12-24-phase3-architecture-review.md` §3。

### 6.3 可访问性侧

- **B-1（P0）**：`design/accessibility-requirements.md` **不存在**，却被 ART-001 §2.5、S5 §4.9、S6 §4.12、S7 §4.13、多份 GDD 头部、索引 §9.5 反复引用 → 分级无唯一权威源。
- **B-2（P1）**：听觉冗余全项目无条款、无验收项；**B-3（P1）**：2× 命名后缀与描边下限需工程确认。
- 3 组引用漂移（如 S11 引「ART §4.9」实际不存在，双语预算在 §5.1；S9 头部仍引 ART v0.8；索引 L302 引 S11 §4.6，图标映射实为 §4.3）。
- R-21 图标结论：96/48/24px 三槽去重后**仅 4 种栅格尺寸（24/48/96/192）**，上限 **47×4 = 188 张 PNG**；「≤24px 只缩不细化」给出 IoU ≥0.9 等可脚本化判据。

## 7. 需要拍板的事项

架构评审 §7 列出 **7 项**、可访问性侧 **5 项**，去重后核心是：Boss 房预算口径、S12 码长（18 字符 vs 上游「约 8–12」目标）、图标 188 张 vs 47 张母版、G12 两项口径、引擎小版本与 Steam 绑定、权威分级文件补建、上游回修授权、听觉冗余归属、M0 前是否冻结尺寸规格。**完整选项与影响见 `后续任务指令.md` §1。**

## 8. 建议阅读顺序

1. `design/gdd/game-concept.md`（CN-002 v2.5）——规则全貌
2. `design/gdd/systems-index.md`（SYS-INDEX v1.5）——14 份 GDD 的地图与裁定登记
3. `docs/architecture/2026-12-24-phase3-architecture.md` + `adr/ADR-00*.md`——怎么落地
4. `docs/architecture/2026-12-24-phase3-architecture-review.md`——**先读这份**，它列了所有阻塞项和 Spike 计划
5. `design/art/accessibility-tier-matrix.md` 与 `2026-12-24-accessibility-crosscheck.md`——可访问性门
6. `后续任务指令.md`——下一步

## 9. 未纳入本包的文件（透明说明）

| 排除项 | 理由 |
|---|---|
| `tmp_verify_w3.py / tmp_verify_w3b.py` | 临时校验脚本，非项目成果 |
| `.tmp_t29/patch_cn.py` | 一次性补丁脚本，非项目成果 |
| `设计肉鸽游戏技能合成.miora` | WorkBuddy 会话元数据（607 B），非项目成果 |
| `.workbuddy/ 其余配置` | 工具侧配置，与游戏内容无关 |

这些文件仍留在原工作区 `G:/WorkBuddy/spaces/2026_12_21_19-36-11`，未删除、未修改。

---

*本包由 WorkBuddy 于 2026-12-25 整理生成；只做复制与编写说明，未改动任何原始成果文件。*
