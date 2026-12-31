# 《织咒》GDD-S8 虚与混沌熵（Void & Chaos Entropy）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S8** |
| 系统编号 | **S8**（照 CN-002 §16.1） |
| 版本 | **v0.2**（下一波第 4 份；Phase 2 · **「累积起来会怎样」：把 S7 的一次次施放积成一条熵，把熵满变成失真，把 run seed 变成可复现的虚性序列**；只读 S1–S7，**S9 v0.1 / S14 v0.2 仅作只读引用（不写、不重算）**，**0 重算**；首版含 `RunState` / `EntropyState` / `DistortState` / `VoidLawRuntime` / `VoidEvent` 契约、熵累计与泄熵、失真（MVP 自伤 8% / 1.0 四抽）、`distortInRuns`、虚性种子 `virtualFactorPpm` 算法、1.0 逆法栈与 `镇`、`S8_KEY_SET` 4 键；**v0.1.1 = 跟随 T25 回修**：S8-A12 的 VO `N` 与 S2 v0.5 兜底一致（`args[2] = "—"`）、附录 C 的 C-1 / C-3 / C-5 / C-8 标关闭（C-7 登记到 CN-002 v2.4）、附录 D 的 S6 `formatSec` 表述更新、上游版本对齐，**规则 / 数值 / 用例不变**；**v0.2 = 用户 2026-12-24 九项裁定的口径回写**：关闭附录 C 的 **C-2 / C-6 / C-7**（C-2 → S14 v0.2 锚点注 ③ `anchor.fullvoidcd` 已落；C-6 → S9 v0.1 `DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` / `DISTORT_SELF_DMG_LETHAL = false` + 护体先吸收，已回写 CN-002 v2.5 §4.4；C-7 → CN-002 v2.5 §4.4 已写「含 Boss 房 / `RUN_END` 后无 `LAYER_START`」+ 局结构读法 A），§4.4 失真执行表 / §4.4.7 1.0 失真表 / §8.3 第 11 项三处「基数未定」改为**已定**；**S8 只发 `amount` / `ms` 的边界不变，规则 / 数值 / 断言 / 用例一字未改**） |
| 变更记录 | 见 **附录 A**（**v0.2：用户 2026-12-24 裁定回写，关 C-2 / C-6 / C-7**；v0.1.1：跟随 T25 回修；v0.1 首版） |
| 上游 | **CN-002 v2.5**（§4.4 虚·五逆法·**熵·失真**（v2.5 补：自伤基数 = 最大生命、不致死、护体先吸收；玩家生命回复与熵泄分开写；含 Boss 房泄熵 / `RUN_END` 后无 `LAYER_START`） / §3.2 局结构读法 A / §6.6 冷却·过载（`chargeModPct` 只读）/ §8.2 量锚 / §9.4 秘传「**镇**」/ §9.5 篆码与种子 / **§13.1 MVP 简化：熵 只累计 + 满 100 → 1 种失真 = 自伤 8%** / §16.1 S8 行）；**GDD-S2 v0.5**（§3.5 逆法表 / §3.6 `ext.{entropyDelta, virtualSeed}` 与 `form.{inverseLaws, fullHex}` / §4.7 逆法与 `N = 1 + (10×A虚) div T` / §4.9 虚显 `chargeModPct = −30` / §5.6 `voidLaws` / §5.8 `staticWarnings`（`INFO_LAW_NOT_PRESENT` 唯一出口）/ §8.2 判定向量 / §8.3-B·VO·VD / §8.4 W7）；**GDD-S5 v0.3**（§3.3 `LAW_*` 6 条 / §4.7.5 逆法量级 6 行 / §4.8.1 `template.trace.void`（args 0 虚显·1 p虚·2 N·3 逆法名串·4 熵）/ §4.8.4 `template.warn.*` 8 码（含 `INFO_LAW_NOT_PRESENT`））；**GDD-S7 v0.2**（§4.11 熵接口 `ENTROPY_ADD`·`OVERLOAD_EVENT` / §4.7 逆燃 / §4.7.4 → 虚性种子 / §7.5 双向接口 S8-1..S8-4·S7-1..S7-4 / §8.3 占位）；**GDD-S6 v0.2**（§3.4 `PreviewView.entropy{delta, text, runs, runsText}` / §4.3 ⑥ 三行数字 / 附录 C-3（等 `distortInRuns`）/ 附录 D `template.hud.distort`）；**GDD-S4 v0.3**（§3.1/§3.3 `MOD_QUENCH`（镇）`scope = V1`、`implementer = S8`、`params = {entropyRelief: 20}` / §7 与 S8 约定：只读 `segments[].modifiers[]`）；**GDD-S1 v0.3**（§5.3 `E-09`：MVP 下 镇 被拒）；**GDD-S9 v0.1**（§4.4 / §4.10：`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`、`DISTORT_SELF_DMG_LETHAL = false`、`want = max(1, hpMax × amountPct div 100)`、`newHp = max(1, hp − want)`、护体先吸收；**C-6 已关闭**）；**GDD-S14 v0.2**（§3.4 锚点注 ③ `anchor.fullvoidcd` = 1575 / 2700；**C-2 已关闭**）；**ART-001 v0.9**（§5.5 熵条 / §4.2 G12 配额（`INFO_LAW_NOT_PRESENT` 中性 info 不占红/黄）/ §4.5 提示可关（**不关** 熵读数））〔画法不变〕 |
| 依赖 | S2（`form.inverseLaws[]`·`form.fullHex`·`casting.chargeModPct`·`ext.entropyDelta`·`ext.virtualSeed`·`effective.A_attr`/`T`（**只用于断言对照，不用于判定**））、S5（`template.trace.void` 的 `N`）、S7（`ENTROPY_ADD` / `OVERLOAD_EVENT` / `CastResult.entropyDelta`）、S4（`segments[].modifiers[]` 的 `MOD_QUENCH`，1.0）、S1（`E-09` 档位门）；**全部只读** |
| 被依赖 | **S7**（`virtualFactorPpm(seed, segIdx)`）、**S6**（`distortInRuns(S, delta)` / `entropyNow(S)`）、**S9/S10**（失真结算：自伤 / 乱序 / 乱流 / 敌增益）、**S12**（`runSeed` 与 每线 `virtualSeed` 入篆码）、**S14**（§8.3 占位 → 锚点表；§8.4 穷举 X1–X5）、工程 HUD（熵条） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-23 |
| 状态 | 下一波产出 **v0.2**（v0.1 首版 + v0.1.1 跟随 T25 回修 + **用户 2026-12-24 九项裁定的口径回写**；规则 / 数值 / 断言 / 用例不变），待 engineering-lead 可实现性评审（AR-003）、用户审阅 |
| 数值约定 | 本文件**不重算任何判定**：`虚显` / `N` / `选哪条逆法` / `entropyDelta` / `chargeModPct` / `finalCooldownMs` 全读 S2；逆法量级全读 S5 §4.7.5；帧级执行全在 S7。S8 只拥有 ① **熵的记账**（加 / 泄 / 夹紧 / 归零）② **失真**（阈值 / 抽取 / 结算交接）③ **虚性种子**（派生 + 因子序列，§4.6 的整数算法）④ **占位常量**（§3.9，交 S14 锚点表的 **11 项**） |
| 主题口径 | **玩家词**：混沌熵 / 熵；失真；虚性种子（玩家读作「这门法的脾气」）；逆法 / 全逆·六合；镇。**规则键**：`RunState.entropy` / `DISTORT` / `virtualSeed` / `LAW_*` / `MOD_QUENCH`。**建筑 / 地点专名（墨夜经阁 / 织机楼阁 等）不进 `textKey` / `fxEvent` / 断言名**（照 S5 §2.4 禁用词表） |
| 语言 | **中英双语**：S8 自持 **4 条**（附录 D，zh + en）；熵 / 失真 / 逆法 的其余展示**沿用 S5 `template.trace.void` / `template.hud.entropy` 与 S6 `template.hud.distort`**，不另立第二套键 |
| 可访问性 | **Standard 起步**（照 `design/accessibility-requirements.md`）；熵读数**不可关**（ART-001 §4.5「提示可关」只关小字，不关 熵 / HP 等关键读数）；失真提示走 `reduceMotion` 时降级为静态字 + 数值（§4.10） |

> **怎么读这份 GDD**：S7 的 §7.5 把分工写成一句话——**S7 负责「这一次施放发生了什么」，S8 负责「这些事累积起来会怎样」**。这句话就是本文件的全部内容。S8 **不判断任何一条规则**：`虚显` 是 S2 的（`chargeModPct == −30`）、`N` 与「取哪几条逆法」是 S2 的（`form.inverseLaws[]`）、每次的熵增量是 S2 的（`ext.entropyDelta = ceil(30·A虚/T)`）。S8 只做四件事：**把每次的增量累成 0–100 的一条熵**（加 / 泄 / 夹紧 / 归零）、**在 100 处触发并结算失真**（MVP 自伤 8%；1.0 四抽）、**把 run seed 变成可复现的虚性因子**（`virtualFactorPpm`，值域 600–1400，均值恰 1000）、**在 1.0 把逆法与「镇」接起来**（逆法栈序 + `MOD_QUENCH` 泄熵）。S8 **不碰 HP、不碰敌人、不碰帧**（S9/S10/S7）；发现上游口径问题只登记（附录 C），不擅改。**虚现即显（v2.1）**——全虚 也 虚显（主理人 2026-12-23 已定向，见 §4.1 / 附录 C-1）。

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**把 S7 发来的每条 `ENTROPY_ADD` 记到一局共用的那条熵上（0–100，可加可泄），在 100 处触发「失真」并把后果交给 S9，同时为每条线持有一支由 run seed 派生的虚性种子（`virtualFactorPpm(seed, segIdx)`），并把 S2 给的逆法列表接成 1.0 的运行栈。**

### 1.2 本系统负责（in scope）

| # | 职责 | 依据 |
|---|---|---|
| 1 | **`RunState` 生命周期**：开局（`beginRun`）、进房、清房、层首、结束、存读档字段（`serializeRun` / `restoreRun`） | CN-002 §3.2 / §4.4；§4.9 |
| 2 | **熵记账**：消费 `ENTROPY_ADD{castId, lineId, delta}` → `entropy = clamp(entropy + delta, 0, 100)`；写 `entropyLog` 一行；**幂等**（同 `castId` 只记一次） | S7 §4.11；§4.3 / §5.4 |
| 3 | **泄熵**：清 1 房 `−12`、每层开始 `−20`（CN-002 §4.4 `[占位]`）、1.0 的「镇」`−QUENCH_VENT` | §4.3 |
| 4 | **失真**：`entropy ≥ 100` → 触发（MVP 恒 `SELF_HURT 8%`；1.0 四抽一，**种子决定**）→ 结算交接给 S9 → **熵归 0**；`distortCount` / `distortLog` | CN-002 §4.4 / §13.1；§4.4 |
| 5 | **`distortInRuns` / `entropyNow`**：给 S6 的预览第三行（`再 {0} 次失真`）与工程 HUD 的熵条读数（纯函数，除零守卫） | S6 附录 C-3；§4.5 |
| 6 | **虚性种子**：`virtualSeedFor(runSeed, lineId)`（**每线一支**）与 **`virtualFactorPpm(seed, segIdx)`**（值域 `600..1400`、均值 1000、**段序前缀稳定**） | CN-002 §4.4「反数值」/ §9.5；§4.6 |
| 7 | **逆法运行时（1.0）**：读 S2 的 `form.inverseLaws[]` / `form.fullHex` → `VoidLawRuntime`（**栈序**、`FULL_HEX` 展开、条数校验）；**只读不改选**；MVP 只 `LAW_FIRE`（执行在 S7 §4.7） | S2 §4.7 / §5.6；S5 §4.7.5；§4.2 |
| 8 | **「镇」（1.0）**：`MOD_QUENCH` 的泄熵（`{entropyRelief}`），**顺序 = 先加、后泄、再判 100**；**MVP 不实现**（S1 `E-09` 拦） | S4 §3.1/§3.3/§7；CN-002 §9.4；§4.7 |
| 9 | **事件与提示**：`VoidEvent` 5 类型；`fx.entropy.add` / `fx.entropy.distort` / `fx.entropy.vent` / `sfx.entropy.distort`；`S8_KEY_SET` **4 键**（`template.distort.*`） | §3.4 / §3.6 / 附录 D |
| 10 | **确定性 / 护栏**：全整数（无浮点）、无 `rand()` / `time()`、纯函数 → 同 seed 同状态逐值复现、重放 byte-equal | §5.10 / §7.4 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不做 | 归属 | 说明 |
|---|---|---|
| `虚显` 判定（`A[虚]×100 ≥ 5×T`）、`N = 1 + (10×A虚) div T`、取哪几条逆法、`entropyDelta = ceil(30·A虚/T)`、`chargeModPct = −30`、`finalCooldownMs` | **S2**（§4.7 / §4.9 / §5.6） | S8 **只读**；S8 源码不得出现 `30 * A`、`10 * A` 之类的判定式（S8-A01） |
| 逐帧的逆法效果（逆燃的 1.2 s 延迟爆发 / 凝滞的停驻 / 折锋的折返 / 瞬生的瞬发 / 崩解的转伤） | **S7**（§4.7，MVP 只 `LAW_FIRE`） | S8 只定 **开关与次序**（`VoidLawRuntime`），不碰帧、不碰命中 |
| 敌人的 HP / 玩家扣血 / 护体吸收 / 乱序与乱流的实际表现 / 敌增益的具体数值 | **S9 / S10** | S8 只发 `DISTORT_TRIGGER{kind, amount, ms}`，**不直接改任何 HP** |
| `INFO_LAW_NOT_PRESENT` 的 emit | **S2**（§5.8） | 唯一出口；S8 **不重复发**（S8-A13） |
| 该 info 与法相名 / 逆法印的渲染 | **S6 / S5** | S8 只读 `inverseLaws[]` |
| `template.hud.entropy` / `template.hud.distort` / `template.trace.void` | **S5 / S6** | S8 **不新建第二套**；S8 只自持 4 条 `template.distort.*`（附录 D） |
| 熵条的美术画法、闪白 / 桩落 / 噪点脉的规格 | **ART-001**（§5.5） | S8 只发 `fxEvent` ID |
| 音频资源 | 音频 / ART | S8 只发 `sfxEvent` ID |
| 篆码 / 分享码 / `runSeed` 的生成与传递 | **S12** | S8 只**消费** `runSeed`、派生 每线 `virtualSeed` 并回给 S12 编码 |
| 数值标定（量化后的 `−12` / `−20` / `8%` / 四抽时长 / `QUENCH_VENT`） | **S14** | §8.3 的 11 项交锚点表 |

### 1.4 入参读取契约（**只读三对**）

| # | 对什么 | 不成立时 | 说明 |
|---|---|---|---|
| R1 | **`ENTROPY_ADD.delta` 与 `resolved.ext.entropyDelta` 同源**（S7 原样搬运 = `resolved.ext.entropyDelta`） | 以 **payload 为准**，差异只 log（`entropyLog.flag = MISMATCH`），**不重算、不修正** | S8 不出现 `ceil(30·…)`（S8-A01）；S7 §4.11 已钉「`delta = resolved.ext.entropyDelta`（原值）」 |
| R2 | **`resolved.ext.virtualSeed` 与 S8 的 `virtualSeedFor(runSeed, lineId)` 相等**（工程在调 `resolveRatio` 前向 S8 取填 `ctx.virtualSeed`） | `0` = **中性**（夹具 / 无种子）：`virtualFactorPpm` 恒 `1000`、`flags.virtualScrolled = false`（S7 §4.7.4 / S7-A17） | **S8 是 `virtualSeed` 的唯一派生源**（S2 §3.6 注「由 run seed 派生（S12/S8 给；无则 0）」）；S12 只编码 |
| R3 | **run 上下文可用**：`runSeed ∈ int32`、`lineIds = [A, B]`（两线）、`scope ∈ {MVP, V1}`（= `ctx.availableLaws` 的来源，**只读**） | `runSeed == 0` → 进入**夹具模式**：`virtualSeed = 0`（中性），熵**照常**累计 | `scope` 决定 `availableLaws`（S2 §4.7）；S8 **不定义**该常量，只读 ctx（附录 C-3） |

- **三对全部只读**：S8 不调 `resolveRatio` / `voidLaws` / `staticWarnings` / `buildName` / `tierOf`（S8-A01）；`ResolvedSpell` 进 S8 时做只读快照比对（深度相等、地址不变）。
- **被动写入**：S8 只写 `RunState` 自己的字段（`entropy` / `entropyLog` / `distortCount` / `distortLog` / `voidSeed` / `seenCastIds` / `seq`），**不回写** `ResolvedSpell`、不写 `LineState`（S6）、不写 `CastRuntime`（S7）。
- `REJECT` 的施放（S7 §1.4）**不会**有 `ENTROPY_ADD` → S8 侧无感（不记 log、不加熵）；`delta == 0` 的施放 S7 **不发**事件 → S8 也**不记**（B-03）。

---

## 2. 设计目标与体验映射

### 2.1 支柱映射（CN-002 §2 的 P1–P6）

| 支柱 | S8 的落点 | 说明 |
|---|---|---|
| **P1 比例即法** | 熵 / `N` / 逆法 / 虚性因子 **全部由「虚的有效占比」一条比例导出**，S8 **不加新规则** | `p虚 9.3% → 熵 +3`、`18.6% → +6`、`56.5% → +17`、`100% → +30`（§4.3 例题）；`N = 1 + ⌊p虚/10⌋`（S2） |
| **P2 顺序不是装饰** | 熵**与顺序无关**（同配比同 `entropyDelta`）；但 **虚性因子按 `segIdx` 取** → **改序 → 改每段的倍率**（`[火3][虚2][火3]` 与 `[虚2][火3][火3]` 的 虚段 拿到不同的 `vrtPpm`） | §4.6「段序前缀稳定」：换位换值、改段数不换前缀 |
| **P3 深度来自规则交互** | 逆法 = 「反规则」的开关（1.0 五条 + 全逆·六合）；S8 只做**栈序与互叠优先级**（§4.2），不逐条手写配方 | CN-002 §4.4「虚 × 基础属性 → 反哪条规则」 |
| **P4 强必有代价，且代价当场可见** | **S8 是 P4 的「代价」本体**：熵条**全程可见** + 第三行「再 N 次失真」（`distortInRuns` 与预览同帧刷新）+ 1.0 的「镇」是唯一泄熵手段 | CN-002 §4.4「代价：熵」；§9.3；ART-001 §5.5 |
| **P5 探索即内容** | 1.0 的失真表由**种子决定**（每局不同、可复现）→ 玩家学到「这条线的脾气」而不只是「随机」 | CN-002 §4.4「种子可复现」；§9.5 |
| **P6 每次按键都能看到** | 虚显施放：`fx.entropy.add`（熵条 1 次断线噪点脉）；失真：`fx.entropy.distort`（桩落 + 1 帧短闪）；泄熵：`fx.entropy.vent` | ART-001 §5.5（画法归 ART，S8 只发 ID） |

### 2.2 设计目标（可验证）

| # | 目标 | 可验证 |
|---|---|---|
| **G1** | **熵可管理**：任何时刻熵是 0–100 的整数，且「再 N 次失真」当场可算、可显示 | `entropy ∈ [0,100]` 恒成立（X2）；`distortInRuns` 在预览与 HUD 同源同值（S8-A05） |
| **G2** | **代价可归因**：每次熵变都有一行账（`src` / `castId` / `delta` / `before` / `after` / `clamped`） | `entropyLog` 逐行可对；每条 `ENTROPY_ADD` 恰一行（或 0 行当 `delta ≤ 0` 或重复 `castId`）（S8-A02 / A15） |
| **G3** | **失真不暗雷**：阈值 100 明示、后果在 MVP 只有 1 种（自伤 8%）、发什么事件可预言 | 阈值/归零/交接逐例（S8-A03 / A07）；MVP 恒 `SELF_HURT`（S8-A06） |
| **G4** | **混沌可读**：`virtualFactorPpm` 期望恰 1000（不高于非虚）、区间 0.6–1.4 可见、同 seed 可复现、**段序前缀稳定** | 均值 1000.10（120000 样本，S8-A10）；`seed 1 → [669,1237,1133,1054,1317,1321]`（S8-A09）；前缀稳定（同） |
| **G5** | **不重算**：0 条判定式、0 次 S1–S5 调用、0 处上游改写 | S8-A01（静态 lint + 调用计数 + 快照比对） |
| **G6** | **确定性**：全整数、无浮点、无 `rand()` / `time()`；同状态重放 byte-equal | S8-A15（重放）；X2（10⁵ 步）；`S8 源码无 rand/time/hash 浮点`（S8-A10 静态） |

