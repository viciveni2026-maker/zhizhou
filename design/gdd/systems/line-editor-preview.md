# 《织咒》GDD-S6 咒线编辑器与实时预览（Line Editor & Live Preview）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S6** |
| 系统编号 | **S6**（照 CN-002 §16.1） |
| 版本 | **v0.4**（下一波第 2 份；Phase 2 · **玩家可见层：织台（编辑器）+ 实时预览**；只读消费 S1–S5 + S8 纯函数，**0 重算**；**v0.2 = AR-002 回修**（R-06 `scope` 进缓存键 / R-07 UNDO·REDO 走 `previewFor` / R-08 `CastRequest.tokens` / R-09 P08 冷却 / R-10 `formatSec` 位值 + 21 处示例串 / R-16 `EditOp` 19 与 `ACT_CLEAR` / R-17 两处正文清理 / R-22 S5 键数措辞 / R-23 数据层 2 ms + UI diff）+ **S8 C-3 接入**（`entropy.runs` ← `distortInRuns`）+ **R-03 消费**（`entries[].boundaryIdx`）） |
| 变更记录 | 见 **附录 A**（**v0.2：AR-002 回修 10 条 + S8 C-3 接入**；v0.1 首版） |
| 上游 | **CN-002 v2.4**（§2 支柱 P1–P6 / §4.3 修饰注 / §5.3 Step 0–8 / §6.6 冷却叠加 / §9.3 预览 7 条 / §13.1 MVP「织台 = 列表型 UI」/ §14 风险）；**GDD-S1 v0.3**（§3.3 `RuneDef` 11 爻符 / §3.4 `Line`、`Token` / §3.6 常量 / §4.3 `LineErrorCode` E-01..E-09 + `LineErrorClass` / §5.1 `validateLine` / §7.2 `LineVerdict`）；**GDD-S2 v0.5**（§3.6 `ResolvedSpell` / §3.7 `Warning` / §4.9 `casting` / §4.10 `nextTierGap` + `diffWarnings` / §4.11 `verdictTrace` 9 key / §4.12 `Warning.args` 8 码 / §7.2）；**GDD-S3 v0.4**（§3.3 相激名 5 + 生 tag 5 / §3.4 `AdjacencyResult`）；**GDD-S4 v0.3**（§3.1 `ModifierId` / §3.3 修饰表（裂 2 / 延 1 / 穿 1 = MVP 3 个）/ §3.4 `Segment`、`SegmentList` / §4.1 附着 / §7.2）；**GDD-S5 v0.3**（§3.6 `textKey` / §4.8.1 `template.trace.*` 9 key / §4.8.4 `template.warn.*` 8 码 / §4.8.5 杂项 / §4.9 文案约束 / §7.2 `FormView`）；**GDD-S8 v0.1**（§4.5 `distortInRuns`（`entropy.runs` 唯一来源）/ §4.3 熵 / §4.6.1 `virtualSeedFor` / §7.5 D-2）；**ART-001 v0.7**（§5.1 视觉语汇 + 双语 ×1.35 + 1280×800 字号 20/16/14px / §5.2 织台 / §5.3 比例环 9 档 8 阈值 + 染点 / §2.5 色觉冗余 / §4.2 G12 配额）〔v0.8 对齐 CN-002 v2.3；v2.4 只补「硬直起算 / 泄熵边界」2 句对齐 GDD，画法不变〕 |
| 依赖 | S1（`validateLine` / `LineVerdict`）、S2（`resolveRatio` / `ResolvedSpell` / `warnings` / `nextTierGap` / `verdictTrace`）、S3（`adjacencyOf`）、S4（`compileSegments`）、S5（`resolveFormView` / `FormView`）、**S8（`distortInRuns` / `virtualSeedFor` 纯函数）**；**全部只读** |
| 被依赖 | **S7**（施法：吃 `CastRequest`）、**S14**（性能与文案 lint 回归）、工程 UI 层（唯一实现规格）；S11 图鉴可选复用织台视觉件，不依赖本文件数据 |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-23 |
| 状态 | 下一波产出 **v0.2**（**AR-002 回修闭环**；表格 / 接口字段小改，数值与 25 用例逐值不变 → 仅秒串与 P08 冷却按 R-09 / R-10 更正），待 engineering-lead 复核、用户审阅 |
| 数值约定 | 本文件**不拥有任何规则数值**：`p` / 档位 / 系数 / 冷却 / 熵 / 警告全读 S1–S5 的输出；S6 只做**显示格式化**（`formatTenths`（S5 提供）/ `formatSec`（本文件））。占位数值（`UNDO_DEPTH` 等）标 `[占位]` |
| 主题口径 | **「织台」** = 编辑器界面（玩家词）；咒线 = 丝线 / 经纬；属性 = 五色丝；虚 = 断线；法相 = 织成的纹样；势 = 织幅等第。**具体建筑/地点专名（墨夜经阁 / 织机楼阁 等）不进 `textKey`、`iconKey`、节点名、断言名** |
| 语言 | **中英双语**：UI 串全部走 `textKey`：S5 的 `FormView`（已按 locale 渲染）+ 本文件自持 **14 条**（附录 D，zh + en）；`locale ∈ {zh, en}`，en 为工作译文 |
| 可访问性 | **Standard 起步**（照 `design/accessibility-requirements.md`）；**最低规格 = Steam Deck 1280×800（16:10）**；手柄 + 触控板可完成全流程；不依赖悬停 |

> **怎么读这份 GDD**：S6 是**显示层与输入层**。它**不判阈值、不定档、不算系数、不拼名字、不选警告**——这些分别是 S1（校验）/ S3（修正）/ S2（九档·法相·名·警告）/ S4（段）/ S5（文案）的活。S6 只做四件事：① **编辑会话**（`EditorState` + `EditOp` → 存成一条线 / 撤销重做 / 保存 / 释放交接）；② **实时预览投影**（把同一份 `ResolvedSpell` + `FormView` 摆成玩家看得懂的织台：有效占比条 / 档位标 / 相激符 / 距下一档差 / 三行数字 / 法相区 / 警告栏）；③ **编辑态合法性反馈**（只渲染 S1 的 `UI_BLOCK` 六类）；④ **交互与配额**（键鼠 / 手柄 / 可访问性 / G12 警告不刷屏）。**发现上游口径问题只登记（附录 C），不擅改。**

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**把 S1 的合法性结果与 S2/S3/S4/S5 的结果，按帧摆成「可编辑的咒线 + 实时预览 + 悬崖警告」，并把玩家输入翻译成 `EditOp`；只显示与输入，不重算任何规则。**

### 1.2 本系统负责（in scope）

| # | 职责 | 说明 | 交付物 |
|---|---|---|---|
| 1 | **编辑会话状态** | `EditorState`（两条线 A/B × `LineState`、`activeLine`、焦点、模式、撤销栈、error）；每条线独立 12 念（U3） | §3.1–§3.2、§4.9 |
| 2 | **编辑动作** | `EditOp` **19 值（12 编辑 + 7 UI-only）**（放爻 / 放修饰 / 删 / 移序 / 改权重 / 清空 / 切线 / 撤销 / 重做 / 保存 / 释放 / 复制线（V1）+ UI-only）；可重绑 `ActionId` **15**（含 `ACT_CLEAR`）；逐个给可否与拒绝行为 | §3.3、§4.2、§4.11 |
| 3 | **只读管道调用** | 每个被接受的 op 恰一次 `validateLine → adjacencyOf → compileSegments → resolveRatio → resolveFormView`；被拒 op **不进 S2** | §4.1、§5.2 |
| 4 | **实时预览投影** | `PreviewView`：6 属性有效占比（主数字）+ 档位标、念费（念点 / 计量条）、相激符号与对撞名、距下一档差（逐属性 1 行）、三行数字、法相区（名 / 术式条目 / 附性·痕味条目 / 微相「染 X」/ 逆法印 / 逆法未现 info）、8 阈值悬崖警告（G12 配额） | §3.4、§4.3–§4.4 |
| 5 | **编辑态合法性反馈** | 只渲染 S1 的 `UI_BLOCK`（`E-01..E-05`、`E-08`）；`DATA` / `BUILD` 不进玩家流程 | §4.5–§4.6 |
| 6 | **错误与提示文案（自持 14 键）** | `template.err.*` 10 + `template.hud.cost` + `template.hud.distort` + `template.hint.cooling` + `template.hint.unsaved`（zh + en） | 附录 D、§8.5 |
| 7 | **交互与可访问性** | 键鼠 + 手柄两套默认映射（可重绑）；色盲双编码 / 文本缩放 100–150% / 动效减弱 / 提示可关；不依赖悬停 | §4.11–§4.12 |
| 8 | **释放交接** | `CastRequest{lineId, tokenSig, tokens, resolved, segments, locale}` → S7；冷却 / 充能 gate 读 S7 的只读 `canCast(lineId)` | §4.9、§5.7、§7.5 |
| 9 | **性能与缓存** | 有序 token 串 `tokenSig` 作缓存键；每 op ≤ 16 ms（P50）/ 33 ms（P99）；零网状重算 | §5.8、§7.4 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不做什么 | 归谁 | 依据 |
|---|---|---|
| 合法性判定（`E-01..E-09`、`ok`、`totalCost`） | **S1** `validateLine` | S1 §4.3 / §5.1；S1-A04 |
| 有效权重 `E100`、修正分 `C` | **S3** | S3 §4.2；S2-A12 |
| 九档 / 席位 / 主态 / 法相 / 名 / 系数 / 浓度 / 冷却叠加 / 熵 / `warnings` / `nextTierGap` / `verdictTrace` | **S2** | S2 §4.3–§4.12；**S2-A12（下游不得再算）** |
| 修饰附着 / 叠乘 / 段表 / 结 / 引 | **S4** | S4 §4.1–§4.5 |
| 法相条目名 / 效果表 / 判定说明模板 / 警告文案模板 / 「染 X」 | **S5** `resolveFormView` | S5 §4.7–§4.8；S5-A03 |
| 施法执行（段序释放、命中、伤害、冷却计时、过载硬直、熵累计） | **S7** | CN-002 §6.6；S2 §7.2 |
| 熵的**当前值**与「再 N 次失真」的**数**（`distortInRuns`） | **S8**（run 态 + 纯函数；v0.2 已接入） | CN-002 §4.4；S8 §4.5；附录 C-3 |
| 图鉴 / 初现 / 铭刻 / 区间文案 | **S11** | CN-002 §9.2；S5 §4.8.3 |
| 存档 / 云同步 / 线数据的落盘格式细节 | **S13**（本地/云存档）+ 工程 | 本文件只给 `LineState` 字段与 `tokenSig` 形态（§3.2） |
| 美术资源、配色、图标、字号实值 | **ART-001** | ART-001 §5.1–§5.3；本文件只引用与传 `token` |
| 数值标定（`[占位]` 变实数） | **S14** | CN-002 §8.2 |
| 施法**执行侧**的冷却 / 过载反馈 | **S7** | 本文件只在织台显示读数（§4.3） |

---

## 2. 设计目标与体验映射

### 2.1 支柱映射（CN-002 §2 的 P1–P6）

| 支柱 | S6 承担的部分 | 怎么验证 |
|---|---|---|
| **P1 比例即法** | 改一格（放/删/移/换权）→ 有效占比条与档位标**同帧**变；玩家看见「效占比 = 法」的因果 | S6-A03（9 组逐值）、S6-A14（同 sig 缓存命中即同结果） |
| **P2 顺序不是装饰** | `MOVE_TOKEN` / `PLACE_RUNE(at)` 触发整链重建；同料异序 → 名与档位都变（P10） | S6-A03（P09→P10）、S6-A02 |
| **P3 深度来自规则交互** | 预览只**呈现**规则生成物（名/系数/微相/逆法），不手写任何条目；明细给出修正明细 | S6-A01（零重算）、§4.8 |
| **P4 强必有代价，且代价当场可见** | 三行数字常显：总念费（含修饰）/ 冷却（读 `finalCooldownMs`）/ 过载标志 + 熵；`overloaded` 走 info 行 | S6-A03（P03/P08/P12/P20）、§4.3 |
| **P5 探索即内容** | 预览不泄「未见之相」的 desc、不给配方；只显示**本次线**的读数（不显示「历史/达成条件」） | §4.3（法相区只读 `FormView`）；S5 §4.8.3 |
| **P6 每次按键都能看到** | 任一被接受 op 后 ≤ 16 ms 刷新；预览与战斗**同一** `ResolvedSpell` | S6-A02、S6-A15、S6-A16 |

### 2.2 设计目标（可验证）

1. **即时**：任一被接受的 `EditOp` 之后，`PreviewView` 在同帧刷新（≤ 16 ms P50 / ≤ 33 ms P99）；缓存命中时 0 次 S2 调用。（S6-A14 / A15）
2. **零重算**：`PreviewView` 的每个数值字段都能追到 S1–S5 的某字段（`p←pPermille`、`tier←tier`、`gaps←nextTierGap`、`cooldown←casting.finalCooldownMs`、`entropy←ext.entropyDelta`、`warnings←warnings`、`trace←verdictTrace`、法相区←`formView`）。（S6-A01）
3. **不刷屏**：警告按 G12 配额落位——全局警告栏 ≤ 1 行、环外缘 ≤ 2 枚、分行行尾每属性 ≤ 1；被压下的进「判定明细」不丢。（S6-A09）
4. **不混淆（"两个数"纪律）**：只显示**有效占比**（主数字）；基础权重只以**念点**贴爻符；**不存在「基础占比」第三个数**（无字段、无节点、无模板）。（S6-A04）
5. **可达**：纯手柄可完成「编线 → 保存 → 释放」；纯键盘可完成同一流程；不依赖悬停；色盲双编码；文本缩放 100–150% 不溢出。（S6-A12、§4.12）
6. **不承诺、不诱导**：S6 自持的 14 键只用陈述性措辞（承 S5 §4.9 词表），不得出现「必选/最强/无敌」等。（§8.5 lint）

### 2.3 范围分层（MVP / 1.0 / 愿景）

| 层 | 内容 |
|---|---|
| **MVP** | 2 条线（`LINE_A` / `LINE_B`）；列表型编辑：`PLACE_RUNE` / `PLACE_MODIFIER` / `REMOVE_TOKEN` / `MOVE_TOKEN` / `SET_WEIGHT` / `CLEAR_LINE` / `SWITCH_LINE` / `UNDO` / `REDO` / `SAVE` / `RELEASE` + UI-only（`FOCUS` / `HOVER` / `TOGGLE_DETAIL` / 设置）；实时预览六项 + 距下一档差 + 三行数字；G12 警告配额；`UI_BLOCK` 拦截；双语；键鼠 + 手柄；字号 100/125/150%；动效减弱；三级新手引导；第三行「再 N 次失真」接 S8 `distortInRuns`（`delta == 0` → `—`） |
| **1.0（目标）** | 拖拽 / 织带滑入动效（`reduceMotion` 时仍直切）；`COPY_LINE`（复制线）；预设；第三条线与微爻 `0.5` 权重档；重绑 UI；熵条读数动画（HUD，S8） |
| **愿景** | 分享码导入为线（S12）；云端构筑预设；触屏手势 |

> MVP 的织台是**列表型 UI**（CN-002 §13.1「上下箭头改序 + 点选权重」）：`MOVE_TOKEN` 与 `SET_WEIGHT` 是 MVP 的编辑方式；拖拽与滑入动画是 1.0。

### 2.4 编织口径（玩家词 ↔ 规则键）

| 玩家看到的词（「织台」） | 规则键（**不改**） | 出处 |
|---|---|---|
| 织台 | 编辑器界面（本文件） | CN-002 §9.3 |
| 咒线 / 丝线 / 经纬 | `Line` / `tokens[]`（`LINE_A` / `LINE_B`） | S1 §3.4 |
| 爻符 | `RuneDef`（`runeId`） | S1 §3.3 |
| 念点 | `baseWeight`（`w ∈ {1,3}`，虚 `2`） | S1 §4.1 |
| 有效占比 | `pPermille`（1 位小数） | S2 §3.6 |
| 档位标 | `Tier`（9 值） | S2 §3.1 |
| 修饰 | `ModifierDef`（裂 / 延 / 穿） | S4 §3.1–§3.3 |
| 法相 | `spellName` / `FormEntry.name` | S5 §3.3 |
| 相激符 / 对撞名 / 生 tag | `relation` / `clashTag` / `generateTag` | S3 §3.3 |
| 势 | `scale`（术 / 法 / 宗 / 禁） | S1 §3.7 |
| 警告 / 悬崖 | `Warning`（red / yellow / info） | S2 §3.7 |
| 判定明细 | `verdictTrace`（9 key）+ `warnings` 全量 | S2 §4.11 / §5.8 |

> 建筑 / 地点专名（墨夜经阁、织机楼阁…）**不进**任何 `textKey`、节点名、资产名（用户裁定 2026-12-23）。

---

## 3. 数据契约

### 3.1 `EditorState`（编辑会话，S6 拥有）