### 2.3 范围分层（MVP / 1.0 / 愿景）

| 项 | MVP（5–7 周） | 1.0 | 愿景 |
|---|---|---|---|
| 熵 | **0–100 累计 + 夹紧 + 归零**；清房 `−12` / 层首 `−20`（照 CN-002 §4.4） | 同（数值标定） | 同 |
| 失真 | **仅 1 种：自伤 8%**（CN-002 §13.1）；瞬时、熵归 0 | **4 抽 1**（自伤 15% / 乱序 3 s / 乱流 3 s / 敌增益 5 s），种子决定 | 更多类 / 层数相关 |
| `distortInRuns` | **上**（S6 第三行 + HUD） | 同 | — |
| 虚性种子 | **上**：每线一支 + `virtualFactorPpm`（§4.6） | 同（+ 篆码可分享，S12） | 每日种子 / 榜单 |
| 逆法 | **只 `LAW_FIRE`**（`availableLaws = [LAW_FIRE]`，**S7 执行**；S8 只读 0/1 条） | **5 条 + 全逆·六合**（栈序 `§4.2`；帧级执行在 S7） | 同 |
| 「镇」 | **不实现**（S1 `E-09` 拦；S7 忽略 + 日志） | **上**：`MOD_QUENCH` 泄熵 §4.7 | 更多泄熵手段 |
| 熵条 / 提示 | **HUD 熵条 + 「再 N 次失真」**（读数不可关） | 同 + 四类失真提示 | 图鉴/统计页 |

### 2.4 口径对照（玩家词 ↔ 规则键）与禁用词

| 玩家词 | 规则键 | 备注 |
|---|---|---|
| 混沌熵 / 熵 | `RunState.entropy`（0–100） | HUD 只显整数，不显小数 |
| 「再 N 次失真」 | `distortInRuns`（S8）→ `template.hud.distort`（S6，args `{0}`） | **模板归 S6**，S8 只给 `N`（§4.5） |
| 失真 | `DISTORT`（`DistortKind`） | MVP 1 种；1.0 4 种 |
| 这门法的脾气 / 虚性种子 | `virtualSeed`（每线一支）→ `virtualFactorPpm` | 玩家侧不显数值，只显区间「0.6–1.4×」（CN-002 §4.4 护栏 1） |
| 逆法 / 全逆·六合 | `form.inverseLaws[].lawId`（S2） | 名与印走 S5 `form.LAW_*.name` |
| 镇 | `MOD_QUENCH`（S4） | 1.0；玩家词「镇」不出现在 `fxEvent` 名里 |
| **禁用词** | 墨夜经阁 / 织机楼阁 等建筑、地点专名 → **不进** `textKey` / `fxEvent` / 断言名 | 照 S5 §2.4 的 `BANNED_TERMS` |

---

## 3. 数据契约

> 记号：`[S8]` = S8 拥有；`[读]` = 只读上游；`[派生]` = S8 算出来的（**不是新规则**，是 S2 已给值的搬运或本文件 §4 定义的记账量）。

### 3.1 `RunState`（**S8 拥有 · 一局一份**）

```
RunState [S8] {
  runId: int,                          // 本次 run 的句柄（工程给；0 = 夹具）
  runSeed: int,                        // int32；S12 给；0 = 夹具模式（中性，无虚性浮动）
  scope: enum,                         // MVP | V1：只读（决定 availableLaws，来自 ctx）
  entropy: int,                        // 0..100（§4.3）
  entropyLog: [ EntropyRow ],          // 每次熵变 1 行（上限 ENTROPY_LOG_CAP = 256，环形）
  distortCount: int,                   // 已触发过失真的次数（单调 +1）
  lastDistortKind: DistortKind|null,   // 上次失真的种类（1.0 的「不连续重复」用）
  distortLog: [ DistortRow ],          // 每次失真 1 行（上限 64，环形）
  voidSeed: { A: int, B: int },        // 每线一支虚性种子；0 = 未派生 → 中性 1000
  seenCastIds: [int],                  // 幂等去重（环形，上限 SEEN_CAST_CAP = 128）
  seq: int,                            // 事件序号（单调 +1；VoidEvent.seq 取自它）
  startedAtMs: int                     // 开局时刻（工程时钟）
}

EntropyRow [S8] { seq, atMs, src, castId, lineId, delta, before, after, clamped: bool, flag }
    src ∈ { CAST_ADD, ROOM_CLEAR, LAYER_START, QUENCH }
    flag ∈ { OK, MISMATCH }            // MISMATCH = R1 的 delta 与 resolved.ext.entropyDelta 不等（只记）
DistortRow [S8] { seq, atMs, kind, amount, ms, entropyBefore }
```

| 字段 | 类型 | 单位 | 取值 | 说明 |
|---|---|---|---|---|
| `entropy` | int | 熵 | `0..100` | **唯一熵值**；两线共用（D-1）；HUD 只显整数 |
| `entropyLog[]` | — | — | 环形 256 | 每次**有效的**熵变 1 行；`delta ≤ 0` / 重复 `castId` **不写** |
| `distortCount` | int | 次 | `≥0` 单调 | 只增不减（读档恢复） |
| `voidSeed.A/B` | int | — | `0` 或 `1..2^32−1` | **每线一支**（CN-002 §9.5 码含「虚性种子」）；`0` 语义 = 中性（§4.6.3） |
| `seenCastIds[]` | int[] | — | 环形 128 | 幂等键（§4.3.4 / B-17） |
| `seq` | int | — | 单调 | 事件排序；重放断言按 `seq` 逐条比 |

### 3.2 `EntropyState`（**只读视图**，给 HUD / 存档 / 断言）

```
EntropyState [派生] {
  value: int,            // = RunState.entropy
  max: int,              // = ENTROPY_MAX (100)
  pct: int,              // 0..100（显示用；= value）
  lastDelta: int,        // 最近一次 CAST_ADD 的 delta（0 若无）
  toDistort: int|null    // = distortInRuns(S, lastDelta)（§4.5；delta 0 → null）
}
```

### 3.3 `DistortState`（**失真运行态**；MVP 瞬时 / 1.0 限时）

```
DistortState [S8] {
  state: enum,           // NONE | ACTIVE
  kind: DistortKind,     // §3.8
  amount: int,           // SELF_HURT: 百分比（MVP 8 / V1 15）；其余: 0
  ms: int,               // SELF_HURT: 0（瞬时）；DISORDER/TURBULENCE: 3000；ENEMY_BUFF: 5000
  startedAtMs: int,
  untilMs: int,          // = startedAtMs + ms（SELF_HURT → 同值）
  entropyBefore: int     // 触发前的熵（恒 100，除非被 镇 拉回 → 见 §4.4.4）
}
```

| 状态 | 含义 | 何时离开 |
|---|---|---|
| `NONE` | 无失真 | 每次 `CAST_ADD` 后判 `entropy ≥ 100` → `ACTIVE` |
| `ACTIVE` | 失真已发出，等待 S9/S10 结算（`ms > 0` 时是限时状态） | `ms == 0`（自伤）→ 同帧回 `NONE`；限时类 → `now ≥ untilMs` 或 S9 提前结束 |

- **S8 不持 `DistortState` 的「正在生效」副本**：`RunState.distortLog` 是历史；`DistortState` 是**一次触发的载荷**，随 `DISTORT_TRIGGER` 事件交给 S9/S10 执行（§4.4.3）。

### 3.4 `VoidLawRuntime`（**1.0 逆法运行栈**；MVP 只读 0/1 条）

```
VoidLawRuntime [S8] {
  castId: int,             // = 本次 CastResult.castId（S7 给）
  visVoid: bool,           // = (casting.chargeModPct == −30)   // 只读，不重判
  entropyDelta: int,       // = resolved.ext.entropyDelta        // 只读
  virtualSeed: int,        // = resolved.ext.virtualSeed         // 只读（R2）
  lawCount: int,           // 实际生效的逆法条数（= len(expandedLaws)）
  fullHex: bool,           // = form.fullHex                     // 只读
  picked: [lawId],         // = form.inverseLaws[].lawId（S2 原序，只读）
  expandedLaws: [lawId],   // 展开后的执行序（§4.2.3；FULL_HEX → 5 条）
  N: int|null,             // 口径条数 N（只读自 S5 trace.void.args[2]；无则 null；只用于校验）
  sameAttrCount: int|null, // 同显基础数（只读 `A[a]×100 ≥ 5×T` 计数的结果，作校验上限；S8 不产出）
  lawNotPresent: bool      // = visVoid && (form.inverseLaws == [])  // 只读；emit 在 S2 §5.8
}
```

| 字段 | MVP | 1.0 | 说明 |
|---|---|---|---|
| `picked` | `[]` 或 `[LAW_FIRE]` | 1–5 条（或 `[FULL_HEX]`） | **S8 不改选、不重排 `picked`**（原序保留） |
| `expandedLaws` | = `picked` | 按 `LAW_STACK_ORDER` 排（§4.2.3）；`FULL_HEX` → 5 条 | 给 S7 的**执行序** |
| `lawCount` | `0/1` | `1..5` | `FULL_HEX` → **5**（不是 1） |
| `N` | `null`（S2 不给 1.0 口径的 N 时）或值 | 值 | **只用于 S8-A12 的对照**，不参与执行 |

### 3.5 `VoidEvent`（**S8 发出的领域事件**；全部走 `seq` 单调配号）

| `type` | 何时 | 载荷 | 谁消费 |
|---|---|---|---|
| `ENTROPY_CHANGED` | 每次有效的 `ENTROPY_ADD`（含被夹紧） | `{value, delta, before, after, clamped}` | S9/S10（HUD）、S14 遥测 |
| `DISTORT_TRIGGER` | 熵达到 100 → 失真 | `{kind, amount, ms, entropyBefore}` | **S9**（自伤 / 乱序 / 乱流 / 敌增益）、S10、HUD |
| `ENTROPY_VENT` | 清房 / 层首 / 镇 泄熵 | `{src, delta}` | HUD（熵条回落）、S14 |
| `VOID_LAW_ACTIVE` | 1.0：`lawCount > 0` 的 cast（每次 `beginCast` 前） | `{castId, expandedLaws[], lawCount, fullHex}` | S7（执行序）、S5/S6（逆法印，已由 `inverseLaws` 渲染） |
| `DISTORT_END` | 1.0 限时类结束（S9 回调 / `now ≥ untilMs`） | `{kind}` | HUD、S10 |

> **`INFO_LAW_NOT_PRESENT` 不在此表**：它由 **S2 §5.8 `staticWarnings`** emit（`visVoid && inverseLaws == []`），S8 **不重复发**（S8-A13）。S8 的 `lawNotPresent` 只是**回显**。

### 3.6 与上游字段逐一对齐（**只读映射表**）

| S8 的字段 / 用法 | 来自哪 | 上游字段（精确） | 一致性 |
|---|---|---|---|
| `entropyDelta` | S2 | `ResolvedSpell.ext.entropyDelta`（`ceil(30·A虚/T)`，0..30） | ✅ S2 §4.7 / §8.2（Ex7 3 / Ex8 6 / Ex9 17 / Ex10 3 / Ex14 3 / W7 5 / VD 15 / VO 30 / STV 3） |
| `visVoid` | S2 | `casting.chargeModPct == −30`（⇔ 虚显 ⇔ `entropyDelta > 0`） | ✅ 与 S7-A14 同口径 |
| `virtualSeed` | S2（**S8 填**） | `ResolvedSpell.ext.virtualSeed`（0 = 中性） | ✅ S2 §3.6 注「由 run seed 派生（S12/S8 给；无则 0）」 |
| `picked` | S2 | `form.inverseLaws[].lawId`（S2 原序：`E` 降序、并列 → 相生序） | ✅ S2 §4.7 第 2/6 行 |
| `fullHex` | S2 | `form.fullHex`（⇔ `inverseLaws` 含 `LAW_FULL_HEX`） | ✅ S5-A08 |
| `N` | S2→S5 | `template.trace.void.args[2]`（S5 §4.8.1，args 序由 S2 §4.11 冻结） | ✅ 只读；S8 不重算（复算式仅作 S8-A12 对照）；**全虚（VO）例外：S2 v0.5 R-14 兜底 `args[2] = "—"`** |
| `lawNotPresent` | S2 | `visVoid && form.inverseLaws == []` → **S2 已 emit** `INFO_LAW_NOT_PRESENT` | ✅ 唯一出口在 S2 §5.8 行 6 |
| `delta`（入） | S7 | `ENTROPY_ADD{castId, lineId, delta}`（`delta = resolved.ext.entropyDelta`） | ✅ S7 §4.11 |
| `overloaded`（入，只记） | S7 | `OVERLOAD_EVENT{castId, lineId, totalCost, stunMs}` | ✅ **不加熵**（§4.3.5 / 附录 C-4） |
| `MOD_QUENCH` 存在性（1.0） | S4 | `segments[].modifiers[]` 含 `MOD_QUENCH` | ✅ S4 §7「S8 ← `segments[]` 中的 `MOD_QUENCH` 实例」 |
| `runs` / `runsText`（出） | → S6 | `PreviewView.entropy.runs`（`int` 或 `null`；`runsText` 由 S6 按 `template.hud.distort` 填） | ✅ S6 §3.4 / 附录 C-3（**S8 只给 `int` 或 `null`，不给字符串**） |
| `entropyNow`（出） | → S6 / HUD | `RunState.entropy`（HUD 熵条读数） | ✅ S6 §3.4 `entropy.delta/text` 仍用 `ext.entropyDelta`；`runs` 用 S8 |

### 3.7 `fxEvent` / `sfxEvent` 事件 ID（**S8 只发 ID，不写资源**）

| 事件 ID | 触发 | 建议时机 | 归属 / 降级 |
|---|---|---|---|
| `fx.entropy.add` | 每条 `ENTROPY_CHANGED`（`delta > 0`） | 熵条内 1 次 断线噪点脉（ART-001 §5.5） | ART；`reduceMotion` → 只跳数字 |
| `fx.entropy.distort` | `DISTORT_TRIGGER` | 「失真」桩落 + 1 帧短闪（可降级，**不是号令级**） | ART；`reduceMotion` → 去闪、留桩 + 字 |
| `fx.entropy.vent` | `ENTROPY_VENT` | 熵条回落（清房 / 层首 / 镇） | ART；`reduceMotion` → 只跳数字 |
| `sfx.entropy.distort` | `DISTORT_TRIGGER` | — | 音频 |

- **单 run 预算**：`fx.entropy.add` 每条 `ENTROPY_ADD` 至多 1 条（**与 S7 的 fx 预算相加仍 ≤ 96/cast**：S8 每 cast 至多 3 fx（+ 1 sfx），与 §4.8 / §7.4 / S8-A16 同值）；`sfx.entropy.distort` 至多 1 条/次失真。
- **S8 不发**：`fx.law.*`（S7 的，S7 §3.6）、`fx.hit.*`、`fx.command.*`、法相 / 逆法的印（S5/S6 渲染）。
- **警告码**：**0 个新增**。S8 **不产** `WARN_*`（`红` / `黄` 配额不动，`grep` 断言 S8 无 `WARN_` 常量）。

### 3.8 枚举

| 枚举 | 值 | 说明 |
|---|---|---|
| `DistortKind` | `NONE = −1`、`SELF_HURT = 0`、`DISORDER = 1`、`TURBULENCE = 2`、`ENEMY_BUFF = 3` | 数字即 1.0 抽签的 `mod 4` 下标（§4.4.2）；MVP 恒 `0` |
| `EntropySrc` | `CAST_ADD`、`ROOM_CLEAR`、`LAYER_START`、`QUENCH` | `entropyLog.src` |
| `VoidEventType` | `ENTROPY_CHANGED`、`DISTORT_TRIGGER`、`ENTROPY_VENT`、`VOID_LAW_ACTIVE`、`DISTORT_END` | §3.5 |
| `Scope` | `MVP`、`V1` | = `ctx.availableLaws` 的来源（只读） |
| `RunPhase` | `IDLE`、`IN_ROOM`、`ROOM_CLEAR`、`LAYER_START`、`RUN_END` | §4.9 状态机 |

### 3.9 常量表（**S8 拥有**；非读上游者一律 `[占位]`）

| 常量 | 值 | 单位 | 来源 / 说明 |
|---|---|---|---|
| `ENTROPY_MIN` / `ENTROPY_MAX` | **0 / 100** | 熵 | CN-002 §4.4（规则，非占位） |
| `ENTROPY_ROOM_CLEAR` | **12** | 熵 | CN-002 §4.4 `[占位]`；§8.3 第 1 项 |
| `ENTROPY_LAYER_START` | **20** | 熵 | CN-002 §4.4 `[占位]`；§8.3 第 2 项 |
| `DISTORT_SELF_DMG_PCT_MVP` | **8** | % | CN-002 §13.1（MVP 简化）`[占位]`；§8.3 第 3 项 |
| `DISTORT_SELF_DMG_PCT_V1` | **15** | % | CN-002 §4.4 `[占位]`；§8.3 第 4 项 |
| `DISTORT_DISORDER_MS` | **3000** | ms | CN-002 §4.4；§8.3 第 5 项 |
| `DISTORT_TURBULENCE_MS` | **3000** | ms | CN-002 §4.4；§8.3 第 6 项 |
| `DISTORT_ENEMY_BUFF_MS` | **5000** | ms | CN-002 §4.4；§8.3 第 7 项 |
| `DISTORT_KIND_COUNT` | **4** | 种 | 1.0 抽签的表长（= `mod 4`） |
| `DISTORT_NO_REPEAT` | **true** | bool | 1.0：与 `lastDistortKind` 相同则 `(k + 1) mod 4`（§4.4.2）`[占位]`；§8.3 第 10 项 |
| `QUENCH_VENT` | **20** | 熵 | 1.0「镇」泄熵（S4 `{entropyRelief: [占位]}` → S8 定）`[占位]`；§8.3 第 8 项 |
| `VIRTUAL_FACTOR_MIN_PPM` / `MAX` | **600 / 1400** | ‰ | CN-002 §4.4「0.6–1.4 倍」；§8.3 第 9 项（量级核） |
| `VIRTUAL_FACTOR_NEUTRAL_PPM` | **1000** | ‰ | 中性（`seed == 0` / 非虚显），与 S7 `VIRTUAL_SEED_NEUTRAL_PPM` **同值、不同字段**（S7 拥有自己的那份） |
| `VIRTUAL_FACTOR_SPAN` | **801** | 值 | = `MAX − MIN + 1`（`600..1400` 闭区间共 801 个整数；均值恰 1000 的前提） |
| `VOID_MIX_SEED_MUL` | **0x9E3779B1** | u32 | §4.6.2 混洗乘数（**仅** 用于 `virtualSeedFor`） |
| `VOID_MIX_SEG_MUL` | **0x85EBCA6B** | u32 | §4.6.2 混洗乘数（`segIdx`） |
| `VOID_LINE_SALT_A` / `_B` | **0x1B873593 / 0xCC9E2D51** | u32 | §4.6.1 每线派生盐（两线不同 → 两线种子独立） |
| `DISTORT_MIX_MUL` | **0x27D4EB2F** | u32 | §4.4.2 抽签乘数 |
| `SEEN_CAST_CAP` | **128** | 条 | 幂等去重环形上限 |
| `ENTROPY_LOG_CAP` / `DISTORT_LOG_CAP` | **256 / 64** | 行 | 环形上限（遥测 / 断言用；超出丢最旧） |
| `VIRTUAL_FACTOR_CACHE` | **0**（不缓存） | — | **纯函数，不缓存**：`virtualFactorPpm` 每次现算（2 次乘法 + 1 次混洗，无热路径压力） |
| `QUENCH_STACK_CAP` | **3** | 枚 | 1.0：多枚 `MOD_QUENCH` 的泄熵上限（加算）`[占位]`；S4 未定叠法 → 附录 C-5 |
| `DISTORT_TABLE_MVP_ONLY` | **true** | bool | MVP 构建：失真恒 `SELF_HURT 8%`、**不调** `pickDistortKind`（§4.4.2） |
| `S8_KEY_SET` | **4** | 键 | 附录 D（`template.distort.*`） |

> **交 S14 锚点表的 11 项** = `ENTROPY_ROOM_CLEAR` / `ENTROPY_LAYER_START` / `DISTORT_SELF_DMG_PCT_MVP` / `DISTORT_SELF_DMG_PCT_V1` / `DISTORT_DISORDER_MS` / `DISTORT_TURBULENCE_MS` / `DISTORT_ENEMY_BUFF_MS` / `QUENCH_VENT` / `VIRTUAL_FACTOR_MIN/MAX`（量级核）/ **1.0 策略项**（`DISTORT_NO_REPEAT` + `QUENCH_STACK_CAP`）。**`ENTROPY_MAX = 100` 是规则不是占位**（CN-002 §4.4）；混洗乘数 / 盐 / 环形上限属**工程确定性常量**，不交锚点表（改它 = 改序列，须走 S14 diff）。

---

## 4. 规则与判定细则

### 4.1 虚显与逆法条数（**只读 S2；1.0 全量 / MVP 最小虚**）

**4.1.1 虚显（`visVoid`）——S8 不判，只读一个字段**

```
visVoid = (resolved.casting.chargeModPct == −30)      # S2 独占产出（S2 §4.9）
        ≡ (A[VOID] > 0) && (A[VOID]×100 >= 5×T)        # S2 的唯一定义（S2 §4.4）
        ≡ (resolved.ext.entropyDelta > 0)              # 同源（S2 §4.9「四者共用同一个虚显」）
```

- S8 **不出现** `A[虚]`、`T`、`×100 ≥ 5×T` 之类的判定式（S8-A01 / A11）；`EntropyState` / `VoidLawRuntime` 里的 `visVoid` 一律 = 上述读法。
- **全虚（`VOID_ONLY`）也 虚显**：`A[VOID] == T` → `A[VOID]×100 = 100·T ≥ 5·T` 成立 → `chargeModPct = −30`、`entropyDelta = 30`。**主理人 2026-12-23 已定向**（S2 为唯一判定源）；S5 v0.2 §4.7.5 末注「全虚 `虚显 == false`、不出 info、不渲染逆法印」为**错**，已登记 **附录 C-1**（S5 在批量回修中改）。
- `INFO_LAW_NOT_PRESENT` 仍由 **S2 §5.8 行 6** emit（`visVoid && inverseLaws == []`）→ **全虚会出该 info**（`inverseLaws == []` 且 `visVoid == true`）。S6 已按 S2 口径渲染（`inverse.infoLine`）；S8 **只读、不重复发**。

**4.1.2 条数 `N` 与「取哪几条」（S2 §4.7 / §5.6，S8 只读）**

```
N        = 1 + (10 × A[VOID]) div T            # S2 独占（1.0 全量口径；S2 §4.7 第 3 行）
n        = min(N, len(同显基础))                # 同显 = [a in 0..4 : A[a]×100 >= 5×T]
picked   = 同显基础[0..n−1]                     # 同显基础按 (−A[a], a) 排序（E 降序；并列 → 相生序）
laws     = [LAW[a] for a in picked if LAW[a] in availableLaws]     # MVP: availableLaws = [LAW_FIRE]
fullHex  = (state == VOID_MAIN && len(同显基础) == 5)              # 1.0：5 条全取
```

- **生效条数上限**：`n = min(N, 同显基础数) ≤ 同显基础数 ≤ 5`——「缺哪一属性 → 缺它对应那条逆法」（CN-002 §6.3）。**`N` 本身可以 > 5**（Ex9 `N = 6`、VO `N = 11`；被 `min` 截到 3 / 0）。
- **S8 只读 `form.inverseLaws[].lawId`（= 过滤后的 `laws`）与 `form.fullHex`**；`N` 只从 S5 `template.trace.void.args[2]` 读（**口径条数**，与生效条数不同，例如 W7 的 `N = 2` 而生效 0 条）。
- **S8 不改选、不补、不重排 `picked`**（S8-A12/A13）；若发现 `lawCount > min(N, 同显基础)` → **不修正**，`assert` 报错并登记（属 S2 缺陷）。

**4.1.3 逐例对照表**（`p虚` = `pPermille/10`，与 S2 §8.2 / §8.3 逐值一致）

| 例 | 线 | `A虚 / T` | `p虚` | `N` | 同显基础数 | `picked`（1.0） | `lawCount` MVP | `lawCount` 1.0 | `entropyDelta` |
|---|---|---|---|---|---|---|---|---|---|
| **Ex7** | `[火2][火2][水2][木2][金1][虚1]` | 100 / 1075 | 9.3% | **1** | 4（火 水 木 金） | `[火]` → 逆燃 | **1** | 1 | **3** |
| **Ex8** | `[火2][火2][虚2][水2][木1][金1]` | 200 / 1075 | 18.6% | **2** | 4（火 水 金 木） | `[火, 水]` → 逆燃 + 凝滞 | **1**（只 `LAW_FIRE`） | 2 | **6** |
| **Ex9** | `[虚3][虚2][火2][水1][金1]` | 500 / 885 | 56.5% | **6** → `min(6,3)=3` | 3（火 水 金） | `[火, 水, 金]` → 逆燃 + 凝滞 + 折锋 | **1** | 3 | **17** |
| **Ex10** | `[火3][火1][水2][木1][金1][土1][虚1]` | 100 / 1085 | 9.2% | **1** | 5 | `[火]` → 逆燃 | **1** | 1 | **3** |
| **Ex14** | `[火3][火3][火3][火2][虚1]` | 100 / 1400 | 7.1% | **1** | 1（火） | `[火]` → 逆燃 | **1** | 1 | **3** |
| **W7** | `[水3][水3][水3][虚2]` | 200 / 1250 | 16.0% | **2** | 1（水） | `[水]` → **MVP 无 凝滞 → `laws = []`** | **0**（+ `INFO_LAW_NOT_PRESENT` 由 S2 emit） | 1（凝滞） | **5** |
| **VD** | `[虚3][虚2][火3][火2]` | 500 / 1050 | 47.6% | **5** → `min(5,1)=1` | 1（火） | `[火]` → 逆燃 | **1** | 1 | **15** |
| **VO**（全虚） | `[虚3][虚3][虚2][虚1]` | 900 / 900 | 100.0% | 11（S2 v0.5：`args[2]` 兜底 "—"）→ `min(11,0)=0` | **0** | `[]`（无同显基础可依） | **0**（+ info，因 `visVoid`） | 0 | **30** |
| **STV**（1.0 scope） | `[火3][火3][火3][虚1][土1]` | 100 / 1250 | 8.0% | **1** | 2（火 土） | `[火]` → 逆燃 | **1** | 1 | **3** |
| **Ex1** | `[火3][火3][火3][火3]` | 0 / 1425 | 0 | — | — | `[]`（无虚爻 → 不虚显） | 0 | 0 | **0** |

> `N` 的复算 **只** 用于 S8-A12 的对照（`N == trace.void.args[2]`、`lawCount ≤ min(N, same)`、`虚主 ⇒ lawCount == same`（`fullHex` 时 5））；**S8 不产出 `N`**（它已在 S5 的 `trace.void` 里）。**全虚 是唯一例外**：内部复算 `N = 11` 成立，但 S2 v0.5（R-14）把 `trace.void.args[2]` 兜底为 `"—"` → A12 该例按 `args[2] == "—" && lawCount == 0` 断言。**W7 是「`N = 2` 而生效 0 条」的活例**（`N` 是口径、`inverseLaws` 是生效）——两者不可混。

### 4.2 逆法运行时（`VoidLawRuntime`）：判定 → 执行 → 可叠加性

**4.2.1 三方分工（一句话）**

| 谁 | 管什么 | 产物 |
|---|---|---|
| **S2** | 「**有没有**逆法、**是哪几条**、**N 多大**」 | `form.inverseLaws[]` / `form.fullHex` / `trace.void.args[2]`（+ `INFO_LAW_NOT_PRESENT`） |
| **S8**（本文件） | 「**按什么序执行**、`FULL_HEX` 怎么**展开**、条数**校验**」 | `VoidLawRuntime{expandedLaws[], lawCount, ...}` |
| **S7** | 「**这一帧怎么演**」（逆燃 1.2 s 延迟爆发 / 凝滞停驻 / 折锋折返 / 瞬生瞬发 / 崩解转伤） | 帧与命中、`fx.law.*`（**MVP 只 `LAW_FIRE`，已落 S7 §4.7**） |

**4.2.2 MVP：`availableLaws = [LAW_FIRE]`（只读 S2 的 `ctx`）**

- `lawCount ∈ {0, 1}`；`1` 时必为 `LAW_FIRE`，且 `picked[0] == 火`。
- `lawCount == 0 && visVoid` → **`lawNotPresent = true`**（S2 已 emit info；S8 只回显）。**W7 锁定**（`N = 2`、`picked = [水]`、MVP 无 `LAW_WATER` → 0 条）。
- **S8 在 MVP 不做任何逆法判定/执行**：`expandedLaws = picked`（0/1 条），帧级执行在 S7 §4.7。
- **熵照计**：`lawCount == 0` **不影响** `entropyDelta`（W7 → 5；S8-A11）。

**4.2.3 1.0：栈序（**管线序**，只有这一个序）**

```
LAW_STACK_ORDER = [ LAW_WOOD, LAW_WATER, LAW_METAL, LAW_EARTH, LAW_FIRE ]     # 瞬生 → 凝滞 → 折锋 → 崩解 → 逆燃
```

| 序 | `lawId` | 作用层 | 为什么在这个位置 |
|---|---|---|---|
| 1 | `LAW_WOOD` 瞬生 | **量**：把「持续/生长」总和**并入 `HIT` 通道**（一次放出） | 改「量归哪个通道」→ 必须最早，否则后面的池/停驻无法看到合并后的量 |
| 2 | `LAW_WATER` 凝滞 | **弹道**：落点**停驻** 1.5 s（成障碍/陷阱，耐久 0.5 SU，触者减速 30%） | 弹道层，先于命中层 |
| 3 | `LAW_METAL` 折锋 | **命中**：命中后折返（朝施法者方向）**二次命中 0.50 SU×** | 命中层，先于护体层 |
| 4 | `LAW_EARTH` 崩解 | **护体**：护体 × 1.0 **等值转伤害**（失去防御） | 护体层，先于结算层（否则转出的量入不了池） |
| 5 | `LAW_FIRE` 逆燃 | **结算时机**：全段 `HIT` 入池，首次命中 +1200 ms 后一次爆发 | **最后**：它吃「前面所有层结算完的量」 |

**规则**：`expandedLaws` = `[l in LAW_STACK_ORDER : l ∈ picked]`；**`FULL_HEX` 展开为 5 条**（`expandedLaws = LAW_STACK_ORDER` 全 5 条，`lawCount = 5`）；其余 `lawId` 直接出现。**无重复**（`len(set) == len`，S8-A13）。`picked`（S2 原序：E 降序、并列相生序）**保留在 `VoidLawRuntime.picked` 里不动**——它只用于「玩家哪条主属性换来的逆法」的追溯，**执行只看 `expandedLaws`**。

**4.2.4 可叠加性（1.0 全量，逐对给结果）**

| # | 组合 | 结果 | 依据 |
|---|---|---|---|
| 1 | 瞬生 + 逆燃 | **瞬生先合**（持续 → 一次 `HIT`）→ 该 `HIT` **入逆燃池**，延后爆发 | 序 1 → 5；「量」先归通道，「时机」后改 |
| 2 | 崩解 + 逆燃 | 护体转出的伤害 = `HIT` → **入池** | 序 4 → 5 |
| 3 | 折锋 + 逆燃 | 折返的**二次命中 = `HIT`** → 与首次命中**分别入池**（按命中累计） | 序 3 → 5 |
| 4 | 凝滞 + 逆燃 | 弹道**停驻**在落点 → 该段**不产生新的命中** → 未命中部分**不入池**（只有已发生命中的量入池） | 序 2 在 5 前；停驻 ≠ 命中 |
| 5 | 凝滞 + 折锋 | 折锋的触发是「**命中后**」；停驻的弹道**没有命中** → **不折返**（**凝滞 压 折锋**） | 序 2 < 3；「不命中就没有折返」 |
| 6 | 凝滞 + 崩解 | 独立（弹道层 vs 护体层）→ 无冲突 | — |
| 7 | 凝滞 + 瞬生 | 独立（弹道 vs 持续）；瞬生 的「一次放出」发生在**命中时** → 停驻未命中 → 不放出 | 序 1 < 2；但 1 的量在 2 的停驻判定之后才落地（**先合、后停**） |
| 8 | 折锋 + 崩解 | 独立；折返二次命中 也吃 崩解 的「护体转伤」 | — |
| 9 | 折锋 + 瞬生 | 独立；折返命中 若触发瞬生 → 只放出**剩余**持续量一次 | — |
| 10 | 瞬生 + 崩解 | 护体**不是**「持续」→ 独立（瞬生 不合并护体） | CN-002 §4.4「瞬生 反持续/生长」 |
| 11 | **全逆·六合**（5 条同开） | `expandedLaws = LAW_STACK_ORDER`；自上而下：瞬生并量 → 凝滞停驻 → 折锋折返 → 崩解转护体 → 逆燃池化；**第 5 行（凝滞）压第 3 行（折锋）** 的例外照 #5 生效 | §4.2.3 + #5 |
| 12 | 同一条重复 | **不可能**：`expandedLaws` 无重复（`assert len(set) == len`） | S8-A13 |

> **一句话**：**「改量的先、改弹道的次、改命中的再次、改护体的再次、改结算时机的最后」**——所以 `LAW_STACK_ORDER` 只有一个。**S8 不重新定义任何一条的效果量级**（照 S5 §4.7.5 原值：凝滞 1.5 s / 折锋 0.50 SU / 瞬生 1.00 / 崩解 1.0 / 逆燃 1.2 s + 半径 1.0 格）。

**4.2.5 条数与「超上限丢哪些」**

- **裁断在 S2**（`n = min(N, len(同显基础))`；`picked` 取 同显基础按 E 降序的前 `n` 个）。**S8 不裁断、不补位**。
- 因此「**丢哪些**」的答案是：**丢 同显基础里 E 最低的那些**（并列 → 相生序大的）；而 MVP 里所有非 `LAW_FIRE` 的条目被 `availableLaws` 过滤掉（例：Ex8 的 `picked = [火, 水]` → MVP 生效 1 条；W7 的 `picked = [水]` → MVP 生效 0 条）。
- S8 的校验（年报不修）：`lawCount = len(expandedLaws)`；`assert lawCount <= min(N, sameAttrCount)`；`assert (fullHex == true) <=> (lawCount == 5)`（1.0）；不成立 → **报错 + 登记**，不静默修。

**4.2.6 对 S7 的执行契约（1.0，本文只定契约不改 S7）**

- S7 在 `beginCast` 时向 S8 取 `VoidLawRuntime`（或由工程把 `expandedLaws[]` 注入 `CastRuntime`）；**按 `expandedLaws` 顺序**在帧内执行。
- 各条的量级照 S5 §4.7.5（`[占位·待 S14]`），**不为 S8 新增数值**。
- **MVP**：S7 v0.1 §4.7 已实现 `LAW_FIRE`（逆燃）；S7 §7.5 的 S8-3 已声明「失真 / 4 条 V1 逆法 / `FULL_HEX` 由 S8 负责口径」。**1.0 的帧级实现留给 S7 的下一版**，本文件不假设已实现。

### 4.3 熵（累计 · 夹紧 · 泄熵 · 归零）

**4.3.1 累计（`onEntropyAdd`）**

```
onEntropyAdd(S, e{castId, lineId, delta}):
    if e.delta <= 0:            return (S, [])                 # S7 本就不发 delta 0（S7 §4.11）；收到也 no-op
    if e.castId in S.seenCastIds: return (S, [])               # 幂等（§4.3.4）
    S.seenCastIds.append(e.castId)
    before = S.entropy
    after1  = min(ENTROPY_MAX, before + e.delta)               # ① 加 + 夹紧（溢出丢弃，不结转）
    vent    = (scope == V1 && hasQuench(resolved)) ? QUENCH_VENT × quenchCount : 0
    after2  = max(ENTROPY_MIN, after1 − vent)                  # ② 1.0 的「镇」泄熵（MVP vent == 0）
    S.entropyLog.append({src: CAST_ADD, delta: e.delta, before, after: after2, clamped: (after1 < before + e.delta)})
    events = [ ENTROPY_CHANGED{value: after2, delta: e.delta, before, after: after2, clamped} ]
    if vent > 0: events += [ ENTROPY_VENT{src: QUENCH, delta: vent} ]
    if after2 >= ENTROPY_MAX:                                  # ③ 判 100（在泄之后！）
        events += distort(S)                                   # → DISTORT_TRIGGER + DISTORT_END(MVP) ；S.entropy = 0
    return (S, events)
```

**4.3.2 泄熵表（clamp 到 0）**

| `src` | 触发 | 量 | 谁触发 | 出处 |
|---|---|---|---|---|
| `ROOM_CLEAR` | 清 1 间房 | `−ENTROPY_ROOM_CLEAR = −12` | S10（房间清理）调 `onRoomClear(S)` | CN-002 §4.4 `[占位]` |
| `LAYER_START` | 每层开始 | `−ENTROPY_LAYER_START = −20` | S10（层切换）调 `onLayerStart(S)` | CN-002 §4.4 `[占位]` |
| `QUENCH` | 1.0：本次施放含 `MOD_QUENCH` | `−QUENCH_VENT × 枚数`（上限 `QUENCH_STACK_CAP = 3`） | S8 在 `onEntropyAdd` 内（§4.3.1 ②） | S4 §3.3 `{entropyRelief}` → S8 定（§4.7） |

- 泄熵同样写 `entropyLog`（`src ∈ {ROOM_CLEAR, LAYER_START, QUENCH}`、`delta < 0`）并发 `ENTROPY_VENT{src, delta}` + `fx.entropy.vent`。
- **clamp 到 0**（不会为负）；已 0 时泄熵 → **不写 log、不发事件**（无变化，B-06）。

**4.3.3 一次施放的完整时序（**唯一顺序**，D-2）**

```
① 加      : e = min(100, entropy + delta)          # 溢出丢弃（96 + 17 → 100，不是 117）
② 镇（1.0）: e = max(0, e − QUENCH_VENT×n)          # MVP 无此步
③ 判      : if e >= 100 → 失真（§4.4）→ entropy = 0
④ 否则     : entropy = e
```

| 夹具 | `before` | `delta` | ① | ②（镇） | ③ | 结果 |
|---|---|---|---|---|---|---|
| 阈值恰好 | 99 | 1 | **100** | — | 失真 → **0** | 1 次 `DISTORT_TRIGGER`（MVP `SELF_HURT 8%`） |
| 溢出丢弃 | 96 | 17 | **100**（溢出 13 丢） | — | 失真 → **0** | 同上（B-02） |
| 镇 可救 | 96 | 5 | 100 | −20 → **80** | 不判 100 | 无失真，熵 80（**先夹紧、后泄**，差 1 的读法见 §4.7.3） |
| 镇 不足 | 96 | 5，`QUENCH_VENT 20` 但 `before 99, delta 6` → 105 | 100 | −20 → 80 | 不判 | 同一结果：**夹紧后泄** |
| 无变化 | 40 | 0 | — | — | — | 无 log、无事件（B-03） |

**4.3.4 幂等（`seenCastIds`）**

- 键 = `castId`（S7 的 `beginCast` 发号，全局唯一）；命中 → **no-op**（不写 log、不加熵、不发事件）。
- 环形 128：超限时丢最旧（只影响极老的重复键；重放按 `seq` 而不是按 `seenCastIds` 判定，见 §5.9 / S8-A15）。
- 目的：**网络/重放/工程重试** 都不至于把同一次施放的熵算两遍（B-17 / X2）。

**4.3.5 `OVERLOAD_EVENT`（从 S7 收到，**不加熵**）**

| 项 | 处置 |
|---|---|
| 加熵？ | **0**。CN-002 §4.4 与 S2 §4.7 的熵只由「含虚的线」的 `entropyDelta` 决定；过载 只影响 冷却（`+20`）与硬直（S1/S2） |
| S8 做什么 | 只写 `entropyLog.flag` 之外的**遥测**（可并入 `entropyLog` 的旁栏或 `S14` 计数）：`overloadCount += 1`；**不写 `entropyLog` 行**（不是熵变） |
| 登记 | 附录 **C-4**（若 1.0 要「过载也加熵」→ 需 S1/S2 先定，S8 不擅自加） |