```
EditorState {
  sessionId: string,
  activeLine: "LINE_A" | "LINE_B",
  lines: { LINE_A: LineState, LINE_B: LineState },
  scope: "MVP" | "V1",                       // flags.scope 透传（S1/S4）
  locale: "zh" | "en",
  inputDevice: "KB_MOUSE" | "GAMEPAD",
  textScalePct: 100 | 125 | 150,
  reduceMotion: bool,
  hintsEnabled: bool,
  hintsTier: 1 | 2 | 3,                      // 新手引导层（§4.13）
  focus: { slot: FocusSlot, lineId?, tokenIdx?, boundaryIdx?, entryIdx? } | null,
  hover: { slot: FocusSlot, tokenIdx?, boundaryIdx? } | null,   // 仅 KB_MOUSE；等于焦点语义的可选快捷
  preview: PreviewView,                      // 当前 activeLine 的快照（§3.4）
  error: EditorErrorView | null,             // 瞬态（§3.5）
  undo: EditorAction[],  redo: EditorAction[],
  pendingInsert: { kind, runeId|modifierId } | null   // 「选中库项、尚未落下」的候选（预映用）
}
```

| 字段 | 说明 |
|---|---|
| `mode` | **派生**：`RELEASING`（有未回执的 `CastRequest`）· 否则 `line.tokenSig != line.savedSig` → `EDITING` · 否则 `IDLE`（§4.9；不独立存字段，防两份真相） |
| `pendingInsert` | 库中选中但未落的爻符 / 修饰；只用于 `cost` 条**预映**与红字预判（否决权仍在 S1，见 §4.2-C） |
| 不变式 | `preview.lineId == activeLine`；`lines[*].tokens` 长度 ≤ `MAX_TOKENS`（= S1 `COST_CAP` 12） |

### 3.2 `LineState`（可持久化的线）

```
LineState {
  lineId: "LINE_A" | "LINE_B",
  tokens: Token[],          // 同 S1 §3.4：{kind: ELEMENT|MODIFIER, runeId?, modifierId?}；长度 0..12
  savedSig: string,         // 最近一次 SAVE 的 tokenSig（"" 初始）
  revision: int             // 每次被接受的编辑 +1（缓存/动画用）
}
```

- `tokens` 的**格式与合法性口径完全归 S1 §3.4**；S6 只存与传。
- **落盘 / 读写档归 S13 + 工程**：S6 只保证 `LineState` 四字段可序列化、`tokenSig` 可重建（§5.1）。
- 每条线**独立 12 念**（U3）：A 的念费不占 B 的。

### 3.3 `EditOp`（编辑动作枚举，**19 值 = 12 编辑 + 7 UI-only**；v0.2 · R-16）

```
EditOp =
  { kind: "PLACE_RUNE",      runeId,     at: { type: "END"|"BEFORE"|"AFTER"|"IDX", idx? } }
  { kind: "PLACE_MODIFIER",  modifierId, at: { type: "END"|"BEFORE"|"AFTER"|"IDX", idx? } }
  { kind: "REMOVE_TOKEN",    tokenIdx }
  { kind: "MOVE_TOKEN",      tokenIdx,   dir: -1 | +1 }
  { kind: "SET_WEIGHT",      tokenIdx,   w: 1 | 2 | 3 }        // 仅元素爻；等价于把 runeId 换成 RUNE_<属性>_<w>
  { kind: "CLEAR_LINE" }
  { kind: "SWITCH_LINE",     lineId }
  { kind: "UNDO" }   { kind: "REDO" }
  { kind: "SAVE" }   { kind: "RELEASE" }
  { kind: "COPY_LINE",       from, to }                          // V1（MVP 不暴露入口）
  — UI-only（不进 undo 栈、不触发 S1–S5）—
  { kind: "FOCUS", slot, idx? }   { kind: "HOVER", slot|null }
  { kind: "TOGGLE_DETAIL" }   { kind: "SET_LOCALE", locale }
  { kind: "SET_TEXT_SCALE", pct }   { kind: "SET_REDUCE_MOTION", on }   { kind: "SET_HINTS", on }
```

| 约束 | 说明 |
|---|---|
| `SET_WEIGHT` 只对 `kind == ELEMENT` 且 `w ∈ {1,2,3}` 的爻有效 | 实现为**换爻符**：读 `RuneCatalog` 找 `element` 相同、`baseWeight == w` 的 `runeId`（MVP 集：权重 1/3；权重 2 在 1.0）。虚爻唯一 `RUNE_VOID_2` → 不可改权（op 被拒，无错码：UI 上该爻不出现权重键） |
| `at.type == "IDX"` | `idx ∈ 0..len(tokens)`（插入位）；越界 → op 丢弃（无 error，非玩家可造） |
| `at.type == "BEFORE" / "AFTER"` | 相对焦点 `tokenIdx`；用于点选库项插到当前行前 / 后 |
| `CLEAR_LINE` | `tokens = []` → 回到 `E-01` 起手态（`preview.kind = EMPTY`）；**入 undo 栈**（可撤销） |
| `COPY_LINE` | V1：`to.tokens = from.tokens` 后按 S1 校验（超 12 念则拒，不发 `CLEAR`） |
| **计数（v0.2 · R-16）** | 上列 **12 个编辑 kind**（`PLACE_RUNE` / `PLACE_MODIFIER` / `REMOVE_TOKEN` / `MOVE_TOKEN` / `SET_WEIGHT` / `CLEAR_LINE` / `SWITCH_LINE` / `UNDO` / `REDO` / `SAVE` / `RELEASE` / `COPY_LINE`）+ **7 个 UI-only**（`FOCUS` / `HOVER` / `TOGGLE_DETAIL` / `SET_LOCALE` / `SET_TEXT_SCALE` / `SET_REDUCE_MOTION` / `SET_HINTS`）= **19**；可重绑动作 `ActionId` = **15**（§3.8；与 S7 §4.12「复用 15 个里的 2 个」同数） |

### 3.4 `PreviewView`（预览快照，S6 的唯一展示契约）

```
PreviewView {
  kind: "EMPTY" | "READY" | "BLOCKED",
  lineId, tokenSig, locale, revision,
  resolved: ResolvedSpell | null,        // READY/BLOCKED(保底) 时为 S2 的同一对象（不复制）
  formView: FormView | null,             // S5 的同一对象（READY/BLOCKED 保底）
  fromCache: bool,                       // 调试/性能用
  ratio: [ { attr, pTenths, pText, tier, tierKey, tierText } × 6 ],   // 固定 6 行（a 升序）
  boundaries: [ { boundaryIdx, relationKey, tagKind: "CLASH"|"GEN"|null,
                  tagText: string|null, cPrevText, cNextText } ],      // 每边界 1 行（符号+名；修正分只进明细）
  gaps: [ { attr, upThresholdPct, gapTenths, gapText } ],              // 0..5 行；只列 upThresholdPct != null
  cost: { totalCost, elementCost, modifierCost, cap, remain, text },   // text = template.hud.cost
  cooldown: { finalMs, baseMs, secText, text },                        // text = S5 hud.cooling；secText = formatSec
  overload: { overloaded, stunMs, text },                              // text = WARN_OVERLOAD 渲染（或 null）
  entropy: { delta, text, runs: int|null, runsText },                  // text = S5 hud.entropy；runs = S8 distortInRuns(runState, delta)（null → runsText = "—"）
  name: { text, slots },                 // S5 formView.nameZh / nameEn
  technique: { formId, text } | null,    // entries 中 kind ∈ {TECH, COMBINE}
  entries: [ { formId, kind, text } ],   // 术式/附性/痕味/微相 条目名（S5 entries，按 S5 顺序）
  microStain: { formId, text } | null,   // entries 中 kind == STAIN（0/1 条）
  inverse: { stamps: [ { formId, text } ], infoLine: string|null },    // LAW 条目印 / INFO_LAW_NOT_PRESENT 行
  fanBalance: string | null,             // S5 hud.panBalance（泛相均衡）
  warnings: {
    banner:   { code, token, text, attr? } | null,                    // ≤ 1
    ringMarks:[ { code, token, text, attr } ],                        // ≤ 2
    rowTags:  [ { attr, code, token, text } ],                        // 每属性 ≤ 1
    overflow: [ { code, token, text } ],                              // 被压下者（进明细，不丢）
    info:     [ { code, token, text, slot: "THIRD_ROW"|"NAME_SUB"|"ENTRY_LINE" } ]
  },
  rows: { cost: string, cooldown: string, state: string },             // 三行数字（§4.3）
  details: { open: bool, lines: [ string ] },                          // 判定明细（默认收起）
  error: EditorErrorView | null,
  ms: int                                                              // 调试/性能
}
```

| 字段 | 来源（**唯一**） |
|---|---|
| `ratio[].pTenths` / `pText` | `resolved.effective.pPermille[a]` / `pPermille div 10` + `"."` + `pPermille mod 10`（+ `%`） |
| `ratio[].tier` / `tierText` | `resolved.effective.tier[a]` / S5 `arg.tier.*`（或 S5 已渲染串） |
| `boundaries[].relationKey` | `resolved.adjacency.boundaries[i].relation` |
| `boundaries[].tagKind` / `tagText` | `boundary.clashTag` → `CLASH`；`generateTag` → `GEN`；名取 `formView.entries` 中 **`boundaryIdx == boundary.idx` 且 `kind` 对应**的条目 `name[locale]`（**v0.2 · R-03**：S5 v0.3 `entries[].boundaryIdx`；同边界 `CLASH` 行先于 `GEN` 行） |
| `boundaries[].cPrevText` / `cNextText` | `boundary.cPrev` / `cNext`（带符号十进制；**只进明细与悬停，不常显**） |
| `gaps[]` | `resolved.nextTierGap[]`（`upThresholdPct != null` 的行；`gapTenths` → `formatTenths`） |
| `cost.*` | `resolved.base.{totalCost, wSum, modifierCost}` + S1 `COST_CAP` |
| `cooldown.*` | `resolved.casting.finalCooldownMs` / `cooldownMs` + S5 `formView.hud.cooling` |
| `overload` | `resolved.casting.overloaded` / `overloadStunMs` + S5 `warnLines` 里 `WARN_OVERLOAD` 的 `text` |
| `entropy` | `resolved.ext.entropyDelta` + S5 `formView.hud.entropy` + **S8 `distortInRuns(S8.runState, delta)`**（**v0.2 · C-3 关闭**）；`delta ≤ 0 → null`（S8 §4.5）→ `runsText = "—"` |
| `name` | `formView.nameZh` / `formView.nameEn` 取 locale；`slots` = `resolved.form.nameSlots`（只读，明细用） |
| `technique` / `entries` / `microStain` | `formView.entries`（`kind ∈ {TECH, COMBINE, AFF, TRACE, STAIN}`；S5 的 `name` 已是 locale 列） |
| `inverse.stamps` | `formView.entries` 中 `kind == LAW` 的条目 |
| `inverse.infoLine` | `formView.warnLines` 中 `code == INFO_LAW_NOT_PRESENT` 的 `text` |
| `fanBalance` | `formView.hud.panBalance` |
| `warnings.*` | `resolved.warnings[]`（code / level / args 只读）+ `formView.warnLines[]`（text / token）→ `placeWarnings`（§5.5） |
| `rows` | §4.3「三行数字」组合式（纯拼接，无算术） |
| `details.lines` | `formView.traceLines`（S2 `verdictTrace` 9 key 按 S5 模板渲染的串）+ 全量警告列表 |

> **`EMPTY` 的初值**：`resolved = null`、`formView = null`；`ratio` = 6 行 `pTenths = 0` / `tier = T_NONE` / `tierText = arg.tier.未成`；`gaps = []`；其余空。**这是常量初值，不是判定**（S6 不调用 `tierOf`）。
> **`BLOCKED` 的保底**：保留**上一份 READY 快照**的全部字段，另挂 `error`（§4.5）。**绝不**为被拒候选生成 `ResolvedSpell`。

### 3.5 `EditorErrorView`（编辑态反馈，只装 `UI_BLOCK`）

```
EditorErrorView {
  code: LineErrorCode,          // S1 §4.3 码（E-01..E-05 / E-08）
  enumName: string,             // S1 枚举名（EMPTY_LINE / NO_ELEMENT / TRAILING_MODIFIER / COST_OVER / ELEMENT_OVER / LOCKED_RUNE）
  key: string,                  // "template.err." + enumName（S6 自持，附录 D）
  text: string,                 // 已按 locale 渲染
  args: string[],               // COST_OVER → ["3"]（差 N 点）；ELEMENT_OVER → ["6"]；其余 []
  slot: "LINE_TAIL" | "PLACE_BAR" | "COST_METER" | "LIBRARY_ITEM",
  tone: "neutral" | "red",
  holdMs: int                   // 0 = 直到下一次被接受的 op；否则 ERROR_HOLD_MS
}
```

### 3.6 `CastRequest`（释放交接，给 S7）

```
CastRequest {
  lineId: "LINE_A" | "LINE_B",
  tokenSig: string,
  tokens: Token[],             // === line.tokens 的同引用、只读（v0.2 · R-08：S7 tokenSig 回验用）
  resolved: ResolvedSpell,     // === state.preview.resolved（同引用，不复制）
  segments: Segment[],         // === resolved.segments（S4 已填）
  locale: "zh" | "en"
}
```

> **`tokens` 只读同引用（v0.2 · R-08）**：S6 不因 S7 持有引用而改其内容；S7 只调 `tokenSig(request.tokens)` 做签名回验（S7 §1.4 R2 / §5.1），不改写、不回写（I14）。

### 3.7 常量表（S6 拥有）

| 常量 | 值 | 单位 | 说明 |
|---|---|---|---|
| `EDITOR_VIEWPORT` | **1280×800** | px | 最低规格（ART-001 §5.1；16:10） |
| `FONT_MIN_PX` | **20 / 16 / 14** | px | 正文 / 标签 / 明细（ART §5.1，最低规格下） |
| `TEXT_SCALE_STEPS` | **100 / 125 / 150** | % | 文本缩放（ART §5.1） |
| `BILINGUAL_WIDTH_FACTOR_PPM` | **1350** | ‰ | 中文串按最小宽度 ×1.35 预留（ART §5.1） |
| `WARN_BANNER_MAX` | **1** | 行 | G12（ART §4.2 ②） |
| `RING_MARK_MAX` | **2** | 枚 | G12（环外缘 ⚠/✕） |
| `ROW_TAG_MAX_PER_ATTR` | **1** | 枚 | G12（分行行尾 per 属性） |
| `UNDO_DEPTH` | **32** | 步 | `[占位]` |
| `ERROR_HOLD_MS` | **3000** | ms | `[占位]`；红字最短停留（或至下一被接受 op） |
| `PREVIEW_BUDGET_MS` | **16** | ms | 每被接受 op 的重建预算（P50） |
| `PREVIEW_BUDGET_P99_MS` | **33** | ms | 上限（P99） |
| `DETAIL_DEFAULT_OPEN` | **false** | — | 判定明细默认收起（ART §5.2） |
| `SEC_FLOOR` | **100** | ms | `formatSec` 粒度（0.1 s，向下取整） |
| `TOKENSIG_SEP` | **"/"** | — | `tokenSig` 分隔符（无 id 含 `/`） |
| `MAX_TOKENS` | **= S1 `COST_CAP`（12）** | 枚 | **读 S1**，S6 不另立数值 |
| `S6_KEY_SET` | **14** | 键 | 自持文本键（附录 D） |

### 3.8 枚举

| 枚举 | 值 | 说明 |
|---|---|---|
| `EditorMode`（派生） | `IDLE` / `EDITING` / `RELEASING` | §4.9 |
| `PreviewKind` | `EMPTY` / `READY` / `BLOCKED` | §3.4 |
| `InputDevice` | `KB_MOUSE` / `GAMEPAD` | 键位提示随此切换（ART §5.1） |
| `FocusSlot` | `LIBRARY` / `LINE` / `RELEASE_BTN` / `MOD_STRIP` / `DETAIL` | 焦点环（§4.11） |
| `WarnSlot` | `BANNER` / `RING` / `ROW_TAG` / `OVERFLOW` / `INFO_THIRD_ROW` / `INFO_NAME_SUB` / `INFO_ENTRY_LINE` | §4.4 |
| `ErrTone` | `NEUTRAL` / `RED` / `LOG_ONLY` | §4.5（`LOG_ONLY` 不构造 `EditorErrorView`） |
| `ActionId`（**15**，v0.2 · R-16） | `ACT_PLACE` / `ACT_CANCEL` / `ACT_DELETE` / `ACT_CYCLE_WEIGHT` / `ACT_MOVE_UP` / `ACT_MOVE_DOWN` / `ACT_SWITCH_LINE` / `ACT_TOGGLE_DETAIL` / `ACT_SAVE` / `ACT_RELEASE` / `ACT_UNDO` / `ACT_REDO` / `ACT_NEXT_SLOT` / `ACT_PREV_SLOT` / **`ACT_CLEAR`**（v0.2 补：`CLEAR_LINE` 的 `Ctrl+Del`） | 可重绑动作集（§4.11）；含 4 个焦点/UI 类（`ACT_CANCEL` / `ACT_TOGGLE_DETAIL` / `ACT_NEXT_SLOT` / `ACT_PREV_SLOT`） |