**4.3.6 从 0 到失真需几次（`ceil(100 / delta)`，与 CN-002 逐例对得上）**

| 例 | `delta` | 需要次数 | 逐次熵（前 5 次） | CN-002 §4.4 / §7 的说法 |
|---|---|---|---|---|
| Ex7 / Ex10 / Ex14 | 3 | **34** | 3, 6, 9, 12, 15 | — |
| W7 | 5 | **20** | 5, 10, 15, 20, 25 | — |
| Ex8 | 6 | **17** | 6, 12, 18, 24, 30 | — |
| VD | 15 | **7** | 15, 30, 45, 60, 75 | — |
| Ex9 | 17 | **6** | 17, 34, 51, 68, 85 | 「≈6 次施放会失真」✅ |
| 全虚 VO | 30 | **4** | 30, 60, 90, （第 4 次 120→夹紧 100 → 失真） | 「熵 +30/次（极端构造）」✅ |

> 公平性备注：`delta` 大 → 次数少，但**熵的「总量」也是 100**（`delta × 次数 ≈ 100 + 最后一次的溢出`）——即「**虚越多，越快失真**」。有房/层泄熵时（−12 / −20）可用余量 ≈ 每房 12 点（4 房 → 48/层）。

### 4.4 失真（Distortion）

**4.4.1 触发**

- 条件：`after2 ≥ ENTROPY_MAX(100)`（§4.3.1 ③）。**只在 `onEntropyAdd` 内**触发（不在 `onRoomClear` / `onLayerStart`）。
- **时点**：`ENTROPY_ADD` 由 S7 在 `finishCast` 发（S7 §4.11）→ **失真不会插在段序中间**；逆燃的延迟 1.2 s 也在 `finishCast` 之前（S7 §4.7.2）→ 失真的自伤发生在 `DONE` 之后同一帧（B-02）。
- **每触发一次 → `distortCount += 1`；熵 → 0**（不是 `−100`，也**不结转溢出**，§4.3.3）。

**4.4.2 抽取（1.0；MVP 恒 `SELF_HURT`）**

```
pickDistortKind(runSeed, distortCount, lastKind):
    raw = mix32( runSeed ^ ( (distortCount + 1) × DISTORT_MIX_MUL ) )   # 见 §4.6.2 的 mix32
    k   = raw mod DISTORT_KIND_COUNT (4)                               # 0..3 → §3.8
    if DISTORT_NO_REPEAT && k == lastKind: k = (k + 1) mod 4           # 不连续重复（占位开关，默认 true）
    return k
```

- **MVP**：不抽——`kind = SELF_HURT(0)`、`amount = 8`、`ms = 0`（CN-002 §13.1「只 1 种失真 = 自伤 8%」）。`pickDistortKind` **不上线**（MVP 构建里常量 `DISTORT_TABLE_MVP_ONLY = true` → 走常量分支；`mix32` 仍在，供 `virtualSeed` 用）。
- **1.0**：`kind = pickDistortKind(...)`；`amount / ms` 照 §4.4.7 表。

**夹具（`runSeed = 20261223`）**：`raw mod 4` 前 6 次 = `[2, 2, 1, 2, 2, 0]`；`DISTORT_NO_REPEAT = true` → `[TURBULENCE, ENEMY_BUFF, DISORDER, TURBULENCE, ENEMY_BUFF, SELF_HURT]`（关掉开关 → `[TURBULENCE, TURBULENCE, DISORDER, TURBULENCE, TURBULENCE, SELF_HURT]`）。同 `runSeed` 复现；换 `runSeed` 换序列（S8-A06）。

**4.4.3 结算交接（**S8 不碰 HP**）**

```
if after2 >= 100:
    kind, amount, ms, before = draw();  S.distortCount += 1;  S.lastDistortKind = kind
    S.distortLog.append({kind, amount, ms, entropyBefore: after2})
    S.entropy = 0
    events += [ DISTORT_TRIGGER{kind, amount, ms, entropyBefore: after2} ]
    events += [ fx.entropy.distort, sfx.entropy.distort ]
    if ms == 0: events += [ DISTORT_END{kind} ]        # 自伤：瞬时；1.0 限时类在 untilMs 后由 S9 回调 / 工程 tick 发 DISTORT_END
```

| `kind` | 谁执行 | 执行什么（S8 只给 `amount / ms`） |
|---|---|---|
| `SELF_HURT`（MVP 8% / V1 15%） | **S9**（HP） | 玩家自伤 `amount%`（**C-6 已关闭**：基数 = **最大生命**（`DISTORT_SELF_DMG_BASIS = MAX_HP_PCT`）、**不致死**（`LETHAL = false`，`newHp = max(1, hp − want)`）、**护体先吸收**，结算归 GDD-S9 v0.1 §4.4 / §4.10；S8 仍只传 `amount` 百分比、不传具体点数） |
| `DISORDER`（1.0） | S7 / S9 | 「某一段乱序 3 s」（`ms = 3000`）：哪一段由 S9 掷（用同一个 `runSeed` 派生，**S8 不掷**） |
| `TURBULENCE`（1.0） | S9 / S10 | 「全屏元素乱流 3 s」（`ms = 3000`） |
| `ENEMY_BUFF`（1.0） | S10 | 「敌人获得 5 s 随机增益」（`ms = 5000`）：增益种类由 S10 掷（S8 不掷） |

> **设计红线**：**S8 只发「是哪一类 + 多大 + 多久」；「打谁 / 扣多少点 / 哪个敌人变强」一律不下传**（S9/S10 的事）。这样 S8 可以纯整数、可单测、不持有任何战斗对象。

**4.4.4 归零 / 可逆性**

- **熵归 0**（"然后熵归 0"，CN-002 §4.4）；**`distortCount` 不回退**。
- **失真不是永久态**：`SELF_HURT` 瞬时（`ms = 0`）；1.0 的三种 是**限时**（`3 / 3 / 5 s`）→ `untilMs` 到期即结束（`DISTORT_END`）。
- **「补偿」不归 S8**：玩家 若 想 提前 消掉 限时态（例如 1.0 的某些道具），归 S11/S14 的后续版本；MVP 无。

**4.4.5 与过载 / 逆法 / 虚显 的交互**

| 对象 | 交互 | 说明 |
|---|---|---|
| 过载 | **无关** | 过载只改 冷却 / 硬直（S1/S2）；`OVERLOAD_EVENT` **不加熵**（§4.3.5） |
| 逆法 | **无关** | 逆法改的是「这一次怎么结算」（S7）；熵的「加多少」已由 S2 的 `entropyDelta` 定死 |
| 虚显 | **相关但只经 `entropyDelta`** | `虚显 ⇔ delta > 0`；S8 不另判 |
| 镇（1.0） | **相关** | 在 ② 步 泄熵（§4.7） |
| 清房 / 层首 | **相关** | 泄熵（§4.3.2） |
| 冷却 / 硬直 | **无关** | 失真 不改 冷却；不改 `chargeReadyAt` / `stunUntilMs`（S7 的字段） |

**4.4.6 战斗与结算的边界**

- **战斗**：失真的 4 类后果全在战斗内（自伤 / 乱序 / 乱流 / 敌增益），由 S9/S10 在 `DISTORT_TRIGGER` 的同一帧或下一帧开跑。
- **结算**：`RUN_END`（层 3 Boss 结束）→ S8 **不做** 任何清算（不按熵算分、不清零）；若 1.0 要「终局熵 换 奖励 / 惩罚」→ 归 S11/S14。
- **层间（`LAYER_START`）**：先 `−20` 泄熵，再进新层（顺序固定）；此时若 熵 已 0 → 不写 log（B-06）。

**4.4.7 1.0 的失真表（4 行；量级照 CN-002 §4.4，全部 `[占位·待 S14]`）**

| `kind` | 值 | `amount` | `ms` | 谁执行 | 备注 |
|---|---|---|---|---|---|
| `SELF_HURT` | 0 | **15**（%）；MVP **8** | 0 | S9 | 基数 = 最大生命、不致死、护体先吸收（S9 v0.1；C-6 已关闭） |
| `DISORDER` | 1 | 0 | **3000** | S7/S9 | 「某一段乱序」：段号由 S9 用 `runSeed` 派生 |
| `TURBULENCE` | 2 | 0 | **3000** | S9/S10 | 「全屏元素乱流」 |
| `ENEMY_BUFF` | 3 | 0 | **5000** | S10 | 增益种类由 S10 掷 |

### 4.5 `distortInRuns`（给 S6 的「再 N 次失真」）

```
distortInRuns(S, deltaThisCast) → int | null:
    d = deltaThisCast                      # = 当前预览线的 resolved.ext.entropyDelta（S6 传给；S8 不读它的来源）
    if d <= 0:                 return null            # 无虚 / 非虚显 → S6 显 "—"（S6 C-3）
    rem = ENTROPY_MAX − S.entropy                      # 99..0?  通常 1..100
    if rem <= 0:               return 0                # 防御：熵 100 不停留（立即归零），不会到这里
    return (rem + d − 1) div d                         # ceil(rem / d)，整数 floor 写法；≥ 1
```

| `S.entropy` | `delta` | `rem` | 结果（`N`） | 读法 |
|---|---|---|---|---|
| 0 | 5 | 100 | **20** | 「再 20 次」 |
| 3 | 3 | 97 | **33** | Ex7 施放后 |
| 25 | 5 | 75 | **15** | — |
| 55 | 5 | 45 | **9** | — |
| 95 | 5 | 5 | **1** | 下一次即失真 |
| 96 | 5 | 4 | **1** | 同上（`ceil(4/5)=1`） |
| 90 | 30 | 10 | **1** | 全虚 第 4 次 |
| 85 | 17 | 15 | **1** | Ex9 第 6 次 |
| 0 | 3 | 100 | **34** | Ex7 从头 |
| 0 | 6 | 100 | **17** | Ex8 从头 |
| 0 | 17 | 100 | **6** | Ex9 从头 |
| 0 | 30 | 100 | **4** | 全虚 从头 |
| 0 | 0 | — | **`null`** | 无虚 → S6 显 `—`（**不是 0、不是 ∞**） |
| 100 | 5 | 0 | **0** | 防御分支（不可观察） |

- **取整**：`div` = floor；`(rem + d − 1) div d` 即 `ceil(rem/d)`（被除数非负）。
- **与 S6 的接口**：S6 `PreviewView.entropy.runs: int|null`；`runsText` 由 **S6** 用 `template.hud.distort`（`再 {0} 次失真`，args 0 = `nRuns`）填。**S8 只返回 `int|null`、不返回字符串**（S6 附录 C-3 的接法）。
- **同源**：HUD 的「再 N 次」与预览的「再 N 次」用**同一个函数、同一个 `entropy`**（S8-A05）——预览用当前线的 `delta`，HUD 用最近一次施放的 `delta`（`EntropyState.lastDelta`）。
- **语义提醒**：`N` 是「**若从现在起每次都施放同一 `delta` 的线**」的预估；换线 → 换 `delta` → 换 `N`（S6 重算；B-13）。**不是承诺**。

### 4.6 虚性种子（「这套线的脾气」）

**4.6.1 `virtualSeedFor(runSeed, lineId)`（**每线一支**；S8 是唯一派生源）**

```
virtualSeedFor(runSeed, lineId):
    if runSeed == 0:        return 0                    # 夹具模式 → 中性（S7：seed 0 → 1000）
    salt = (lineId == A) ? VOID_LINE_SALT_A : VOID_LINE_SALT_B
    v = mix32( runSeed XOR salt )                       # 32 位混洗（§4.6.2）
    return (v == 0) ? 1 : v                             # 0 保留给「中性」，派生值不落 0
```

- **夹具**：`runSeed = 20261223` → `voidSeed.A = 2287170060`、`voidSeed.B = 4038475290`（`0x8853720C` / `0xF0B63E1A`）；两线不同；同 `runSeed` 复现（S8-A08）。
- **`runSeed == 0`** → A/B 均 0 → 中性（所有虚性因子 1000；`flags.virtualScrolled = false`）。**夹具默认走中性**，所以 S7 §4.3 的 11 行复算表 在 `virtualSeed == 0` 下逐值成立。
- **同一 `runSeed` 的 两线互不相关**（两个不同 salt）；**不同 `runSeed` → 不同序列**。
- 工程在调 `resolveRatio` 之前把 `ctx.virtualSeed = virtualSeedFor(runSeed, lineId)` 填进去（S2 §3.6 `ext.virtualSeed` 的来处）；S12 把它写进篆码（CN-002 §9.5「码含 虚性种子」）。

**4.6.2 `virtualFactorPpm(seed, segIdx)`（**纯函数、无缓存、无状态**）**

```
mix32(x):                                   # 32 位整数混洗（lowbias32 型终点器；全部 uint32 运算，无浮点）
    x = (x XOR (x >> 16)) × 0x7FEB352D  mod 2^32
    x = (x XOR (x >> 15)) × 0x846CA68B  mod 2^32
    x = (x XOR (x >> 16))                    mod 2^32
    return x

virtualFactorPpm(seed, segIdx):
    if seed == 0:            return VIRTUAL_FACTOR_NEUTRAL_PPM (1000)     # 中性（S7-A17）
    x = ( seed × VOID_MIX_SEED_MUL + (segIdx + 1) × VOID_MIX_SEG_MUL ) mod 2^32
    h = mix32(x)
    return VIRTUAL_FACTOR_MIN_PPM (600) + (h mod VIRTUAL_FACTOR_SPAN (801))         # → 600..1400 闭区间
```

- **`segIdx` 0 基**（= `Segment.index`，S4）；**每段独立取值**（互不依赖、不做累加）；**不做区间收缩 / 不做保底**。
- **区间** `600..1400`（801 个整数）→ **均值恰 1000**（等概率；CN-002 §4.4「期望 = 1.0，不高于非虚」）；单段**最大值 1.4×、最小 0.6×**（护栏 1：区间在预览可见）。
- **段序前缀稳定**：`segIdx = 0..k−1` 的值**与总段数无关** → 只是「下标 → 值」的查表；**改段数不改前面的段；改顺序 = 改下标 = 换值**（P2 的落点）。
- **跨局变化**（`runSeed` 变 → 变）；**同局不变**（同 `seed` 同 `segIdx` 恒同值）。
- **非虚显时**：S7 §4.7.4 自己短路（`if !虚显 → 1000`）→ **S8 不重复判**（S8 不知道 `visVoid` 在该函数里；它只被 S7 在虚显时才问）。
- 不缓存（`VIRTUAL_FACTOR_CACHE = 0`）：每次 2 乘 1 混洗，代价可忽略；**避免「缓存与存档不一致」这类 bug**。

**4.6.3 `0` 的语义（三方一致）**

| 值 | 含义 | 谁判 |
|---|---|---|
| `virtualSeed == 0` | **中性**：无浮动（`1000`），`flags.virtualScrolled = false` | S7 §4.7.4（短路）；S8 的 `virtualFactorPpm` 也短路 |
| `virtualSeed != 0` 且 非虚显 | 中性（`1000`） | **S7**（S7 §4.7.4；S8 不判） |
| `virtualSeed != 0` 且 虚显 | `virtualFactorPpm(seed, segIdx)` → `600..1400` | S7 调 S8 |

**4.6.4 夹具（本文算法实算，供断言逐值）**

| # | `seed` | `segIdx = 0..` | 备注 |
|---|---|---|---|
| 1 | `1` | **669, 1237, 1133, 1054, 1317, 1321** | 6 段；前缀稳定核：0..2 为 `669,1237,1133`（与 0..5 同） |
| 2 | `2287170060`（`runSeed 20261223` 的 A） | **619, 1338, 1069, 885, 1189, 874, 1400, 1077** | 8 段；**seg6 恰为 1400（上界）** |
| 3 | `4038475290`（同 run 的 B） | **1322, 615, 662, 1035, 1252, 653, 1140, 1002** | 8 段；与 A 完全不同 |
| 4 | `1029` | **600, 852, 851** | **下界 600 可达**（seg0） |
| 5 | `1165` | **1400, 1022, 720** | 上界 1400 可达（seg0） |
| 6 | `0` | 恒 **1000** | 中性（不进入公式） |

> S7 §8.2 的「夹具 `[700, 1300, 1000, 1000]`」是 **S7 的 mock 序列**（它只按 `S7-A17` 测「会不会乘 `vrtPpm`」用的），**不要求**与 S8 的真实算法相等；S7 §7.5 S8-1 的契约是「值域 600..1400、`seed == 0 → 1000`」，本文件即该契约的实现。

**4.6.5 统计（120000 样本 = `seed 1..20000` × `segIdx 0..5`）**

| 量 | 实测 | 期望 | 断言（S8-A10） |
|---|---|---|---|
| 均值 | **1000.10** | 1000 | `abs(mean − 1000) ≤ 5`（`[占位]`） |
| 最小 / 最大 | **600 / 1400** | 600 / 1400 | 端点可达（S8-A09 的 #4/#5） |
| `600` 出现 | 144 次 | 120000/801 ≈ 149.8 | `abs(cnt − 预期) ≤ 4σ`（σ ≈ 12.2；`[占位]`） |
| `1400` 出现 | 132 次 | ≈ 149.8 | 同上 |
| 单 seed 12 段互异 | 12 / 12（`seed 1`） | — | 无强制（允许碰撞） |

**4.6.6 与 S7 §4.3 的衔接（不改 S7）**

- S7 §4.3 第 12 行（**最后一个乘区**）：`scalePpm = (((intPpm × techPpm div 1000) × balPpm div 1000) × vrtPpm div 1000)`，`vrtPpm = virtualFactorPpm(seed, seg.index)`；**S8 只供 `vrtPpm`**。
- S7 调用的 `segIdx` = `Segment.index`（0 基）；**S8 不知道 `Segment` 的任何别的字段**（不读 `e100` / `w` / `element`）。
- 由于 `vrtPpm` 是最后一个乘区，**S8 的值不改** `intPpm` / `techPpm` / `balPpm`（S7-A18 的「改数不改规则」）。

### 4.7 镇（`MOD_QUENCH`，1.0；**MVP 不实现**）

**4.7.1 契约（只读 S4）**

| 项 | 值 | 出处 |
|---|---|---|
| `modifierId` / `effectKind` | `MOD_QUENCH` / `QUENCH` | S4 §3.1 |
| 名 | 镇 | S4 §3.1 / S5 §3.3 |
| `scope` | **V1**（MVP 门 = `{SPLIT, DELAY, PIERCE}`） | S4 §3.5；S1 `E-09` |
| `cost` | `[占位]`（建议 1；念费属 S1/S4，**S8 不碰**） | S4 §3.3 |
| `params` | `{entropyRelief: [占位]}` | S4 §3.3 |
| `implementer` | **S8** | S4 §3.3 / §7 |
| S8 怎么看到它 | 只读 `segments[].modifiers[]` 里 `modifierId == MOD_QUENCH` 的**枚数** | S4 §7「S8 ← `segments[]` 中的 `MOD_QUENCH` 实例」 |
| MVP | **不实现**：S1 `E-09` 在构建期拦；S7 §4.4 忽略 + 日志；S8 的 `vent = 0` 分支直接跳过 | §4.7.4 |

**4.7.2 效果（S8 定的那一半：数值 + 顺序）**

```
quenchCount = 本次施放 resolved.segments[] 中 MOD_QUENCH 的枚数              # 只读
vent        = min(quenchCount, QUENCH_STACK_CAP(3)) × QUENCH_VENT(20)        # 泄熵量 [占位·待 S14]
```

- **泄在哪**：`onEntropyAdd` 的 **② 步**（§4.3.1）——「**加 → 夹紧 → 泄 → 再判 100**」（D-2）。
- **为什么 先加后泄**：`镇` 的语义是「**压熵**」——玩家付念换「**这一次的熵不算满**」。若「先泄后加」，`镇` 永远 慢一步（且 `96 + 5` 会得 `81` 而不是 `80`），读数不整；先夹紧再泄 → 读数永远是整十（`100 → 80`），可解释（B-10 / P14）。
- **一枚**（`quenchCount = 1`）→ `−20`；多枚加算、封顶 3 枚（`[占位]`；多枚的叠法 S4 未定 → 附录 C-5）。
- 泄熵 起来 **不受** `entropy` 已 0 的阻碍（clamp 到 0）；`镇` **不抵消失真**（若 无 镇 时的 `after2` 已 100，且 `vent == 0` → 仍失真）。

**4.7.3 D-2 的取整读法（避免二读）**