---

## 4. 规则与判定细则

### 4.1 只读管道（每次编辑一次，顺序固定）

**被接受**的一次编辑 → **恰好一次**下列链（每一步都调对应系统的唯一实现）：

```
tokens ──S1 validateLine──▶ LineVerdict（ok / W / totalCost / elementRunes / casting 基准三字段）
       ──S3 adjacencyOf───▶ AdjacencyResult（boundaries / runes / eAttrSum / eTotal）
       ──S4 compileSegments▶ SegmentList（segments / coda / modifierCost）
       ──S2 resolveRatio──▶ ResolvedSpell（ctx.before = 本线上一次成功结果）
       ──S5 resolveFormView▶ FormView（locale / scope）
       ──S6 projectPreview▶ PreviewView（§4.3）
```

| 规则 | 内容 |
|---|---|
| **R1 单源** | S6 只调上列 5 个入口；**不得**直接引用 S2/S3 的阈值表、`tierOf`、`diffWarnings`、`buildName`、`assembleForm`（静态 lint，S6-A01） |
| **R2 否决权在 S1** | 被 `validateLine` 拒的候选：**0 次** S3/S4/S2/S5 调用；`tokens` 不动（S6-A02 / A11） |
| **R3 `ctx.before`** | 传**本线**上一份成功 `ResolvedSpell`（没有则 `null`）；换线后 `before` 取该线自己的上一份（线间不互传） |
| **R4 `ctx.availableLaws`** | `scope == MVP` → `[LAW_FIRE]`；`V1` → 5 条（读 S2 常量；S6 不自建） |
| **R5 不设第二套** | 任何「预映」只可读 S1 的字段做**加和**（见 R6），不得判阈值 / 档位 |
| **R6 候选预映（唯一允许的加法）** | 库项悬停/选中尚未落下时，`attemptCost = lastGood.base.totalCost + catalog[item].cost`（读 `RuneDef.cost` / `ModifierDef.cost`）；`cost.remain = COST_CAP − lastGood.base.totalCost`。**仅用于念费条预映与红字预判**；真正允许与否仍以 `validateLine` 为准（附录 C-2） |
| **R7 同帧** | 一次 op 结束后预览即最新；不做延迟刷新、不做「点释放才计算」 |

### 4.2 编辑动作（可否 / 边界 / 拒绝）

| op | 可否 | 状态变化 | 边界与拒绝 |
|---|---|---|---|
| `PLACE_RUNE` | 爻符在 `RuneCatalog`（MVP 11 枚）且已解锁 | 候选插入 → S1 通过则落 | 被拒按 S1 码：`E-04`（>12 念）/`E-05`（元素 >6）/`E-08`（未解锁）；**被拒不改 tokens** |
| `PLACE_MODIFIER` | 修饰在 `ModifierCatalog` 且 `scope` 内（MVP：裂/延/穿） | 同上 | 落在**线尾** → `E-03`；空线单放 → `E-02`；V1 修饰（引/返/爆/镇）在 MVP **不出现**在库里（`E-09` 属 BUILD，不进 UI） |
| `REMOVE_TOKEN` | `tokenIdx ∈ 0..len−1` | 删除该 token | 删到空 → 合法，`preview.kind = EMPTY`（`E-01` 起手态，不是错误）；删虚爻 / 删到虚被舍 → S2 给 `WARN_VOID_LOST`（红） |
| `MOVE_TOKEN` | `tokenIdx` 有效且 `tokenIdx + dir` 在界内 | 与相邻 token 交换 | 界外 → 丢弃（无 error）；交换后若把修饰挪到线尾 → `E-03` 拒绝 |
| `SET_WEIGHT` | 目标为元素爻且存在同属性 `RUNE_<E>_<w>`（MVP：1/3） | 替换 `runeId` | 虚爻不可改权（UI 不给入口）；权重 2 只能换到 1.0 爻符（MVP 不可达） |
| `CLEAR_LINE` | 恒可 | `tokens = []`（入 undo 栈） | 结果 `preview.kind = EMPTY` |
| `SWITCH_LINE` | 恒可 | `activeLine` 切换；各自 `tokenSig` 独立 | 未保存改动**保留**在各自 `LineState`（不代保存、不丢） |
| `UNDO` / `REDO` | 栈非空 | `tokens = a.tokensBefore / a.tokensAfter` → **走 `previewFor(state)`**（`k3` 命中 → 只 `projectPreview`，**S2 +0**；未命中才全链；**v0.2 · R-07**） | 空栈 → 无操作、无 error；新编辑清空 redo |
| `SAVE` | `preview.kind == READY` | `savedSig = tokenSig` → `mode = IDLE` | 空线 / `EMPTY` 也可保存（存一条空线）；`BLOCKED` 时按钮灰，**不代保存** |
| `RELEASE` | `preview.kind == READY` 且 `canCast(lineId) == true` | 生成 `CastRequest` → `mode = RELEASING` | 冷却 / 充能未就绪 → 拒，`hint = template.hint.cooling`；`EMPTY`/`BLOCKED` 同拒；**S6 不驱动施法**（§7.5） |
| `COPY_LINE` | V1 | 复制后按 S1 校验 | MVP 不暴露入口 |
| UI-only | — | 不改 tokens；`TOGGLE_DETAIL` / `SET_LOCALE` 可能重建显示（§4.1 R3 缓存键） | 不进 undo 栈 |

> **原子性**：每个 op 先算出 `tentative tokens`，再交给 S1；**只有** S1 给 `ok` 才写回 `LineState`。因此「失败 op 后状态逐字不变」可断言（S6-A11）。

### 4.3 实时预览投影（`PreviewView` 的各块怎么来的）

| 区块 | 显示什么（玩家看到） | **只**读的字段 | 格式 |
|---|---|---|---|
| **① 有效占比（主数字）** | 6 属性条/环：属性名 + `p` + 档位标（主 / 次一~四 / 痕一~二 / 染 / 未成） | `effective.pPermille[a]`、`effective.tier[a]` | `p` 一位小数（`pPermille div 10` + `.` + `pPermille mod 10`） |
| **② 念费（副数字）** | 每个元素爻上的**念点**（1/3，虚 2）+ 计量条「元素 X + 修饰 Y ≤ 12」+ 剩余 | `base.runes[].w`（念点）、`base.{wSum, modifierCost, totalCost}`、S1 `COST_CAP` | `cost.text`（`template.hud.cost`）+ `cost.remain` |
| **③ 相激线** | 每边界 1 个符号（叠/生/承/激/役/乱）+ 对撞名 / 生 tag 名（`激`→对撞名；`生`→生 tag 名） | `adjacency.boundaries[].relation` / `clashTag` / `generateTag`、`formView.entries` | 符号由 ART 画；名取 S5 条目 zh/en；**修正分 `cPrev/cNext` 与 `C/E` 不常显**（只进明细/悬停） |
| **④ 距下一档差** | 每个「未到下一阈值」的属性 1 行：`距 ≥X% 还差 Y 个百分点`（不折叠） | `nextTierGap[]`（`upThresholdPct != null`） | `gapText = formatTenths(gapTenths)`（S5 同法）；例 `17 → 1.7` |
| **⑤ 法相区** | 名（`spellName`）+ 术式条目（含系数 `×1.24`）+ 附性 / 痕味条目 + 微相「染 X」+ 逆法印（MVP ≤1 枚）+「逆法未现」info 行 + 泛相均衡行 | `spellName`、`formView.entries`（`TECH/COMBINE/AFF/TRACE/STAIN/LAW`）、`formView.hud.panBalance`、`formView.warnLines` | 名 = `formView.nameZh` / `nameEn`；系数显示 `formatCoeff(coeffPpm)`（S5）；微相 = `entries[kind=STAIN]` 的 `name[locale]`（= 染 + 痕字） |
| **⑥ 三行数字** | 行 1 总念费（元素 X + 修饰 Y，≤12）· 行 2 冷却（`finalCooldownMs` 的 ms + 秒）· 行 3 过载标志（+ 硬直 ms）与 熵（+「再 N 次失真」） | `base.{totalCost, wSum, modifierCost}`、`casting.{finalCooldownMs, cooldownMs, overloaded, overloadStunMs}`、`ext.entropyDelta`、S5 `hud.cooling` / `hud.entropy` | 行 1 = `cost.text`；行 2 = `hud.cooling` + `secText`；行 3 = `overload.text`（无则「—」）+ `hud.entropy` + `runsText`（**v0.2**：`runs = S8.distortInRuns(S8.runState, resolved.ext.entropyDelta)` → `template.hud.distort`；`null` → `—`） |
| **⑦ 悬崖警告** | 红 ✕（已掉档 / 虚显失效）/ 黄 ⚠（可挽回）；按 G12 配额放置（§4.4） | `warnings[]` + `formView.warnLines[]` | 文案 = S5 模板渲染串（S6 不复写模板、不重排 `warnings` 本体） |
| **⑧ 判定明细（收起）** | `verdictTrace` 9 key 行（势 / 6 属性档位 / 附性 / 痕味 / 微相 / 修正 / 主态 / 虚 / 席位舍）+ 全量警告 | `formView.traceLines`、`warnings[]` | 默认 `open = false`（`DETAIL_DEFAULT_OPEN`）；`T`（实际展开）由用户/键位控制 |

**三行数字的组合式（纯拼接，无算术）**

```
rows.cost     = cost.text                                  # template.hud.cost(totalCost, wSum, modifierCost, cap)
rows.cooldown = formView.hud.cooling + " · " + formatSec(resolved.casting.finalCooldownMs)
rows.state    = (overload.text ?? "—") + " · " + formView.hud.entropy + " · " + (entropy.runsText ?? "—")
```

- **`formatSec(ms)`**（S6 自己的位值助手，0 位算术判定；**v0.2 · R-10 / C-11 改正确式**）：`(ms div 1000)` + `"."` + `((ms mod 1000) div 100)` + `" s"`（**向下取整**到 0.1 s；与 S7 `formatSec7` 同式同串）→ `3600 → "3.6 s"`、`2475 → "2.4 s"`、`2250 → "2.2 s"`、`3000 → "3.0 s"`、`1750 → "1.7 s"`、`1250 → "1.2 s"`、`1000 → "1.0 s"`、`750 → "0.7 s"`、`525 → "0.5 s"`、`0 → "0.0 s"`。**注**：`750 → 0.7` 是 floor 的结果（0.75 → 0.7），**不做 round-half-up**（否则与 S7 的 HUD 不同串）。
- **不出现第三个数**：`PreviewView` 无「基础占比」字段；爻符上只有念点（`w`）；档位只按有效占比（§8.1 S6-A04）。
- **不外推**：`p`、阈值、`N`、熵、系数一律取 S2/S5 字符串或位值换算，**不做除法、不做比较**（对比 S5 的「无除法」纪律）。

### 4.4 警告渲染与 G12 配额（只摆放，不判定）

`resolved.warnings[]`（S2 已定序：`staticWarnings` info + `diffWarnings` red/yellow，见 S2 §5.8）与 `formView.warnLines[]`（同序、同 `text`/`token`）是**唯一**输入。S6 做三件事：**分槽、配额、取最严重**。

| 步骤 | 规则 |
|---|---|
| 1 分槽 | `level ∈ {red, yellow}` → 候选集合 `cand`（保持 S2 顺序）；`level == info` → `info` 集合（不进红 / 黄配额） |
| 2 级别优先 | `stable_partition`：**red 在前、yellow 在后**；**同级保持 S2 原序**（不重算「掉档幅度 / 距阈值近」，见附录 C-6） |
| 3 全局警告栏 | `banner = ordered[0]`（≤ `WARN_BANNER_MAX` = 1 行） |
| 4 环外缘 | `ringMarks = ordered[0..RING_MARK_MAX)`（≤ 2 枚 ⚠ / ✕，红优先） |
| 5 分行行尾 tag | 按 `ordered` 顺序，**每属性只取第 1 条**（`ROW_TAG_MAX_PER_ATTR` = 1）；无 `attr` 者（如 `WARN_VOID_LOST` 归 虚）按 `attr = 虚` 记 |
| 6 溢出 | `overflow = ordered` 中未进 1 / 3 / 5 的条目（**不丢**，进明细） |
| 7 info 落位 | `WARN_OVERLOAD` → 第三行（`slot = THIRD_ROW`）；`INFO_LAW_NOT_PRESENT` → 法相名下中性细字（`NAME_SUB`）；`WARN_SEAT_FULL` / `WARN_PURE_PAN` → 法相区条目行（`ENTRY_LINE`）；**均不占红 / 黄配额**（ART C-4f） |
| 8 升档 | **不报黄**（升档时 S2 的 `diffWarnings` 本就不产黄 → S6 无红 / 黄可摆）；S6 **不得**自行补一条警告；默认静默（可留 1 行中性细字属美术选项，MVP 不做） |

**断言口径（S6-A09）**：`banner ∪ ringMarks ∪ rowTags ∪ overflow ∪ info`（按原始下标集合）**覆盖** `warnings[]` 的每一条（可同条多槽）；`|banner| ≤ 1`、`|ringMarks| ≤ 2`、每属性 `rowTags ≤ 1`。

### 4.5 编辑态合法性反馈（只渲染 `UI_BLOCK`）

| 码 | 枚举名 | 类 | S6 处置 | 落点（`slot`） | `tone` | `key` / `args` |
|---|---|---|---|---|---|---|
| **E-01** | `EMPTY_LINE` | `UI_BLOCK` | **起手态**（不是错误 toast）：不拦编辑、不弹红 | `LINE_TAIL` | `neutral` | `template.err.EMPTY_LINE` |
| **E-02** | `NO_ELEMENT` | `UI_BLOCK` | 拒放（候选不落） | `PLACE_BAR` | `red` | `template.err.NO_ELEMENT` |
| **E-03** | `TRAILING_MODIFIER` | `UI_BLOCK` | 拒放 | `LINE_TAIL` | `red` | `template.err.TRAILING_MODIFIER` |
| **E-04** | `COST_OVER` | `UI_BLOCK` | 拒放 + 念费条闪红 | `COST_METER` | `red` | `template.err.COST_OVER`，`args = [gap]`（`gap = attemptCost − COST_CAP`） |
| **E-05** | `ELEMENT_OVER` | `UI_BLOCK` | 拒放 | `LINE_TAIL` | `red` | `template.err.ELEMENT_OVER`，`args = ["6"]`（S1 `MAX_ELEMENT_RUNES`） |
| **E-08** | `LOCKED_RUNE` | `UI_BLOCK` | 库中该项**置灰不可选**；旁路触发时拒放 | `LIBRARY_ITEM` | `red` | `template.err.LOCKED_RUNE` |
| E-06 | `WEIGHT_OUT_OF_RANGE` | `DATA` | **不进 UI**（装载期 fast-fail + 日志） | — | `LOG_ONLY` | （键存在，仅日志） |
| E-07 | `UNKNOWN_RUNE` / `UNKNOWN_MODIFIER` | `DATA` | **不进 UI**（同上） | — | `LOG_ONLY` | （键存在，仅日志） |
| E-09 | `MODIFIER_NOT_IN_SCOPE` | `BUILD` | **不进 UI**（库按 `scope` 过滤；强行引用 = 构建错误） | — | `LOG_ONLY` | （键存在，仅日志） |

- **呈现方式**：就地红字（ART 朱砂）+ 拒绝放下该候选；**不弹模态对话框**、不锁定编辑、不清空线（S1 的「拒放」语义 = 状态不变）。
- **`E-01` 例外**：空线是起手态 → `tone = neutral`，只显示「还没有爻 · 点选爻符开始织线」；`SAVE` 仍可（空线），`RELEASE` 不可。
- **红字停留**：`ERROR_HOLD_MS`（或至下一次被接受的 op 清 `error`）；同一码连按不叠加（幂等替换）。
- **`holdMs = 0`** 的语义：仅「起手态」类提示常驻到非空。

### 4.6 `template.err.*` 归属决定（**S6 自持**）

- **决定**：`template.err.*`（10 条）+ `template.hud.cost` + `template.hud.distort` + `template.hint.cooling` + `template.hint.unsaved` = **14 条**，**由 S6 自持**（`S6_KEY_SET`，附录 D）；键名沿用 S5 的 `textKey` 文法（`template.<组>.<码>`）与 `arg.*` 换词法（en 侧复用 S5 §4.8.2 的 43 词表，不新建词表）。
- **理由**：① 这些键是**编辑器 / 校验层**文案（错误、念费条、冷却提示、熵外推占位），不属法相展示；② S5 v0.2 未收录它们、本轮不改 S5；③ S6 自持可避免「每加一个校验码就改 S5」的耦合。
- **约束**：S6 **不改** S5 的任何键；`textLint()` 双跑：S5 的 `textLint()`（**22 个模板** = 9 trace + 8 warn + 5 misc；模板全键集 **146 zh / 189 en**）+ S6 自己的 §8.5（14 键）；**键集不相交按全键比对**（146 + 14，断言 `S6_KEY_SET ∩ S5_KEY_SET = ∅`，**v0.2 · R-22**）。注：S6 的 `template.hud.cost` / `template.hud.distort` 落在 S5 的 `hud` **组前缀**内但键名不同 —— **组前缀不是契约**，键名才是（保留不改名）。
- **可选后续（附录 C-1）**：若用户 / 后续要把全部玩家可见文本收归 S5（单一文案层），S5 的后续版本（v0.4 起）可直接把附录 D 的 14 行原样搬入（键名不变、S6 只改取键处）——**不阻塞本版**。

### 4.7 显示格式（纯位值 / 字符串）

| 项 | 规则 | 例 |
|---|---|---|
| 有效占比 `p` | `pPermille div 10` + `"."` + `pPermille mod 10` + `"%"` | `681 → 68.1%`、`1000 → 100.0%`、`0 → 0.0%` |
| 距下一档差 | `formatTenths(gapTenths)`（S5 助手）+ 「个百分点」（zh）/「pp」（en） | `17 → 1.7`、`50 → 5.0` |
| 冷却（ms） | 直接取 S5 `hud.cooling`（已含 `finalCooldownMs` 与 `cooldownMs`） | `冷却 3600 ms（基准 3000 ms）` |
| 冷却（秒） | `formatSec(finalCooldownMs)`（§4.3；向下取整 0.1 s，**v0.2 正确式**） | `3600 → 3.6 s`、`525 → 0.5 s` |
| 系数 | `formatCoeff(coeffPpm)`（S5） | `1240 → 1.24`、`500 → 0.50` |
| 潮/势/档 | 取 S5 `arg.*` 词表 | `禁` / `主` / `次四` |
| ms | 数字与 `ms` 间 1 半角空格 | `1200 ms` |
| 符号 | 红 ✕ / 黄 ⚠ / info ○（形 + 字，不靠色；ART C-4c / C-4f） | — |
| 单位 | 不新造单位；S2 已给的 `coeffPpm` 用 `‰`（仅明细） | — |

### 4.8 焦点、悬停与判定明细

- **明细默认收起**（`details.open = false`）：展开后显示 `formView.traceLines`（按 S2 §4.11 顺序，≤ 25 行预算，超出滚动）+ 全量 `warnings`（含 `overflow` 与 `info`）。
- **悬停**（仅 `KB_MOUSE`）：`hover` 与 `focus` 同语义——只高亮该边界的 `cPrev/cNext`（来自 `trace.correction` 行）与所属散点；**不常显**修正分 / `C` / `E`（G12 ③）。
- **手柄 / 纯键盘**：`ACT_TOGGLE_DETAIL`（`View` 键 / `C` 键 / `Tab` 焦点到 `DETAIL` 后 `Enter`）打开同一套明细——**信息不以悬停为唯一入口**（ART §5.1：键位提示随输入设备切换；`KB_MOUSE` 才显示鼠标悬停提示）。
- 焦点永远可见（焦点环）；焦点丢失（`BLUR`）→ 清 `hover`、保 `focus` 的 slot（下次进入恢复）。

### 4.9 状态机（编辑 → 保存 → 释放 → 失焦）

```
模式（派生）：IDLE  ⇄  EDITING  →  RELEASING  →  IDLE
  dirty := (line.tokenSig != line.savedSig)；RELEASING 时有未回执 CastRequest
```

| 事件 | 从 | 到 | 规则 / 副作用 |
|---|---|---|---|
| 被接受的编辑 `op` | `IDLE` / `EDITING` | `EDITING` | `tokenSig` 变 → dirty；入 undo；清 `error`；重建预览 |
| 被拒的 `op`（S1 不给 ok） | 任意 | **不变** | 设 `error`；`tokens` 不动；无 S2 调用 |
| `UNDO` / `REDO` | `EDITING` | `EDITING` 或 `IDLE`（若回到 `savedSig`） | 栈往返；预览走缓存/重建 |
| `SAVE`（`kind == READY` 或 `EMPTY`） | `IDLE` / `EDITING` | `IDLE` | `savedSig = tokenSig`；发写盘请求（S13/工程；S6 不落盘） |
| `SAVE`（`kind == BLOCKED`） | `EDITING` | 不变 | 按钮灰、不发请求 |
| `RELEASE`（`kind == READY` 且 `canCast`） | `IDLE` / `EDITING` | `RELEASING` | 发 `CastRequest`（§3.6）；**允许未保存直接释放**（用当前 tokens） |
| `RELEASE`（冷却 / 充能未就绪） | 任意 | 不变 | `hint = template.hint.cooling`；不消费 `canCast` 以外状态 |
| `RELEASE`（`EMPTY` / `BLOCKED`） | 任意 | 不变 | 按钮灰（无 hint 或 hint 同冷却样式） |
| S7 回执 `ACK` | `RELEASING` | `IDLE`（若 `savedSig == tokenSig`）否则 `EDITING` | 释放**不代保存** |
| `SWITCH_LINE` | `IDLE` / `EDITING` | 按新线派生 | 各自 dirty 独立；`preview` 切到新线快照（缓存或重建）；`before` 取新线上一份 |
| `BLUR`（切窗口 / 手柄断连） | 任意 | 不变 | 清 `hover`；状态**全保留**（含 dirty 与 undo 栈） |
| `FOCUS`（回到织台） | 任意 | 不变 | `tokenSig` 未变 → 命中缓存（S2 +0） |
| 退出织台（`Esc`） | `EDITING` | — | dirty 时首次提示 `template.hint.unsaved`（「再按一次放弃未保存改动」）；第二次才关 |
| 退出织台（`Esc`） | `IDLE` / `RELEASING`? | — | `IDLE` 直接关；`RELEASING` 等回执或超时（§6） |

### 4.10 撤销 / 重做

- 栈元素（**v0.2 · R-17 定稿一句**）：`EditorAction { tokenSigBefore, tokenSigAfter, tokensBefore, tokensAfter }` —— 签名用于**比较**（`UNDO` 后 `tokenSig == tokenSigBefore`，I8），浅数组用于**恢复**（**以数组为准**：回放无法由 `tokenSig` 反查 tokens）；两数组长度 ≤ 12（`MAX_TOKENS`）；`revisionBefore/After` 只作缓存/动画用，可省。
- `UNDO_DEPTH = 32`（`[占位]`）；新编辑清空 `redo`；`SAVE` 不清栈；`SWITCH_LINE` 不清栈（**拖栈按线独立**）。
- 只被接受的编辑入栈（被拒 op、UI-only 不入栈）。
- 交换 / 换权 / 插入 / 删除各算 1 步（不做合并）；`MOVE_TOKEN` 逐步 1 步。

### 4.11 输入映射（默认 + 可重绑）

**键鼠（`KB_MOUSE`）**

| 动作 | 默认 | 说明 |
|---|---|---|
| 选爻 / 选边界 | 鼠标左键 | 点选行；边界相激符可点选 → 只读该边界（弹 1 行） |
| 选库项并放下 | 左键点库项（或选中后 `Enter`） | `PLACE_RUNE` / `PLACE_MODIFIER`（落点 = 线尾或焦点前后） |
| 选中上一个 / 下一个 | `↑` / `↓` | 焦点在 `LINE` 槽内移动 |
| 上移 / 下移 token | `Shift + ↑` / `Shift + ↓` | `MOVE_TOKEN(±1)` |
| 换权重 | `1` / `2` / `3` | `SET_WEIGHT`（`2` 在 MVP 无效 → 无响应） |
| 删 token | `Delete` / `Backspace` | `REMOVE_TOKEN` |
| 清空 | `Ctrl + Del` | `CLEAR_LINE`（入 undo） |
| 切 A / B 线 | `Q` / `E` | `SWITCH_LINE` |
| 切焦点区 | `Tab` / `Shift + Tab` | `LIBRARY → LINE → RELEASE_BTN → MOD_STRIP → DETAIL` 循环 |
| 判定明细 | `C`（或 `Tab` 到 `DETAIL` 后 `Enter`） | `TOGGLE_DETAIL` |
| 撤销 / 重做 | `Ctrl + Z` / `Ctrl + Y` | `UNDO` / `REDO` |
| 保存 | `Ctrl + S` | `SAVE` |
| 释放 | `Space`（焦点在 `RELEASE_BTN` 或全局） | `RELEASE` |
| 取消 / 退出 | `Esc` | 取消 `pendingInsert` → 关明细 → 退出（dirty 二次确认） |

**手柄（`GAMEPAD`；Steam Deck 手柄 + 触控板）**

| 动作 | 默认 | 说明 |
|---|---|---|
| 区内移动 | 十字键 / 左摇杆 | `LINE` 槽内 = 选 token（上下）/ 选边界（左右）；`LIBRARY` = 选爻符 |
| 确认 / 放下 | `A` | `PLACE_*` / 按下 `RELEASE_BTN` / 展开明细 |
| 取消 / 返回 | `B` | 取消 `pendingInsert` / 折叠明细 |
| 删 token | `X` | `REMOVE_TOKEN` |
| 换权重 | `Y` | `SET_WEIGHT` 循环 1 → 3 → 1（虚无权重键） |
| 上移 / 下移 | `LB` / `RB` | `MOVE_TOKEN(−1 / +1)` |
| 切 A / B 线 | `LT` / `RT` | `SWITCH_LINE` |
| 切焦点区 | 焦点到区尽头继续推 | 环：`LIBRARY → LINE(0..n) → RELEASE_BTN → MOD_STRIP → DETAIL → LIBRARY` |
| 判定明细 | `View`（≡ 键） | `TOGGLE_DETAIL` |
| 保存 | `Menu`（Start） | `SAVE` |
| 撤销 / 重做 | `View` 长按 = 撤销；`L3`（左摇杆按下）= 重做 | 长按 ≥ 400 ms `[占位]` |
| 释放 | 聚焦 `RELEASE_BTN` + `A` | 无隐藏组合键 |

- **可重绑**：动作以 `ActionId` 命名（§3.8，**15 个**）；默认绑定 = 上两表；重绑存 `InputMap`（工程），S6 只定义动作集与默认。**映射（v0.2 · R-16）**：`PLACE_RUNE` / `PLACE_MODIFIER` → `ACT_PLACE`；`REMOVE_TOKEN` → `ACT_DELETE`；`SET_WEIGHT` → `ACT_CYCLE_WEIGHT`；`MOVE_TOKEN` → `ACT_MOVE_UP` / `ACT_MOVE_DOWN`；`CLEAR_LINE` → **`ACT_CLEAR`**；`SWITCH_LINE` → `ACT_SWITCH_LINE`；`UNDO` / `REDO` → `ACT_UNDO` / `ACT_REDO`；`SAVE` → `ACT_SAVE`；`RELEASE` → `ACT_RELEASE`；`TOGGLE_DETAIL` → `ACT_TOGGLE_DETAIL`；`Esc` → `ACT_CANCEL`；焦点环 → `ACT_NEXT_SLOT` / `ACT_PREV_SLOT`。**不可重绑**：① 鼠标左键点选 / 悬停（`KB_MOUSE` 专属，不入动作集）；② 手柄「长按撤销 ≥ 400 ms」的**长按手势**（阈值不可重绑）；③ `SET_LOCALE` / `SET_TEXT_SCALE` / `SET_REDUCE_MOTION` / `SET_HINTS`（走设置页）；④ `FOCUS` / `HOVER` 的**槽语义**（焦点环顺序固定）；⑤ `COPY_LINE`（V1 未暴露入口）。
- **键位提示**：按 `inputDevice` 切换图标（键帽 / 手柄；ART §5.1）；**禁止**用手柄下的文字提示或键鼠文字提示。
- **无悬停依赖**：手柄下的"悬停式信息"= 聚焦弹出（`View` 明细），与键鼠同一套数据。

### 4.12 可访问性（Standard，照 `design/accessibility-requirements.md`）

| 项 | S6 落实 |
|---|---|
| 色盲冗余 | 属性 = 颜色 + 字形（ART 爻符）+ **字名**；档位 = **9 档文字 tag**（不只靠色）；警告 = 形（✕ / ⚠ / ○）+ 文本（不靠色）；虚 = 无彩 + 断线（形） |
| 双编码 | 念点（形：点数）= 基础权重；有效占比（数字 + `%`）= 主数字；两者形状与语义都不同 |
| 文本缩放 | 100 / 125 / 150%（`TEXT_SCALE_STEPS`）；150% 时优先**折叠明细 / 两行换行**（ART ×1.35），不溢出 9-slice |
| 最小字号 | 正文 ≥ 20px、标签 ≥ 16px、明细 ≥ 14px @1280×800（ART §5.1）；最小规格下不出现 <14px 字 |
| 动效减弱 | `reduceMotion = true` → 段长 morph / 缩放 / 警告脉冲 / 落印动效一律**直切**（≤1 帧变终态）；信息不靠动画传达 |
| 手柄全流程 | 无鼠标可达：编线 / 移动 / 换权 / 保存 / 释放 / 切语言 / 开明细 / 撤销（§4.11；S6-A12） |
| 键盘全流程 | 同上（`Tab` + `Enter` + 表内键位；无鼠标依赖） |
| 提示可关 | `hintsEnabled = false` → 新手引导 / 长按提示 / 空线提示关掉；**错误红字与警告仍显示**（不关安全信息） |
| 不依赖悬停 | 悬停信息全可聚焦弹出（§4.8） |
| 对比 / 描边 | 引 ART §2.5 对比与 1px 纸白描边，S6 不自设色值 |
| 闪烁 / 抖动 | 无 > 3 Hz 闪烁；`reduceMotion` 下无抖动（过载「带抖」在 `reduceMotion` 时改静置 ✕ + 字） |

### 4.13 新手引导（三层递进，可关）

| 层 | 教什么 | 触发层 | 内容边界 |
|---|---|---|---|
| **1 主 / 次** | 「有效占比 = 主数字」「9 档位标」「主 / 次席」 | 首次开织台 | 只指认条 + 档位标；不说修正 |
| **2 痕 / 染** | 痕一~二 / 染 / 未成 与「距下一档差」 | 首次出现痕或染档 | 只指认条上的档位标 + 一行差 |
| **3 修正 / 虚显** | 相激符号 → 修正分（明细）；虚显 → 逆法印 / 逆法未现 | 首次有 生 / 承 / 激 / 役 边界或有虚爻 | 只引导打开展定明细；**不在常显区** |

- 判定层（`hintsTier`）只增不退（同一档案内）；`hintsEnabled = false` → 全部不显；提示不阻塞编辑（无模态）。

---

## 5. 算法与流程（编号步骤 + 伪代码）

### 5.1 `tokenSig(tokens)` 与缓存键

```
1  parts = []
2  for t in tokens:
3      if t.kind == ELEMENT:  parts.append(t.runeId)        # 如 RUNE_FIRE_3
4      else:                  parts.append(t.modifierId)   # 如 MOD_SPLIT
5  return join(parts, "/")                                # 空线 → ""
---
6  key2 = lineId + "#" + sig                              # 只含 lineId + 签名（locale / scope 无关）
7  key3 = key2 + "#" + scope + "#b" + beforeSig          # resolved 缓存键（v0.2 · R-06 scope；v0.4 · C-12 beforeSig）
8  key5 = key3 + "#" + locale                            # FormView 缓存键（scope / beforeSig 已在 key3 内）
   # beforeSig = tokenSig(上一份成功 resolved 的 tokens)；无线史 → "-"
```

- **同串判别**：`tokenSig` 与 `tokens` **一一对应**（放序敏感、同属性不同权重不同串、修饰与元素不撞名：`RUNE_*` vs `MOD_*`）。
- 缓存双层：`cache.resolved[key3]`（S2 产物，**随 scope / beforeSig 变**、locale 无关）、`cache.formView[key5]`（S5 产物，locale / scope / beforeSig 相关）。**v0.2 · R-06**：`key2` 不含 scope → `resolveRatio` 的 `ctx.availableLaws`（R4）随 scope 变，缓存键必须带 `scope`（`key3`）。**v0.4 · C-12**：R3 的 `ctx.before` 让 S2 `diffWarnings` 的四条差分警告（`WARN_CLIFF_DROP` / `WARN_NEAR_UP` / `WARN_NEAR_DOWN` / `WARN_VOID_LOST`）随**上一版**变——`ResolvedSpell.warnings` 不是 `sig` 的纯函数，故键必须带 `beforeSig`（上一份成功 `resolved` 的 `tokenSig`；无线史记 `-`）。**不加会脏读**：`A→B→A` 回退命中 A 的旧值，而 R3 要求以 B 为 `before`（实测差 2 条）。

### 5.2 `reduce(state, op) → EditorState`（主状态转移）