| 读法 | 96 + 5 的结果 | 说明 |
|---|---|---|
| **先加→夹紧→泄（本文 D-2）** | 100 → **80** | 夹紧在前（溢出丢弃），泄在后 |
| 先加（不夹紧）→泄→夹紧 | 101 → 81 → **81** | 溢出会「留」1 点 → 依赖溢出而不是整体量 → 不采用 |
| 先泄→加 | 96 → 76 → 81 → **81** | 「镇」慢一步 → 不采用 |

**4.7.4 MVP 不实现（写死）**

- S8 在 `scope == MVP` 下 **不读** `MOD_QUENCH`（S8-A14）：`vent ≡ 0`、`entropyLog` 无 `src = QUENCH` 行、`fx.entropy.vent` 只来自 `ROOM_CLEAR` / `LAYER_START`。
- 上游保证：S1 `E-09`（`BUILD` 类错误）在构建期就把 `镇` 拦掉（S1 §5.3）；S7 §4.4 忽略 + 日志；S4 §3.5 的 `MVP_MODIFIERS` 不含 `QUENCH`。

**4.7.5 与 S4 的对齐**

- **`cost`（念费）归 S1/S4**；S8 **不读 `modifierCost`**、不参与 `totalCost`（`镇` 的念费已由 S4 计进 `base.modifierCost`）。
- S8 只补 S4 留白的 `entropyRelief`（`QUENCH_VENT 20`）。建议 **S4 v0.3** 把 `{entropyRelief}` 写成数值或引用 GDD-S8 §4.7（**附录 C-5**）。

### 4.8 事件与反馈（看得见的代价）

| 触发 | `VoidEvent` | `fxEvent` | `sfxEvent` | UI 文本（归属） |
|---|---|---|---|---|
| `ENTROPY_ADD`（`delta > 0`） | `ENTROPY_CHANGED` | `fx.entropy.add` | — | HUD 熵条 + 数字（**工程 / ART**）；预览第三行 = `template.hud.entropy`（**S5**）+ `template.hud.distort`（**S6**，args `runs`） |
| 熵 达到 100 | `DISTORT_TRIGGER` + `DISTORT_END`（MVP） | `fx.entropy.distort` | `sfx.entropy.distort` | `template.distort.selfhurt`（**S8**，附录 D，args `pct`） |
| 1.0 限时类结束 | `DISTORT_END` | — | — | — |
| 清房 / 层首 / 镇 泄熵 | `ENTROPY_VENT` | `fx.entropy.vent` | — | HUD 熵条回落 |
| 1.0 逆法 `lawCount > 0` | `VOID_LAW_ACTIVE` | （**无**：逆法的印与 `fx.law.*` 归 S7/S5） | — | 逆法印走 S5 `form.LAW_*.name`（S6 渲染） |
| 逆法未现（`visVoid && laws == []`） | **无**（S8 不发） | — | — | `INFO_LAW_NOT_PRESENT`（**S2 emit → S6 渲染**，中性 info，**不占红/黄**） |

- **0 个新增警告码**：S8 **不产**任何 `WARN_*`（`grep` 断言：`void-chaos.md` 与实现里无 `WARN_` 常量）→ 红/黄配额（S6 G12 / ART-001 §4.2）不受影响。
- **预算**：每 cast `fx.entropy.add ≤ 1`、`fx.entropy.vent ≤ 1`（或 镇 → 1）、`fx.entropy.distort ≤ 1`；`sfx.entropy.distort ≤ 1`。→ S8 每 cast 至多 **3 fx + 1 sfx**。
- **可关 ≠ 可藏**：ART-001 §4.5 的「提示可关」只关小字；**熵条与数字不可关**（关键读数）。

### 4.9 状态机（`RunPhase`）

```
IDLE ──beginRun──► IN_ROOM ──onRoomClear──► ROOM_CLEAR ──nextRoom──► IN_ROOM
                     │                                            │
                     ├──onLayerStart──► LAYER_START ──nextRoom──► IN_ROOM
                     └──onRunEnd────► RUN_END
```

| 相位 | 谁触发 | S8 做什么 |
|---|---|---|
| `IDLE` | 开局前 | 无状态；`beginRun(runSeed, lineIds, scope)` → 建 `RunState`（`entropy 0`、`voidSeed = virtualSeedFor(...)`、`seq 0`） |
| `IN_ROOM` | 进房 | 正常 `onEntropyAdd`（+ 失真）；接受 `OVERLOAD_EVENT`（只记） |
| `ROOM_CLEAR` | 清房（S10 调 `onRoomClear`） | `−12`（clamp 0）+ `ENTROPY_VENT`；不判失真 |
| `LAYER_START` | 层切换（S10 调 `onLayerStart`） | `−20`（clamp 0）+ `ENTROPY_VENT` |
| `RUN_END` | 本局结束（胜/败） | 冻结（不再接受 `ENTROPY_ADD`）；`serializeRun` 可写（结算/图鉴 S11 读） |

- **非法迁移**一律 **no-op + 日志**（不崩、不抛；例如 `RUN_END` 后收到 `ENTROPY_ADD` → 忽略并记一行 `flag = MISMATCH`）。
- `DistortState` 不是 `RunPhase` 的一层：它是**一次触发的载荷**（`NONE/ACTIVE`），见 §3.3。

### 4.10 可访问性（S8 侧读设置；降级画法在 ART/工程）

| 项 | S8 侧的约定 |
|---|---|
| 熵读数**不可关**（ART-001 §4.5） | `entropyNow` 必须恒可读（数字 + 条）→ 不提供「隐藏熵」开关 |
| `reduceMotion` | `fx.entropy.add`（噪点脉）→ **只跳数字**；`fx.entropy.distort` → 去闪、留桩 + 字；`fx.entropy.vent` → 只跳数字 |
| 色觉（A-4） | 熵条 用「形 + 数」（裂纹刻度 + 数字）→ 不新增色相（ART-001 §5.5） |
| 提示可关 | 失真提示的**小字**可关（ART），`template.distort.*` 走 S6 的字号档（100/125/150%） |
| 手柄 | S8 **无输入**（无 `ActionId`）；熵 / 失真 全被动 |
| 语言 | `template.distort.*` zh / en 齐备（附录 D） |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

### 5.1 `beginRun(runSeed, lineIds, scope) → RunState`

```
 1  S.runId = ENGINE.nextRunId()
 2  S.runSeed = runSeed                  # int32；0 = 夹具模式
 3  S.scope  = scope                     # MVP | V1（只读 ctx.availableLaws 的来源）
 4  S.entropy = ENTROPY_MIN (0)
 5  S.entropyLog = [] ; S.distortLog = [] ; S.seenCastIds = [] ; S.seq = 0
 6  S.distortCount = 0 ; S.lastDistortKind = null
 7  S.voidSeed.A = virtualSeedFor(runSeed, A)        # §5.2
 8  S.voidSeed.B = virtualSeedFor(runSeed, B)
 9  S.startedAtMs = now()
10  S.phase = IN_ROOM ; return S
```

- `runSeed == 0` → `voidSeed = {A: 0, B: 0}`（中性）→ 虚性因子恒 1000（§4.6.3），**其余照常**。
- `beginRun` 幂等：对已在 `IN_ROOM` 的 `RunState` 再调 → 返回原 `S` + 日志（不重置熵）。

### 5.2 `virtualSeedFor(runSeed, lineId)`

```
1  if runSeed == 0:  return 0
2  salt = (lineId == A) ? VOID_LINE_SALT_A : VOID_LINE_SALT_B
3  v = mix32( (runSeed XOR salt) AND 0xFFFFFFFF )          # §5.3 的 mix32
4  return (v == 0) ? 1 : v                                  # 0 保留给「中性」
```

### 5.3 `mix32(x)` 与 `virtualFactorPpm(seed, segIdx)`

```
mix32(x):                                   # 全 uint32；无浮点
  x = (x XOR (x >> 16)) * 0x7FEB352D   mod 2^32
  x = (x XOR (x >> 15)) * 0x846CA68B   mod 2^32
  x = (x XOR (x >> 16))                mod 2^32
  return x

virtualFactorPpm(seed, segIdx):
  if seed == 0: return 1000
  x = ( seed * VOID_MIX_SEED_MUL + (segIdx + 1) * VOID_MIX_SEG_MUL ) mod 2^32
  return 600 + (mix32(x) mod 801)
```

- **调用序**：S7 在每段结算时按 `seg.index` 现算（`VIRTUAL_FACTOR_CACHE = 0`）；**S8 不缓存、不预生成序列**（预生成会带来「段数变 → 序列不一致」的风险；现算 ⇒ 前缀稳定天然成立）。
- **`segIdx` 的界**：`0 .. MAX_SEG−1`（`MAX_SEG = 6`，S1 `COST_CAP 12` → 最多 12 爻但 `runes` ≤ 6，按 S4 的段数上界）；越界 → 按模处理**不采用**，直接 `assert`（`0 ≤ segIdx`）。

### 5.4 `onEntropyAdd(S, e) → { S, events[] }`

```
 0  assert e.delta == resolved.ext.entropyDelta   || flag = MISMATCH     # R1：只记不修
 1  if e.delta <= 0:              return (S, [])                        # B-03
 2  if e.castId in S.seenCastIds:  return (S, [])                        # B-17 / §4.3.4
 3  S.seenCastIds.push(e.castId, cap = 128)
 4  before = S.entropy
 5  raw    = before + e.delta
 6  after1 = min(ENTROPY_MAX, raw)                                      # ① 夹紧（溢出丢弃）
 7  vent   = (S.scope == V1) ? min(quenchCount(resolved), 3) * QUENCH_VENT : 0   # ② 只 1.0
 8  after2 = max(ENTROPY_MIN, after1 − vent)
 9  log(CAST_ADD, before, after2, delta = e.delta, clamped = (after1 < raw), flag)
10  events = [ ENTROPY_CHANGED{value: after2, delta: e.delta, before, after: after2, clamped} ]
11  if vent > 0: events += [ ENTROPY_VENT{src: QUENCH, delta: vent} ]
12  if after2 >= ENTROPY_MAX:  events += distort(S)                     # §5.5（会把 S.entropy 置 0）
13  else: S.entropy = after2
14  return (S, events)
```

- **`quenchCount(resolved)`**：`resolved.segments[].modifiers[]` 里 `modifierId == MOD_QUENCH` 的枚数（**只读 S4**；MVP 恒 0）。
- **`flag` 写在 `entropyLog` 行上**（`OK` / `MISMATCH`），**不影响记账**。

### 5.5 `distort(S) → events[]`（**只在 `onEntropyAdd` 里被调**）

```
 1  n = S.distortCount
 2  if S.scope == MVP:  kind, amount, ms = SELF_HURT, DISTORT_SELF_DMG_PCT_MVP(8), 0
 3  else:               kind = pickDistortKind(S.runSeed, n, S.lastDistortKind)
 4                      (amount, ms) = DISTORT_TABLE[kind]                # §4.4.7
 5  S.distortCount = n + 1 ; S.lastDistortKind = kind
 6  S.distortLog.push({kind, amount, ms, entropyBefore: ENTROPY_MAX})
 7  S.entropy = 0                                                        # 归零（不结转）
 8  events = [ DISTORT_TRIGGER{kind, amount, ms, entropyBefore: 100}, fx.entropy.distort, sfx.entropy.distort ]
 9  if ms == 0: events += [ DISTORT_END{kind} ]
10  return events
```

- **`entropyBefore` 恒 100**（`after2 ≥ 100` 且 ≤ 100 → = 100）。
- `distort` 不改 `chargeReadyAt` / `stunUntilMs`（S7 的字段不归 S8）。

### 5.6 `distortInRuns(S, deltaThisCast)`

```
1  d = deltaThisCast
2  if d <= 0: return null
3  rem = 100 − S.entropy
4  if rem <= 0: return 0
5  return (rem + d − 1) div d
```

### 5.7 `onRoomClear(S)` / `onLayerStart(S)`

```
onRoomClear(S):
  if S.phase == RUN_END: return (S, [])
  d = min(S.entropy, ENTROPY_ROOM_CLEAR(12))               # 不可能为负 → clamp 到 0
  if d == 0: return (S, [])                                 # B-06：无变化 → 无 log、无事件
  S.entropy -= d ; log(ROOM_CLEAR, delta = −d)
  return (S, [ ENTROPY_VENT{src: ROOM_CLEAR, delta: d}, fx.entropy.vent ])

onLayerStart(S):
  if S.phase == RUN_END: return (S, [])
  d = min(S.entropy, ENTROPY_LAYER_START(20))
  if d == 0: return (S, [])
  S.entropy -= d ; log(LAYER_START, delta = −d)
  return (S, [ ENTROPY_VENT{src: LAYER_START, delta: d}, fx.entropy.vent ])
```

- **不判失真**（泄熵只会降，不会触发）；**不写 `seenCastIds`**（不是施放）。

### 5.8 `buildLawRuntime(resolved, castId, scope) → VoidLawRuntime`

```
 1  R.castId = castId
 2  R.visVoid = (resolved.casting.chargeModPct == −30)
 3  R.entropyDelta = resolved.ext.entropyDelta
 4  R.virtualSeed  = resolved.ext.virtualSeed
 5  R.picked = [lw.lawId for lw in resolved.form.inverseLaws]        # S2 原序，只读
 6  R.fullHex = resolved.form.fullHex
 7  if scope == MVP:
 8      R.expandedLaws = R.picked                                    # 0 或 [LAW_FIRE]
 9  else:
10      R.expandedLaws = R.fullHex ? LAW_STACK_ORDER : [l for l in LAW_STACK_ORDER if l in R.picked]
11      # 单一分支（2026-12-31 修 C-9）：fullHex → 全 5 条；否则 → picked 的**保序子序列**。
12      # 两分支互斥，**不再拼接 + dedup**（原写法会得到 [picked…, ORDER…]，违反 §4.2.3「保序」）
12  R.lawCount = len(R.expandedLaws)
13  R.N = readTraceVoidArg2(resolved)                                # 只读 S5 trace.void.args[2]；无则 null
14  R.sameAttrCount = null                                           # 仅测试夹具注入（S8 不自己算）
15  R.lawNotPresent = (R.visVoid && len(R.picked) == 0)              # 回显；emit 在 S2 §5.8
16  if R.N != null: assert R.lawCount <= min(R.N, R.sameAttrCount ?? INF)     # 不修，只报错
17  assert len(set(R.expandedLaws)) == R.lawCount
18  return R
```

- **第 10 行（C-9 已修）**：`FULL_HEX` → `expandedLaws = LAW_STACK_ORDER`（全 5 条）；否则 → `picked` 在 `LAW_STACK_ORDER` 中的**保序子序列**（与 §4.2.3 逐字一致）。`fullHex` 与「非空 picked」在语义上互斥（`picked == [FULL_HEX]` 时保序筛选会得空集，故必须分两支而非拼接）。
- **原写法（拼接 + `dedup`）废止**：`picked` 非空且 `fullHex` 时会得到 `[picked…, ORDER…]`，实测 52 组组合违反 X5 的「保序」判据（`s8_verify.py` 参考实现一直取 §4.2.3）。
- **第 13 行**：`N` 来自 S5 的 `trace.void` args（**不重算**）；没有该行（非虚显）→ `null`。
- **`sameAttrCount`**：S2 不导出「同显基础数」→ S8 **不自己算**（S8-A01）；断言时由 S14/测试夹具注入（`null` 时跳过第 16 行）。

### 5.9 `onOverload(S, e)` / 幂等与重放

```
onOverload(S, e{castId, lineId, totalCost, stunMs}):
  S.overloadCount += 1                    # 遥测；不加熵（§4.3.5，附录 C-4）
  return S

replay(S0, eventStream):
  S = restoreRun(S0.snapshot)
  for ev in eventStream:                  # 按 seq 升序
      assert ev.seq == S.seq + 1
      apply(ev)                           # ENTRTY_ADD / ROOM_CLEAR / LAYER_START / OVERLOAD / DISTORT_END
      S.seq = ev.seq
  return S                                # 终态必须与首次执行逐字段相等（S8-A15）
```

- **重放以 `seq` 为准**（不是 `seenCastIds`）；`seenCastIds` 仅防**同一次运行内**的重复投递（B-17）。
- 重放结束 → `serializeRun(S)` 与首次的存档 **byte-equal**（X2 / A15）。

### 5.10 `serializeRun(S)` / `restoreRun(snapshot)`（**S8 给字段，S13 落盘**）

```
snapshot = {
  v: 1,
  runSeed, scope, entropy, distortCount, lastDistortKind,
  voidSeed: {A, B}, seq, startedAtMs, phase,
  entropyLog: [... 保留最近 256 行 ...], distortLog: [... 保留最近 64 行 ...],
  seenCastIds: [... 最近 128 个 ...], overloadCount
}
```

- **不存**派生值（`distortInRuns` / `virtualFactorPpm` 是纯函数 → 恢复后现算必同值，S8-A15 / P17）。
- 版本号 `v` 变更 → 走迁移（`v2` 时补字段默认值）；S13 的存档契约引用本表。

### 5.11 复杂度与确定性

| 操作 | 复杂度 | 计数（每次） |
|---|---|---|
| `onEntropyAdd` | O(1) | 1 次 `min/max`、至多 1 次 `mix32`（1.0 抽签） |
| `virtualFactorPpm` | O(1) | 2 乘 + 1 `mix32`（3 乘 3 移位）+ 1 取模 |
| `distortInRuns` | O(1) | 1 次加 + 1 次 `div` |
| `buildLawRuntime` | O(6) | 5 条常量的筛选 |
| `replay` | O(事件数) | 逐条 `apply` |

- **无浮点**、**无 `rand()` / `time()` / `hash()`**（S8-A10 静态断言）；跨平台一致（全部 `uint32` + `mod 2^32`）。
- **无内存分配热路径**：`onEntropyAdd` 只往环形数组写（预分配）；`virtualFactorPpm` 无分配。

---

## 6. 边界情形（逐条给结果）

| # | 情形 | 结果 | 依据 |
|---|---|---|---|
| **B-01** | 熵恰 100（`99 + 1`） | 失真 1 次 → `entropy = 0`；`distortCount +1`；MVP `SELF_HURT 8%` | §4.3.3 / §4.4.1 |
| **B-02** | 溢出（`96 + 17`） | `after1 = 100`（溢出 13 **丢弃**）→ 失真 → `entropy = 0`（不是 13，也不是 −17） | §4.3.1 ⑥ / §4.4.4 |
| **B-03** | `delta == 0`（无虚 / 非虚显；S7 不发） | **no-op**：无 log、无事件、熵不变；`distortInRuns(S, 0) = null` | §4.3.1 ① / §4.5 |
| **B-04** | `virtualSeed == 0`（未派生 / 夹具） | `virtualFactorPpm(0, i) ≡ 1000`；`flags.virtualScrolled = false`；**熵照加** | §4.6.3 |
| **B-05** | 全虚（VO `[虚3][虚3][虚2][虚1]`） | `visVoid = true`、`entropyDelta = 30`、`inverseLaws = []` → **S2 仍 emit `INFO_LAW_NOT_PRESENT`**；S8 `lawCount = 0`；4 次 → 失真 | §4.1.1 / §4.1.3；附录 C-1 |
| **B-06** | 熵已是 0 时泄熵（清房 / 层首 / 镇） | `d = 0` → **无 log、无事件**（clamp 0，无变化） | §5.7 |
| **B-07** | 满 5 逆法（`FULL_HEX` 成立） | `expandedLaws = LAW_STACK_ORDER`（5 条）、`lawCount = 5`、`fullHex = true` | §4.2.3 |
| **B-08** | 种子为 0（`runSeed 0` 夹具模式） | `voidSeed = {0,0}`；`virtualSeedFor` 返 0；`beginRun` 照常；`entropy` 照常记 | §4.6.1 / §5.1 |
| **B-09** | 读档 / 重开 | `restoreRun` 恢复 `entropy / distortCount / lastDistortKind / voidSeed / seq / phase / seenCastIds`；`distortInRuns` 与 `virtualFactorPpm` **现算同值**（纯函数） | §5.10 |
| **B-10** | 镇 顺序边界 | `96 + 5` 含镇 → 夹紧 100 → 泄 20 → **80**（**不是 81**）；`96 + 17` 含镇 → 100 → 80 → 无失真 | §4.3.3 / §4.7.3 |
| **B-11** | 多线共用同一 run | **熵 = run 级一条**（A/B 共用）；**`voidSeed` = 每线一支**（A/B 各自序列） | §3.1 / D-1 |
| **B-12** | Boss 房清空 | 按普通房 `−12`（统一口径；S8 决策，附录 C-7） | §5.7 |
| **B-13** | `distortInRuns` 的 `delta` 是「当前预览线」的 | 换线 → 换 `N`（**只是预览，不是承诺**）；`delta == 0 → null`（S6 显 `—`） | §4.5 |
| **B-14** | 1.0 抽到与上次同类 | `DISTORT_NO_REPEAT = true` → `(k+1) mod 4`（`runSeed 20261223`：`[2,2,1,2,2,0] → [TURBULENCE, ENEMY_BUFF, DISORDER, TURBULENCE, ENEMY_BUFF, SELF_HURT]`）；开关关掉 → 允许连出 | §4.4.2 |
| **B-15** | `OVERLOAD_EVENT` | **不加熵**；只 `overloadCount += 1`；不写 `entropyLog` | §4.3.5；附录 C-4 |
| **B-16** | `RUN_END` 之后收到 `ENTROPY_ADD` | **no-op + 日志**（`flag = MISMATCH`）；不改熵、不发事件 | §4.9 |
| **B-17** | 同 `castId` 重复 `ENTROPY_ADD`（重投 / 重试） | **只算一次**（`seenCastIds` 命中 → no-op）；`replay(事件流)` 终态 byte-equal | §4.3.4 / §5.9 |
| **B-18** | 1.0 限时失真 与 清房 / 层切 同帧 | 互不影响：`DistortState.untilMs` 用**绝对时刻**；`onRoomClear` 只改熵（已 0 → 无 log）；`DISTORT_END` 由 S9 tick / `now ≥ untilMs` 发 | §3.3 / §4.4.4 |
| **B-19** | R1 违反（`delta ≠ resolved.ext.entropyDelta`） | **以 payload 为准**，`entropyLog.flag = MISMATCH`，**不重算、不修正** | §1.4 / §5.4 行 0 |

> 覆盖完整性：`熵 0/100/溢出/恰 100`（B-01/02/06）· `无虚 / 非虚显`（B-03/04）· `全虚 / 满 5 逆法`（B-05/07）· `种子 0 / 读档`（B-08/09）· `镇 / 与逆法无关 / 过载`（B-10/11/15）· `预览 vs HUD`（B-13）· `幂等 / 重放 / 非法迁移 / 上游不一致`（B-16/17/19）· `1.0 限时 / 抽取 / 同帧`（B-14/18）· `Boss 房`（B-12）。

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 输入 | 形态 | 读取频率 |
|---|---|---|---|
| S7 | `ENTROPY_ADD` | `{castId, lineId, delta}`（`finishCast` 且 `delta > 0`） | 每次施放至多 1 条 |
| S7 | `OVERLOAD_EVENT` | `{castId, lineId, totalCost, stunMs}` | 每次过载 1 条（**只记**，§4.3.5） |
| S2 | `resolved.ext.entropyDelta` / `casting.chargeModPct` / `form.inverseLaws[]` / `form.fullHex` / `ext.virtualSeed` | 只读字段 | 每次施放 / 每次预览 |
| S5 | `template.trace.void.args[2]`（`N`） | 只读字符串转 int | 只用于校验（§4.1.2） |
| S4 | `segments[].modifiers[].modifierId`（`MOD_QUENCH` 枚数） | 只读 | 1.0 每次施放；**MVP 不读** |
| S12 / 工程 | `runSeed`（int32）、`scope`（MVP/V1）、`lineIds = [A, B]` | 只读上下文 | `beginRun` 一次 |
| S10 / 工程 | `onRoomClear()` / `onLayerStart(layer)` / `onRunEnd()` | 回调 | 每房 / 每层 / 每局一次 |

### 7.2 输出（给谁）

| 给谁 | 输出 | 形态 |
|---|---|---|
| **S7** | `virtualFactorPpm(seed, segIdx)` | `int`（600..1400；`seed == 0` → 1000）（S7 §7.5 S8-1） |
| **S6** | `distortInRuns(S, delta)` | `int` 或 `null`（S6 附录 C-3；`runsText` 由 S6 填） |
| **S6 / HUD** | `entropyNow(S)` | `int 0..100`（= `RunState.entropy`） |
| **S9 / S10** | `DISTORT_TRIGGER{kind, amount, ms, entropyBefore}` / `DISTORT_END{kind}` | `VoidEvent` |
| **S9 / S10 / HUD** | `ENTROPY_CHANGED` / `ENTROPY_VENT` | `VoidEvent` |
| **S7（1.0）** | `VoidLawRuntime{expandedLaws[], lawCount, fullHex}` | 结构（`buildLawRuntime` 的返回） |
| **S12** | `voidSeed{A, B}` / `virtualSeedFor(runSeed, lineId)` | `int`（篆码用，CN-002 §9.5） |
| **S11 / S14** | `RunState`（含 `entropyLog[]` / `distortLog[]`） | 只读结构 / 遥测 |
| **S13 / 工程** | `serializeRun` / `restoreRun` | 快照（§5.10） |
| **ART / 音频** | `fx.entropy.add` / `fx.entropy.distort` / `fx.entropy.vent` / `sfx.entropy.distort` | 事件 ID（§3.7） |

### 7.3 不变量（跨系统）

| # | 不变量 |
|---|---|
| **I1** | `entropy ∈ [0, 100]` 恒成立（每次写后有 clamp；X2） |
| **I2** | 同 `castId` 的 `ENTROPY_ADD` **至多生效 1 次**（幂等）；`delta ≤ 0` **永不**写 log、永不发事件 |
| **I3** | `entropy` 归 0 的**唯一**原因是失真；失真发生时 `distortCount` **恰 +1**、`entropy` **恰 = 0** |
| **I4** | `distortCount` 单调不减；`seq` 单调 +1 |
| **I5** | `virtualFactorPpm(0, i) == 1000`；`seed ≠ 0` → `∈ [600, 1400]`（含端点） |
| **I6** | `virtualFactorPpm` 是 `(seed, segIdx)` 的**纯函数**：同参数跨调用/跨存档/跨进程同值；**前缀稳定**（`segIdx 0..k−1` 与总段数无关） |
| **I7** | `runSeed ≠ 0` → `virtualSeedFor` 的 A、B **均 ≠ 0 且互不相等**（`0` 只表示中性） |
| **I8** | `len(expandedLaws) == lawCount`；**无重复**；`expandedLaws ⊆ picked`（`fullHex` 时 = `LAW_STACK_ORDER` 5 条） |
| **I9** | S8 **不发** `Warning`、不 emit `INFO_LAW_NOT_PRESENT`、不产 `WARN_*`（唯一出口 = S2 §5.8；S6 渲染） |
| **I10** | `distortInRuns(S, d)`：`d ≤ 0 → null`；`0 < entropy < 100` 且 `d > 0` → `≥ 1`；随 `entropy` 单调减；`= ceil((100 − e)/d)` |
| **I11** | S8 **只写** `RunState` / `DistortState` / `VoidLawRuntime` 三处；不写 `ResolvedSpell` / `LineState` / `CastRuntime` / HP |
| **I12** | 全整数、无浮点、无 `rand()` / `time()` / `hash()`；`replay` 与 `restoreRun` 后逐字段、逐字节相等 |

### 7.4 性能 / 确定性

| 项 | 预算 | 说明 |
|---|---|---|
| `onEntropyAdd` | ≤ **0.01 ms**（参考机） | O(1)；1.0 抽签多 1 次 `mix32` |
| `virtualFactorPpm` | ≤ **0.005 ms** | O(1)；2 乘 + 1 `mix32` + 1 取模；**每段 1 次**（S7 调用） |
| `distortInRuns` | ≤ **0.001 ms** | 1 加 1 `div`；S6 预览每次重算 |
| 常驻内存 | **≈ 4 KB / run** | 环形数组预分配（256 + 64 + 128） |
| 内存分配（运行期） | **0**（除 `beginRun` 一次） | 环形写；无 `new` |
| 每 cast 事件 | `fx ≤ 3` / `sfx ≤ 1` | §4.8 |
| 时钟依赖 | **无**（除 `atMs` 记录用的工程时钟） | 判定不含时间 → 重放可复现 |
| 浮点 | **0**（`grep` 无 `\d+\.\d+` 浮点字面量） | 全 `int` / `uint32` |

### 7.5 接口清单（**双向**；与 S7 §7.5 的 S8-1..S8-4 对齐）

**S8 需要上游（未接时的行为）**

| # | 提供方 | 接口 / 字段 | 未接时 S8 的行为 |
|---|---|---|---|
| U-1 | **S7** | `ENTROPY_ADD{castId, lineId, delta}` | 无输入 → 熵不动（不崩；`entropy` 恒 0） |
| U-2 | **S7** | `OVERLOAD_EVENT{castId, lineId, totalCost, stunMs}` | 忽略（`overloadCount` 0） |
| U-3 | **S2** | `ext.entropyDelta` / `casting.chargeModPct` / `form.inverseLaws[]` / `form.fullHex` / `ext.virtualSeed` | 必需（缺则 `beginRun` 起不了；S8 无 fallback 重算） |
| U-4 | **S5** | `template.trace.void.args[2]`（`N`） | `N = null` → 跳过 `≤ min(N, same)` 校验（只做 `lawCount ≤ 5`） |
| U-5 | **S4** | `segments[].modifiers[]`（`MOD_QUENCH` 枚数） | 1.0：`vent = 0`；MVP：不读 |
| U-6 | **S12 / 工程** | `runSeed` / `scope` / `lineIds` | `runSeed 0` → 中性；`scope` 缺 → 视 `MVP`（保守） |

**S8 提供下游**

| # | 给谁 | 接口 | 形态 | 对应 S7 §7.5 |
|---|---|---|---|---|
| D-1 | **S7** | `virtualFactorPpm(seed, segIdx) → int` | 600..1400；`seed == 0` → 1000 | **S8-1**（同一条） |
| D-2 | **S6** | `distortInRuns(S, delta) → int` 或 `null` | §4.5 | （S6 附录 C-3；S7 S8-2 的延伸） |
| D-3 | **S6 / HUD** | `entropyNow(S) → int` | 0..100 | S8-2（`entropyNow` 的**唯一**出口） |
| D-4 | **S9 / S10** | `DISTORT_TRIGGER` / `DISTORT_END` | `VoidEvent` | **S8-3**（失真的实际后果由 S9 执行） |
| D-5 | **S9 / S10 / HUD** | `ENTROPY_CHANGED` / `ENTROPY_VENT` | `VoidEvent` | — |
| D-6 | **S7（1.0）** | `VoidLawRuntime{expandedLaws[], lawCount, fullHex}` | 结构 | 1.0 的 4 条 + `FULL_HEX` 的栈序 |
| D-7 | **S12** | `virtualSeedFor(runSeed, lineId)` / `voidSeed{A,B}` | int | 篆码（CN-002 §9.5） |
| D-8 | **S11 / S14** | `RunState`（含两本 log） | 只读 / 存储 | 图鉴元进度、遥测 |
| D-9 | **S13 / 工程** | `serializeRun` / `restoreRun` | 快照 | §5.10 |
| D-10 | **S7 / S9（1.0）** | `MOD_QUENCH` 的泄熵已结算（`ENTROPY_VENT{src: QUENCH}`） | 事件 | S8-4（`镇` 的 `implementer = S8` 已落） |

**分界线一句话**：**S7 交「这一次的 delta」，S8 交「这条熵、这次失真、这支种子」；S9 执行失真，S12 编码种子，S14 标定占位，S6 渲染读数。** S8 **不持有**任何战斗对象（HP / 敌人 / 弹体）；S7 / S9 **不持有** `RunState`。

### 7.6 调用时序（与 S6 的预览 + 与 S7 的战斗）

```
【预览（织台，S6 每帧）】
  S6 读 resolved.ext.entropyDelta（当前线）
  n = S8.distortInRuns(S8.runState, delta)        # int | null；S6 只读、不写 RunState
  S6.runsText = template.hud.distort(args={0: n})（n == null → 显 "—"）

【战斗（S7）】
  S7.beginCast → … → finishCast
    → S8.onEntropyAdd(S, ENTROPY_ADD{castId, lineId, delta}) → {S', events[]}
    → events：ENTROPY_CHANGED → HUD；可能 DISTORT_TRIGGER → S9（自伤），DISTORT_END
    → 若 1.0 且 含 MOD_QUENCH：ENTROPY_VENT{QUENCH}

【房间 / 层（S10）】
  S10.onRoomClear → S8.onRoomClear(S) → ENTROPY_VENT{ROOM_CLEAR}
  S10.onLayerStart → S8.onLayerStart(S) → ENTROPY_VENT{LAYER_START}
```

- **S6 不写 `RunState`**（只读 + 纯函数调用）；**S8 不调 S6**（单向）。
- **S7 在 `beginCast` 时（1.0）取 `VoidLawRuntime`**；MVP 不需要（只有 `LAW_FIRE`，S7 §4.7 自己读 `form.inverseLaws`）。
- **下游 S14**：§8.3 的 11 项 → 锚点表；§8.4 的 X1–X5 → CI 穷举。
- **下游 S11/S13**：`RunState` 的 `entropyLog` / `distortLog` 是全局面板与「这局有多虚」统计的原料（1.0）；MVP 只做「初现」图鉴，不读 S8。

---

## 8. 验收标准（可自动化）

### 8.1 断言清单（**16 条**）

| # | 断言（给定输入 → 期望） | 类型 |
|---|---|---|
| **S8-A01** | **只读 / 零重算**：S8 源码不出现 `THRESHOLDS`、`tierOf`、`resolveRatio`、`voidLaws`、`buildName`、`diffWarnings`、`staticWarnings`、`assembleForm`、`scaleOf`、`ceil(30`、`(10 * A`；一次 `beginRun` + 10 次 `onEntropyAdd` + 2 次失真后，S1–S5 的调用计数 **均 +0**；`ResolvedSpell` 的只读快照深度相等且地址不变 | 静态 + 运行期 |
| **S8-A02** | **熵累加逐例**：`delta` 取自 S2 的 `ext.entropyDelta`（W7 **5**、Ex7 **3**、Ex8 **6**、Ex9 **17**、Ex10 **3**、Ex14 **3**、VD **15**、VO **30**、STV **3**）→ 从 0 起，一次 `onEntropyAdd` 后 `entropy == delta`；**Ex1（`delta 0`）→ 无 log、无事件**；每次 `ENTROPY_CHANGED{delta, before, after}` 的 `after == before + delta`（未夹紧时） | 运行期 |
| **S8-A03** | **阈值 / 归零 / 溢出**：`99 + 1 → 100 →` 1 次 `DISTORT_TRIGGER` → `entropy == 0`；`96 + 17 → 100`（`clamped == true`）→ 失真 → `0`（**不是 13**）；`99 + 0 → 99`（无变化）；`40 + 0 → 40`（无 log） | 运行期 |
| **S8-A04** | **泄熵**：`30 → onRoomClear → 18`；`18 → onLayerStart → 0`（clamp）；`0 → onRoomClear →` **无 log、无事件**；`30 → 2×onRoomClear → 6`；`ENTROPY_VENT{src, delta}` 各 1 条；泄熵**不触发**失真 | 运行期 |
| **S8-A05** | **`distortInRuns` 逐值**：§4.5 表的 14 行逐值（`(0,5)→20`、`(3,3)→33`、`(25,5)→15`、`(55,5)→9`、`(95,5)→1`、`(96,5)→1`、`(90,30)→1`、`(85,17)→1`、`(0,3)→34`、`(0,6)→17`、`(0,17)→6`、`(0,30)→4`、`(0,0)→null`、`(100,5)→0`）；预览与 HUD 同源同值（同 `entropy` 同 `delta`） | 运行期 |
| **S8-A06** | **失真抽取**：MVP（`scope == MVP`）恒 `SELF_HURT{amount 8, ms 0}`（**不调** `pickDistortKind`）；1.0 `runSeed 20261223` 前 6 次 = `[TURBULENCE, ENEMY_BUFF, DISORDER, TURBULENCE, ENEMY_BUFF, SELF_HURT]`（`DISTORT_NO_REPEAT = true`）/ `[TURBULENCE, TURBULENCE, DISORDER, TURBULENCE, TURBULENCE, SELF_HURT]`（关掉）；同 `runSeed` 复现；换 `runSeed` 换序列 | 运行期 |
| **S8-A07** | **失真结算交接**：触发 → `distortCount +1`、`lastDistortKind` 写入、`entropy == 0`、`entropyLog` 该行 `after == 0`、`DISTORT_TRIGGER` 恰 1 条（MVP 另有 `DISTORT_END` 1 条）；S8 源码**无** `hp` / `damage` / `applyHit` 字样（静态：**S8 不碰 HP**） | 运行期 + 静态 |
| **S8-A08** | **虚性种子派生**：`virtualSeedFor(20261223, A) == 2287170060`、`(…, B) == 4038475290`；`runSeed == 0 → 0`；派生值**不落 0**（`mix32` 结果为 0 的夹具 → 返 1）；同 `runSeed` 复现；A ≠ B；`beginRun(runSeed 0)` → `voidSeed = {0, 0}` | 运行期 |
| **S8-A09** | **因子逐值**：`seed 1 → [669,1237,1133,1054,1317,1321]`；`2287170060 → [619,1338,1069,885,1189,874,1400,1077]`（seg6 == **1400**）；`4038475290 → [1322,615,662,1035,1252,653,1140,1002]`；`1029 → 600`（seg0）；`1165 → 1400`（seg0）；`seed 0 → 1000`（任意 seg）；**前缀稳定**：`seed 1` 的 0..2 == `[669,1237,1133]`（与 0..5 同）；`segIdx < 0` → `assert` | 运行期 |
| **S8-A10** | **统计与确定性**：120000 样本（`seed 1..20000` × `seg 0..5`）→ 均值 **1000.10**（断言 `abs(mean − 1000) ≤ 5`）、min **600**、max **1400**、`600` 出现 **144** 次、`1400` 出现 **132** 次（预期 ≈ 149.8，容差 4σ）；S8 源码**无** `rand(`、`time(`、`hash(`、`float`、`\d+\.\d+`（浮点字面量） | 运行期 + 静态 |
| **S8-A11** | **虚显只读 + 全虚自洽**：`visVoid ⇔ (chargeModPct == −30)`（逐例：Ex7/8/9/10/14/W7/VD/VO/STV true；Ex1 false）；**VO（全虚）**→ `visVoid true`、`entropyDelta 30`、`lawCount 0`、`lawNotPresent = true`（回显）→ S2 的 `warnings[]` 里**有** `INFO_LAW_NOT_PRESENT`（**由 S2 产生；S8 的 `warnings` 入参原样不动**）；W7 → 同（`N = 2`、`picked = [水]`、`lawCount 0`、info 在）；S8 源码无 `A[5]` / `× 5 * T` 判定式 | 运行期 + 静态 |
| **S8-A12** | **`N` 与 S2 一致（1.0 复算作对照）**：`N` 复算 == S5 `trace.void.args[2]` 逐例（Ex7 **1**、Ex8 **2**、Ex9 **6**、Ex10 **1**、Ex14 **1**、W7 **2**、VD **5**、STV **1**；**VO（全虚）：内部复算 `N = 11` 仍成立，但 S2 v0.5（R-14）把 `args[2]` 兜底为 `"—"` → 该例按 `args[2] == "—"` 与 `lawCount == 0` 断言**）；`lawCount ≤ min(N, sameAttrCount)` 对全部夹具成立（Ex9 → `min(6,3)=3`、VO → `min(11,0)=0`）；`虚主 ⇒ lawCount == sameAttrCount`（`fullHex` 例外 → 5）；**S8 不产出 `N`**（只 `assert`） | 运行期 |
| **S8-A13** | **逆法栈**：`LAW_STACK_ORDER == [LAW_WOOD, LAW_WATER, LAW_METAL, LAW_EARTH, LAW_FIRE]`；Ex8（1.0）→ `expandedLaws == [LAW_WATER, LAW_FIRE]`、`lawCount 2`；`FULL_HEX` → `expandedLaws == LAW_STACK_ORDER`（5 条）、`lawCount 5`；`len(set(expandedLaws)) == lawCount`；MVP → `expandedLaws == picked`（0/1 条）；S8 不构造 `Warning`、不 emit `INFO_LAW_NOT_PRESENT`（`warnings` 的源唯一是 S2） | 运行期 |
| **S8-A14** | **镇（1.0）与 MVP 边界**：`scope == MVP` → 即使 `segments[]` 含 `MOD_QUENCH`，`vent ≡ 0`（不读）；1.0：`quenchCount 1 → −20`、`2 → −40`、`4 → −60`（cap 3）；**D-2 顺序**：`96 + 5` 含镇 → `80`（不是 81），无失真；`96 + 17` 含镇 → `80`；不带镇 同两输入 → 失真 → `0` | 运行期 |
| **S8-A15** | **幂等 / 重放 / 存读档**：同 `castId` 第二次 `ENTROPY_ADD` → no-op（`entropy` 不变、`entropyLog` 长度不变、无事件）；`replay(S0, 事件流)` 终态与首次执行**逐字段相等**（含 `entropyLog` / `distortLog` / `seq`）；`seq` 单调 +1；`restoreRun(serializeRun(S))` 后 `distortInRuns` 与 `virtualFactorPpm` 逐值同，`entropy` / `distortCount` / `lastDistortKind` / `voidSeed` 原值 | 运行期 |
| **S8-A16** | **文本 / 警告 / 预算**：`S8_KEY_SET` **4 键** zh / en 齐备、无空串、无未替换 `{0}`；`zh ≤ 16 字` / `en ≤ 40 字符`；与 `S5_KEY_SET` / `S6_KEY_SET` / `S7_KEY_SET` **不相交**；串内无数字字面量；`template.distort.*` 不进 `fxEvent`；**0 个新增 `WARN_*`**（`grep` 断言）；每 cast `fx ≤ 3` / `sfx ≤ 1` | 静态（构建期 lint） |