```
 1  if op.kind in UI_ONLY:
 2      state = applyUiOnly(state, op)                   # FOCUS/HOVER/TOGGLE_DETAIL/SET_LOCALE/…
 3      if op.kind in {TOGGLE_DETAIL, SET_LOCALE, SET_TEXT_SCALE, SET_REDUCE_MOTION, SET_HINTS}:
 4          return withPreview(state, previewFor(state))  # 仅显示重建（可只重建 S5；见 §5.3）
 5      return state
 6  line = state.lines[state.activeLine]
 7  if op.kind == UNDO:   if undo栈空 → return state; a = undo栈.pop(); redo栈.push(a);
                          line.tokens = a.tokensBefore; line.revision += 1; state.error = null;
                          return withPreview(state, previewFor(state))   # v0.2 · R-07：k3 命中 → 只 projectPreview（S2 +0）
 8  elif op.kind == REDO: if redo栈空 → return state; a = redo栈.pop(); undo栈.push(a);
                          line.tokens = a.tokensAfter; line.revision += 1; state.error = null;
                          return withPreview(state, previewFor(state))
 9  elif op.kind == SWITCH_LINE: return switchLine(state, op.lineId)          # §5.3
10  elif op.kind == SAVE:    return doSave(state, line)
11  elif op.kind == RELEASE: return doRelease(state, line)                    # §5.7
12  elif op.kind == CLEAR_LINE: tentative = []
13  else: tentative = applyTokenOp(line.tokens, op)      # PLACE_*/REMOVE/MOVE/SET_WEIGHT（纯变换）
14  verdict = validateLine(tentative, RuneCatalog, ModifierCatalog, flags)     # S1（唯一否决权）
15  if !verdict.ok:
16      if verdict.codeClass == UI_BLOCK: state.error = renderError(verdict.code, attemptCost(line, op, state))
17      else: log(verdict.code)                                                  # DATA / BUILD：日志
18      return withPreview(state, blockedPreview(state))                       # 保留上一份 READY 快照
19  adjacency = adjacencyOf(verdict.elementRunes)                             # S3
20  segments  = compileSegments(verdict, adjacency, ModifierCatalog)           # S4
21  resolved  = resolveRatio(verdict, adjacency, { before: state.prevResolved[state.activeLine],
22                                                  segments, availableLaws: lawsFor(state.scope),
23                                                  virtualSeed: (runSeed != null ? virtualSeedFor(runSeed, line.lineId) : 0) })   # S2；per-line（S8 §4.6.1）
24  formView  = resolveFormView(resolved, state.locale, state.scope)           # S5
25  preview   = projectPreview(resolved, formView, verdict)                    # §4.3 / §5.4
26  line.tokens = tentative; line.revision += 1; state.prevResolved[lineId] = resolved
27  pushUndo(undo, {tokenSigBefore: tokenSig(line.tokens@before), tokenSigAfter: tokenSig(tentative),
                         tokensBefore: line.tokens@before, tokensAfter: tentative}); redo.clear()
28  state.error = null
29  return withPreview(state, preview)
```

- **`attemptCost`（仅格式化用，附录 C-2）**：`= line.totalCost(上次成功) + cost(op 的候选)`；`gap = attemptCost − COST_CAP` → 进 `EDITOR_ERROR.args`。
- `applyTokenOp` 纯变换不判规（插/删/交换/换 `runeId`）；**任何合法性都交第 14 行的 S1**。
- **`virtualSeed`（v0.2 · 对齐 S2 v0.5 + S8 附录 C-8）**：有 run → `S8.virtualSeedFor(runSeed, line.lineId)`（**per-line**，S8 唯一派生源）；无 run（夹具 / 织台外预览）→ `0`（中性）。S6 只传、不派生（S2 §3.6 注）。
- **v0.2 · R-07**：`UNDO` / `REDO` 不走第 14–24 行的全链，而是**恢复 tokens 后走 `previewFor(state)`**（`k3` 命中 → 只 `projectPreview`，S2 +0；未命中才全链）；新编辑照旧清 `redo` 并 `pushUndo`（第 27 行）。

### 5.3 `previewFor(state)` / `switchLine`（缓存）

```
1  line = state.lines[state.activeLine]; sig = tokenSig(line.tokens)
2  if sig == "" → return emptyPreview(line.lineId, state)          # EMPTY（不调 S1–S5）
3  beforeSig = tokenSig(state.prevResolved[line.lineId]?.tokens) ?? "-"        # v0.4 · C-12
   k3 = line.lineId + "#" + sig + "#" + state.scope + "#b" + beforeSig   # v0.2 · R-06 scope；v0.4 · C-12
4  if cache.resolved[k3] 命中: resolved = cache.resolved[k3]; hit2 = true
5  else:
6      verdict = validateLine(line.tokens, …);  若 !ok → return blockedPreview(state)   # 由 §5.2 已处理
7      adjacency / segments / resolveRatio(before = prevResolved[lineId]) → resolved; cache.resolved[k3] = resolved（LRU ≤ 2/线）;
8      if sig != state.prevSig[lineId]:                  # **只在 sig 变化时前移**（v0.4 · C-12）
           state.prevResolved[lineId] = resolved; state.prevSig[lineId] = sig   # ctx.before 链（R3）
9  k5 = k3 + "#" + locale
10 if cache.formView[k5] 命中: formView = 命中
11 else: formView = resolveFormView(resolved, state.locale, state.scope); cache.formView[k5] = formView
12 return projectPreview(resolved, formView, …)  # fromCache = hit2 && hit5
```

- **切 locale 不重跑 S2**（`key3` 不含 locale）→ S2 +0、S5 +1（S6-A14）。
- **失焦恢复 / 切线返回**：`sig` 未变 → 直接命中（`k3`；S2 +0）。
- **切 `scope`（v0.2 · R-06）**：`k3` 变 → `resolved` 重建（**S2 +1**）+ `k5` 变 → `FormView` 重建（S5 +1）。
- **`UNDO` / `REDO`（v0.2 · R-07）**：恢复 tokens 后走本函数 → `k3` 命中则 S2 +0（P22 / S6-A13）。**v0.4 · C-12 前提**：回退目标的 `beforeSig` 必须与当时一致才命中——`A→B→A` 的 `before` 是 B（按 R3 本就该重算），故 **S2 +1**。
- **`prevResolved` 前移规则（v0.4 · C-12）**：「上一个**不同** sig 的成功结果」，同 sig 重入**不改写** `prevResolved` / `prevSig`。否则重复预览会把 `before` 变成自己，`previewFor` 的结果将依赖调用次数（非幂等）。

### 5.4 `projectPreview(resolved, formView, verdict)`

按 §3.4 的「来源」表逐字段赋值（全部只读）；`ratio` 6 行用 `formatTenths`（S5 助手）生成 `pText`；`gaps` 过滤 `upThresholdPct != null`；`warnings` 走 §5.5；`rows` 走 §4.3 组合式；`details.lines = formView.traceLines`（默认 `open=false`）。

### 5.5 `placeWarnings(warnings, warnLines) → WarnSlots`

```
 1  cand = [ w for w in warnings if w.level in {red, yellow} ]          # 保持 S2 顺序
 2  ordered = stable_partition(cand, red 先、yellow 后)                  # 同级保持 S2 序（C-6）
 3  banner = ordered[0] or null                                        # ≤ 1
 4  ring   = ordered[0 .. RING_MARK_MAX)                               # ≤ 2
 5  rows = []; seenAttr = {}
 6  for w in ordered:
 7      a = w.attr ?? VOID
 8      if seenAttr[a] == false: rows.append(w); seenAttr[a] = true    # 每属性 ≤ 1
 9  used = {0} ∪ {0..len(ring)} ∪ {idx of rows}
10  overflow = [ w for (i, w) in ordered if i not in used ]            # 不丢；进明细
11  info = [ w for w in warnings if w.level == info ]                  # 不进红/黄配额
12  return { banner, ringMarks: ring, rowTags: rows, overflow, info(带 slot) }
```

- 第 2 行是**层级优先**（ART G12 ①红 > 黄），不是判定；`token` 与 `text` 一律取 `formView.warnLines` 同下标条目（S5 已按 locale 渲染）。

### 5.6 `renderError(code, attemptCost)`

```
1  enumName = ENUM_NAME[code]                       # E-01→EMPTY_LINE … E-08→LOCKED_RUNE（S1 §4.3）
2  key = "template.err." + enumName
3  args = (code == COST_OVER)    ? [ str(attemptCost − COST_CAP) ]
4       : (code == ELEMENT_OVER) ? [ str(MAX_ELEMENT_RUNES) ]
5       : []
6  tone = (code == E-01) ? NEUTRAL : RED
7  slot = SLOT[code]                                # §4.5 表
8  return EditorErrorView{ code, enumName, key, text: s6Text(key, args, locale),
9                           args, slot, tone, holdMs: (code == E-01 ? 0 : ERROR_HOLD_MS) }
```

### 5.7 `doRelease(state, line) → CastRequest | null`（交接）

```
1  if state.preview.kind != READY: return null                      # 按钮灰
2  if !s7.canCast(line.lineId): state.hint = template.hint.cooling; return null
3  req = { lineId: line.lineId, tokenSig: tokenSig(line.tokens),
4          tokens: line.tokens,                                    # 同引用、只读（v0.2 · R-08）
5          resolved: state.preview.resolved,                       # 同一引用
6          segments: state.preview.resolved.segments, locale: state.locale }
6  state.outstanding = req; state.mode = RELEASING; emit req  → S7
7  return req
```

- S6 **不驱动施法**：不扣冷却、不掷伤害、不累计熵；只发交接并等 S7 的 `ACK`（§4.9）。

### 5.8 性能预算（每 op）

| 项 | 预算 | 做法 |
|---|---|---|
| 单次重建（全链） | **帧内整 op 上限（含 UI）**：≤ **16 ms** P50 / ≤ **33 ms** P99（参考机口径） | 全整数；表常驻内存；无 I/O；`O(#tokens)`（≤12）+ 固定 6 属性 + ≤25 行渲染；**分层见下两行** |
| **数据层**（S1–S5 + 投影） | ≤ **2 ms**（GDScript 实测目标；v0.2 · R-23） | O(12 token) 整数 + ≤25 行字符串 → 微秒–亚毫秒量级，余量 > 8× |
| **UI 层**（`PreviewView` → 控件） | **只做 diff**：只改 `Label.text` / 显隐 / 数值，**不重建 Control 子树**（v0.2 · R-23） | `PreviewView` 是纯数据快照（§3.4）；控件按字段一对一绑定，值未变不写 |
| 缓存命中（同 `tokenSig`） | ≤ **1 ms** | 仅 `projectPreview`（不调 S1–S5） |
| 分配 | 热路径目标 **0 堆分配**（**目标项、非断言项**；以 P50/P99 与数据层 2 ms 为准） | 对象池（`PreviewView` 复用缓冲）；字符串仅来自 S5 渲染 / 位值拼接 |
| 调用上限 | 每被接受 op **1 次** 各系统 | 不网状重算（S1/S3/S2 不互相回调；见 AR-001 工程意见〔S6 侧遵守〕） |
| 表读取 | 启动期载入；运行期只读 | S14 可离线预计算表（如 `p` 文案格式）为可选优化，**不改变语义** |

---

## 6. 边界情形（逐条给结果）

| # | 情形 | 结果 |
|---|---|---|
| B-01 | 空线（起手 / 删空 / 清空） | `preview.kind = EMPTY`；`E-01` 中性提示；**不调 S2**；`SAVE` 可、`RELEASE` 不可 |
| B-02 | 候选 `totalCost` 恰 = 12 | S1 `ok` → 正常落；`cost.remain = 0`；`overloaded = true`（totalCost ≥ 10） |
| B-03 | 候选 13 念（如 Ex1 再放 1 枚火3） | `E-04`（`tokens` 不动）；红字「念不够了（差 3 点）」（args `["3"]`）；念费条闪红 |
| B-04 | 修饰落线尾（`[火3][裂]`） | `E-03` 拒放；快照保持 `[火3]`；红字「修饰后面得有爻 · 不能放在线尾」 |
| B-05 | 空线单放修饰（`[裂]`） | `E-02`（元素爻 0）；红字「无爻不成咒 · 至少放 1 枚属性爻」 |
| B-06 | 元素爻 7 枚（`[火1]×7`，念费 7） | `E-05`（元素 7 > 6；校验序：E-05 先于 E-03/E-04，S1 §4.3）；红字「一条线最多 6 枚爻」 |
| B-07 | 未解锁虚爻（`flags` 未解锁 `SECRET_VOID`） | 库中置灰、焦点跳过；旁路 `PLACE(RUNE_VOID_2)` → `E-08`「尚未悟得此爻」；解锁后恢复可选 |
| B-08 | V1 修饰（引 / 返 / 爆 / 镇）在 MVP 构建 | 库里**不出现**（按 `ModifierDef.scope` 过滤）；强引用 = `E-09`（BUILD，仅日志，不进 UI） |
| B-09 | `DATA` 错（`E-06`/`E-07`，目录损坏） | 不进 UI：装载期 fast-fail + 日志；`EditorErrorView` 不构造 |
| B-10 | 冷却 / 充能未就绪时按「释放」 | 拒；`template.hint.cooling`（「冷却中 · 尚不可释放」）；不产 `CastRequest`；不改 tokens |
| B-11 | 删虚爻 / 虚被舍 | S2 给 `WARN_VOID_LOST`(红) → `banner` 槽；逆法印随之空（`inverse.stamps = []`）；`inverse.infoLine = null`（虚显已失） |
| B-12 | 同一 `tokenSig` 重入（失焦恢复 / 切线回来 / 撤销回旧态） | 命中缓存（`k3`）：`resolved` 同引用，S2 调用 +0（S6-A14；**撤销路径见 §5.2 第 7–8 行 · R-07**） |
| B-13 | 切 `locale` | `k3` 不变 → S2 +0；`FormView` 按 `k5` 重建（S5 +1）；文本与 `warnLines`/`traceLines` 全换语言；数值不变 |
| B-14 | 切 `scope`（MVP ↔ V1，仅构建期/测试） | **`k3` 变 → `resolved` 重建（S2 +1）** + `k5` 变 → `FormView` 重建（S5 +1）（v0.2 · R-06）；`availableLaws` 变（R4）；UI 库按 `scope` 过滤 |
| B-15 | 文本缩放 150% | 明细默认仍收起可展开；名与行 tag 折 2 行后 `…` + 可展开（ART ×1.35）；不溢出 9-slice |
| B-16 | `reduceMotion = true` | 段长 morph / 脉冲 / 落印直切；信息不丢（同帧终态） |
| B-17 | 释放后 S7 迟迟不回执 | 保持 `RELEASING`（不重发 `CastRequest`）；超时 `[占位]` 5000 ms → 回 `IDLE` 并记日志；**不**重复扣费（费用在 S7） |
| B-18 | 多修饰同爻（`[裂][延][火3]`） | 合法（S4 叠乘）；预览的 `entries` / 段标只显示修饰徽标链（S4 `modifiers` 顺序）；`p` 不变、`totalCost` 含两修饰 |
| B-19 | 离线表缺失（S14 预计算表未载入） | 回退为即时格式化（纯位值）；不崩、不阻塞；`installed = false` 记日志 |
| B-20 | `COPY_LINE`（V1） | 复制 `from.tokens` 后按 S1 校验；超 12 念 → 拒（保留 `to` 原状，不清空） |
| B-21 | 无虚 / 非虚显（`entropyDelta == 0`，v0.2） | `S8.distortInRuns(R, 0) == null` → `runs = null`、`runsText = "—"`（**不是 0、不是 ∞**）；第三行显示 `熵 +0 · —` |
| B-22 | S8 运行态未建立（`runState == null`，夹具 / 织台外预览，v0.2） | `runs = null`、`runsText = "—"`；**不调** `distortInRuns`；不写 `RunState`（S6 只读） |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 时机 |
|---|---|---|
| `RuneCatalog`（S1） | `runeId / element / baseWeight / cost / secretUnlockId / scope` | 库与念点、`SET_WEIGHT` 换符、解锁置灰 |
| `ModifierCatalog`（S4） | `modifierId / cost / scope` / 显示名（S5 键） | 修饰库与念费条 |
| `LineVerdict`（S1 `validateLine`） | `ok / code / codeClass / W / totalCost / elementCount / elementRunes / scale / casting{cooldownMs, overloaded, overloadStunMs}` | 每次编辑 |
| `AdjacencyResult`（S3） | `boundaries[] / runes[] / eAttrSum / eTotal` | 每次编辑（进 `resolved.adjacency`） |
| `SegmentList`（S4 `compileSegments`） | `segments[] / codaIdx / codaMultiplierPpm / modifierCost` | 每次编辑（进 `resolved.segments`） |
| `ResolvedSpell`（S2 `resolveRatio`） | `effective / form / casting / ext / warnings / nextTierGap / verdictTrace / base / spellName / mainState / scale` | 每次被接受的编辑 |
| `FormView`（S5 `resolveFormView`） | `entries[]`（含 **`boundaryIdx`**，v0.2 · R-03）/ `nameZh / nameEn / traceLines / warnLines / hud{cooling,entropy,panBalance} / codexUnknown / miss` | 同上（locale 变时重取） |
| **S8 只读纯函数**（v0.2） | `distortInRuns(runState, delta) : int|null`（S8 §4.5；`d ≤ 0 → null`）；`virtualSeedFor(runSeed, lineId)`（S8 §4.6.1）；`runState` **只读、不写** | 预览第三行每次重建（`delta` = 当前预览线的 `ext.entropyDelta`；`runState == null` → `null` → `—`） |
| S7 只读 gate | `canCast(lineId) : bool`、`onCastAck(req)` | `RELEASE` 前 / 回执时 |
| 环境 | `flags{scope, unlocked(secretId)}`、`locale`、`inputDevice`、`textScalePct`、`reduceMotion`、`hintsEnabled` | 会话期 |