### 8.2 可执行用例（**18 组**：`操作序列` → `预期执行结果` → `预期事件 / UI 反馈`）

> 记号：`BEGIN(seed)` = `beginRun`；`ADD(castId, delta)` = `onEntropyAdd`；`RC()` = `onRoomClear`；`LS()` = `onLayerStart`；`DIR(delta)` = `distortInRuns(S, delta)`；`VF(seed, i)` = `virtualFactorPpm`。

| # | 操作序列 | 预期执行结果（关键字段逐值） | 预期事件 / UI 反馈 |
|---|---|---|---|
| **P01** | `BEGIN(20261223)`，`scope V1`，`lineIds [A, B]` | `entropy 0`；`voidSeed = {A: 2287170060, B: 4038475290}`；`distortCount 0`；`seq 0`；`phase IN_ROOM`；`entropyLog []` | 无事件 |
| **P02** | `ADD(1, Ex7: 3)` | `entropy 3`；`entropyLog` 1 行 `{src CAST_ADD, delta 3, before 0, after 3, clamped false}`；`DIR(3) = 33`；`DIR(0) = null` | `ENTROPY_CHANGED{3, 0, 3}`；`fx.entropy.add`；预览第三行 `再 33 次失真`（S6 模板）；HUD 熵条 3 |
| **P03** | `ADD(c, 5)` **连 20 次**（W7 `delta 5`） | 第 1–19 次 → `5,10,…,95`（`DIR(5)` 逐次 20→…→1）；**第 20 次** → `after1 100` → 失真 → `entropy 0`、`distortCount 1`、`lastDistortKind SELF_HURT`；`distortLog` 1 行 `{SELF_HURT, 8, 0, 100}` | 第 20 次：`ENTROPY_CHANGED{100…}` + `DISTORT_TRIGGER{SELF_HURT, 8, 0}` + `DISTORT_END` + `fx.entropy.distort` + `sfx.entropy.distort`；HUD `template.distort.selfhurt {0}=8` |
| **P04** | 边界：`ADD(1, 99)` → `ADD(2, 1)`；另 `ADD(1, 96)` → `ADD(2, 17)`；另 `ADD(1, 40)` → `ADD(2, 0)` | ① `99 → 100 → 失真 → 0`；② `96 → 100`（`clamped true`）→ 失真 → `0`（溢出丢，**非 13**）；③ `40 → 40`（**无变化**：`delta 0` 无 log、无事件） | ①② 各 1 次 `DISTORT_TRIGGER`；③ 无事件 |
| **P05** | `ADD(1, 30)` → `RC()` → `LS()` → `RC()` | `30 → 18`（`ROOM_CLEAR`）→ `0`（`LAYER_START`，clamp）→ 0 时 `RC()` **无 log、无事件** | 2 条 `ENTROPY_VENT`（`ROOM_CLEAR` 12 / `LAYER_START` 18）+ 2 条 `fx.entropy.vent`；HUD 熵条 30→18→0 |
| **P06** | `ADD(c, 17)` **连 6 次**（Ex9） | `17,34,51,68,85`；第 5 次后 `DIR(17) = 1`；**第 6 次** → `102 → 100` → 失真 → `0`、`distortCount 1` | 同 P03 的事件形状；「≈6 次施放会失真」与 CN-002 §7 Ex9 注一致 |
| **P07** | `ADD(c, 30)` **连 4 次**（全虚 VO） | `30,60,90`；`DIR(30) = 1`（在 90）；**第 4 次** → `120 → 100` → 失真 → `0`；`visVoid true`；`lawCount 0`；`lawNotPresent true` | 4 次 `ENTROPY_CHANGED`；第 4 次 `DISTORT_TRIGGER`；`INFO_LAW_NOT_PRESENT` **由 S2 给出**（S6 渲染 `逆法未现`，中性 info，不占红/黄） |
| **P08** | `DIR` 表：`(0,5) (3,3) (25,5) (55,5) (95,5) (96,5) (90,30) (85,17) (0,3) (0,6) (0,17) (0,30) (0,0) (100,5)` | `20 / 33 / 15 / 9 / 1 / 1 / 1 / 1 / 34 / 17 / 6 / 4 / null / 0`（逐值） | `null` → S6 显 `—`（不显 `0`、不显 `∞`） |
| **P09** | `virtualSeedFor(20261223, A/B)`；`virtualSeedFor(0, A/B)`；`virtualSeedFor(20261223, A)` 再算一次 | `2287170060 / 4038475290`；`0 / 0`；复算同值；A ≠ B | 无事件 |
| **P10** | `VF(1, 0..5)`；`VF(2287170060, 0..7)`；`VF(4038475290, 0..7)`；`VF(1029, 0..2)`；`VF(1165, 0..2)`；`VF(0, 任意)` | `[669,1237,1133,1054,1317,1321]`；`[619,1338,1069,885,1189,874,1400,1077]`；`[1322,615,662,1035,1252,653,1140,1002]`；`[600,852,851]`；`[1400,1022,720]`；`1000` | 无事件（纯函数） |
| **P11** | `buildLawRuntime(W7, scope MVP)` 与 `(Ex7, scope MVP)` | W7 → `picked []`、`expandedLaws []`、`lawCount 0`、`lawNotPresent true`、`N 2`；Ex7 → `picked [LAW_FIRE]`、`expandedLaws [LAW_FIRE]`、`lawCount 1`、`N 1`、`entropyDelta 3` | 无（S8 不发 `fx.law.*`；`LAW_FIRE` 的执行在 S7 §4.7） |
| **P12** | 1.0：`buildLawRuntime(Ex8, scope V1)` | `picked = [LAW_FIRE, LAW_WATER]`（S2 原序：火 41.9 → 水 18.6）；`expandedLaws = [LAW_WATER, LAW_FIRE]`（**栈序**：凝滞在逆燃前）；`lawCount 2`；`N 2`；`fullHex false` | `VOID_LAW_ACTIVE{expandedLaws, lawCount 2}`（1.0） |
| **P13** | 1.0 夹具：`fullHex true`（虚主 + 五基础全同显，`picked [FULL_HEX]`） | `expandedLaws = [LAW_WOOD, LAW_WATER, LAW_METAL, LAW_EARTH, LAW_FIRE]`；`lawCount 5`；`len(set) == 5`；`N == 5`；`assert lawCount <= min(5, 5)` 过 | `VOID_LAW_ACTIVE{lawCount 5, fullHex true}` |
| **P14** | 1.0：`ADD(1, 96+5)` 含 `MOD_QUENCH`×1 → `ADD(1, 96)` 无镇 → 同输入；MVP 同输入含镇 | 1.0 含镇：`100 → 80`（`ENTROPY_VENT{QUENCH, 20}`）、**无失真**；1.0 无镇：`100` → 失真 → `0`；MVP 含镇：**忽略**（`vent 0`）→ 失真 → `0` | 1.0 含镇：`ENTROPY_CHANGED{after 80}` + `ENTROPY_VENT{QUENCH, 20}` + `fx.entropy.vent`；无 `DISTORT_*` |
| **P15** | `onOverload(S, {castId, lineId, totalCost 12, stunMs 1200})` | `overloadCount 1`；`entropy` 不变；`entropyLog` **不增行**；无 `VoidEvent` | 无（`OVERLOAD_EVENT` 只入遥测） |
| **P16** | `ADD(7, 5)` 两次（同 `castId 7`）；`replay(S0, 流)` | 第 2 次 → no-op（`entropy` 5 不变、`entropyLog` 1 行）；`replay` 终态 == 在线跑完的终态（`entropy` / `distortCount` / `seq` / 两本 log 逐字段） | 无 |
| **P17** | `S = serializeRun(S)` → `restoreRun(S)` → 比 `DIR` 与 `VF` | `entropy` / `distortCount` / `lastDistortKind` / `voidSeed` / `seq` 原值；`DIR(5)` 同值；`VF(2287170060, 6) == 1400` 同值 | 无 |
| **P18** | 文本 / 预算 lint（构建期） | `S8_KEY_SET` 4 键：zh / en 齐备；zh ≤ 16 字 / en ≤ 40 字符；与 S5 / S6 / S7 键集无交集；串内无数字字面量；0 个 `WARN_*`；每 cast `fx ≤ 3` / `sfx ≤ 1` | lint 0 err；`S8_KEY_SET` 计数 == 4 |

### 8.3 占位数值清单（**S14 锚点表入口，11 项**）

| # | 占位 | 当前值 | 量纲 | 归属 / 可替换方式 |
|---|---|---|---|---|
| 1 | `ENTROPY_ROOM_CLEAR` | 12 | 熵 | 节奏（CN-002 §4.4 `[占位]`）；改它只改泄熵量 |
| 2 | `ENTROPY_LAYER_START` | 20 | 熵 | 同上 |
| 3 | `DISTORT_SELF_DMG_PCT_MVP` | 8 | % | 量级（CN-002 §13.1）；MVP 唯一种 |
| 4 | `DISTORT_SELF_DMG_PCT_V1` | 15 | % | 量级（CN-002 §4.4）；1.0 |
| 5 | `DISTORT_DISORDER_MS` | 3000 | ms | 时长（CN-002 §4.4） |
| 6 | `DISTORT_TURBULENCE_MS` | 3000 | ms | 时长 |
| 7 | `DISTORT_ENEMY_BUFF_MS` | 5000 | ms | 时长 |
| 8 | `QUENCH_VENT` | 20 | 熵 | 量级（S4 `{entropyRelief}` 留白 → S8 定）；1.0 |
| 9 | `VIRTUAL_FACTOR_MIN_PPM` / `MAX` | 600 / 1400 | ‰ | 量级核（CN-002 §4.4「0.6–1.4」已定；`SPAN = 801` 随之） |
| 10 | 1.0 策略项：`DISTORT_NO_REPEAT` / `QUENCH_STACK_CAP` | true / 3 | bool / 枚 | 抽取不连续重复；多枚镇的泄熵上限（加算） |
| 11 | `DISTORT_SELF_DMG_BASIS` | `MAX_HP_PCT` | 枚举 | **已回填（S9 v0.1 / CN-002 v2.5 §4.4）**：基数 = 最大生命、`LETHAL = false`、护体先吸收（C-6 已关闭）；仍列 S14 锚点表作标定项，不再属未定缺口 |

> 其余常量（`ENTROPY_MAX 100` 是规则；混洗乘数 / 盐 / 环形上限 / `VIRTUAL_FACTOR_SPAN` / `DISTORT_KIND_COUNT` / `DISTORT_TABLE_MVP_ONLY`）属**工程确定性常量或规则导出量**，**不交** S14 锚点表；改乘数/盐 = 改序列 → 须走 S14 diff 并全表重算（S8-A09 的夹具会 fail 提醒）。
> S5 §4.7.5 的逆法量级（1.2 s / 0.50 SU / 1.00 / 1.0 / 1.5 s）**不在本表**（S8 不改 S5 的数）。

### 8.4 穷举 / CI 断言（交 S14）

| # | 穷举 | 期望 |
|---|---|---|
| **X1** | 全部合法线（S1 校验通过）→ 取 S2 的 `ext.entropyDelta` 与 `casting.chargeModPct` | `delta ∈ [0, 30]`；`delta > 0 ⇔ chargeModPct == −30`；`delta == ceil(30·A虚/T)`（**S2 的**，S8 只读不重算） |
| **X2** | 随机 10⁵ 步（`ADD` / `RC` / `LS` / `OVERLOAD` / `DISTORT_END` 混合；`delta ∈ {0,3,5,6,15,17,30}`） | 不变量：`entropy ∈ [0,100]`；每次达到 100 恰 1 次失真 + 归 0；`distortCount` 单调；`seq` 单调 +1；`seenCastIds` 不重复生效；`replay` byte-equal |
| **X3** | 全部 `(seed 1..20000) × (seg 0..5)` = 120000 点 | 因子 ∈ [600,1400]；均值 **1000.10**（`abs(Δ) ≤ 5`）；端点 600 / 1400 各可达（144 / 132 次）；`seed ⊕ seg` 无异常聚集（`[占位]`） |
| **X4** | 全部 `runSeed`（`0` + 随机 10⁴ 个 int32） | `virtualSeedFor`：0 → 0；非 0 → A、B 均 ≠ 0 且 A ≠ B；同 seed 复现；`virtualFactorPpm` 对 A/B 的 12 段前缀无常数段（`[占位]`） |
| **X5** | 1.0 逆法组合穷举（`picked` 1..5 条 × 同显数 0..5 × `fullHex ∈ {false,true}`） | `lawCount ≤ min(N, sameAttrCount)`；`len(set(expandedLaws)) == lawCount`；`expandedLaws` 是 `LAW_STACK_ORDER` 的子序列（保序）；`fullHex ⇔ lawCount == 5`；`picked == [] && visVoid` → `lawNotPresent == true` |

> **X5 的两条口径注（2026-12-31 由 `code/rule_kernel/s8_verify.py` 穷举实证后登记，见附录 C-9 / C-10）**：① `fullHex ⇔ lawCount == 5` 只在**可达组合**成立——`fullHex` 的前提是「同显 = 5 且 `N ≥ 5`」，纯组合域里 `picked` 5 条而 `fullHex == false` 的构造在 22 万条真实线里**实测 0 例**（不可达）；② `expandedLaws` 的取值按 **§4.2.3**（`fullHex → LAW_STACK_ORDER`；否则 `[l in ORDER : l ∈ picked]`），**不按 §5.8 伪代码第 10–11 行**的 `picked + ORDER` 相加写法（那写法在 `picked` 非空且 `fullHex` 时会把 `picked` 排到栈序前面，破坏保序）。

### 8.5 文本 lint（`S8_KEY_SET`，4 键）

| 检查 | 规则 |
|---|---|
| 闭合 | 4 键 zh / en 齐备、无空串、无未替换 `{0}` |
| 长度 | `zh ≤ 16 字` / `en ≤ 40 字符`（`[占位]`；HUD 一行，比 S7 的 18 / 44 更紧） |
| 互斥 | `S8_KEY_SET ∩ S5_KEY_SET = ∅`、`∩ S6_KEY_SET = ∅`、`∩ S7_KEY_SET = ∅`；`template.distort.*` 前缀专属 S8 |
| 不复用别人的键 | 熵读数走 S5 `template.hud.entropy`；「再 N 次」走 S6 `template.hud.distort`；`N` / 逆法名 / 熵 的判定说明走 S5 `template.trace.void` —— **S8 不另建** |
| 无数字 | 串内**不得**出现数字字面量（`8` / `15` / `3.0` 等）；数值一律经 `{0}` |
| 禁用词 | 建筑 / 地点专名不得出现（S5 §2.4） |

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.2** | 2026-12-24 | **用户 2026-12-24 九项裁定的口径回写（不改规则 / 数值 / 断言 / 用例）**：① **关闭附录 C 的 C-2 / C-6 / C-7** —— C-2 → S14 v0.2 §3.4 锚点注 ③ `anchor.fullvoidcd` 已落（全虚 `finalCooldownMs` 随 `totalCost`：9 念 1575 / 12 念 2700）；C-6 → S9 v0.1 定 `DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` + `DISTORT_SELF_DMG_LETHAL = false` + 护体先吸收，CN-002 v2.5 §4.4 已回写；C-7 → CN-002 v2.5 §4.4 已写「Boss 房清空也 −12」+「`RUN_END` 后无 `LAYER_START`」，且局结构按读法 A（3 层 ×〔4 房 + 独立 Boss 房〕）；② §4.4 失真执行表 `SELF_HURT` 行、§4.4.7 1.0 失真表 `SELF_HURT` 行、§8.3 第 11 项三处「基数未定」→ **已定**；③ 上游版本对齐 **CN-002 v2.5 / S9 v0.1 / S14 v0.2 / ART-001 v0.9**，并把 §4.4 的「玩家生命回复（清房 5% / 层起 20%）与 熵泄（−12 / −20）分开写清」按 CN-002 v2.5 标为两套独立通道；④ `S8_KEY_SET` 4 键、16 断言、18 用例、11 占位、5 穷举均不变 |
| **v0.3** | 2026-12-31 | **只登记不改规则 / 数值 / 断言 / 用例**：`code/rule_kernel/s8_verify.py` 把 §8.4 X1–X5 全部落成可跑的真断言（X1 22 万线取 S2 的 `entropyDelta`/`chargeModPct`；X2 10 万步混合事件状态机；X3 12 万点因子统计；X4 `virtualSeedFor` + 夹具逐值；X5 可达组合 459 组 + 22 万线反向核对），副产物登记两条口径缺口：**C-9**（§5.8 伪代码 `picked + ORDER` 写法会破坏 §4.2.3 的保序，实现取 §4.2.3）、**C-10**（X5 的 `fullHex ⇔ lawCount==5` 只在可达域成立）；§8.4 X5 后加口径注 |
| **v0.3.1** | 2026-12-31 | **D4① 授权回修（只改文字/伪代码，不动规则 / 数值 / 断言 / 用例）**：① **关闭附录 C 的 C-9** —— §5.8 第 10–11 行 `expandedLaws` 由「`[l for l in ORDER if l in picked]` + `(fullHex ? ORDER : [])` 再 `dedup`」改为**单一分支** `fullHex ? LAW_STACK_ORDER : [l for l in LAW_STACK_ORDER if l in picked]`，与 §4.2.3（保序子序列 / `fullHex → ORDER`）逐字一致；原写法在 `picked` 非空且 `fullHex` 时得 `[picked…, ORDER…]`，实测 52 组组合违反 X5 保序判据（`s8_verify.py` 参考实现一直取 §4.2.3）；② §5.8 后的两条说明同步改写（原「第 10 行 / `dedup` 后仍 5 条」表述作废，新增「拼接 + `dedup` 废止」条）；③ 不改任何常量、断言与用例 |
| **v0.1.1** | 2026-12-23 | **跟随 T25 回修（不改规则 / 数值 / 用例）**：① **S8-A12** 的 VO 例改为「内部复算 `N = 11` 成立，但按 S2 v0.5 R-14 的 `trace.void.args[2] == "—"` 断言」；§3 上游对齐表的 `N` 行与 §4.1 夹具表 VO 行同步加注；② **附录 C 关闭 4 条**：C-1（S5 v0.3 改 4 处并关 S5 C-4）、C-3（S2 v0.5 新增 `V1_AVAILABLE_LAWS`）、C-5（S4 v0.3 `MOD_QUENCH.params = {entropyRelief: 20}` + `QUENCH_STACK_CAP = 3`）、C-8（S2 v0.5 `ext.virtualSeed` 注改 per-line / 0 = 中性）；C-7 标「已登记到 CN-002 v2.4 §4.4」；③ 附录 D 注：S6 v0.2 的 `formatSec` 已改为同式（与 S7 `formatSec7` 同串）→ 两侧 `{0}` 可互换；④ 上游版本对齐（CN-002 v2.4 / S2 v0.5 / S4 v0.3 / S5 v0.3 / S6 v0.2 / S7 v0.2） |
| **v0.1** | 2026-12-23 | **首版**（T24）：§1 职责边界与入参三对（R1–R3）· §2 目标与体验映射（P1–P6 / 6 目标 / MVP·1.0 分层 / 口径与禁用词）· §3 数据契约（`RunState` / `EntropyState` / `DistortState` / `VoidLawRuntime` / `VoidEvent` / 上游对齐表 / `fxEvent`·`sfxEvent` / 枚举 / 常量表）· §4 规则（虚显与 N 只读 §4.1 · 逆法栈（1.0）与叠加 §4.2 · 熵累计·泄熵·归零 §4.3 · 失真 §4.4 · `distortInRuns` §4.5 · 虚性种子算法 §4.6 · 镇 §4.7 · 事件与反馈 §4.8 · 状态机 §4.9 · 可访问性 §4.10）· §5 算法（`beginRun`·`virtualSeedFor`·`mix32`·`virtualFactorPpm`·`onEntropyAdd`·`distort`·`distortInRuns`·`onRoomClear`/`onLayerStart`·`buildLawRuntime`·`onOverload`/`replay`·`serializeRun`）· §6 边界 B-01..B-19 · §7 接口（输入/输出/不变量 I1–I12/性能/与上游下游接口/调用时序）· §8 验收（**16 断言** + **18 用例** + **11 占位** + **5 穷举** + 文本 lint）· 附录 B（CN-002 对照 15 行 + D-1..D-9）· 附录 C 缺口 C-1..C-8 · 附录 D `S8_KEY_SET` 4 键 |

---

## 附录 B · 与 CN-002 v2.4 的条款对照

| CN-002 条 | 内容 | S8 落点 | 一致性 |
|---|---|---|---|
| §4.4 虚 | 虚 = 「让规则失效或翻转」的开关；虚显 = 有虚爻且有效占比 ≥5% | §4.1.1（只读 `chargeModPct == −30`） | 一致（S8 不判，只读 S2） |
| §4.4 五逆法 + 全逆·六合 | 逆燃 / 凝滞 / 折锋 / 瞬生 / 崩解 + 5 条全开 | §4.1.2（条数只读）/ §4.2（**1.0 栈序与展开**；帧级在 S7） | 一致（量级读 S5 §4.7.5，不新增数值） |
| §4.4 反数值 | 每段 0.6–1.4 倍、**由本线虚性种子决定序列**、期望 1.0、不高于非虚 | §4.6（`virtualFactorPpm` 600..1400；均值 1000） | 一致（实测均值 1000.10，S8-A10） |
| §4.4 反冷却 | 该线充能 −30% | 只读 `casting.chargeModPct`（**S2 独占**） | 边界清楚（S8 不产出） |
| §4.4 逆法条数 | `N = 1 + ⌊p虚 ÷ 10%⌋`，上限 = 同显基础数；取哪几条 = E 降序前 N | §4.1.2 / §4.1.3（只读 S2 的 `inverseLaws[]`；`N` 只读 S5 `trace.void`） | 一致（S2 §4.7 已算，S8 只校验） |
| §4.4 MVP 逆法 | 只 1 条逆燃；同显不含火 → 「逆法未现」（不报警、不称截断）；熵照计 | §4.2.2 / §4.3.1（`lawCount 0` 不影响 `entropyDelta`） | 一致 |
| §4.4 代价：熵 | 初始 0、上限 100；每次施放含虚的线 `+= ceil(p虚 × 30)` | §4.3.1（**只累加**；公式在 S2 §4.7） | 一致 |
| §4.4 泄熵 | 每清 1 间房 `−12`；每层开始 `−20`（`[占位]`） | §4.3.2 / §5.7 | 一致（`[占位]`，§8.3 第 1–2 项） |
| §4.4 失真 | 熵达 100 → 从表随机 1 条（**种子决定**）：自伤 15% / 某段乱序 3 s / 全屏乱流 3 s / 敌增益 5 s → 然后熵归 0 | §4.4.2（`mix32(runSeed ^ (n+1)×K) mod 4`）/ §4.4.7（4 行表） | 一致（「种子决定」= §4.4.2；执行在 S9/S10） |
| §4.4 熵条 | 全程可见 + 「再 N 次施放将失真」 | §4.5（`distortInRuns`）/ §4.8（`fx.entropy.add`） | 一致（读数由 S6 / HUD 渲染） |
| §13.1 MVP 简化 | 熵 只 累计 + 满 100 → **1 种失真 = 自伤 8%** | §2.3 / §4.4.2 / §4.4.7 | 一致（MVP 恒 `SELF_HURT{8, 0}`） |
| §9.4 秘传 | 修饰「**镇**」（1.0，消耗念，**泄熵**） | §4.7（`QUENCH_VENT 20`；**MVP 不实现**，S1 `E-09` 拦） | 一致（`cost` 归 S1/S4，S8 不碰） |
| §9.5 篆码 / 种子 | 码含「虚性种子」；同 run seed 下 虚性可复现 | §4.6.1（`virtualSeedFor`）/ §7.5 D-7 | 一致（S12 编码，S8 派生） |
| §6.6 冷却 | `chargeModPct` / `finalCooldownMs` 由 S2 独占产出 | 只读（§4.1.1）；S8 不改冷却 | 边界清楚 |
| §7 Ex9 | 「熵 +17/次 → ≈6 次施放会失真」 | §4.3.6（`ceil(100/17) = 6`） | 一致 |

**S8 的 9 条自定决策（D-1..D-9；均为「GDD 内口径」，不动上游）**

| # | 决策 | 落点 |
|---|---|---|
| **D-1** | **熵是 run 级一条**（A/B 两线共用同一条熵）；**`voidSeed` 是每线一支**（对应篆码「每线含虚性种子」） | §3.1 / B-11 |
| **D-2** | **镇的运算序**：加 → 夹紧 100 → 泄 → **再判 100**（`96+5` 含镇 → `80`，不是 81） | §4.3.3 / §4.7.3 |
| **D-3** | **MVP 保留 房/层 泄熵**（−12 / −20）：CN-002 §4.4 是通用规则，§13.1 只简化「失真表 1 种」 | §2.3 / §4.3.2 |
| **D-4** | **溢出丢弃**（不结转）：`96 + 17 → 100 → 失真 → 0`（不是 13） | §4.3.3 / B-02 |
| **D-5** | **`virtualFactorPpm` = `600 + mix32(seed·K1 + (segIdx+1)·K2) mod 801`**：闭区间 801 值 → 均值**恰** 1000；前缀稳定；无缓存 | §4.6.2 |
| **D-6** | **失真抽取** = `mix32(runSeed ^ ((n+1)·K)) mod 4` + `DISTORT_NO_REPEAT`（默认 true） | §4.4.2 |
| **D-7** | **`distortInRuns` 采纳 S6 C-3 的提议式** `ceil((100 − e)/d)`，加除零守卫（`d ≤ 0 → null`）与 `rem ≤ 0 → 0` | §4.5 |
| **D-8** | **1.0 逆法栈序 = 管线序** `WOOD → WATER → METAL → EARTH → FIRE`（**逆燃最后**）；`FULL_HEX` 展开 5 条 | §4.2.3 |
| **D-9** | **幂等键 = `castId`**（`seenCastIds` 环形 128）；**重放以 `seq` 为准** | §4.3.4 / §5.9 |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 发现 | 位置（上游） | 影响 | S8 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | **全虚 `虚显` 自相矛盾（S5 错）**：S5 v0.2 有 **4 处**按「全虚 `虚显 == false`」写——① §4.7.5 末注「全虚（`VOID_ONLY`）：`inverseLaws == []` 且 `虚显 == false` → 不渲染逆法印、**也不出** `INFO_LAW_NOT_PRESENT`」；② §4.2 表行「全虚 `VOID_ONLY` → 无术式、无逆法（§4.7.5 末行）」的读法；③ §5.7 `textLint()` 第 6 行「`虚显 == false` 且 `inverseLaws == []`（**含全虚**、无虚线）→ 无逆法印、**无** `INFO_LAW_NOT_PRESENT`」；④ §5.7 第 10 行「全虚：条目 0 … 名 `势·无相·妄`」（该行本身不错，但它引的是 §4.7.5 末注）。而 **S2** §4.4 / §4.9 / §5.8 行 6 / §6-#8 与 §8.3-VO：`A[虚] == T` → `A[虚]×100 ≥ 5·T` 成立 → `虚显 == true` → `chargeModPct −30`、`entropyDelta 30`、**会出** `INFO_LAW_NOT_PRESENT` | GDD-S5 v0.2 §4.7.5 末注 / §4.2 / §5.7 两行（vs GDD-S2 §4.4·§4.9·§5.8·§6-#8） | 全虚 的 冷却 / 熵 / info 三处口径打架（1575 或 2250、30 或 0、出不出 info） | **〔v0.1.1：S5 v0.3 已改 4 处并关 S5 C-4 → 关闭〕** **主理人 2026-12-23 已定向：全虚 `虚显 = true`（S2 为唯一判定源）** → S8 依 S2：`visVoid true`、`delta 30`、`lawCount 0`、`lawNotPresent true`（回显）、**info 由 S2 emit**（P07 锁定；S6 已按 S2 渲染） | **S5 v0.3 改上列 4 处**（§4.7.5 末注 → 「全虚 `虚显 == true`（S2 §4.9）：`chargeModPct −30`、`entropyDelta 30`、`inverseLaws == []` → `INFO_LAW_NOT_PRESENT` 由 S2 §5.8 emit」）并关 S5 C-4；**S2 不动** |
| **C-2** | **全虚 的冷却数字易误算**：`[虚3][虚3][虚2][虚1]`（S2 §8.3-VO，`totalCost 9`）→ `2250 × (100−30) div 100 =` **1575**（**不过载**）；**2700 只在 `totalCost 12` 的全虚线**出现（`[虚3]×4` → `3000 × (100−30+20) div 100 = 2700`） | GDD-S2 §4.9 / §8.2 VO 行；GDD-S7 §4.10 | 若把「全虚 = 2700」写进任何断言，会与 S2 / S7 的 1575 打架 | **〔v0.2：S14 v0.2 §3.4 锚点注 ③ `anchor.fullvoidcd` 已落（1575 / 2700 双行）→ 关闭〕** S8 **不产出** 冷却（只读 `chargeModPct`）；引用时照 S2 逐值：**9 念 → 1575 / 12 念 → 2700**；请 S7 与 S14 用同一读法 | 已关闭（S14 v0.2）；S2 / S7 不必改 |
| **C-3** | **1.0 的 `availableLaws` 无常量名**：S2 §3.4 只给 `MVP_AVAILABLE_LAWS = [LAW_FIRE]`（并注「1.0 = 5 条」）；1.0 的集合只能从 S2 §3.5 的 6 行表推 | GDD-S2 §3.4 / §3.5 / §4.7（`ctx.availableLaws`） | S8 判 `scope` 时只能按「`scope == V1 → §3.5 全 6 行`」推 | **〔v0.1.1：S2 v0.5 已补 `V1_AVAILABLE_LAWS`（5 条 + 注「`LAW_FULL_HEX` 不是第 6 条 law」）→ 关闭；S8 改读该常量〕** S8 依 **S2 §3.5 表**：`V1 → {LAW_FIRE, LAW_WATER, LAW_METAL, LAW_WOOD, LAW_EARTH, FULL_HEX}`；**不定义第二份常量**（只读 ctx） | 建议 **S2 v0.5** 补 `V1_AVAILABLE_LAWS`（6 值）常量，S8 改读；非阻塞 |
| **C-4** | **`OVERLOAD_EVENT` 是否加熵**：S7 §4.11 把 `OVERLOAD_EVENT` 抄给了 S8（并注「1.0 的『过载相关』规则」），但 CN-002 §4.4 与 S2 §4.7 的熵**只由含虚的线**决定，未提过载 | GDD-S7 §4.11；CN-002 §4.4；GDD-S2 §4.7 | 若 1.0 想「过载也加熵」→ 会让非虚线也涨熵（与「代价只来自虚」的叙事冲突） | S8 定：**不加熵**（`OVERLOAD_EVENT` 只 `overloadCount += 1`，不写 `entropyLog`、不发 `VoidEvent`）；B-15 / P15 锁定 | 若要加 → 需 **CN-002 §4.4 + S2** 先定式；S8 不擅自加 |
| **C-5** | **「镇」的两个数值留白**：S4 §3.3 给 `MOD_QUENCH` 的 `params = {entropyRelief: [占位]}`、`cost = [占位]`（建议 1）；**多枚 `镇` 的叠法** S4 未写 | GDD-S4 §3.3 / §7 | 泄熵量无 owner；多枚时未定 | **〔v0.1.1：S4 v0.3 已落 `MOD_QUENCH.params = {entropyRelief: 20}`（`[占位·待 S14]`）+ `QUENCH_STACK_CAP = 3`（1.0；MVP 不含）→ 关闭〕** S8 补 `entropyRelief`：**`QUENCH_VENT = 20`**；多枚 **加算、`QUENCH_STACK_CAP = 3`**；`cost` 仍归 S1/S4（S8 不读 `modifierCost`） | 建议 **S4 v0.3** 把 `{entropyRelief}` 写 20 或引用 GDD-S8 §4.7；并在 §3.3 注「多枚 加算、上限 3」 |
| **C-6** | **失真 自伤的「基数」与吸收**：CN-002 §4.4「自伤 15%」/§13.1「自伤 8%」未说基数（最大生命 vs 当前生命），也没说 护体 / 无敌帧 是否吸收 | CN-002 §4.4 / §13.1；GDD-S7 §4.10（`overloadStunMs` 的硬直，与自伤无关） | 8% 的绝对点数差数倍；能不能被护体吃掉决定「崩解」的强度 | **〔v0.2：S9 v0.1 定 `DISTORT_SELF_DMG_BASIS = MAX_HP_PCT` / `DISTORT_SELF_DMG_LETHAL = false` / 护体先吸收（`want = max(1, hpMax × amountPct div 100)`、`newHp = max(1, hp − want)`），CN-002 v2.5 §4.4 已回写「基数 = 最大生命、不致死、护体先吸收、结算归 S9」→ 关闭〕** S8 **只传百分比**（`DISTORT_TRIGGER.amount = 8 / 15`，`ms 0`），**不传点数**；`IFRAME_MS = 0`、无恢复道具（CN-002 v2.5 / S9 v0.1），故无敌帧不参与吸收 | 已关闭（S9 v0.1 + CN-002 v2.5）；S8 不碰 HP |
| **C-7** | **Boss 房 / 层末房 的泄熵归属**：CN-002 §4.4「每清 1 间房 −12」未说 Boss 房算不算；也未说「层 3 Boss 结束后是否还有 `LAYER_START`」 | CN-002 §4.4 / §3.2（每层 3–4 房 · 末房 Boss） | 每局差 12–36 点熵（≈ 1 次自伤的 1/3） | **〔v0.2：CN-002 v2.5 §4.4 已写「Boss 房清空也按 −12」+「`RUN_END` 后不再有 `LAYER_START`」，§3.2 / §16.1 已定局结构读法 A（3 层 ×〔4 普通房 + 独立 Boss 房〕、层 6.0 min、整局 ≈ 18 min）→ 关闭〕** S8 定：**Boss 房清空 也按 −12**（统一；S10 调 `onRoomClear`）；**`RUN_END` 后不再 `LAYER_START`**（`RUN_END` 冻结，§4.9） | 已关闭（CN-002 v2.5 + S10 读法 A）；非阻塞 |
| **C-8** | **`virtualSeed` 的 0 语义与派生归属未写**：S2 §3.6 只注「由 run seed 派生（S12/S8 给；无则 0）」；`0` 在 S7 是「中性」（S7 §4.7.4），但「谁能派生」「派生值能不能为 0」「每线几支」没写 | GDD-S2 §3.6；GDD-S7 §4.7.4；CN-002 §9.5 | 若 S12 自己派生一套 → 与 S8 的不同 → 篆码与实战不一致（玩家分享的线 打出不同伤害） | **〔v0.1.1：S2 v0.5 已改 §3.6 `ext.virtualSeed` 注（per-line；派生 = GDD-S8 §4.6.1；0 = 中性）→ 关闭〕** S8 定：**S8 是唯一派生源**；**每线一支**（A/B 两盐）；**派生值不落 0**（`v == 0 → 1`）；**`0` 只表示中性**（`runSeed == 0` 的夹具模式）；`seed` 与 `segIdx` 的因子算法 = §4.6.2 | 建议 **S2 §3.6 注** 改 1 句「per-line；派生 = GDD-S8 §4.6.1（S8 唯一）；0 = 中性」；**S12** 只编码不派生 |
| **C-9** | **§5.8 伪代码的 `expandedLaws` 写法与 §4.2.3 冲突**：§4.2.3 要求 `expandedLaws` = `[l in LAW_STACK_ORDER : l ∈ picked]`（保序子序列）、`FULL_HEX` 展开为全 5 条；§5.8 第 10–11 行写 `[l for l in ORDER if l in picked] + (fullHex ? ORDER : [])` 再 `dedup` → `picked` 非空且 `fullHex` 时得到 `[picked…, ORDER…]`，**不是保序子序列**（实测 52 组组合违反 X5 的「保序」判据） | GDD-S8 §4.2.3 vs §5.8 第 10–11 行 | 若照伪代码实现，`expandedLaws` 顺序会与 §3.4 `VoidLawRuntime` / §4.2.4 的叠加表相反 → S7 帧内执行序错 | **已修（2026-12-31，D4① 授权）**：`s8_verify.py` 的参考实现取 **§4.2.3**（`fullHex → ORDER`；否则保序筛选），X5 判据按保序核；§5.8 伪代码已改写为单一分支 | **`CLOSED`（S8 §5.8 已回修）** |
| **C-10** | **X5 的 `fullHex ⇔ lawCount == 5` 在纯组合域不成立**：组合域含「`picked` 5 条 × `fullHex == false`」的构造，按 X5 自身判据必失败；但这些构造在可达域（`n≤6`、`W≤12` 的 220,014 条真实线）**实测 0 例** | GDD-S8 §8.4 X5 | 若把 `⇔` 当成无条件断言，等价的组合穷举必然红（1775 组不可达组合里有 2 组触发） | 已在 §8.4 X5 后加口径注；`s8_verify.py` 的 X5b 只跑**可达组合**（459 组），另用 X5a 在 22 万真实线上跑反向 `lawCount == 5 ⇒ fullHex`（0 反例） | **不改断言，只加注**（可达域内 `⇔` 仍成立） |

---

## 附录 D · S8 自持文本键（`S8_KEY_SET`，4 键 × zh / en）

| `textKey` | args | zh | en | 用途 / 何时出现 |
|---|---|---|---|---|
| `template.distort.selfhurt` | 0 `pct`（`8` / `15`） | `失真 · 自伤 {0}%` | `Distortion · {0}% self-harm` | **MVP 唯一**（`SELF_HURT` 恒出）；1.0 抽到 才出 |
| `template.distort.disorder` | 0 `sec`（`3.0`） | `失真 · 乱序 {0} s` | `Distortion · disordered {0} s` | 1.0（`DISORDER`） |
| `template.distort.turbulence` | 0 `sec`（`3.0`） | `失真 · 乱流 {0} s` | `Distortion · turbulence {0} s` | 1.0（`TURBULENCE`） |
| `template.distort.enemybuff` | 0 `sec`（`5.0`） | `失真 · 敌增益 {0} s` | `Distortion · enemy buff {0} s` | 1.0（`ENEMY_BUFF`） |

> 键名文法同 S5/S6/S7（`template.<组>.<码>`）；`组 = distort` 专属 S8（与 `S5_KEY_SET` 22 键、`S6_KEY_SET` 14 键、`S7_KEY_SET` 8 键**均不相交**）。**不重建** 熵读数（S5 `template.hud.entropy`「熵 +{0}」）、「再 N 次失真」（S6 `template.hud.distort`「再 {0} 次失真」）、判定说明（S5 `template.trace.void`「虚显 {1}% · N={2} · 逆法：{3} · 熵 +{4}」）。
> `{0}` 的 ms→秒 格式化走 **S7 的 `formatSec7`**（S7 §4.10：`(ms div 1000) + "." + ((ms mod 1000) div 100)`，向下取整 0.1 s → `3.0` / `5.0`）；**S6 v0.2 已把 `formatSec` 改为同式**（R-10 / C2-6；S6-A19 锁同串）→ 两侧 `{0}` 可互换（S6 v0.1 的旧式位值错 10 倍，已作废）。`{0}` 的 `pct` 是整数（`8` / `15`），不带小数。