| 不得 | 说明 |
|---|---|
| 不得把 S2 `ResolvedSpell` 拆出字段自己算 `p`/`tier`/`N`/`conf` | S2-A12 |
| 不得重新排序 / 改写 `warnings[]` 与 `verdictTrace[]` 本体 | 数组只读；分区是新建数组 |
| 不得缓存 `FormView` 到 S5 内部 | 缓存属 S6（`cache.formView`） |
| 不得自行算「再 N 次失真」（`ceil((100−e)/d)`） | 只调 `S8.distortInRuns`（S8-A05：预览与 HUD 同源同值） |
| 不得自己派生 `virtualSeed`（`mix32` 算式） | 只调 `S8.virtualSeedFor(runSeed, lineId)`（S8 唯一派生源；0 = 中性） |
| 不得让 S1/S3/S2 互相回调 | 一次性顺序链（§4.1） |

### 7.2 输出（给谁）

| 消费者 | 拿什么 | 备注 |
|---|---|---|
| **S7** | `CastRequest{lineId, tokenSig, tokens, resolved, segments, locale}` | 同一 `ResolvedSpell` / `tokens` 引用（只读；S7 可 `tokenSig(request.tokens)` 回验 · R-08）；S7 不再重算（S2-A12） |
| **工程 UI 层** | `EditorState` / `PreviewView` / `EditorErrorView` | 直接照 §3.4 字段绑定；不读内部中间量 |
| **S14** | 断言清单（§8.1）+ 穷举清单（§8.4）+ `S6_KEY_SET` | 性能回归 / 文案 lint |
| **S13（可选）** | `LineState` 四字段、`tokenSig` | S6 不写盘（落盘归 S13/工程） |
| **S11（可选）** | 无数据依赖（视觉件可复用） | 图鉴数据归 S11 |
| **S8** | 无（只读调用 `distortInRuns` / `virtualSeedFor`） | S6 不写 `RunState`（v0.2） |

### 7.3 不变量（跨系统）

| # | 不变量 |
|---|---|
| I1 | `preview.resolved` 必为 `resolveRatio` 的**原对象**（非复制），`preview.formView` 同理 |
| I2 | `kind == READY ⇒ formView.miss == []` 且 `resolved != null` |
| I3 | `ratio[a].pTenths == resolved.effective.pPermille[a]`（6 行逐值） |
| I4 | `PreviewView` 无「基础占比」字段 / `baseRatio` / 第三个数（结构 + 模板双查） |
| I5 | 被拒 op ⇒ `lines[*].tokens` 逐字不变、S2 调用数 +0 |
| I6 | `tokenSig` 与 `tokens` 一一对应（`tokenSig(a) == tokenSig(b) ⇔ a == b`） |
| I7 | `savedSig` 仅在成功 `SAVE` 时更新 |
| I8 | `undo.length ≤ UNDO_DEPTH`；`UNDO` 后 `tokenSig` 精确回 `tokenSigBefore` |
| I9 | `RELEASE` 产生的 `CastRequest.resolved === preview.resolved` |
| I10 | S6 源码不引用 `THRESHOLDS` / `tierOf` / `diffWarnings` / `buildName` / `assembleForm` / `assign…`（静态 lint） |
| I11 | S6 不写 `ResolvedSpell` / `FormView` 的任何字段（只读；`:=` 写入编译期禁止） |
| I12 | `warnings` 分区覆盖全量（I5 的展示面：S6-A09） |
| I13 | `PreviewView.entropy.runs == S8.distortInRuns(S8.runState, resolved.ext.entropyDelta)`（同源；`delta ≤ 0 → null`）；S6 不自算 `ceil`（v0.2 · S8 C-3） |
| I14 | `CastRequest.tokens === line.tokens`（只读同引用），且 `tokenSig(request.tokens) == request.tokenSig`（v0.2 · R-08） |

### 7.4 性能

| 项 | 指标 |
|---|---|
| 每被接受 op | ≤ 16 ms（P50）/ ≤ 33 ms（P99）@参考机；含 S1→S5 全链 + UI（**帧内整 op 上限**） |
| 数据层 | ≤ **2 ms**（S1–S5 + 投影；GDScript 实测目标；v0.2 · R-23） |
| UI | **只做 diff**（改 `Label.text` / 显隐）；不重建 Control 子树（v0.2 · R-23） |
| 缓存命中 | ≤ 1 ms（仅投影 + 文本复用） |
| 内存 | `PreviewView` 缓冲池（≤ 2 条线 × 2 出口）；行串 ≤ 25 |
| 分配 | 热路径 0 堆分配（**目标项、非断言项**）；字符串复用 |
| 调用上限 | 每被接受 op 各上游恰 1 次 |

### 7.5 与 S7 的交接（**S6 不驱动施法**）

1. `RELEASE` → §5.7 → 发 `CastRequest`（`tokens` / `resolved` 同引用 + `segments`）→ `mode = RELEASING`。
2. S7 据 `canCast` 之外自行决定执行（施法、冷却计时、过载硬直、熵累计）；S6 不重复检查、不扣冷却。
3. S7 `ACK` → S6 回 `IDLE` / `EDITING`（§4.9）；S6 **不代保存**。
4. 释放后的冷却 / 过载**反馈**（冷却条下载、硬直提示）在 S7；织台只显示**读数**（三行数字），不做倒计时动画（1.0 可加灰显跑条）。
5. S7 若中途拒绝（如 `canCast` 竞态变 false）→ S6 撤 `outstanding`、显示 `template.hint.cooling`。

---

## 8. 验收标准（可自动化）

### 8.1 断言清单（**20 条**）

| ID | 断言（给定输入 → 期望） | 类型 |
|---|---|---|
| **S6-A01** | **零重算 / 只读**：S6 源码不出现 `THRESHOLDS`、`tierOf`、`diffWarnings`、`buildName`、`assembleForm`；`PreviewView` 每个数值字段与 S1–S5 对应字段逐值相等（`p/tier/gaps/cooldown/entropy/warnings/entries/name`） | lint + 结构 |
| **S6-A02** | **调用契约**：每被接受 op 恰调 `validateLine`/`adjacencyOf`/`compileSegments`/`resolveRatio`/`resolveFormView` 各 1 次；被拒 op 后 4 者 0 次；`EMPTY`（空 `tokenSig`）时 0 次 | 计数桩 |
| **S6-A03** | **逐值 + 覆盖**：§8.2 的 P02 / P03 / P07 / P10 / P11 / P12 / P14 / P15 / P16 / P17 / P20 快照逐字段与表一致；**§8.2 的 `Ex → 用例` 覆盖表** 9 组 MVP 可复现 Ex 逐组有落点（v0.2 · AR-002 §3.5） | 用例 |
| **S6-A04** | **无第三个数**：`PreviewView` 无 `baseRatio*` 字段；UI 树无「基础占比」节点；S6 14 键文本中不出现「基础占比」 | 结构 + lint |
| **S6-A05** | **微相**：`microStain != null` ⇔ `formView.entries` 含 1 条 `kind == STAIN`；文本 = 该条目 `name[locale]`（zh 形如「染厚」）；虚从不作微相（W7 `虚 16.0 痕一` → `microStain == null`） | 用例 |
| **S6-A06** | **逆法未现**：`INFO_LAW_NOT_PRESENT ∈ warnings` ⇔ `inverse.infoLine != null`；该条不在 `banner / ringMarks / rowTags / overflow`，`info[slot=NAME_SUB]` | 用例 |
| **S6-A07** | **升档不报黄**：`diffWarnings` 为空（如 P16）→ `banner == null`、`ringMarks == []`、`rowTags == []`；S6 不自造任何红 / 黄 | 用例 |
| **S6-A08** | **红 > 黄**：P15（S2 序黄在前、红在后）→ `banner` = 红（土）、`ringMarks[0]` 红、`ringMarks[1]` 黄；P14 纯黄 → `banner` 黄 | 用例 |
| **S6-A09** | **配额与不丢**：`≤1 / ≤2 / 每属性 ≤1`；`banner ∪ ringMarks ∪ rowTags ∪ overflow ∪ info` 覆盖 `warnings` 全部下标 | 结构 |
| **S6-A10** | **文本闭合**：`PreviewView` 的每个串 ∈ `FormView` 的串 ∪ S6 14 键渲染结果；`formView.miss == []`；`textLint()`（§8.5）通过；`S6_KEY_SET ∩ S5_KEY_SET == ∅` | lint |
| **S6-A11** | **错误拦截**：`E-02/E-03/E-04/E-05/E-08` → tokens 不变、`error.key` 正确、`args` 正确（`COST_OVER → ["3"]`）；无新 `ResolvedSpell`；`E-06/E-07/E-09` → 不构造 `EditorErrorView` | 用例 |
| **S6-A12** | **手柄可达**：仅 `GAMEPAD` 事件完成「空线 → 4×火3 → `Menu` 保存 → 十字到 `RELEASE_BTN` → `A`」；键盘 / 鼠标事件 0 次；结果 = P03 + P23 + P24 | 交互脚本 |
| **S6-A13** | **撤销 / 重做**：任一 op 后 `UNDO` → `tokenSig` 与 `PreviewView` 逐值回前任；`REDO` 同；`undo.length ≤ 32`；新 op 清 `redo`；**UNDO / REDO 走 `previewFor` → `k3` 命中时 S2 调用 +0**（P22；v0.2 · R-07）；**v0.4 · C-12 前提**：命中的条件是回退目标的 `beforeSig` 与当时一致（`A→B→A` 时 `before` = B，按 R3 重算 → **S2 +1**，非缺陷） | 用例 |
| **S6-A14** | **缓存一致**：同 `tokenSig` + 同 scope + 同 locale 重入 → `resolved` 同引用且 S2 调用 +0；仅 locale 变 → S2 +0、S5 +1；`tokenSig` 变 → 全链重建；**切 `scope` → `k3` 变 → `resolved` 重建（S2 +1）**（v0.2 · R-06）；**UNDO / REDO 命中 → S2 +0**（§5.2；R-07） | 计数桩 |
| **S6-A15** | **性能**：P50 ≤ 16 ms / P99 ≤ 33 ms（参考机，**含 UI 的帧内整 op**）；**数据层 ≤ 2 ms**（GDScript 实测目标）；UI 只做 diff（Control 子树重建 0 次）；热路径 0 堆分配（目标项，非断言项）；缓存命中 ≤ 1 ms | 基准 |
| **S6-A16** | **交接**：`CastRequest.resolved === preview.resolved`；`segments === resolved.segments`；**`tokens === line.tokens` 且 `tokenSig(request.tokens) == request.tokenSig`**（v0.2 · R-08）；`canCast == false` 时不产 `CastRequest`；S6 不调用 S7 执行接口 | 用例 |
| **S6-A17** | **只读冻结**：`resolved` / `formView` 字段不可变（运行期写入即 fail）；S6 不改写 `verdictTrace` 与 `warnings` 数组本体 | 运行期断言 |
| **S6-A18** | **纯泛夹具**：`WARN_PURE_PAN`（若 MVP 不可达，直喂 `warnings` 夹具）→ info 行「最高档未到次四：无术式（纯泛）」渲染于 `ENTRY_LINE`，不占红 / 黄配额（见附录 C-4；C2-11：MVP 0 命中 / 1.0 990 例，保留实现 + 夹具） | 夹具用例 |
| **S6-A19** | **`formatSec` 逐值（v0.2 · R-10 / C-11）**：`3600→"3.6 s"`、`2475→"2.4 s"`、`2250→"2.2 s"`、`3000→"3.0 s"`、`1750→"1.7 s"`、`1250→"1.2 s"`、`1000→"1.0 s"`、`750→"0.7 s"`、`525→"0.5 s"`、`0→"0.0 s"`（floor，**不做 round-half-up**）；**与 S7 `formatSec7` 同串**；`rows.cooldown` 的秒串 = `formatSec(resolved.casting.finalCooldownMs)`；P02 / P03 / P08 / P12 / P20 的秒串逐个对上 | 用例 |
| **S6-A20** | **「再 N 次失真」同源（v0.2 · S8 附录 C-3 关闭）**：`entropy.runs == S8.distortInRuns(S8.runState, resolved.ext.entropyDelta)`；`delta ≤ 0 → null → runsText = "—"`（不显 `0`、不显 `∞`）；`(e 0, d 5) → 20 → "再 20 次失真"`；`(95, 5) → 1`；`runState == null` → `—`；S6 源码不出现 `ceil((100` 之类的算式（lint） | 用例 + lint |

### 8.2 可执行用例（操作序列 → 预期预览 / 预期 UI 反馈）

> 记号：`PL(runeId, at)` = `PLACE_RUNE`；`PM(modId, at)` = `PLACE_MODIFIER`；`RM(i)` = `REMOVE_TOKEN`；`MV(i, d)` = `MOVE_TOKEN`；`SW(i, w)` = `SET_WEIGHT`；`at` = `END`/`IDX n`。全部 token 串为 **MVP 11 爻符**（`RUNE_<属性>_1/3` + `RUNE_VOID_2`）。

| # | 操作序列 | 预期预览快照（关键字段） | 预期 UI 反馈 |
|---|---|---|---|
| **P01** | 初始（空线 A，无 op） | `kind=EMPTY`；`resolved=null`；`ratio` 6 行 `0.0%` / `未成`；`rows.cost=总念费 0/12（元素 0 + 修饰 0）`；`warnings` 空 | 中性提示「还没有爻 · 点选爻符开始织线」；S2 调用 0 |
| **P02** | `PL(FIRE_3, END)` | `[火3]`：`T=300`；火 `100.0%` 主、其余 `0.0%` 未成；名 `术·炎`；`total=3`；`hud.cooling=冷却 750 ms（基准 750 ms）` → `0.7 s`；`gaps` 5 行 `5.0`（火列入空）；`boundaries` 0 行 | 无红 / 黄（`banner=null`）；无 info |
| **P03** | P02 后再 `PL(FIRE_3)×3`（= Ex1 ≡ Ex13B） | `[火3][火3][火3][火3]`：`T=1425`；火 `100.0%` 主；名 `禁·炎`；`cost=12`（元素 12 + 修饰 0）、`remain=0`；`hud.cooling=冷却 3600 ms（基准 3000 ms）` → `3.6 s`；`overload=true`、`overload.text=总念费 12：施法后硬直 1200 ms（过载）`；`entropy=熵 +0`、`runs=null`；`gaps` 5 行 `5.0`；`boundaries` 3×`叠` | `info` 1 条（`WARN_OVERLOAD`，`slot=THIRD_ROW`）；无 red/yellow → `banner=null`、`ringMarks=[]`、`rowTags=[]` |
| **P04** | P03 后 `PL(FIRE_3, END)`（第 5 枚：候选 15 念） | 快照保持 P03（`resolved` 同引用）；`error.key=template.err.COST_OVER`、`args=["3"]`、`tone=red`、`slot=COST_METER` | 红字「念不够了（差 3 点）」；念费条 `12/12` 闪红；S2 调用 +0 |
| **P05** | `[]` → `PM(SPLIT, END)` | 候选 `[裂]`：`tokens=[]` 不变；`kind=EMPTY`；`error.key=template.err.NO_ELEMENT`、`args=[]`、`slot=PLACE_BAR` | 红字「无爻不成咒 · 至少放 1 枚属性爻」（E-02）；S2 0 |
| **P06** | `[火3]` → `PM(SPLIT, END)` | 候选 `[火3][裂]` 被拒；快照保持 `[火3]`（P02 值）；`error.key=template.err.TRAILING_MODIFIER` | 红字「修饰后面得有爻 · 不能放在线尾」（E-03） |
| **P07** | `PL(FIRE_3), PL(FIRE_3), PL(FIRE_1)` → `PM(SPLIT, IDX 0)` | `[裂][火3][火3][火1]`（Ex13A）：`W=7`；`total=9`（元素 7 + 修饰 2）；势 `宗`；名 `宗·炎`；`T=800`、火 `100.0%` 不变；`hud.cooling=冷却 2250 ms（基准 2250 ms）` → `2.2 s`；`overload=false`；`boundaries` 2×`叠` | 修饰徽标（裂）挂段 0；无警告（无红 / 黄） |
| **P08** | P07 后 `PM(DELAY, IDX 0)` | `[延][裂][火3][火3][火1]`：`total=10`（元素 7 + 修饰 3）；`overload=true`；`hud.cooling=冷却 3000 ms（基准 2500 ms）` → `3.0 s`；名 / `p` 不变（修饰不改 `E/p`） | `info` 增 `WARN_OVERLOAD`（`args=["10","1200"]`）；无红 / 黄 |
| **P09** | `[火3][火3][水3][水3]`（Ex4a） | 并主 `禁·沸`；火 `44.4%` / 水 `55.6%`（两主）；`T=1350`；`total=12` → `3.6 s`；`boundaries`：`叠 / 役 / 叠` | `info` 过载；无红 / 黄 |
| **P10** | P09 后 `MV(1, +1)`（Ex4b） | `[火3][水3][火3][水3]`：单主 `禁·渊炎`；火 `37.5%` 次一 / 水 `62.5%` 主；`T=1080`；术式`水` `coeffPpm=1080`（显示 `1.08`）；`gaps` 火 `≥40%` 差 `2.5`；`boundaries`：`役 / 激 蒸爆 / 役` | 红 `WARN_CLIFF_DROP(火, 40, 44.4 → 37.5)`：`banner`=红火；`ringMarks`=[红火]；`rowTags`=[火]；`overflow=[]` |
| **P11** | `[火3][火3][土1]`（Ex6b-1）→ `PL(FIRE_3, IDX 2)`（Ex6b-2） | `[火3][火3][火3][土1]`：单主 `禁·炎厚`；火 `89.4%` 主 / 土 `10.6%` 痕二；`T=1175`；`total=10` → `3.0 s`；`overload=true`；术式`火` `coeffPpm=1180` | 红 `WARN_CLIFF_DROP(土, 15, 15.6 → 10.6)`：`banner`=红土；`info` 过载；`gaps` 土 `≥15%` 差 `4.4` |
| **P12** | `[水3][水3][水3][虚2]`（W7） | 单主 `禁·渊·妄`；水 `84.0%` 主 / 虚 `16.0%` 痕一；`T=1250`；`total=11`；`hud.cooling=冷却 2475 ms（基准 2750 ms）` → `2.4 s`；`overload=true`；`entropy=熵 +5`；`microStain=null`（痕席 = 虚 → 槽空）；`inverse.stamps=[]`、`inverse.infoLine=逆法未现（需 虚 + 火 同显）`；`gaps` 虚 `≥20%` 差 `4.0` | `info` 2 条：`WARN_OVERLOAD`（第三行）+ `INFO_LAW_NOT_PRESENT`（`slot=NAME_SUB`）；`banner=null`、`ringMarks=[]`、`rowTags=[]` |
| **P13** | P12 后 `RM(3)`（删虚） | `[水3][水3][水3]`：单主 `宗·渊`；水 `100.0%`；`T=1050`；`total=9` → `2.2 s`；`overload=false`；`entropy=熵 +0`；`info=[]` | 红×2：`CLIFF_DROP(虚, 15, 16.0 → 0.0)` + `VOID_LOST(虚)`；`banner`=红算前（CLIFF_DROP）；`ringMarks`=2 枚红；`rowTags`=[虚]；`overflow=[]` |
| **P14** | `[木1][火1][木3]` → `RM(0)` | `[火1][木3]`：单主 `法·苍炎`；木 `76.7%` 主 / 火 `23.3%` 次四；`T=430`；`total=4` → `1.0 s`；`gaps` 火 `≥25%` 差 `1.7` | 黄 1 条 `WARN_NEAR_UP(火, 25, "1.7")`：`banner`=黄；`ringMarks` 1 枚 ⚠ 火；`rowTags`=[火] |
| **P15** | `[木1][土1][水3]` → `RM(1)`（删土） | `[木1][水3]`：单主 `法·渊苍`；木 `23.3%` 次四 / 水 `76.7%` 主；`T=430`；`total=4` → `1.0 s`；`gaps` 木 `≥25%` 差 `1.7` | S2 序 = [黄 木, 红 土]；排序后 `banner`=**红 土**（`CLIFF_DROP(土, 15, 16.7 → 0.0)`）；`ringMarks`=[红土, 黄木]；`rowTags`=土·木 各 1；`overflow=[]` |
| **P16** | `[木3][木3][火3]` → `SW(0, 1)` | `[木1][木3][火3]`：并主 `宗·炽`；木 `55.9%` / 火 `44.1%`（两主）；`T=850`；`total=7` → `1.7 s`；`gaps` 仅 5 条（木 / 火 均已主 → 不列） | 升档不报黄：无红 / 黄 → `banner=null`、`ringMarks=[]`、`rowTags=[]`（默认静默，无中性字） |
| **P17** | `[木3][土1][木3]` | 单主 `宗·苍`（微相不入名）；木 `90.9%` 主 / 土 `9.1%` 染；`microStain=染厚`（`STAIN_EARTH`，土→厚）；`gaps` 土 `≥10%` 差 `0.9`；`total=7` → `1.7 s` | 微相标「染厚」；无警告 |
| **P18** | `[木1][火1][土1][金1][水1]` | `五行圆满` 名 `法·圆满`；木 `16.7%` 痕一、火 / 土 / 金 / 水 各 `20.8%` 次四；`T=600`；`total=5` → `1.2 s`；`entries=[]`（无术式）；`fanBalance=null` | 法相区「五行圆满：无术式（全段 +10%）」；无警告（`dropped` 为 `PERFECT_STATE`，不产 `WARN_SEAT_FULL`） |
| **P19** | `[木1][火1][土1][金1]` | 泛相 `法·泛炎`（代主 火）；火 / 土 / 金 各 `26.3%` 次三、木 `21.1%` 次四 **舍**；`T=475`；`total=4` → `1.0 s` | `info` `WARN_SEAT_FULL`（`args=["次","2","木","21.1"]`）→「次席已满（2 席）：木（21.1%）被舍」（`slot=ENTRY_LINE`）；无红 / 黄 |
| **P20** | `[火1][虚2]` | `虚主` 名 `术·虚妄`；虚 `66.7%` 主 / 火 `33.3%` 次二；`T=300`；`total=3`；`hud.cooling=冷却 525 ms（基准 750 ms）` → `0.5 s`（虚显 −30）；`entropy=熵 +20`；`inverse.stamps=[逆燃]`；`gaps` 火 `≥35%` 差 `1.7` | 逆法印 1 枚「逆燃」；无警告 |
| **P21** | `[]` → `PL(VOID_2, END)`（虚未解锁） | 无变化（保持 EMPTY）；`error.key=template.err.LOCKED_RUNE`（仅旁路触发；正常入口库项置灰不可选） | 库中虚爻置灰 + 焦点跳过；红字「尚未悟得此爻」（掩路时）；`flags.unlocked(SECRET_VOID)` 后可选 |
| **P22** | P11 后 `UNDO` → `REDO` | UNDO：回 Ex6b-1 快照（`resolved` 同引用命中缓存，S2 +0）；REDO：回 Ex6b-2 | 栈深 2；新 op 清 redo（S6-A13） |
| **P23** | P11 后 `Ctrl+S` / `Menu` | `savedSig = tokenSig`；`mode IDLE`；快照逐值不变 | 落印「已保存」；写盘交 S13/工程，S6 不写盘 |
| **P24** | P23 后 `RELEASE` → 冷却中再 `RELEASE` | 首次：`CastRequest{LINE_A, tokenSig, tokens 同引用, resolved 同引用, segments}`、`mode=RELEASING`；冷却中：无 `CastRequest`、保持原态 | 释放按钮冷却中灰；`template.hint.cooling`（「冷却中 · 尚不可释放」）；ACK 后回 `IDLE` |
| **P25** | 手柄：`RT` → 十字选 `RUNE_FIRE_3` → `A`×4 → `Menu` → 十占到 `RELEASE_BTN` → `A` | 与 P03 + P23 + P24 一致（名 `禁·炎`、`3.6 s`、`CastRequest` 已发） | 全程 **0** 次键鼠事件；键位提示为手柄图标；S6-A12 |

> **冷却 ms 口径（v0.2 · R-09）**：`hud.cooling` 的 `baseMs = totalCost × 250`（S1 §4.5 / §5.3），`finalMs = S2 §4.9 叠加式`（`chargeModPct` / `过载 +20`）；秒串 = `formatSec(finalCooldownMs)`（§4.3，floor 到 0.1 s，与 S7 `formatSec7` 同串）。**P08 已按此更正**：`total 10 → 基准 2500 / final 3000`（原 `2100 / 1750` 只算了元素念费）。

**`Ex → 用例` 覆盖表（v0.2 · AR-002 §3.5；MVP 11 爻符可复现的 9 组）**

| Ex（CN-002 §7） | S6 用例 | 关键读数 |
|---|---|---|
| **Ex1 ≡ Ex13B** `[火3][火3][火3][火3]` | **P03**（+ **P23 / P24** 保存·释放 + **P25** 手柄复现） | 禁·炎 / `total 12` / 3.6 s |
| **Ex13A** `[裂][火3][火3][火1]` | **P07**（+ **P22** UNDO / REDO） | 宗·炎 / `W 7` / `total 9` / 2.2 s |
| **Ex4a** `[火3][火3][水3][水3]` | **P09** | 并主 禁·沸 / 3.6 s |
| **Ex4b** `[火3][水3][火3][水3]` | **P10**（P09 后 `MV(1,+1)`） | 单主 禁·渊炎 |
| **Ex6b-1** `[火3][火3][土1]` | **P11** 前段 | 宗·炎厚 / 土 15.6 痕一 |
| **Ex6b-2** `[火3][火3][火3][土1]` | **P11** 后段（`PL(FIRE_3, IDX 2)`） | 禁·炎厚 / 土 10.6 痕二 / 3.0 s |
| **Ex12B** `[火3][水1][金1]` | —（**由 S2 §8.2 向量覆盖**；S6 取 P03 同路径代偿） | 单主 法·炎渊；S6 渲染无新增 UI 分支 |
| **W7** `[水3][水3][水3][虚2]` | **P12**（+ **P13** 删虚） | 禁·渊·妄 / 虚 16.0 痕一 / 2.4 s |
| **边界（非 §7 Ex 编号）**：圆满 / 泛相 / 虚主 / 虚未解锁 | **P18 / P19 / P20 / P21** | 法·圆满 / 法·泛炎 / 术·虚妄（0.5 s） |

> **另**：CN-002 §7 的 **Ex2a / Ex2b / Ex3 / Ex5 / Ex7 / Ex8 / Ex9 / Ex10 / Ex11A·B / Ex12A / Ex14** 含权重 2 或 `虚1 / 虚3`（**1.0 集**）→ **MVP 编辑器不可复现**（附录 C-5；AR-002 §3.5 把其中几组列为「仍缺的 MVP 可复现 Ex」，按 C-5 的爻符集判定实为 1.0 集，故本表只对上述 9 组负责）；规则层由 S2 §8.2 向量覆盖，S7 §4.3 / §8.2 有对应执行行。

### 8.3 占位数值清单（S6）

| 常量 / 项 | 当前值 | 归属校准方 |
|---|---|---|
| `UNDO_DEPTH = 32` | `[占位]` | S14 / 用户体验 |
| `ERROR_HOLD_MS = 3000` | `[占位]` | S14 |
| `PREVIEW_BUDGET_MS = 16` / `PREVIEW_BUDGET_P99_MS = 33` | `[占位]` | 工程（参考机口径） |
| `WARN_BANNER_MAX=1` / `RING_MARK_MAX=2` / `ROW_TAG_MAX_PER_ATTR=1` | 沿用 ART G12 | 用户（已定） |
| 字号 `20 / 16 / 14` px、文本缩放 `100–150%`、双语 `×1.35` | 沿用 ART-001 §5.1 | 用户（已定） |
| `S7 回执超时 5000 ms` | `[占位]` | 工程 |
| `长按撤销 400 ms`（手柄） | `[占位]` | 工程 / 可访问性 |
| `新手引导层级触发` | `[占位]` | 用户测试（`hintsTier`） |

### 8.4 穷举 / CI 断言（交 S14）

| # | 断言 | 说明 |
|---|---|---|
| **X1** | **随机漫游不变量**：1000 步随机合法 / 非法 op → I5（被拒不改）、I6（sig 双射）、I8（undo 还原）恒成立 | 穷举 |
| **X2** | **缓存无脏读**：任一 READY 状态的 `PreviewView` 与「**同参新 `EditorState` 重放同一 op 序列**」逐字段相等（排除 `fromCache` / `ms`）。**v0.4 · C-12 口径**：`before` 是历史函数（R3），只清缓存而留着 `before` 链时两边**本就应当**不同（非脏读）；重放连 `before` 链一起从零长出来，`(sig, beforeSig)` 序列一致，逐字段相等才是严格判据 | 穷举 |
| **X3** | **调用计数**：∀ 被接受 op → 各 1 次；∀ 被拒 op → S2 调用 +0 | 穷举（桩） |
| **X4** | **分区完整性**：对任意 `warnings` 集合（含 0..8 条任意组合），`placeWarnings` 覆盖全量且不超额 | 穷举小集合 |
| **X5** | **性能回归**：10 万次随机 op 的 `PreviewView` 重建设 P50 / P99 不超基线（基线数值由工程录） | 回归 |
| **X6** | **文本穷举**：14 键 × 2 locale × args 取值域（`gap 0..99`、`n 0..30`、`cap 12`）→ 无残留 `{n}`、无超长、无空串、无禁用词 | 穷举 |

### 8.5 文本 lint（`S6_KEY_SET` 14 键）

| 项 | 约束 | 检查 |
|---|---|---|
| 键数 | 14（zh + en = 28 行） | `len(S6_KEY_SET) == 14`；两列非空 |
| 占位符 | 键用 `{0}..{3}`；**不重编号、不跳号** | 模板 × args 穷举（X6） |
| 长度 | zh ≤ **22** 全角字 / en ≤ **52** 字符（与 S5 警告单行同限） | 逐键 assert |
| 禁用词 | 不得出现「必选 / 必须 / 最强 / 无敌 / 稳赚 / 不亏」等承诺 / 诱导词；不出现 emoji / 颜文字 / 网络语；不出现「基础占比」 | 词表 lint |
| 禁用专名 | 不出现建筑 / 地点专名（墨夜经阁、织机楼阁…） | 词表 lint |
| 键集隔离 | `S6_KEY_SET ∩ S5_KEY_SET = ∅`；S5 的 `textLint()` 不检查这 14 键（由本文件 §8.5 自检） | 交叉 lint |
| en 换词 | en 侧复用 S5 `arg.*` 43 词表；未新增词表（如出现新中文 token → lint fail） | 词表 lint |

---

## 附录 A · 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| **v0.4** | 2026-12-31 | **V4b · S6 六条跑绿后的口径回修（用户裁定）**：① **C-12 关闭**——§5.1 `key3` 增补 `#b<beforeSig>`（R3 的 `before` 让四条差分警告随上一版变，键必须带 `beforeSig`）；§5.3 伪代码同步 + 新增「`prevResolved` 只在 sig 变化时前移」纪律（保 `previewFor` 幂等）；S6-A13 加「`beforeSig` 一致」前提；§8.4 X2 定稿为「同参新 `EditorState` 重放同一 op 序列」；② **C-13 关闭**——附录 D `template.hud.cost` zh 串去 3 处填充空格（最坏 23 → **20 字**，键名 / args / 语义不变）。**未改**：14 键键名与 en 串、`S6_KEY_SET=14`、G12 配额、`formatSec`、20 条断言编号、25 用例数值、`PreviewView` / `EditOp` 字段 |
| **v0.3** | 2026-12-31 | **V4b · S6 六条穷举断言落地**（只登记缺口，**不改任何规则 / 数值 / 用例**）：附录 C 新增 **C-12**（`key3` 不含 `ctx.before`，缓存脏读；参考实现 `key3` 增补 `#b<beforeSig>`、X2 改「重放同一 op 序列」口径、S6-A13 加前提）、**C-13**（附录 D `template.hud.cost` zh 串最坏 23 字破 §8.5 的 22 上限；参考实现去 3 处填充空格 → 20 字）。**未改**：14 键键名与 args、G12 配额、`formatSec`、20 条断言编号、25 用例数值 |
| **v0.2** | 2026-12-23 | **AR-002 回修（T25）+ S8 v0.1 附录 C 的 C-3 接入**（表格 / 接口字段小改；**数值与 25 用例逐值不变**，仅秒串与 P08 冷却按 R-09 / R-10 更正）：① **R-06** 缓存键加 `scope`（`key3 = key2 + "#" + scope`，`cache.resolved[key3]`；`key5 = key3 + "#" + locale`；§5.1 / §5.3 / B-14 同步；S6-A14 增项）；② **R-07** `UNDO` / `REDO` 恢复 tokens 后走 `previewFor(state)`（`k3` 命中 → 只 `projectPreview`，S2 +0）；§5.2 第 7–8 行改写 + §4.2 表行 + B-12；S6-A13 增项；P22 一致；③ **R-08** `CastRequest` 加只读同引用 `tokens`（§3.6 / §5.7 / §7.2 / §7.5）；S6-A16 增项 + I14；④ **R-09** P08 冷却改 **3000 ms（基准 2500 ms）** + §8.2 加「冷却 ms 一律 `totalCost × 250`」注；⑤ **R-10 / C-11** `formatSec` 改正 `(ms div 1000) + "." + ((ms mod 1000) div 100)`（floor；750 → 0.7；与 S7 `formatSec7` 同串）+ **18 行 / 21 处**示例串同步（§4.3 4 例 / §4.7 2 例 / §8.2 15 处：P02 0.7 · P03 3.6 · P07 2.2 · P08 3.0 · P09 3.6 · P11 3.0 · P12 2.4 · P13 2.2 · P14 1.0 · P15 1.0 · P16 1.7 · P17 1.7 · P18 1.2 · P19 1.0 · P20 0.5 · P25 3.6）+ 新增 **S6-A19**；⑥ **R-16** `EditOp` 写「**12 编辑 + 7 UI-only = 19**」、`ActionId` **15**（补 `ACT_CLEAR`）+ §4.11 映射与「不可重绑」清单；⑦ **R-17** §4.10 `EditorAction` 定稿一句（签名比较 / 数组为准）+ §4.8 乱码「đỉnh」→「散点」；⑧ **R-22** §4.6 写明「22 = 模板数，键集不相交按全键比对（146 + 14），组前缀不是契约」；⑨ **R-23** §5.8 / §7.4 加「**数据层 ≤ 2 ms** + **UI 只做 diff**」，16/33 ms 改为「帧内整 op 上限（含 UI）」；⑩ **R-03 消费**：`tagText` 按 `entries[].boundaryIdx` 取（S5 v0.3）+ §7.1 输入表；⑪ **S8 C-3 关闭**：`entropy.runs = S8.distortInRuns(runState, delta)`（`null → "—"`）→ §3.4 / §4.3 ⑥ / §5.4 / §7.1 / I13 / B-21 / B-22 / 新增 **S6-A20**；`virtualSeed` 走 `S8.virtualSeedFor(runSeed, lineId)`（per-line；附录 C-8 对齐）；⑫ §8.2 加 **`Ex → 用例` 覆盖表**；附录 C 的 C-2 / C-3 / C-4 / C-6 标关闭（C2-5 / S8 v0.1 / C2-11 / C2-10）。**未改**：18 → 20 条断言之外的既有断言数值、`S6_KEY_SET` 14 键、G12 配额、输入映射默认键、25 用例的 `T / p / tier / seats / warnings` 数值 |
| **v0.1** | 2026-12-23 | 首版（下一波第 2 份）：八节 + 附录 A–D；`EditorState` / `LineState` / `EditOp`（14 值）/ `PreviewView` / `EditorErrorView` / `CastRequest` 六契约；只读管道（0 重算，R1–R7）；实时预览 8 块投影；G12 警告配额（`placeWarnings`）；`UI_BLOCK` 六类拦截 + `DATA`/`BUILD` 不进 UI；**`template.err.*` 等 14 键 S6 自持**（附录 C-1）；键鼠 + 手柄双套映射 + 可重绑动作集；可访问性 Standard 12 项；状态机（IDLE/EDITING/RELEASING）+ 撤销重做 + 交接（`CastRequest`）；**18 条断言（S6-A01..A18）+ 25 组用例（P01–P25）+ 6 条穷举（X1–X6）**；上游缺口 C-1..C-6 登记（未改 CN-002 v2.3 / S1–S5 / ART-001） |

## 附录 B · 与 CN-002 v2.4 的条款对照

| CN-002 v2.3 条款 | S6 落点 | 一致？ |
|---|---|---|
| §9.3-1 有效占比条（主数字）+ 档位标 | §4.3 ①、`ratio[6]`、P02/P03 | ✅ |
| §9.3-2 基础权重（副数字）：爻上念点 + 总念费（元素 X + 修饰 Y ≤12） | §4.3 ②、`cost`、`template.hud.cost` | ✅（**不显示基础占比**） |
| §9.3-3 相激线（每边界符号 + 修正分） | §4.3 ③、`boundaries[]`（修正分只进明细，G12 ③） | ✅ |
| §9.3-4 法相（已发现 → 名 + 效果；未发现 → 未见之相） | §4.3 ⑤、`entries/microStain/inverse`；效果数值归 S11/S14，预览不显（MVP 占位） | ✅ |
| §9.3-5 三行数字 + 距下一档差（逐属性不折叠） | §4.3 ⑥、`rows` / `gaps`；冷却读 `finalCooldownMs`；熵 `runs` = S8 `distortInRuns`（v0.2 已接） | ✅（C-3 关闭） |
| §9.3-6 悬崖警告（8 阈值 + 虚显失效；黄 / 红；升档不报黄） | §4.4、P10–P16；虚显失效 = 删虚（P13） | ✅（升档不报黄 = P16；同级排序取 S2 序，C-6） |
| §9.3-7 "两个数"不混（无基础占比第三个数） | §4.3、S6-A04 | ✅ |
| §5.3 Step 0（合法性） | §4.1 R2 / §4.5（只渲染 `UI_BLOCK`） | ✅ |
| §5.3 Step 1–8（一次调用 → 同一 `ResolvedSpell`） | §4.1 管道；§7.5 交接同引用 | ✅ |
| §6.6 冷却叠加（`finalCooldownMs`） | `cooldown.text`（S5 `hud.cooling`）+ `formatSec` | ✅ |
| §13.1 MVP 织台 = 列表型 UI（上下箭改序 + 点选权重） | §2.3 范围 + §4.11（`MOVE_TOKEN` / `SET_WEIGHT`）；拖拽 = 1.0 | ✅ |
| §13.1 爻符 11 / 修饰 3 / 两线各 12 念 | §3.2/§3.7；库过滤；`SWITCH_LINE` | ✅ |
| §14 风险 R4（配比学习成本）与 R12（警告刷屏） | §4.4 配额、§4.8 明细收起、§4.13 三层新手引导 | ✅ |
| P4 强必有代价当场可见 | §4.3 ⑥ 三行数字 + 过载 info | ✅ |

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

> **v0.4**：`C-12` / `C-13` 两条经**用户裁定取 ①** 已落正文（`C-12` → §5.1 / §5.3 / S6-A13 / §8.4 X2；`C-13` → 附录 D），表中标「已关闭」；其余条目仍为登记态。

| # | 发现 | 位置（上游） | 影响 | S6 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | **文案层双源**：S5 收了法相 / 警告 / 判定说明 / 杂项 5 键，但**没**收编辑器类文案（错误、念费条、冷却提示、熵外推）；`E-xx` 的玩家文案在 S1 只是「示例」 | S5 §3.6（键集）；S1 §4.3「玩家文案 key（示例）」 | 若无 owner → UI 手写串、双语缺漏 | **S6 自持 14 键**（附录 D，键文法同 S5；en 复用 `arg.*` 词表）；`S6_KEY_SET ∩ S5_KEY_SET = ∅`；S6 自跑 §8.5 lint；**不改 S5** | **S6（现 owner）**；若后续要单一文案层 → S5 v0.3 原样搬入 14 行（键名不变），S6 只改取键处 |
| **C-2** | **`E-04` 的「差 N 点」拿不到数**：S1 `validateLine` 失败时只返 `{ok:false, code}`（不回候选 `totalCost`），但文案「念不够了（差 N 点）」需要 `attemptCost − COST_CAP` | S1 §5.1 第 20 行 / §7.2 `LineVerdict` | 红字缺参数或 S6 自算 | **〔v0.2：已关闭 — 主理人 C2-5 裁定「S6 自算」，不改 S1〕** S6 仅做一次加法：`attemptCost = lastGood.totalCost + catalog[item].cost`（读 `RuneDef.cost`/`ModifierDef.cost`），`gap = attemptCost − COST_CAP` **只用于文案**；**否决权仍在 S1**（S6-A11 断言二者一致：若 S1 说 ok 而预映超 12 → 以 S1 为准并报调试告警） | 建议 **S1 v0.4** 在失败 `LineVerdict` 带回候选 `totalCost`（或 `overCost`）；届时 S6 删预映加法 |
| **C-3** | **「再 N 次失真」缺输入**：需要 run 当前熵值与每次 `+entropyDelta`（`RunState.entropyNow`），属 S8/S12；S2 只给**本次** `ext.entropyDelta` | S2 §3.6 `ext`；S8 未写 | 第三行无法算「再 N 次」 | **〔v0.2：已关闭 — S8 v0.1 §4.5 已提供 `distortInRuns`（`d ≤ 0 → null`；`(rem+d−1) div d`）〕** S6 预置 `entropy.runs` / `runsText` 与模板 `template.hud.distort`（`再 {0} 次失真`）；S8 未提供前恒 `null` → 显示 `—`，不擅算；**v0.2 起接 `S8.distortInRuns(runState, delta)`**（§3.4 / S6-A20） | 建议 **S8** 提供 `distortInRuns`（`= ceil((100 − entropyNow) / entropyDelta)`，口径由 S8 定）后由 S6 接 |
| **C-4** | **`PURE_PAN`（纯泛）在 MVP 11 爻符下疑似不可达**：本轮 2–6 爻穷举（5 属性 × {1,3} + `虚2`，≤6 元素爻）0 命中 `st=纯泛`；`五行圆满` 可达（`[木1][火1][土1][金1][水1]`，P18）；`虚主` 可达（`[火1][虚2]`，P20） | CN-002 §13.1（MVP 集）；S2 §3.3（7 主态） | `WARN_PURE_PAN` / 「无术式（纯泛）」分支在 MVP 可能永不触发 | **〔v0.2：C2-11 已定向 — 保留实现 + 夹具；MVP 0 命中（1,224,561 条）/ 1.0 990 例；S14 锚点表记 1 行；不要求 CN-002 加读表注〕** S6 **仍实现**其渲染（`ENTRY_LINE` + info，不占红 / 黄配额）；§8.1 S6-A18 用**构造夹具**（直喂 `warnings`）锁定；不声称可达 | 建议 **S14 穷举确认**；若确不可达 → MVP 可标「死分支（保留）」或转 V1 用例 |
| **C-5** | **CN-002 §7 示例与 MVP 爻符集不匹配**：14 组 Ex 中多数用 `RUNE_*_2`（权重 2）或 `虚1/虚3`，属 1.0 集（S1 §3.3：MVP = 权重 {1,3} + `虚2`）→ **MVP 编辑器能逐字复现的只有 9 组**：Ex1（≡ Ex13B 同串）、Ex4a、Ex4b、Ex6b-1、Ex6b-2、Ex12B、Ex13A、W7（+ Ex13B，共 9 行）；Ex3 含 `土2`、Ex6a/Ex14 含 `火2`、Ex2a/2b/Ex5/Ex7/Ex8/Ex9/Ex10/Ex11A/Ex11B/Ex12A 同理 | CN-002 §7；S1 §3.3 | 读例者以为 MVP 织台能摆出全部 14 组 | S6 §8.2 **只用 9 组 MVP 可复现 + MVP 自造线**（P09–P20）；规则层仍以 S2 §8.2 全 21 行为准（S6 不改 S2） | 建议在 **CN-002 §7** 加 1 行「本表爻符含 1.0 权重 2；MVP 编辑器可复现集见 GDD-S6 §8.2」；不改示例数值 |
| **C-6** | **G12「同级取掉档幅度大 / 距阈值近者」需排序 `量`**，但 S2 `warnings[]` 只按 `a` 升序（同级不按幅度） | ART-001 §4.2 G12；S2 §4.10 | 同级多条时「更严重者优先」无现成序 | **〔v0.2：已关闭 — 主理人 C2-10 裁定「不改 S2」；同级按属性序（S2 `a` 升序）〕** S6 v0.1 **不重算**：`placeWarnings` 只做**级别**优先（红 > 黄），**同级保持 S2 输出序**；断言以 P15 锁定（红 > 黄在序列逆序时仍生效） | 若需要真「更严重优先」→ 建议 **S2** 在 `diffWarnings` 输出时排序（S6 只按数组序取）；或用户裁定接受「同级按属性序」 |
| **C-12** | **`key3` 不含 `ctx.before`，缓存会脏**：R3 让 `before` 参与 S2 `diffWarnings`（`WARN_CLIFF_DROP` / `WARN_NEAR_UP` / `WARN_NEAR_DOWN` / `WARN_VOID_LOST` 四类是**相对上一版**的差分），`ResolvedSpell.warnings` 因此**不是 `tokenSig` 的纯函数**；而 §5.1 `key3` 只含 sig。实测 `A→B→A` 回退命中 A 的旧 `resolved`，按 R3 应以 B 为 `before`（warnings 差 2 条） | §5.1 `key3`；§5.3；§4.1 R3；S2 §4.10 | 缓存脏读：`PreviewView.warnings` 与「按 R3 重建」不等（X2 直接命中） | **〔v0.4：已关闭 — 用户裁定取 ①，正文已落〕** ① `key3 = lineId#sig#scope#b<beforeSig>`（无线史记 `-`）；② `prevResolved` / `prevSig` 只在 sig 变化时前移（= 上一个**不同** sig 的成功结果，同 sig 重入不改写 → `previewFor` 幂等）；③ X2 的「从零重建」定稿为**同参新 `EditorState` 重放同一 op 序列**（连 `before` 链一起从零长出）；④ S6-A13 加前提：`A→B→A` 的 `before` 是 B，按 R3 重算 → **S2 +1**（非缺陷）。L1 CI 已按此跑绿 | **S6（现 owner）**；`EditOp` / `PreviewView` 字段不变，无跨系统影响 |
| **C-13** | **附录 D `template.hud.cost` 的 zh 串在最坏 args 下 23 字，破自身 22 上限**：`总念费 {0}/{3}（元素 {1} + 修饰 {2}）` 填 `12/12/12/3` → `总念费 12/12（元素 12 + 修饰 3）` = **23 字符** > §8.5「zh ≤ 22」 | 附录 D；§8.5 | X6 长度 lint 恒 fail（36 例） | **〔v0.4：已关闭 — 用户裁定取 ①，正文已落〕** 附录 D 去掉 3 处填充空格：`总念费 {0}/{3}（元素{1}+修饰{2}）` → 最坏 **20 字符**；键名 / args 序 / 语义不变，en 串不动（实测 ≤ 52） | **S6（现 owner）** |

## 附录 D · S6 自持文本键（`S6_KEY_SET`，14 键 × zh / en）

| `textKey` | args | zh | en | 用途 / `tone` |
|---|---|---|---|---|
| `template.err.EMPTY_LINE` | — | 还没有爻 · 点选爻符开始织线 | No strands yet · pick a rune to start | E-01 起手态（`neutral`） |
| `template.err.NO_ELEMENT` | — | 无爻不成咒 · 至少放 1 枚属性爻 | No rune, no spell · place at least 1 elemental rune | E-02（红） |
| `template.err.TRAILING_MODIFIER` | — | 修饰后面得有爻 · 不能放在线尾 | A modifier needs a rune after it | E-03（红） |
| `template.err.COST_OVER` | 0 `gap` | 念不够了（差 {0} 点） | Not enough cost ({0} short) | E-04（红） |
| `template.err.ELEMENT_OVER` | 0 `max` | 一条线最多 {0} 枚爻 | At most {0} runes per line | E-05（红） |
| `template.err.WEIGHT_OUT_OF_RANGE` | — | 权重越界（数据错误） | Weight out of range (data) | E-06（**仅日志**） |
| `template.err.UNKNOWN_RUNE` | — | 未知爻符（数据错误） | Unknown rune (data) | E-07（**仅日志**） |
| `template.err.UNKNOWN_MODIFIER` | — | 未知修饰（数据错误） | Unknown modifier (data) | E-07（**仅日志**） |
| `template.err.LOCKED_RUNE` | — | 尚未悟得此爻 | This rune is not yet unlocked | E-08（红 / 库项置灰） |
| `template.err.MODIFIER_NOT_IN_SCOPE` | — | 该修饰不在当前范围（构建错误） | Modifier out of scope (build) | E-09（**仅日志**） |
| `template.hud.cost` | 0 `totalCost` · 1 `elementCost` · 2 `modifierCost` · 3 `cap` | 总念费 {0}/{3}（元素{1}+修饰{2}） | Total cost {0}/{3} (runes {1} + mods {2}) | 三行数字 行 1 / 念费条 |
| `template.hud.distort` | 0 `nRuns` | 再 {0} 次失真 | Distorts in {0} casts | 三行数字 行 3（`runs` = S8 `distortInRuns`，v0.2；`null` → 不渲，显 `—`） |
| `template.hint.cooling` | — | 冷却中 · 尚不可释放 | Cooling · cannot cast yet | `RELEASE` 被 gate 拒（`KB_MOUSE`/手柄伺） |
| `template.hint.unsaved` | — | 再按一次退出 · 未保存改动将丢弃 | Press again to exit · unsaved changes lost | `Esc` 首次于 `EDITING` |

> 键名文法与 S5 一致（`template.<组>.<码>`）；en 侧换词复用 S5 `arg.*` 43 词表；长度上限 zh ≤ 22 字 / en ≤ 52 字符（§8.5）。
> **v0.4 · C-13**：`template.hud.cost` 的 zh 串原为 `总念费 {0}/{3}（元素 {1} + 修饰 {2}）`，填满 `12/12/12/3` 时 **23 字**破 22 上限 → 去掉 3 处填充空格（**20 字**）；键名 / args 序 / 语义不变，en 侧不动。
