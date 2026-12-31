# 《织咒》GDD-S7 施法与战斗执行（Cast & Combat Execution）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S7** |
| 系统编号 | **S7**（照 CN-002 §16.1） |
| 版本 | **v0.2**（下一波第 3 份；Phase 2 · **战斗层：把 `CastRequest` 变成帧与命中**；只读 S1–S6，**0 重算**；**v0.2 = AR-002 回修（R-04 DOT 叠加 / R-05 共享 `Shot` 计数 / R-08 用 `tokens` 回验 / R-11 三条可测分配口径 / R-12 步进余数 / R-18 删 `run` / R-19 措辞 / R-20 定点方向表 / R-23 预算切分 / R-25 爆发恒 `PHASELESS` / R-03 读 `formId`）+ 改读 S5 v0.3 `params.<键>`（`UNMAKE_HIT_MILLISU` 降 fallback）+ S2 v0.5 `虚主` kind**） |
| 变更记录 | 见 **附录 A**（**v0.2：AR-002 11 条 + 读 S5 `params` + 虚主 kind**；v0.1 首版） |
| 上游 | **CN-002 v2.4**（§4.1 五术式家族 / §4.3 修饰 / §4.4 虚·五逆法·熵 / §6.4 并主·泛相·圆满 / §6.5 段与节奏 / §6.6 冷却·过载·熵 / §7 示例 / §13.1 MVP 范围）；**GDD-S1 v0.3**（§3.6 常量 / §3.7 势 `scaleOf` / §5.3 `castingOf`）；**GDD-S2 v0.5**（§3.6 `ResolvedSpell` / §3.5 逆法表 / §4.9 `casting` / §4.11 `verdictTrace` / §4.12 `args` / §8.2 判定向量）；**GDD-S3 v0.4**（§3.3 对撞 5 名 + 生 tag 5 名 / §3.4 `AdjacencyBoundary.clashTag`·`generateTag`）；**GDD-S4 v0.3**（§3.1 修饰 7 值 / §3.3 修饰数据表 / §3.4 `Segment`·`SegmentList` / §4.4 结 / §4.5 段序·引 / §5.3 与 S7 的执行约定）；**GDD-S5 v0.3**（§3.1 `FormEntry`（`params` 只给 S7，键见 §3.1.1）/ §3.3 47 条 / §4.7 效果数值表（MVP 基准，全 `[占位·待 S14 标定]`）/ §4.7.1–§4.7.6 / §7.2 `FormView`）；**GDD-S6 v0.2**（§3.6 `CastRequest`（含只读 `tokens`）/ §7.5 交接 / §4.9 状态机 / §4.12 输入）；**ART-001 v0.8**（§4.1 Z 序 / §4.2 弹幕可读性护栏 G1–G12 / §4.3 相激号令三件套 / §4.4 顿帧·震屏 / §4.5 打击反馈优先级 / §4.6 VFX 性能预算）〔画法不变〕 |
| 依赖 | S1（`scale.multPpm` / `casting.*` 基准）、S2（`ResolvedSpell` 全量，只读）、S3（`adjacency.runes[].e100`）、S4（`Segment[]` / `isCoda` / `pulls` / `reactionMarks`）、S5（`entries[].params` + `coeffPpm`）、S6（`CastRequest` 含 `tokens`）；**全部只读** |
| 被依赖 | **S8**（熵 / 失真 / 虚性种子 / 镇）、**S9/S10**（敌人与波次吃 `HitEvent`）、**S14**（§4 的效果向量作锚点表）、工程战斗运行层（唯一实现规格） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-23 |
| 状态 | 下一波产出 **v0.2**（**AR-002 回修**；数值 / 11 行复算表 / 20 用例逐值不变，仅执行口径与接口字段对齐），待用户审阅 |
| 数值约定 | 本文件**不拥有任何规则数值**：`p`/档位/系数/冷却/熵/名/警告 全读 S1–S5；**效果量级一律读 S5 §4.7 的 `params`（全 `[占位·待 S14 标定]`）**。S7 只拥有 ① **合成顺序与整数取整**（§4.3 / §4.4 / §4.5）② **时序与状态机**（§4.1 / §4.10）③ **占位常量**（§3.9：量级/节奏类 **9 个**交 S14 锚点表，其余为工程阈值） |
| 主题口径 | **战场玩家词**：咒线 = 引线；段 = 一「拍」；发 = 一枚「丝弹」；对撞 / 生 tag 名照 S3（蒸爆 / 熔断 / 伐 / 破土 / 截流；焦土 / 薪火 / 矿脉 / 凝露 / 抽枝）；逆法名照 S2/S5（逆燃）。**建筑 / 地点专名（墨夜经阁 / 织机楼阁 等）不进 `textKey` / `fxEvent` / 断言名**（照 S5 §2.4 禁用词表） |
| 语言 | **中英双语**：战场串走 `textKey`（S7 自持 **8 条**，附录 D，zh + en）；法相 / 逆法 / 对撞 / 生 tag 名一律**复用 S5 `form.*`**，不另立第二套键 |
| 可访问性 | **Standard 起步**（照 `design/accessibility-requirements.md`）；战场可读性照 ART-001 §4.1（Z 序）/ §4.2（G1–G12）/ §4.3（号令可降级）；「减弱闪烁 / 减弱屏幕震动」只**读设置**（§4.13），判定与降级在 ART/工程侧 |

> **怎么读这份 GDD**：S6 把「线」变成一份 `CastRequest`（`resolved` 同引用 + `segments`）；**S7 只做一件事：把这份快照按时间展开成「段 → 发 → 命中 → 效果」**。它**不判断、不改写**：档位 / 系数 / 名字 / 警告 / 冷却 / 熵增量 / 逆法条数 全部是 S1–S5 的既成事实，S7 **只读**（S7-A01 / A02）。S7 自己拥有的只有三样：**时序**（何时起手、段间隔、`延`、`引`、逆燃的 1.2s）、**合成**（段强度 = `e100 × 势 × 修饰链 × 结`，再乘术式系数与均衡；通道加算见 §4.5）、**状态机**（施法 / 硬直 / 冷却 / 双线独立）。**S7 不实现失真**（S8）、**不实现敌方 AI**（S9/S10）、**不做存档**（工程）。发现上游口径问题只登记（附录 C），不擅改。

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**把 S6 交来的 `CastRequest` 快照，按 `Segment` 展开成一段可被帧驱动的执行序列（起手 → 逐段 → 发 → 命中 → 效果），并在结束时交出 `CastResult`、向 S8 发熵事件、把该线送入冷却、按 `overloadStunMs` 做硬直。**

### 1.2 本系统负责（in scope）

| # | 职责 | 依据 |
|---|---|---|
| 1 | **入参校验（只读三查）**：`request.resolved` 引用一致性、`resolved.segments === request.segments`、`kind != BLOCKED`；被拒则 `CastResult = null` + `RejectReason` | S6 §3.6 / §7.5 |
| 2 | **执行计划**：`order[]`（`execOrder`）、每段 `plannedAtMs`（含 `延`）、`引` 的提前触发点 | §4.1 / §4.2 |
| 3 | **段强度合成**：`intensityPpm`（`e100 × 势 × 修饰链 × 结`）→ `scalePpm`（× `coeffPpm` × `panBalance` × 虚性种子） | §4.3 / §5.3 |
| 4 | **修饰链执行**：`裂`（3 发 × 40%）、`延`（+500 ms）、`穿`（+2 目标）〔MVP〕；`引`/`返`/`爆`〔V1，本文一并定口径〕；`镇` → **不归 S7**（S4 `implementer = S8`） | S4 §3.3 / §4.5；§4.4 |
| 5 | **术式家族 / 合体 / 代主 / 圆满 / 无术式 / 虚段** 的执行落点（**不编数值**，全读 S5 §4.7） | §4.6 |
| 6 | **相激执行**：`reactionMarks` 的 `CLASH`（5 名）与 `GENERATE`（5 名）触发点、落点、作用域 | §4.8 |
| 7 | **逆法执行（MVP 只有 `LAW_FIRE` 逆燃）**：全段直击延后 1200 ms、按累计全额一次范围爆发 | §4.7 |
| 8 | **命中与判定**：形状抽象（圆 / 矩形 / 射线 / 格块）、命中集去重、穿透 / 弹射 / 多段 / 地面域 tick | §4.9 |
| 9 | **状态机与运行期**：`READY → STARTUP → EMIT → RESOLVE → DONE`、冷却 `chargeReadyAt`、硬直 `stunUntil`、双线独立、输入缓冲（`ACT_RELEASE` / `ACT_SWITCH_LINE`） | §4.10 / §4.12 |
| 10 | **交接与事件**：`CastResult`、`fxEvent` / `sfxEvent` 事件 ID、向 S8 的 `ENTROPY_ADD` / `OVERLOAD_EVENT`、回 S6 的 `ACK` | §7.2 / §7.5 / §7.6 |
| 11 | **对象池与热路径**：弹体 / 命中代理 / 域 三类池；单帧上限；0 堆分配目标 | §5.9 / §7.4 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不做 | 归属 | 说明 |
|---|---|---|
| 判定任何规则（阈值 / 档位 / 系数 / 名字 / 警告 / 冷却 / 熵增量 / 逆法条数） | S1–S5 | S7 **只读**；S7 源码不得出现 `THRESHOLDS` / `tierOf` / `buildName` / `resolveRatio`（S7-A01） |
| 编辑、预览、`UI_BLOCK` 提示、`RELEASE` 的 `canCast` | S6 | S6 决定能否释放并把 `CastRequest` 交来；S7 只"照做或拒（竞态）" |
| 熵上限 100、**失真** 触发/抽取/结算、`distortInRuns`、虚性种子**序列**生成、`镇` 的泄熵 | **S8** | S7 只发 `ENTROPY_ADD` / `OVERLOAD_EVENT`，并**读** `virtualFactorPpm`（未接 → 1000） |
| 敌人 AI、波次、房间、Boss | S9 / S10 | S7 只经 `CombatWorld` 接口取目标（§3.7） |
| 抗性表、易伤、护体值的**存储**与结算规则 | S9（数据）/ 工程 | S7 只设 `damageType` / `status` 并调 `world.applyStatus` |
| 存档、读盘、场景切换 | S13 / 工程 | — |
| 美术资源与 VFX 规格（Z 序、弹幕护栏、号令画法、顿帧帧数） | ART-001 | S7 **只发事件 ID**（§3.6），像素归 ART |
| 音频资源 | 音频 / ART | S7 只发 `sfxEvent` ID |
| 平衡数值（`params` 的标定） | S14 | S7 把 §8.3 占位清单交 S14 锚点表 |

### 1.4 入参读取契约（**只读三查**）

| # | 查什么 | 不合法时 | 说明 |
|---|---|---|---|
| R1 | `request.resolved` 与 `request.segments` 同源：`request.segments === request.resolved.segments`（同数组引用） | `reject = REQ_INCONSISTENT`（`CastResult = null`、`entropyDelta` 不加、冷却不扣） | 不复制、不二次解析（S6 §3.6） |
| R2 | `request.resolved != null` 且 `request.tokenSig == tokenSig(request.tokens)`（签名回验；**v0.2 · R-08**：`CastRequest.tokens` = S6 v0.2 新增的**同引用只读**浅数组，`tokenSig(tokens)` 才能重建含修饰序的签名） | `REQ_INCONSISTENT` | `tokenSig` 算法 = S6 §5.1（**S7 只调用、不重写**）；`tokens == null` → `REQ_INCONSISTENT` |
| R3 | 运行期可施放：`phase(cast)` 空、`now >= chargeReadyAt[lineId]`、`now >= stunUntil`、施法者 `alive` | `reject = BUSY / COOLING / STUNNED / DEAD` | 竞态兜底（S6 §7.5 第 5 条）：不合法只拒、不改数据 |

- 三查**全部只读**：S7 不调 `validateLine` / `adjacencyOf` / `compileSegments` / `resolveRatio` / `resolveFormView`（S7-A01 的调用计数断言；`resolved` 与 `formView` 均为同一对象引用，S7-A02）。
- `REJECT` 时**无副作用**：不发 `ENTROPY_ADD`、不扣冷却、不进硬直（S7-A10）。

---

## 2. 设计目标与体验映射

### 2.1 支柱映射（CN-002 §2 的 P1–P6）

| 支柱 | S7 怎么落实 | 可验 |
|---|---|---|
| P1 **比例可读** | 段强度 = `e100 × 势`（S3 的 `E` 直接成为弹体量级）→ 玩家看到「我把火挪到木后面，火弹变大了」 | §4.3 式；`CastResult.segScales[]` |
| P2 **顺序有意义** | ① 段序 = 线序（`execOrder`）；② 结只奖末段 +20%；③ `引` 让后段提前；④ 相邻修正已进 `e100` | §4.2 / §4.3 / §4.4 |
| P3 **强必有代价，且当场可见** | 过载（`totalCost ≥ 10`）→ 冷却 ×1.2 + 硬直 1200 ms；虚显 → 冷却 ×0.7 但**熵照计**；逆燃延迟爆发（先爽后爆） | §4.7 / §4.10；`template.combat.stunned` |
| P4 **相激是奖励** | `CLASH` 5 名 = 号令级事件（ART §4.3 三件套）；`GENERATE` 5 名 = 落点留场物 | §4.8；`fx.command.clash` |
| P5 **无手写配方** | S7 里**没有任何「某条线专属行为」**：43 条 `params` 行按 `formId` 通用执行 | §4.6 朝代表 |
| P6 **一局可复现** | 全整数、无浮点、无随机（虚性种子由 S8 给序列、S7 只按段下标取） | §5.3；S7-A17 |

### 2.2 设计目标（可验证）

| # | 目标 | 验收 |
|---|---|---|
| G1 | **「读快照 → 一段执行」0 判断**：S7 任一函数都不调 S1–S5 的判定函数 | S7-A01 / A02 |
| G2 | **同一快照 → 同一结果**（两遍跑 byte-level 相同；**同 `dtMs` 序列**确定 —— 帧长只改演出时刻，v0.2 · R-19） | S7-A04 / §7.3 I9 |
| G3 | **段是唯一的时间单位**：段数 == 元素爻数；`裂` 不改段数只改发数 | S7-A03 |
| G4 | **代价当场可见**：冷却 / 硬直 / 逆燃延迟，三者都在 HUD 有键（8 键） | S7-A09 / A16 |
| G5 | **不刷屏**：单次施法发数上界 12（最坏 6 段 + 3 裂）；同屏池化 | S7-A15 |
| G6 | **可被 S14 替换**：9 个占位常量 + S5 的 `params`，改数不改规则 | S7-A18 / §8.3 |

### 2.3 范围分层（MVP / 1.0 / 愿景）

| 项 | MVP（5–7 周） | 1.0 | 愿景 |
|---|---|---|---|
| 段 / 发 | 段序 + 结（+20%） | 同 | 同 |
| 修饰执行 | **`裂` / `延` / `穿`**（MVP 三个） | `引` / `返` / `爆`（V1 口径已在 §4.4 写死） | `镇`（S8）与更多 |
| 术式家族 | **5 家族 + 虚段（无相直击）** | 同 | 第 4–5 层新家族（不加第 7 属性） |
| 合体 / 代主 / 圆满 / 纯泛 / 全虚 | **全上**（S2 七主态全覆盖） | 同 | 同 |
| 并发 / 多目标 / 地形 | **单场地**（arena），多目标 + 弹射/穿透 | 复杂地形（阻弹、高点） | 多场地 |
| **「引」提前触发 / 硬直 / 无敌帧** | 骨架 + 占位（`引` 随 V1 走） | 落地打磨（无敌帧细则） | — |
| 相激执行 | **对撞 5 + 生 tag 5 全上**（S3 已 5 名全齐） | 同 | — |
| 逆法执行 | **只 `LAW_FIRE` 逆燃**（`availableLaws` 读 S2 = `[LAW_FIRE]`） | 5 条 + 全逆·六合 | 同 |
| 敌人 / 波次 | **不属 S7**（S9/S10 接口占位） | — | — |
| 物理 | 自己写 2D 代理（圆 / 矩形 / 射线 / 格块），**不锁引擎物理** | 同 | — |

### 2.4 战场口径（玩家词 ↔ 规则键）

| 玩家词 | 规则键 | 备注 |
|---|---|---|
| 引线 / 咒线 | `CastRequest` / `LineState.tokens` | 玩家词只在 `textKey` |
| 一「拍」 | `Segment` | 段 = `elemIdx` |
| 一枚「丝弹」 | `Shot`（`裂` 后变 3 枚） | — |
| 一「发」 | `Shot`（`裂` 的一枚） | 日志用 `shotIdx` |
| 命中 / 落点 | `HitEvent.at`（格坐标，×10 定点） | 玩家词「落点」 |
| 留场物 | `Area`（地面域） / `Buff`（增益） / `Zone`（挂点） / `Cell`（格记） / `Blocker`（土堤） | §4.8 表 |
| 硬直 | `stunUntilMs`（`overloadStunMs` 读 S1） | 玩家词「硬直」 |
| 充能 / 冷却 | `chargeReadyAtMs[lineId]`（`finalCooldownMs` 读 S2） | 两线独立 |
| 逆燃 | `LAW_FIRE` | 只 MVP 逆法 |
| 无相 | `DamageType.PHASELESS`（虚显时全段） | CN-002 §4.4 反抗性 |
| 裸击 | `BARE_HIT`（无术式时的直击） | 只圆满 / 纯泛 |

**禁用词**：建筑 / 地点专名（墨夜经阁 / 织机楼阁 等）**不进** `textKey` / `fxEvent` / `sfxEvent` / 断言名 / 节点名；**「基础占比」** 不属 S7 词表（照 S1 §3.5 守则 3）。

---

## 3. 数据契约

### 3.1 `CastRequest`（**S6 拥有**；S7 只消费，不重定义）

```
CastRequest {                      // GDD-S6 §3.6 原文；S7 不复制、不扩展
  lineId: "LINE_A" | "LINE_B",
  tokenSig: string,
  resolved: ResolvedSpell,         // === state.preview.resolved（同引用）
  segments: Segment[],             // === resolved.segments（S4 已填）
  locale: "zh" | "en"
}
```

| S7 读什么 | 字段 | 用法 |
|---|---|---|
| 引用等价 | `request.resolved === request.segments` | R1（§1.4） |
| 签名回验 | `tokenSig(resolved)`（S6 §5.1 的算法，**引用**） | R2 |
| 势 | `resolved.scale.multPpm` / `resolved.scale.scale` | §4.3 的 `multPpm` |
| 段 | `resolved.segments[i]`：`index` / `elemIdx` / `element` / `w` / `e100` / `modifiers[]` / `isCoda` / `pulls` / `pulledBy` / `reactionMarks[]` | §4.1–§4.4 |
| 术式 | `resolved.form.technique {kind, attrs[], coeffPpm}` | §4.6 |
| 附性 / 痕味 / 微相 | `resolved.form.affinities[]` / `traces[]` / `stain` 的 `coeffPpm` | §4.5 通道 |
| 均衡 | `resolved.form.panBalancePpm`（100 或 0） | §4.3 的 `balancePpm` |
| 逆法 | `resolved.form.inverseLaws[]`（MVP 最多 1 条 `LAW_FIRE`） | §4.7 |
| 相激标签 | `resolved.adjacency.boundaries[].clashTag` / `generateTag`（**不重算关系**） | §4.8 |
| 冷却 / 过载 | `resolved.casting {cooldownMs, overloaded, overloadStunMs, chargeModPct, finalCooldownMs}` | §4.10 |
| 熵 | `resolved.ext.entropyDelta` / `virtualSeed` | §4.11 / §4.7.4 |
| 势名 / 法相名 | `resolved.spellName` | 只用于日志与 `CastResult`（**不拼名**） |

- **S7 不读**（防越权）：`resolved.effective.*`（S2 的判定中间量）、`resolved.warnings[]`（S6 的展示面）、`nextTierGap`、`verdictTrace`。→ S7-A01 的可读清单断言（源码只允许访问本表列出的路径）。
- **`虚显` 的读法（D-7）**：S7 不重算 `A/T`；**用 `resolved.casting.chargeModPct == −30` 作为 `虚显` 的判据**（S2 §4.9：`chargeModPct = 虚显 ? −30 : 0`，S2 独占字段）。等价读法还有 `ext.entropyDelta > 0`；二者必须一致（S7-A14）。

### 3.2 `CastRuntime`（**S7 拥有**，一次施法的运行态）

```
CastRuntime {
  castId: int,                  // 本局内单调递增（= 0,1,2…）
  request: CastRequest,         // 同引用（不复制！）
  phase: CastPhase,             // STARTUP | EMIT | RESOLVE | DONE
  tMs: int,                     // 本次施法已过毫秒（beginCast = 0）
  order: int[],                 // execOrder（段下标序列，§5.2）
  segStates: SegmentRuntime[],  // 长度 == segments.length
  shots: Shot[],                // 活跃弹体（池内视图）
  areas: AreaRuntime[],         // 留场物（池内视图）
  backfire: BackfirePool|null,  // 仅 逆燃 时非 null（§4.7）
  events: Event[]               // 本帧外发事件缓冲（fx / sfx / entropy / overload）
}
```

| 字段 | 类型 | 单位 | 约束 | 默认 |
|---|---|---|---|---|
| `castId` | int | — | 单调；`CastResult.castId` 同值 | — |
| `tMs` | int | ms | 累加 `dtMs`（`tick` 内），**不做浮点累加** | 0 |
| `order` | int[] | 段下标 | `length == segments.length`；`引` 只改**触发时刻**不改数组（§4.2） | `[0..n−1]` |
| `segStates` | `SegmentRuntime[]` | — | 与 `segments` 同长 | §3.3 |
| `phase` | enum | — | `STARTUP → EMIT → RESOLVE → DONE`（不可回退） | `STARTUP` |

### 3.3 `SegmentRuntime`（段运行态）

```
SegmentRuntime {
  index: int,                // = Segment.index（elemIdx）
  state: "PENDING" | "DUE" | "FIRED" | "DONE",
  plannedAtMs: int,          // 计划触发时刻（含 延）
  dueAtMs: int,              // 实际触发时刻（可能被 引 提前；<= plannedAtMs）
  firedAtMs: int | null,
  shotsTotal: int,           // 本次施法这一段的发数（裂 → 3；否则 1）
  shotsSpawned: int, shotsLanded: int,
  pulled: bool               // 是否被前段「引」提前
}
```

| 字段 | 约束（S7-A03） |
|---|---|
| `shotsTotal` | `hasModifier(seg, MOD_SPLIT) ? params.splitCount(3) : 1`；**`裂` 不改 `segments.length`** |
| `dueAtMs` | 初值 = `plannedAtMs`；被 `引` 命中后 = `min(dueAtMs, hitTimeMs)`（**不早于 0**） |
| `state` | `PENDING → DUE → FIRED → DONE`；`DUE` 仅本帧（发射即 `FIRED`）；落地即 `DONE` |

### 3.4 `CastResult`（一次施法的结果，给 S8 / S9 / S14 / 工程）

```
CastResult {
  castId, lineId, tokenSig,
  rejected: RejectReason | null,      // 非 null → 其余统计量全 0 / null（无副作用）
  mainState, spellName,               // 回显 S2（只读；不重拼）
  techniqueLabel: string | null,      // form.technique.label（回显）
  segCount, shotCount, hitCount,
  segScales: int[],                   // 每段 scalePpm（§4.3 终值；断言用）
  damageMilliSU: int,                 // 本次「直击 + 一次性命中」合计（不含 DOT/延迟爆发）
  dotMilliSU: int,                    // 本次产生的持续伤害总量（按跳数×每跳，理论值）
  backfireMilliSU: int,               // 逆燃 累计（无逆燃 → 0）
  entropyDelta: int,                  // = resolved.ext.entropyDelta（回显，不重算）
  overloaded: bool, stunMs: int,      // = casting.overloaded / overloadStunMs
  cooldownMs: int,                    // = casting.finalCooldownMs
  durationMs: int,                    // 起手 → DONE
  counts: { clash: int, gen: int, wheel: int, law: int, pierce: int, bounce: int },
  fxEvents: int[], sfxEvents: int[],  // 本施法发出的事件 ID 序列（调试/回归）
  flags: { phaseless: bool, backfire: bool, bareHit: bool, virtualScrolled: bool }
}
```

### 3.5 `Shot` / `HitEvent` / 通道类型（S7 内部契约）

```
Shot {
  shotId: int, segIndex: int, sub: int,          // sub = 裂 的第几发（0..2）
  origin: Vec2i, dir: Vec2i,                      // 格坐标 ×10 定点（Vec2i = (x10, y10)）
  speedUnitsPerS: int,                           // 格/秒 ×10
  pierceLeft: int, bounceLeft: int,               // 穿 / 弹射 剩余次数
  damageMilliSU: int,                             // 已算好的直击量（§4.3）
  channelSet: ChannelSet,                         // 该段的通道终值（§4.5）
  rowIds: int[],                                  // 该段要执行的效果行（formId 或 S7_*）
  state: "FLY" | "HIT" | "DONE"
}
HitEvent {
  segIndex: int, shotSub: int, targetId: int|null, at: Vec2i,
  milliSU: int, damageType: DamageType, channel: "HIT" | "TICK" | "BURST",
  order: int            // 同帧多命中的确定序（升序：segIndex → sub → targetId）
}
```

| 枚举 | 值 | 说明 |
|---|---|---|
| `CastPhase` | `STARTUP` / `EMIT` / `RESOLVE` / `DONE` | §4.1 |
| `RejectReason` | `BUSY` / `COOLING` / `STUNNED` / `DEAD` / `REQ_INCONSISTENT` / `NOT_READY` | §1.4 |
| `DamageType` | 五行 6 值里的 5 + `PHASELESS`（虚显时全段） | §4.7.5 |
| `RowSource` | `TECH` / `COMBINE` / `PAN` / `BARE` / `UNMAKE` / `WHEEL` / `CLASH` / `GEN` / `LAW` | §4.6–§4.8 |
| `Channel` | `HIT` / `TICK` / `BURN` / `WARD` / `RADIUS` / `KNOCKBACK` / `BIND` / `PIERCE` / `BOUNCE` / `JUMP` / `DOT_PCT` / `BURN_PCT` / `WARD_PCT` / `SHRED_PCT` / `SLOW_PCT` / `VULN_PCT` | §4.5 |
| `AreaKind` | `GROUND_RING` / `CELLS` / `ZONE` / `CELL` / `BLOCKER` / `BUFF` | §4.8 |

### 3.6 `fxEvent` / `sfxEvent` 事件 ID（**S7 只发 ID，不写资源**）

| 事件 ID（`fxEvent`） | 何时发 | 备注（画法归 ART-001） |
|---|---|---|
| `fx.cast.start` | `beginCast` 成功 | ART §6.2「织咒镜头」可用 |
| `fx.shot.spawn.<ELEM>` | 每发 `Shot` 出生（`ELEM ∈ WOOD/FIRE/EARTH/METAL/WATER/VOID`） | §4.2 Z6 玩家弹幕 |
| `fx.shot.hit.<ELEM>` | 命中（含穿透 / 弹射的每次命中） | 对象闪白 + 墨爆（ART §4.5 三件套） |
| `fx.shot.pierce` / `fx.shot.bounce` | 穿 / 弹射 触发 | 轻量 |
| `fx.hit.phaseless` | 无相命中（虚显或虚段） | 无彩负形（ART §2.3） |
| `fx.command.clash` | `CLASH` 触发（号令级：白闪 + 顿帧 + 落印） | ART §4.3 A 类；**可降级** |
| `fx.clash.<formId>` | 同上（落印纹样与命名） | 5 条（`CLASH_WATER_FIRE` …） |
| `fx.gen.<formId>` | `GENERATE` 落点物生成 | 5 条；**不做号令**（ART §4.3 微标） |
| `fx.area.tick` / `fx.area.expire` | 地面域跳 / 到期 | — |
| `fx.law.LAW_FIRE` | 逆燃 记录 / 延迟爆发（`fx.law.LAW_FIRE.burst` 为爆发） | 只 MVP 逆法 |
| `fx.wheel` | 五行轮 触发 | §4.6.5 |
| `fx.stun.overload` | 硬直开始 / 结束（`fx.stun.overload.end`） | §4.10 |
| `fx.cooldown.end` | 该线充能完成 | §4.10 |
| `fx.command.dualMain` | 并主 合体号令（ART §4.3 B 类） | 若 S6 已在预览播过，S7 只在**释放瞬间**再发 1 次 |

| 事件 ID（`sfxEvent`） | 何时发 |
|---|---|
| `sfx.cast.start` / `sfx.cast.finish` | 起手 / `DONE` |
| `sfx.shot.spawn.<ELEM>` / `sfx.shot.hit.<ELEM>` | 每发 / 每次命中 |
| `sfx.hit.phaseless` | 无相命中 |
| `sfx.clash.<formId>` / `sfx.gen.<formId>` | 相激 / 生 tag |
| `sfx.law.LAW_FIRE` / `sfx.wheel` | 逆燃 / 五行轮 |
| `sfx.stun.overload` / `sfx.cooldown.end` | 硬直 / 充能完成 |
| `sfx.reject` | 被拒（§1.4，可选） |

- **数量上界**：单次施法 `fxEvent` ≤ 96 条（最坏 12 发 × (1 spawn + 3 hit) + 相激 6 + 域 tick 12 + 状态 8）〔占位〕；`sfxEvent` ≤ 48 条〔占位〕。
- **「逆法未现」不进场内**：`INFO_LAW_NOT_PRESENT` 是 S6 的 `infoLine`（S6 §4.4），S7 **不进** `fxEvent`（S7-A07）。
- **`fx.command.clash` 的降级**（减弱闪烁 / 减弱屏幕震动）与闪白频率 ≤ 3 次/秒、顿帧 200ms 不叠加：**判定在 ART/工程**，S7 只按 ART 的节流结果发不发（S7 内部**有** 1 个 `FLASH_MIN_GAP_MS = 200` 的合并闸，见 §4.13）。

### 3.7 `CombatWorld`（**接口占位**，S9/S10/工程实现）

```
CombatWorld {
  now(): int,                                    // 毫秒时钟
  casterPos(): Vec2i, casterFacing(): Vec2i,     // 朝向：施放方向
  casterAlive(): bool,
  query(shape: HitShape, at: Vec2i): int[],      // 目标 id 列表（**必须按 id 升序**）
  applyHit(targetId: int, hit: HitEvent): void,  // 扣血 / 结算抗性 / 触发受击反馈
  applyStatus(targetId: int, status: StatusApply): void,
  applyWard(targetId: int, deltaMilliSU: int, durMs: int): void,
  spawnArea(area: AreaSpec): int,                // 返回 areaId
  bindToken(scope: "TARGET"|"ZONE"|"CELL", at: Vec2i, token: TokenSpec): void,
  grantBuff(buff: BuffSpec): void,
  hasBlocker(at: Vec2i): bool                    // 截流 / 土堤 用
}
```

| 约束 | 说明 |
|---|---|
| **`query` 必须按 `targetId` 升序返回** | S7 的确定性依赖它（S7-A04 / I9） |
| S7 **不调** `world` 的伤害/抗性算法 | 抗性表、易伤、护体值存储归 S9；S7 只传 `damageType` 与 `milliSU` |
| 无 `world` 时（单测 / CI）用 **`NullWorld`**：`query` 恒 `[]`，`spawnArea` 记账不落地 | S7-A04 的"两遍跑相同"在 `NullWorld` 上做 |
| S7 不在 `world` 里建节点、不建物理体 | 弹体是 `Shot` 数据数组 + 实例化渲染（ART §4.6） |

### 3.8 枚举（补 §3.5 未列者）

| 枚举 | 值 |
|---|---|
| `ModEffect` | `SPLIT`（裂）/ `DELAY`（延）/ `PIERCE`（穿）/ `PULL`（引）/ `RETURN`（返）/ `BURST`（爆）/ `QUENCH`（镇→S8） |
| `StatusApply.kind` | `SHRED` / `SLOW` / `VULN` / `BIND` / `BURN_STACK` / `BLIND` |
| `BuffSpec.kind` | `FIRE_DMG_PCT`（薪火）/ `PIERCE_NEXT_METAL`（矿脉）/ `BOUNCE_NEXT_WATER`（凝露）/ `JUMP_CELL_WOOD`（抽枝） |
| `Attention` | `NORMAL` / `COMMAND`（号令级：`CLASH` / 并主） |

### 3.9 常量表（**S7 拥有**；非读上游者一律 `[占位]`）

| 常量 | 值 | 单位 | 说明 |
|---|---|---|---|
| `SEG_GAP_MS` | **120** | ms | 段间默认间隔 `[占位]`；`延` 在此之上加 `params.delayMs`（500，读 S5） |
| `CAST_STARTUP_MS` | **0** | ms | 起手（MVP 瞬时；动画可延后读 `phase`）`[占位]` |
| `CAST_SETTLE_MS` | **0** | ms | 起手 → 硬直起算的偏移 `[占位]`（§4.10；附录 C-7） |
| `TICK_GRID_MS` | **100** | ms | 全局 tick 时钟粒度（0.5 s 跳 = 5 tick）`[占位]` |
| `SPLIT_FAN_MILLIRAD` | **262** | mrad（≈15°） | 裂 3 发的扇形夹角（中间 0，左右 ±15°）`[占位]` |
| `SPLIT_STACK_MAX_COUNT` | **2** | 枚 | **同段 `裂` 的生效枚数上限**（`kEff = min(kSplit, 2)`）→ `chainPpm` 封顶 160，`shotsTotal` 封顶 9（v0.3 · 附录 C-19） |
| `SHOT_SPEED_CELLS_PER_S` | **12** | 格/s | 弹速（↑ 由 `params` 缺省时用）`[占位]` |
| `SHOT_MAX_MS` | **1200** | ms | 单发寿命上限（超时 `EXPIRE` 不命中）`[占位]` |
| `BOUNCE_RANGE_TENTHS` | **30** | 格×10 | 弹射搜索半径（S5：3 格/次）`[占位]` |
| `BACKFIRE_DELAY_MS` | **1200** | ms | 读 S5 `LAW_FIRE` 的「延迟 1.2 s」（**引用**；S7 不改数） |
| `BACKFIRE_RADIUS_TENTHS` | **10** | 格×10 | 读 S5 `LAW_FIRE`「半径 1.0 格」 |
| `STUN_MS` | **= `casting.overloadStunMs`** | ms | **读 S1/S2**，S7 不另立 |
| `PAN_WHEEL_CYCLE` | **5** | 段 | 五行轮「每 5 段 1 次」（CN-002 §6.4 `[占位]`） |
| `PAN_WHEEL_TICK_MILLISU` | **500** | mSU | 五行轮 一次范围效果的量级 `[占位·待 S14]`（附录 C-5） |
| `PAN_WHEEL_RADIUS_TENTHS` | **20** | 格×10 | 五行轮 半径 2.0 格 `[占位·待 S14]`（附录 C-5） |
| `BARE_HIT_MILLISU` | **1000** | mSU | 无术式「裸击」1.00 SU `[占位·待 S14]` |
| `UNMAKE_HIT_MILLISU` | **1000** | mSU | 虚段无相直击的 **fallback**（**v0.2 · R-01**：S5 v0.3 §4.7.7 已给 `TECH_VOID.params.hitBaseMilliSU = 1000` → **S7 优先读 `params.hitBaseMilliSU`**，缺键才用本常量；§8.3 占位相应标「fallback」） |
| `MAX_SHOTS_PER_CAST` | **18** | 发 | 上界 = `MAX_ELEMENT_RUNES(6) × splitCount(3)`；**最坏实测 12**（≤3 修饰）〔S7-A15〕 |
| `SHOT_POOL_CAP` | **64** | 枚 | 弹体池 `[占位]` |
| `HIT_PROXY_POOL_CAP` | **128** | 枚 | 命中代理池 `[占位]` |
| `AREA_POOL_CAP` | **32** | 个 | 域 / 留场物池 `[占位]` |
| `EVENT_BUFFER_CAP` | **128** | 条 | 单帧事件缓冲 `[占位]` |
| `INPUT_BUFFER_MS` | **120** | ms | 施放输入缓冲（顿帧期间仍响应，ART §4.4）`[占位]` |
| `FLASH_MIN_GAP_MS` | **200** | ms | 号令级事件的合并闸（ART §4.3：闪白 ≤3 次/秒、顿帧 200ms 不叠加）`[占位]` |
| `HIT_REPEAT_GUARD_MS` | **200** | ms | 同一发对同一目标的重复结算保护窗 `[占位]` |
| `VIRTUAL_SEED_NEUTRAL_PPM` | **1000** | ‰ | `virtualSeed == 0` → 不浮动（§4.7.4） |
| `S7_KEY_SET` | **8** | 键 | 自持文本键（附录 D） |

> **交 S14 锚点表的 9 个量级 / 节奏占位**（§8.3 逐项）：`SEG_GAP_MS` / `SPLIT_FAN_MILLIRAD` / `SHOT_SPEED_CELLS_PER_S` / `SPLIT_STACK_MAX_SHOTS` / `PAN_WHEEL_CYCLE` / `PAN_WHEEL_TICK_MILLISU` / `PAN_WHEEL_RADIUS_TENTHS` / `BARE_HIT_MILLISU` / `UNMAKE_HIT_MILLISU`。其余（`CAST_STARTUP_MS` / `CAST_SETTLE_MS` / `TICK_GRID_MS` / `SHOT_MAX_MS` / `BOUNCE_RANGE_TENTHS` / `SIM_STEP_MS` / 池与缓冲 / `INPUT_BUFFER_MS` / `FLASH_MIN_GAP_MS` / `HIT_REPEAT_GUARD_MS` / `VIRTUAL_SEED_NEUTRAL_PPM`）属**工程阈值**。

---

## 4. 规则与判定细则

> 全整数、无浮点、无随机（虚性种子由 S8 给序列，S7 只按下标取）。本节的每个式子里，**只有 S7 拥有的量**（时序 / 取整顺序 / 通道合成 / 占位常量）是新的；一切「量级」都读 S5 §4.7 的 `params`。

### 4.1 施法时序模型（**段是唯一的时间单位**）

```
  t=0 ── STARTUP ──► EMIT ────────────► RESOLVE ────────► DONE
        beginCast     逐段 FIRE          等 弹体落地 /         finishCast
        (三查 R1–R3)  dueAt(i) 到点       逆燃池 到 1200ms
```

| 相位 | 进入条件 | 里发生什么 | 离开条件 |
|---|---|---|---|
| `STARTUP` | `beginCast` 通过 R1–R3 | 建 `CastRuntime`（`tMs=0`）、`order`、`segStates`；发 `fx.cast.start` / `sfx.cast.start`；并主 → `fx.command.dualMain` | `tMs >= CAST_STARTUP_MS (0)` → `EMIT` |
| `EMIT` | 有段未 `FIRED` | 按 `dueAt` 逐段 `FIRE`：发 `shotsTotal` 发 `Shot`、建行、落 `dueAt` | 全部段 `FIRED` → `RESOLVE` |
| `RESOLVE` | 全段 `FIRED` | 弹体飞行 / 命中 / 域 tick / 逆燃池等爆发 / 相激落点物 | 无活跃 `Shot` 且（`backfire == null` 或 已爆发或 `pool==0`）→ `DONE` |
| `DONE` | — | `finishCast`：写 `CastResult`、扣冷却、起硬直、发 `ENTROPY_ADD` | `activeCast = null` |

**每段的两个时刻**

```
plannedAt(0) = 0
plannedAt(i) = plannedAt(i−1) + SEG_GAP_MS                       # 120 ms
若 seg[i] 带 MOD_DELAY → plannedAt(i) += params.delayMs           # 500 ms（读 S5 §3.3）
dueAt(i)     = plannedAt(i)   （初值；仅 引 可再提前，§4.2）
```

- **`tMs` 是本次施法的相对毫秒**（`beginCast = 0`），由 `tick(dtMs)` 累加；`dtMs` 为整数，**不做浮点累加**（I9 确定性）。
- 弹体与域用**自己的时钟**（`tick` 内以 `TICK_GRID_MS 100` 推进，§4.9）→ 帧率变化不改结果（只改画面）。
- 段数 = 元素爻数（`segments.length`，S4）；`裂` 只改 `shotsTotal`，**不改段数**（S7-A03）。
- 时间线示例：**Ex1**（4 段、无修饰）→ `dueAt = [0, 120, 240, 360]`；**Ex13A**（3 段，`裂` 在段 0）→ `dueAt = [0, 120, 240]`，段 0 发 3 发、段 1/2 各 1 发（共 5 发）。

### 4.2 执行顺序与「引」（`execOrder`）

```
 1  order = [0, 1, …, n−1]                    # 段序 = 线序（S4 §4.5）；S7 不重排
 2  for i in 0..n−1:
 3      if seg[i].pulls != null:              # 仅 V1（MOD_PULL）
 4          当 seg[i] 首次命中（t_h）时：
 5              j = seg[i].pulls              # = i+1（S4 §5.1 已填）
 6              若 segStates[j].state == PENDING：
 7                  segStates[j].dueAtMs = min(segStates[j].dueAtMs, t_h)
 8                  segStates[j].pulled = true
 9                  emit fx.shot.pull (V1)
```

| 规则 | 说明 |
|---|---|
| **`order` 恒为 `[0..n−1]`** | 「引」只改**触发时刻**（`dueAt`），不重排数组 → 段序的唯一真相仍是线序 |
| **`引` 不改 `isCoda`** | 被牵出段仍是线序末段 → 仍吃 `codaPpm 1200`（S4 §4.4 / §4.5） |
| `引` 在末段 | `pulls == null` → 无效果（S4 §4.5；不是非法） |
| 提前量 | 提前量 = `plannedAt(j) − t_h`（**不设固定提前量**）；下限 `dueAt ≥ 0`；上限 `dueAt ≤ plannedAt` |
| 提前 0 时 | `t_h` 已晚于 `plannedAt(j)`（前段命中太晚）→ `min` 取 `plannedAt(j)`（**不推迟**） |
| `延` + `引` | `延` 只抬 `plannedAt`；被牵出时 `dueAt` 可低于它（`引` 优先，S4 §4.4「不受引影响」只针对 `isCoda`） |

### 4.3 段强度合成式（**S7 拥有的取整顺序**）

```
 1  mulPpm   = resolved.scale.multPpm                     # 1000 / 1250 / 1500 / 1800（S1，只读）
 2  basePpm  = seg.e100 × mulPpm div 1000                 # 势后段强度（S4 §5.3「base」）
 3  chainPpm = chainOf(seg)                               # §4.4（无修饰 → 1000）
 4  codaPpm  = seg.isCoda ? SEGLIST.codaMultiplierPpm : 1000   # S4 §3.4（1200）；结在链后（S4 §4.4）
 5  x1       = basePpm × chainPpm div 1000
 6  intPpm   = x1 × codaPpm div 1000                       # ◀── 段强度（‰；1.0 = 1.00）
 7  techPpm  = techOf(seg)                                # §4.3.1
 8  balPpm   = 1000 + resolved.form.panBalancePpm         # 泛相/纯泛/圆满 1100；其余 1000（S2）
 9  vrtPpm   = virtualFactorPpm(seg.index)                # §4.7.4；S8 未接 → 1000
10  y1       = intPpm × techPpm div 1000
11  y2       = y1 × balPpm div 1000
12  scalePpm = y2 × vrtPpm div 1000                       # ◀── 终值（进 CastResult.segScales[]）
13  amount(b) = b × scalePpm div 1000                     # SU 量级 b（mSU）→ 实际 mSU
```

**4.3.1 `techOf(seg)`**

```
techOf(seg):
  if seg.element == 虚:
      return (form.technique != null && form.technique.kind == 虚主)
             ? form.technique.coeffPpm        # 虚主：1000+20k（S2）
             : 1000                           # 非虚主：虚段不吃别人的术式系数
  if form.technique == null: return 1000      # 无术式（圆满 / 纯泛）：裸击
  return form.technique.coeffPpm              # 1000+20k（单主）/ 500（并主 / 代主）
```

- **取整**：每一步 `div` 都是 floor；**顺序不可换**（`base → chain → 结 → 系数 → 均衡 → 种子`）。换序会改整数结果 → S7-A04 逐值锁定。
- **结在链之后**（S4 §4.4 的 S7 口径）：`裂` 与 结 叠在同一段时 = 先 ×0.40 再 ×1.20。
- **均衡 `balPpm` 只来自 `panBalancePpm`**（S2：泛相 / 纯泛 / 圆满 = 100）→ 不自行判断主态。

**已复核的逐值表（整数复算；`scalePpm` 即 `CastResult.segScales[]`）**

| 例 | 线（元素序） | `W` | `multPpm` | `techPpm` | `balPpm` | 每段 `e100` | `intPpm` | **`scalePpm`** |
|---|---|---|---|---|---|---|---|---|
| **Ex1**（≡ Ex13B） | 火3 火3 火3 火3 | 12 | 1800 | 1240 | 1000 | 300 / 375 / 375 / 375 | 540 / 675 / 675 / 810 | **669 / 837 / 837 / 1004** |
| **Ex13A**（`裂` 段 0） | 火3 火3 火1 | 7 | 1500 | 1240 | 1000 | 300 / 375 / 125 | 180 / 562 / 224 | **223 / 696 / 277** |
| **Ex4a**（并主 沸） | 火3 火3 水3 水3 | 12 | 1800 | 500 | 1000 | 300 / 300 / 375 / 375 | 540 / 540 / 675 / 810 | **270 / 270 / 337 / 405** |
| **Ex4b** | 火3 水3 火3 水3 | 12 | 1800 | 1080 | 1000 | 225 / 300 / 180 / 375 | 405 / 540 / 324 / 810 | **437 / 583 / 349 / 874** |
| **Ex7**（泛相 代主火） | 火2 火2 水2 木2 金1 虚1 | 10 | 1800 | 500 | 1100 | 200 / 200 / 250 / 200 / 125 / 100 | 360 / 360 / 450 / 360 / 225 / 216 | **198 / 198 / 247 / 198 / 123 / 237** |
| **Ex8**（单主火） | 火2 火2 虚2 水2 木1 金1 | 10 | 1800 | 1000 | 1000 | 200 / 250 / 200 / 200 / 100 / 125 | 360 / 450 / 360 / 360 / 180 / 270 | **360 / 450 / 360 / 360 / 180 / 270** |
| **Ex10**（泛妄 代主虚，6 爻） | 木1 火1 土1 金2 水2 虚3 | 10 | 1800 | 500 | 1100 | 100 / 125 / 125 / 250 / 250 / 300 | 180 / 225 / 225 / 450 / 450 / 648 | **99 / 123 / 123 / 247 / 247 / 712** |
| **W7**（单主水） | 水3 水3 水3 虚2 | 11 | 1800 | 1160 | 1000 | 300 / 375 / 375 / 200 | 540 / 675 / 675 / 432 | **626 / 783 / 783 / 432** |
| **Ex14**（单主火） | 火3 火3 火3 火2 虚1 | 12 | 1800 | 1200 | 1000 | 300 / 375 / 375 / 250 / 100 | 540 / 675 / 675 / 450 / 216 | **648 / 810 / 810 / 540 / 216** |
| **圆满** | 木1 火1 土1 金1 水1 | 5 | 1250 | 1000 | 1100 | 100 / 125 / 125 / 125 / 125 | 125 / 156 / 156 / 156 / 187 | **137 / 171 / 171 / 171 / 205** |
| **全虚** | 虚3 虚3 虚2 虚1 | 9 | 1500 | 1000 | 1000 | 300 / 300 / 200 / 100 | 450 / 450 / 300 / 180 | **450 / 450 / 300 / 180** |

> 复算注：`e100` 与 `T / p / tier / mainState / spellName` 全与 S2 v0.4 §8.2 一致（本表只多出 S7 的 `intPpm` 与 `scalePpm`）。`intPpm` 的「结」已含在末段（如 Ex1 末段 `675 → 810`；Ex1 的 `scalePpm` 末段 1004 vs 无结的 837 = **+20.0%**，S7-A05）。
>
> `techPpm` 列给出的是**非虚段**取值；带 `虚` 的末段按 §4.3.1 走「虚主 → `coeffPpm`；否则 1000」，故 Ex7 / Ex8 / Ex10 的末段实际为 **1000**（Ex14 末段 `虚1` 亦同）。
>
> **Ex10 行已按 DEF-05 后的 6 爻上限重算**（原行为 7 段线，超 S1 `MAX_ELEMENT_RUNES = 6`，不可构造；附录 C-15）。新行实测：`W=10`、`multPpm=1800`、`mainState=PAN`（`禁·泛妄·妄`）、`panBalancePpm=100`（`balPpm=1100`）、`form.technique=代主(虚,500)`、`e100` = `100/125/125/250/250/300`、`intPpm` = `180/225/225/450/450/648`（末段 ×1.20 结：`540 → 648`）、`scalePpm` = `99/123/123/247/247/712`。逐段复算：`180×500÷1000×1100÷1000 = 99`、`225→123`、`450→247`、末段 `648×1000÷1000×1100÷1000 = 712`。

### 4.4 修饰链执行（`chainOf` / `shotsTotal` / 各修饰的落点）

```
chainOf(seg):
  p = 1000
  kSplit = 0
  for m in seg.modifiers (order 升序，= 书写序):
      SPLIT  : kSplit += 1; p = p × params.perShotScalePpm div 1000   # 400 → 每发 40%
      DELAY  : p 不变（只抬 plannedAtMs）
      PIERCE : p 不变（只加 pierceLeft）
      PULL   : p 不变（只设 pulls，§4.2）
      RETURN : p 不变（回程另起 1 次 hit，量 × returnScalePpm div 1000）
      BURST  : p 不变（落点另起 1 个 Area，量 = 该发命中量）
      QUENCH : 不归 S7（S4 implementer = S8）→ 忽略 + 日志
  # 封顶：`裂` 的**有效枚数**与发数同封顶（kSplit 截 SPLIT_STACK_MAX_COUNT = 2）
  #   → chainPpm ∈ {1000, 400, 160}；与 shotsTotal 的 int(…, 9) 同步
  #   （附录 C-19：v0.2 只写 400^k，k ≥ 3 时与 shotsTotal 的截断不自洽）
  kEff = min(kSplit, SPLIT_STACK_MAX_COUNT)          # 2
  p = 1000
  for _ in range(kEff): p = p × params.perShotScalePpm div 1000
  return p

shotsTotal(seg) = 1
  for m in seg.modifiers (order):  if m == SPLIT: shotsTotal *= params.splitCount   # 3
  shotsTotal = min(shotsTotal, SPLIT_STACK_MAX_SHOTS)   # 9；超出截断 + 日志（附录 C-9）
  # 与 chainOf 的 kEff 同源：kEff = min(kSplit, 2) → 3^2 = 9 恰好落在 9 的封顶
```

| 修饰 | 范围 | 对 **damage** 的影响 | 对 **时序** 的影响 | 对 **目标数** 的影响 | 依据 |
|---|---|---|---|---|---|
| **裂** `MOD_SPLIT` | **MVP** | 每发 `× perShotScalePpm(400) div 1000`；**3 发合计 120%**（S5 占位值，S7 不改）；**同种叠乘 `400^k` / `3^k`，生效枚数 `k` 截 `SPLIT_STACK_MAX_COUNT 2`，发数再截 `SPLIT_STACK_MAX_SHOTS 9`** → `chainPpm ∈ {1000, 400, 160}`、`shotsTotal ∈ {1, 3, 9}`（v0.3 · 与 S4 §4.2 对齐，附录 C-19） | 同 `dueAt` 内 3 发同帧出生；扇形 **查 `FAN_DIR[dir][k]` 定点方向表**（中间 1 发直飞、左右 ±15°；`SPLIT_FAN_MILLIRAD 262` 只作**表生成期文档值**，热路径不调 `cos/sin`；v0.2 · R-20） | 3 发各算各的命中集 | S5 §3.3 / S4 §4.5 |
| **延** `MOD_DELAY` | **MVP** | 无 | `plannedAt(i) += params.delayMs(500)`；段序/段数不变 | 无 | S4 §4.5 |
| **穿** `MOD_PIERCE` | **MVP** | 无（**每发不衰减** — S5 无衰减项） | 无（命中后继续飞） | `pierceLeft = pierceAdd(2)` → 最多命中 3 个目标 | S5 §3.3 |
| **引** `MOD_PULL` | **V1** | 无 | 命中后 `dueAt(i+1) = min(…, t_h)`（§4.2） | 无 | S4 §4.5 |
| **返** `MOD_RETURN` | **V1** | 回程 `× returnScalePpm(500) div 1000`（第 2 次 hit） | 命中后立即折返（**0 延迟**，`[占位]`） | 回程对「已命中目标」再结算 1 次（**不受** `HIT_REPEAT_GUARD_MS` 限） | S5 §3.3 |
| **爆** `MOD_BURST` | **V1** | 落点 `GROUND_RING` 半径 `radiusCells(2)` 格，量 = 该发 `HIT` 量 | 命中时 | 范围内全部目标各 1 次 | S5 §3.3 |
| **镇** `MOD_QUENCH` | **V1** | **不属 S7** | — | — | S4 §3.1（`implementer = S8`）；附录 C-1 |

- **链序有意义**（S4 §4.2）：`[裂][延][火3]` = 3 发 且 延 500；`[延][裂][火3]` = 同样 3 发且 延 500（**S7 的两类效果正交**：`裂` 只改 damage/发数，`延` 只改时间）→ S7-A03 用的是**正交性**，不依赖链序（另注：S4 说「顺序有意义、数值行为由 S7 定义」，本文件把它定为「正交」——见附录 C-9 的建议）。
- **`裂 × 结`**：同一段既带 `裂` 又是末段 → `chainPpm 400` 先乘，`codaPpm 1200` 后乘（§4.3 第 5–6 行）。

### 4.5 修正通道表（附性 / 痕味 / 微相 怎么进量）

**两类通道**：**量级通道**（mSU / 格×10 / ms，可乘 `scalePpm`）与**百分比通道**（‰，**不乘** `scalePpm`，直接加）。

```
absAdd(c)  = Σ_k (base_k × coeffPpm_k div 1000)          # k 取「附性」项（AFF_*）
pctAdd(c)  = Σ_k (basePpm_k × coeffPpm_k div 1000)       # k 取「痕味 / 微相」项（TRACE_* / STAIN_*）
量级终值    = (base × scalePpm div 1000 + absAdd) × (1000 + pctAdd) div 1000
百分比终值  = base‰ + pctAdd                              # ‰，不再乘任何东西
```

> **数值来源（v0.2 · R-01）**：本表「基准」列的数字 = **S5 v0.3 §4.7.7 的 `params.<键>`**（`hitBaseMilliSU` / `tickMilliSU` / `tickCount` / `durationMs` / `radiusTenths…`）；S7 **只读 `params`**、不散读 S5 §4.7 散文表（I12）。

| 通道 | 类型 | 基准（S5 §4.7.7 `params`） | 加算来源（`coeffPpm` 读 S2 的 `form.*`） | 备注 |
|---|---|---|---|---|
| `HIT` | 量级 mSU | 家族行「即时 / 每发」 | — | 直击 |
| `TICK` | 量级 mSU/跳 | 家族 / 对撞 / 生 tag「每跳 / 每 0.5 s」 | — | 相激用 `boundaryScalePpm`（§4.8） |
| `BURN` | 量级 mSU/跳 | 家族「灼烧 0.10/跳」 | `AFF_FIRE` 0.06 SU = **60** × coeff | 终值再乘 `BURN_PCT` |
| `WARD` | 量级 mSU | 家族「护体 0.20 × 念点」 | `AFF_EARTH` **100** × 念点 × coeff | 「念点」= `base.totalCost`（D-4；附录 C-4） |
| `RADIUS` | 量级 格×10 | 家族「半径 1.5 格」= **15** | `AFF_FIRE` +0.5 格 = **+5** × coeff | 终值 `div 10` 得格 |
| `KNOCKBACK` | 量级 格×10 | 「击退 1.0 格」= **10** | `AFF_EARTH` +0.5 格 = **+5** × coeff | 同上 |
| `BIND` | 量级 ms | 家族「束缚 0.6 s」= **600** | `AFF_WOOD` 0.4 s = **400** × coeff | 只到 `applyStatus(BIND)` |
| `PIERCE` | 计数（整数） | 家族「穿透 1」 | `AFF_METAL` **+1**（整数，不缩放） | 只加到 `Shot.pierceLeft` |
| `BOUNCE` | 计数 | 家族「弹射 3 次」 | `GEN_METAL_WATER` 凝露 +1 | §4.8 |
| `JUMP` | 计数 | 家族「8 跳」 | `GEN_WATER_WOOD` 抽枝 +1 | §4.8 |
| `DOT_PCT` | 百分比 ‰ | 0 | `TRACE_WOOD` **80** × coeff / `STAIN_WOOD` 同（coeff 500 → 40） | 持续伤害加成 |
| `BURN_PCT` | 百分比 ‰ | 0 | `TRACE_FIRE` 80 × coeff / `STAIN_FIRE` | 灼烧加成 |
| `WARD_PCT` | 百分比 ‰ | 0 | `TRACE_EARTH` **60** × coeff / `STAIN_EARTH` | 护体加成 |
| `SHRED_PCT` | 百分比 ‰ | `AFF_METAL` **100** × coeff | `TRACE_METAL` 60 × coeff / `STAIN_METAL` | 破甲 |
| `SLOW_PCT` | 百分比 ‰ | `AFF_WATER` **200** × coeff | `TRACE_WATER` 80 × coeff / `STAIN_WATER` | 减速 |
| `VULN_PCT` | 百分比 ‰ | `AFF_WATER` **50** × coeff | — | 易伤 |

**例 CH-1（夹具，逐值锁定 S7-A05 的通道算术）**：`TECH_FIRE` 段，`scalePpm = 1004`（= Ex1 末段），`AFF_FIRE 1100` + `TRACE_FIRE 1300` + `STAIN_FIRE 500`：

- `HIT` = 1000 × 1004 div 1000 = **1004 mSU**
- `BURN` 量级部分 = 100 × 1004 div 1000 = 100；`absAdd` = 60 × 1100 div 1000 = **66** → 166
- `BURN_PCT` = 80 × 1300 div 1000 (**104**) + 80 × 500 div 1000 (**40**) = **144** → 终值 = 166 × 1144 div 1000 = **189 mSU/跳**（× 6 跳）
- `RADIUS` = 15 + (5 × 1100 div 1000 = 5) = **20** → **2.0 格**

**DOT 叠加规则（v0.2 · R-04）**
- 同一目标、同一 DOT 通道（`BURN`）：**每跳量加算（`absAdd`）**，`终值 = (base × scalePpm div 1000 + absAdd) × (1000 + pctAdd) div 1000`。
- **跳数 / 时长取家族基准**：`TECH_FIRE` = **6 跳 / 3.0 s（`tickIntervalMs 500`）** → CH-1 的 `189 mSU/跳 × 6 跳` 不变；`AFF_FIRE.tickCount 4 / durationMs 2000`（S5 v0.3 `params`）**仅在其独立生效（非并入家族 `BURN` 通道）时使用**；并入家族通道时只贡献每跳量、**不改跳数与时长**。
- `TRACE_*` / `STAIN_*` 的 `durationMs` 只作用于其自身百分比通道（`DOT_PCT` / `BURN_PCT` / `WARD_PCT` / `SHRED_PCT` / `SLOW_PCT` / `VULN_PCT`），不影响 DOT 跳数。
- 生 tag 域（`GEN_FIRE_EARTH` 焦土）：**4 跳 / 2.0 s 为自身域基准**（读 `params.tickCount 4 / durationMs 2000`），不并入家族通道。

### 4.6 术式家族 / 合体 / 代主 / 圆满 / 无术式 / 虚段（**执行落点，不编数值**）

> 全表数值列都读 **S5 v0.3 §4.7.7 的 `params.<键>`**（键集见 S5 §3.1.1；`[占位·待 S14 标定]`）。本节的「发什么、命中后发生什么」是 S7 的**执行落点**（S5 只给行，不给顺序与时序）。**找不到键 = 构建期 lint fail（v0.2 · R-01），不在运行时兜底**。

**4.6.1 单主 / 代主（`TECH_*`）—— 6 家族的执行形态**

| 家族（`formId`） | 发什么（弹道抽象） | 命中后发生什么 | S7 行 |
|---|---|---|---|
| 木 `TECH_WOOD` 生 | 1 发 直线 `RAY` | **无即时直击**（该行只有每跳）→ 落点 `GROUND_RING` 半径 2 格 / 4.0 s / 每 0.5 s 1 跳（**8 跳**，`TICK`）；命中目标 `BIND 600 ms` | `TECH_WOOD` |
| 火 `TECH_FIRE` 爆 | 1 发 直线 | 落点 `GROUND_RING` 半径 1.5 格：`HIT` 即时 **1.00**；目标 `BURN` **0.10/跳 × 6 跳** / 3.0 s | `TECH_FIRE` |
| 土 `TECH_EARTH` 垒 | 1 发 近战 `RECT`（前方 1.0 格） | `HIT` 即时 **0.80**；目标 `KNOCKBACK 1.0 格`；自身 `WARD` **0.20 × 念点** / 3.0 s | `TECH_EARTH` |
| 金 `TECH_METAL` 锋 | 1 发 `RAY` 射程 5 格（**单体优先**） | `HIT` **1.00 × 2 段**（段间 0.25 s = **250 ms**，同目标）；`pierceLeft = 1` | `TECH_METAL` |
| 水 `TECH_WATER` 流 | 1 发 直线 | `HIT` **0.60**；命中后 `BOUNCE` **3 次**（每次 3 格、0.60）；目标 `SLOW` 30% / 2.0 s | `TECH_WATER` |
| 虚 `TECH_VOID` 妄 | 1 发（虚段） | **无相直击 1.00**（§4.6.6）；无域 / 无状态 / 无相激 | `UNMAKE` |

- **「每段发数」** = `shotsTotal`（§4.4）：无 `裂` → 1 发；有 `裂` → 3 发（**各家族不额外增发**；金 的「2 段」是同一发的两次命中，不是两发）。
- **范围多目标**：`GROUND_RING` 对 `world.query` 的全部目标各结算 1 次 `HIT`（`query` 升序 → 结算序确定）。
- **无即时直击的家族（木）**：`damageMilliSU` 不计，`dotMilliSU` 计 8 跳 × `TICK`。

**4.6.2 并主（`COMBINE_*`）—— 两术式各 50% 的「一个执行体」（D-2）**

```
for seg in segments:
    A, B = 两主属性（按 attrs 升序，S2 已给）           # 固定次序 A → B
    执行 rowA = TECH_<A>（§4.6.1 的形态）              # 每段都执行，不按段的 element 分流
    执行 rowB = TECH_<B>
    共用：seg 的 shotsTotal / 命中集 / dueAt / isCoda
    不改：coeffPpm 已是 500（S2）→ 两条行各自 ×500（不是各 50% 再 ×50%）
```

- **例 Ex4a（`[火3][火3][水3][水3]`，并主 沸 = 火 爆 + 水 流）**：每段 2 条行 —— 爆 `HIT` = `1000 × scalePpm div 1000` → **[270, 270, 337, 405]**；流 `HIT` = `600 × scalePpm div 1000` → **[162, 162, 202, 243]**；流 还带 `BOUNCE 3` 与 `SLOW 30% / 2.0 s`（百分比/计数**不缩放**，S5 原值）。**段数 4、发数 4（无裂）**。
- **半径不合并**（D-2）：两条行的 `RADIUS` 各自独立结算（两个 `Area`，不去重、不取 max）；若两条行的半径相同 → 仍 2 个（`AREA_POOL_CAP` 内）。
- **共享 `Shot` 的计数字段（v0.2 · R-05）**：并主两行共用 1 发 → **`pierceLeft` / `bounceLeft` 取两行的 `max`**（**不 `sum`**）；`rowIds` **两行都进**（`[rowA, rowB]`）；量级/百分比通道按 §4.5 **逐字段加算**（`absAdd` / `pctAdd`）；P09 锁 `bounceLeft = 3`（流 行）。
- **合体号令**：`beginCast` 发 `fx.command.dualMain`（ART §4.3 B 类：合体字印）。

**4.6.3 代主（泛相 `PAN`）**：单行 = 代主属性的家族（`technique.kind = 代主`、`coeffPpm = 500`）+ `balPpm 1100`（已含在 §4.3）；**所有非虚段都跑这一条行**（不按段 element 分流 —— Ex7 的水/木/金 段也跑 爆，因为代主是火）。附性 / 痕味 的 `coeffPpm` 已由 S2 减半（S5 §4.3），S7 不再除。

**4.6.4 圆满（`PERFECT`）—— 无术式：裸击 + 五行轮**

- `technique == null` → 每段 **裸击**：`BARE_HIT_MILLISU(1000) × scalePpm div 1000`（`scalePpm` 的 `techPpm = 1000`、`balPpm = 1100`）。
- **五行轮**：段 `index = PAN_WHEEL_CYCLE − 1, 2·PAN_WHEEL_CYCLE − 1, …`（即第 5、10 段）→ `fx.wheel` + `GROUND_RING` 半径 `PAN_WHEEL_RADIUS_TENTHS`(2.0 格) `HIT` = `PAN_WHEEL_TICK_MILLISU(500) × 该段 scalePpm div 1000`。6 段上限内 → **最多 1 次**（第 5 段）。
- 例 **圆满** `[木1][火1][土1][金1][水1]`（`scalePpm = [137,171,171,171,205]`）：裸击向量 **[137, 171, 171, 171, 205]**；`counts.wheel = 1`（第 5 段，`500 × 205 div 1000 = 102 mSU`）。
- 无附性（S2：圆满无附性）；无代主、无痕字。

**4.6.5 纯泛（`PURE_PAN`）**：与 4.6.4 同（裸击），但 **无五行轮**（只属圆满）。`WARN_PURE_PAN` 在 MVP 疑似不可达（S6 C-4）→ S7 仍实现，用**构造夹具**（S7-A12）。

**4.6.6 虚段（`UNMAKE`）—— 解决 S5 C-4 的 MVP 原型（决策 D-1）**

> **决策**：`TECH_VOID` 的 MVP 可执行原型 = **无相直击**（不新增任何数值：量级用 S5 §4.7.1 该行已写的 `1.00`）。**不是**「虚主不产生术式效果」。

```
对每个 seg.element == 虚 的段：
  1  base = params.hitBaseMilliSU of TECH_VOID (S5 v0.3 §4.7.7 = 1000；缺键 → fallback UNMAKE_HIT_MILLISU)
  2  techPpm = techOf(seg)                       # 虚主 → 1000+20k；否则 1000（§4.3.1）
  3  scalePpm 按 §4.3 算（含 结 / 均衡 / 种子）
  4  HIT：1 次（damageType = PHASELESS），无 DOT、无域、无状态、无相激（虚边界=乱，S3）
  5  虚段不吃任何 五行家族 行（不是「火的段」也不是「水的段」）
```

| 为什么这么定（理由） | |
|---|---|
| ① **不破坏数值** | 虚段的 `e100` 已计入 `A/T`（S3 给 `乱` → `c=0` → `e100 = w×100`）；用 1.00 SU × `scalePpm` 与五行段同一个量纲（1 念 = 1.00 SU 基准），不另立锚 |
| ② **读 `params`（v0.2 更新 · C2-7）** | **S5 v0.3 已补 `TECH_VOID.params.hitBaseMilliSU = 1000` + `appliesFamilyEffects: false`** → S7 **读该字段**（`UNMAKE_HIT_MILLISU` 只作 fallback）；`appliesFamilyEffects == false` ⇒ 不吃五行家族行 |
| ③ **与「无相」自洽** | 虚段 `damageType = PHASELESS`（CN-002 §4.4 反抗性）→ 抗性半效 / 易伤无效，正好是「反规则」的最低配 |
| ④ **可被 S14 替换** | 改 1 个占位常量（`UNMAKE_HIT_MILLISU`）或 S5 的 `1.00` 即可调平衡；规则不动 |
| ⑤ **不留空转** | 虚主 / 全虚 的段不会「什么也不发生」（否则 虚主 是「花钱买无效果」） |

- **`VOID_ONLY`（全虚）**：`technique == null` → 全段 虚段 → 每段 无相直击（`techPpm` 1000、无均衡）；例 **全虚** `[虚3][虚3][虚2][虚1]` → **[450, 450, 300, 180] mSU**；无逆法（S2）、无域；`entropyDelta = 30` 照发（§4.11）。
- 虚段 **不触发** `CLASH`/`GENERATE`（S3：虚边界 = 乱、无 tag）。

### 4.7 逆法执行（MVP 只有 `LAW_FIRE` 逆燃）

**4.7.1 条件**：`resolved.form.inverseLaws` 含 `LAW_FIRE`（S2 按 `availableLaws = [LAW_FIRE]` 选完）。S7 不判断「为什么有 / 没有」。

**4.7.2 逆燃 `LAW_FIRE`（反「即时结算」）**

| 项 | 执行口径 |
|---|---|
| 什么被延后 | **本 cast 全部段的 `HIT` 通道**：① 每次命中的直击量；② 含 `裂` 的每一发；③ 含穿透 / 弹射的每次命中；④ 含金属「2 段」的两次 |
| 「延后」怎么实现 | **不调 `world.applyHit`**（伤害不落地）→ `backfire.pool += hit.milliSU`，记 `lastHitAt`；发 `fx.law.LAW_FIRE`（标记） |
| 多久 | `BACKFIRE_DELAY_MS = 1200`（读 S5 `LAW_FIRE` 的「延迟 1.2 s」）；起点 = **首次命中** `firstHitAtMs`，**不因后续命中顺延** |
| 爆发 | `tMs >= firstHitAtMs + 1200` 且 `pool > 0` → 在 `lastHitAt` 生成 `GROUND_RING` 半径 `BACKFIRE_RADIUS_TENTHS(1.0 格)`：对 `world.query` 内每个目标 `applyHit(pool, PHASELESS)`（**全额、不打折、不递减**；**v0.2 · R-25：`LAW_FIRE` 只可能来自 `虚显` 的线（S2 §4.7 步 1）且 `虚显 ⇒ 全段 PHASELESS`（§4.7.3）→ 爆发恒 `PHASELESS`**）→ `fx.law.LAW_FIRE.burst` |
| 叠爆 | 窗内继续命中 → `pool += `；同一 cast **只有 1 个 pool、1 次爆发**；`pool == 0` → 不爆发、不发 `.burst` |
| 不延后（照常即时） | DOT（`BURN` / `TICK` / 域跳）、状态（`SHRED`/`SLOW`/`VULN`/`BIND`）、`WARD`、相激（`CLASH` / `GEN`）、五行轮、护体 |
| 与 相激 的关系 | `CLASH` 的「即时 0.60 SU」是**相激效果**不是段直击 → **不延后**（D-3；附录 C-3） |
| 与 `phase` 的关系 | `RESOLVE` 等 `backfire` 爆完才 `DONE`（`durationMs` 含这 1200 ms）；冷却 / 硬直**仍从 `beginCast` 起算**（不因延迟爆发顺延） |

**逆燃 逐值（单目标、每发 1 次命中；`pool = Σ hits`）**

| 例 | `scalePpm` 向量 | `hit` 向量（mSU） | **`pool`** | 爆发 |
|---|---|---|---|---|
| **Ex7** | 198/198/247/198/123/237 | 198 / 198 / 247 / 198 / 123 / 237 | **1201** | `t_h + 1200`，半径 1.0 格，每目标 1201 |
| **Ex8** | 360/450/360/360/180/270 | 360 / 450 / 360 / 360 / 180 / 270 | **1980** | 同上 |
| **Ex10** | 297/99/247/99/123/108/237 | 297 / 99 / 247 / 99 / 123 / 108 / 237 | **1210** | 同上 |
| **Ex14** | 648/810/810/540/216 | 648 / 810 / 810 / 540 / 216 | **3024** | 同上 |

> 注：`hit` 列对「非虚段」按家族 `HIT` 基准（Ex7/Ex10 代主火 = 1000；Ex8 单主火 = 1000；Ex14 = 1000），虚段按 1000 → 故 `hit == scalePpm`（等比 1:1 时）。若 `TECH_*` 的基准不是 1000（如 水 600），`hit = 600 × scalePpm div 1000`（见 §8.2 用例）。

**4.7.3 无相（反「抗性」，CN-002 §4.4）**：`虚显` → **全段**的 `damageType = PHASELESS`（不只虚段）。S7 **只设字段**；「抗性只生效一半 / 自己吃不到易伤」由 S9 的 `applyHit` 实现（S7 不碰抗性表）。

**4.7.4 虚性种子（反「数值」，CN-002 §4.4）**

```
virtualFactorPpm(segIdx):
    seed = resolved.ext.virtualSeed            # S2 字段；0 → 无种子（S8/S12 未填）
    if seed == 0: return VIRTUAL_SEED_NEUTRAL_PPM (1000)     # 不浮动（S7-A17）
    if !虚显: return 1000
    return S8.virtualFactorPpm(seed, segIdx)    # S8 给序列，值域 600..1400（0.6–1.4×）
```

- S7 **不自造随机**、不取模、不用时间种子；S8 未接 → 恒定 1000（`flags.virtualScrolled = false`）。
- 应用位置 = §4.3 第 12 行（**最后一个乘区**）：`scalePpm = y2 × vrtPpm div 1000`。

**4.7.5 逆法未现**：无 `LAW_FIRE` → 无 LAW 行、无 `fx.law.*`、`flags.backfire = false`；`entropyDelta` **照发**（例 **W7** → 5）。**该提示只走 S6 的 `infoLine`**（`INFO_LAW_NOT_PRESENT`），S7 不发事件（S7-A07）。

### 4.8 相激执行（对撞 5 / 生 tag 5）

- **数据源**：`seg.reactionMarks[]`（S4 §5.1 在 `compileSegments` 从 `adjacency.boundaries` 填好：`GENERATE → sink ON_TARGET`、`CLASH → sink EVENT`；**S4 v0.3 已加 `formId`**）→ `fx.clash.<formId>` / `fx.gen.<formId>` **直接取 `reactionMarks[].formId`**；**S7 不自建 name→formId 反查表**（v0.2 · R-03；S7-A01 lint 增项）。**S7 不看 `relation` / `clashTag` / `generateTag` 重算**（S7-A11）。
- **`boundaryScalePpm`** = **该段（后段）**的 `scalePpm`（§4.3；已含 势 / 链 / 结 / 系数 / 均衡 / 种子）。
- **数值规则（D-6）**：**只有 `mSU` 量级乘 `boundaryScalePpm div 1000`**；**百分比（破甲 / 减速 / 削护体 / 增伤）、时长（s）、格数、整数计数 一律照 S5 §4.7.6 原值**，不再缩放。
- **触发点**：`sink == EVENT`（对撞）→ 该段**首次命中**（无命中 → 该段落点，`[占位]`，附录 C-8）；`sink == ON_TARGET`（生 tag）→ 该段**命中**时。
- **每条 `reactionMark` 恰 1 次**（S7-A11）；同一 cast 多条各触发。

**对撞 5（`CLASH`；`fx.command.clash` + `fx.clash.<formId>`，ART §4.3 A 类号令）**

| `formId` | 方向 | S7 形态 | 数值（S5 §4.7.6） |
|---|---|---|---|
| `CLASH_WATER_FIRE` 蒸爆 | 水→火 | `GROUND_RING` 落点 半径 1.5 格：`HIT` 即时 `×boundaryScale` + 目标 `STATUS:BLIND 800 ms` | 0.60 SU；遮蔽 0.8 s |
| `CLASH_FIRE_METAL` 熔断 | 火→金 | 目标 `STATUS:SHRED +150‰ / 2.0 s` + `KNOCKBACK 1.0 格` | 破甲 15%；击退 1.0 格 |
| `CLASH_METAL_WOOD` 伐 | 金→木 | 目标 `applyWard(−300‰ × 当前护体)`（**瞬时**，削掉） | 护体 −30% |
| `CLASH_WOOD_EARTH` 破土 | 木→土 | `CELLS 2×2` 落点 / 2.5 s：`STATUS:SLOW +200‰` + 削**土系**护体 `200‰` | 减速 20%；削土护体 20% |
| `CLASH_EARTH_WATER` 截流 | 土→水 | `BLOCKER` 落点 1 格 / 2.0 s；该次**水段**弹体 `world.hasBlocker(at)` → 被截停（`EXPIRE`，不命中） | 土堤 1 段；2.0 s |

**生 tag 5（`GENERATE`；`fx.gen.<formId>` 微标，不做号令）**

| `formId` | 方向 | S7 形态 | 数值（S5 §4.7.6） |
|---|---|---|---|
| `GEN_FIRE_EARTH` 焦土 | 火→土 | `GROUND_RING` 后段落点 1 格 / 2.0 s：每 0.5 s `TICK` × **4 跳** | 0.05 SU/跳 |
| `GEN_WOOD_FIRE` 薪火 | 木→火 | `BUFF(FIRE_DMG_PCT +100‰, 扩散 +1 格)` / 1.5 s（作用于后段及其后火段） | 火段 +10%；扩散 +1 格 |
| `GEN_EARTH_METAL` 矿脉 | 土→金 | `ZONE` 落点 1 格：`Token(PIERCE_NEXT_METAL +1)` / 3.0 s 或至下次金段 | 下次金段穿透 +1 |
| `GEN_METAL_WATER` 凝露 | 金→水 | `ZONE` 金段命中点：`Token(BOUNCE_NEXT_WATER +1)` / 2.0 s 或至下次水段 | 下一水段弹射 +1 |
| `GEN_WATER_WOOD` 抽枝 | 水→木 | `CELL` 水段经过的 1 格：`Token(JUMP_CELL_WOOD +1)` / 2.0 s | 木段该格 +1 跳 |

**逐值（10 个夹具：`[A3][B3][B3]`；已复核 `e100` 与 `scalePpm`）**

| 夹具 | 主态 | `techPpm` | `e100` | `scalePpm` | 相激量（`boundaryScale` = 段 1 的 `scalePpm`） |
|---|---|---|---|---|---|
| `[水3][火3][火3]` 蒸爆 | 单主 火 | 1120 | 225/225/375 | 377 / 377 / 754 | `HIT 600 × 377 div 1000 = **226 mSU**`；BLIND 800 ms |
| `[火3][金3][金3]` 熔断 | 单主 金 | 1120 | 225/225/375 | 377 / 377 / 754 | SHRED **150‰** / 2.0 s；KNOCKBACK 10（1.0 格） |
| `[金3][木3][木3]` 伐 | 单主 木 | 1120 | 225/225/375 | 377 / 377 / 754 | 削护体 **300‰**（瞬时） |
| `[木3][土3][土3]` 破土 | 单主 土 | 1120 | 225/225/375 | 377 / 377 / 754 | `CELLS 2×2` / 2.5 s；SLOW 200‰；削土护体 200‰ |
| `[土3][水3][水3]` 截流 | 单主 水 | 1120 | 225/225/375 | 377 / 377 / 754 | `BLOCKER` 1 格 / 2.0 s |
| `[火3][土3][土3]` 焦土 | 单主 土 | 1120 | 300/375/375 | 504 / 629 / 754 | 每跳 `50 × 629 div 1000 = **31 mSU**` × 4 跳（2.0 s） |
| `[木3][火3][火3]` 薪火 | 单主 火 | 1120 | 300/375/375 | 504 / 629 / 754 | `BUFF +100‰` / 1.5 s；扩散 +1 格 |
| `[土3][金3][金3]` 矿脉 | 单主 金 | 1120 | 300/375/375 | 504 / 629 / 754 | `Token PIERCE_NEXT_METAL +1` / 3.0 s |
| `[金3][水3][水3]` 凝露 | 单主 水 | 1120 | 300/375/375 | 504 / 629 / 754 | `Token BOUNCE_NEXT_WATER +1` / 2.0 s |
| `[水3][木3][木3]` 抽枝 | 单主 木 | 1120 | 300/375/375 | 504 / 629 / 754 | `Token JUMP_CELL_WOOD +1` / 2.0 s |

> 10 个夹具全是「后段与再后段同属性（叠）」的构造，所以三条 `e100` 只有两种形（225/225/375 与 300/375/375）；**`techPpm` 1120 由 S2 口径算出**（单主：`k = (100·A − 40·T) div 5T` → 6 → `1000 + 120`）。

### 4.9 命中与判定（形状抽象，**不锁物理引擎**）

| `HitShape` | 参数 | 用在哪 |
|---|---|---|
| `RAY {lengthTenths, halfWidthTenths}` | 射程格×10 / 半宽格×10 | 直线弹体（木/火/水/虚）的扫描 |
| `RECT {lenTenths, widTenths}` | 前方矩形 | 土 垒（1.0 格） |
| `CIRCLE {rTenths}` | 半径 | 爆心 / 弹射搜索（3 格） |
| `CELLS {w, h}` | 格块 | 破土（2×2） |
| `GROUND_RING {rTenths}` | 半径 | 域 / 爆发（§4.6–§4.8） |

**弹体步进（确定性）**

```
SIM_STEP_MS = 20                     # 50 Hz 固定步 [占位]
# v0.2 · R-12：`speed 12 格/s = 120` → 每步 rem 2400 → step 2 / rem 400；100 步（2 s）累计位移恰 2400（格×10）
#（旧式每步 floor 会吞成 10 格/s，偏差 16.7% —— 已弃用）
每发：rem = 0                                  # 余数累加（v0.2 · R-12）
每步：rem += speedUnitsPerS × SIM_STEP_MS ;  step = rem div 1000 ;  rem = rem mod 1000
     pos += dir × step                         # 全整数（格×10）；不丢速度
     shape = RAY(已走距离, halfWidth) → targets = world.query(shape, pos)
     for t in targets（升序）:
         if t == 已命中过 且 该发不允许重复: continue
         emit HitEvent(segIndex, sub, t, at=pos, milliSU, damageType, "HIT")
         world.applyHit(t, hit)                    # 逆燃时改为入 pool（§4.7.2）
         if pierceLeft > 0: pierceLeft -= 1; 继续飞
         else: state = HIT（或 bounce）
```

| 规则 | 值 / 说明 |
|---|---|
| 命中集序 | `world.query` 升序（`targetId`↑）+ 同帧多发按 `segIndex → sub` 排（`HitEvent.order`） |
| 穿透 | `pierceLeft = params.pierceAdd(2)`（+ `AFF_METAL` 1）→ 最多 3 个目标；**不衰减** |
| 弹射（水 / 凝露） | `bounceLeft = 3`（+ 凝露 1）；每次命中后取 `CIRCLE(3 格)` 内**未命中过**的最近目标（并列 → id 小）；找不到 → `EXPIRE` |
| 多段（金） | 同一发对同一目标 **2 次** `HIT`，间隔 **250 ms**（读 S5「段间 0.25 s」）；第 2 次不受 `HIT_REPEAT_GUARD_MS` 限（属「多段」例外） |
| 地面域 tick | `Area.nextTickAtMs` 每 500 ms（S5「每 0.5 s 1 跳」），对齐 `TICK_GRID_MS 100`；到期前 `tick` 结算 1 次 `TICK` |
| 去重 | 同一 `shotId` + `targetId` 在 `HIT_REPEAT_GUARD_MS(200)` 内不二次结算（**例外**：金 的 2 段、返 的回程） |
| 空放 | 无命中 → 弹体 `SHOT_MAX_MS(1200)` 后 `EXPIRE`；段仍 `DONE`；`CLASH` 仍触发（`EVENT`，§4.8） |
| 落点 | 命中的 `HitEvent.at`；无命中 → 射程末端 / `RECT` 前缘（`[占位]`） |
| 敌弹 / 受击 | S7 **不生成敌弹**（ART Z7 归 S9/S10）；受击反馈 = `world.applyHit` 内部（S9/工程） |
| 硬直 / 无敌帧 | **只到占位**：硬直见 §4.10；**无敌帧 S7 不实现**（在 `beginCast` / `onCasterDamaged` 留钩子位，另见 §7.1） |

### 4.10 冷却 / 过载 / 硬直 / 充能（**只读 S1/S2 的字段**）

```
onBeginCast(now, lineId):  activeCast = new CastRuntime(castStartMs = now)
onFinishCast(now):
    c = resolved.casting                                    # 只读（S1 + S2 独占字段）
    chargeReadyAt[lineId] = castStartMs + c.finalCooldownMs  # ← 唯一读 finalCooldownMs 的地方
    if c.overloaded:
        stunUntilMs = castStartMs + CAST_SETTLE_MS + c.overloadStunMs   # 1200，读 S1
        emit fx.stun.overload / sfx.stun.overload / OVERLOAD_EVENT
    activeCast = null
canRelease(lineId, now) = activeCast == null && now >= chargeReadyAt[lineId]
                          && now >= stunUntilMs && casterAlive
```

| 规则 | 说明 |
|---|---|
| 读哪些字段 | `cooldownMs`（只回显）、**`finalCooldownMs`**（只此一处使用）、`overloaded`、`overloadStunMs`、`chargeModPct` |
| **不改** | S7 不乘不改这四个数（`chargeModPct −30` 与 `+20%` 的合成在 S2 §4.9 已完；S7 再乘就是双算 → S7-A09） |
| 起算点 | 冷却与硬直都从 **`castStartMs`** 起算（MVP 施法瞬时 `CAST_SETTLE_MS = 0`；附录 C-7） |
| 双线独立 | `chargeReadyAt` 两格（`LINE_A` / `LINE_B`）；切线与冷却无关 |
| 硬直是**全局** | `stunUntilMs` 挡两条线（"施法后硬直" 是人的，不是线的） |
| 冷却完成 | 首次 `now >= chargeReadyAt[lineId]` → `fx.cooldown.end`（每线每次 1 条） |
| 冷却中再 `RELEASE` | `reject = COOLING`（S6 侧显示 `template.hint.cooling`；S7 侧 HUD 显 `template.combat.cooling` {0}） |
| 硬直中 `RELEASE` | `reject = STUNNED`（HUD `template.combat.stunned`） |
| 允许「冷却已好但 cast 未 DONE」再按 | `reject = BUSY`（逆燃 的 1.2 s 窗口内 `activeCast != null`） |
| **不实现** | 冷却缩减 / 加速词条（1.0 再说）、无敌帧、受击硬直（不属 S7） |

**秒值显示助手（S7 自持，位值正确）**

```
formatSec7(ms) = (ms div 1000) + "." + ((ms mod 1000) div 100) + " s"     # 向下取整 0.1 s
  → 3600 → "3.6 s" ; 2475 → "2.4 s" ; 2250 → "2.2 s" ; 2700 → "2.7 s" ; 1575 → "1.5 s" ; 1250 → "1.2 s" ; 1200 → "1.2 s"
```

- **C-11（v0.2 已关闭）**：S6 v0.1 §4.7 的 `formatSec` 曾位值错 10 倍（把 ms 当「百分秒」，读数 ×10）→ S7 **不沿用**该式，改用上面的 `formatSec7`；**S6 v0.2 已把 `formatSec` 改为同式同串**（`(ms div 1000) + "." + ((ms mod 1000) div 100)`，S6-A19 锁定）→ 两侧 `{0}` 可互换（键不变、传值不变）。

**逐值（S2 v0.4 §4.9 已裁定，S7 只搬运）**

| 例 | `totalCost` | `overloaded` | `chargeModPct` | `finalCooldownMs` | `overloadStunMs` | `chargeReadyAt`（起点 0） |
|---|---|---|---|---|---|---|
| **Ex1 / Ex13B** | 12 | true | 0 | **3600** | **1200** | 3600（且 `stunUntil` 1200） |
| **Ex13A** | 9 | false | 0 | **2250** | 0 | 2250 |
| **Ex4a / Ex4b** | 12 | true | 0 | **3600** | 1200 | 3600 |
| **Ex14**（过载 + 虚显） | 12 | true | −30 | **2700** | 1200 | 2700（`stunUntil` 1200） |
| **W7**（过载 + 虚显） | 11 | true | −30 | **2475** | 1200 | 2475（`stunUntil` 1200） |
| **Ex7 / Ex8 / Ex10** | 10 | true | −30 | **2250** | 1200 | 2250 |
| **Ex9**（虚主，未过载） | 9 | false | −30 | **1575** | 0 | 1575 |

### 4.11 熵接口（**S7 只累加事件，不判阈值**）

| 事件 | 何时发 | 载荷 | 谁消费 |
|---|---|---|---|
| `ENTROPY_ADD` | 每次 `finishCast`，**`delta > 0` 才发** | `{castId, lineId, delta = resolved.ext.entropyDelta}` | **S8** |
| `OVERLOAD_EVENT` | `overloaded == true` 的 `finishCast` | `{castId, lineId, totalCost, stunMs}` | **S8**（1.0 的「过载相关」规则）/ S10 遥测 |

- S7 **不做**：熵上限 100 的比较、失真抽取、失真结算、`distortInRuns`、`镇`（`MOD_QUENCH`）的泄熵、`RunState.entropyNow` 的显示。→ 全属 **S8**（§7.5）。
- S7 **不读** `RunState`（S12）：`entropyDelta` 与 `virtualSeed` 都已在 `resolved.ext`（S2 字段）。
- 例：**W7** → `ENTROPY_ADD{delta: 5}`（`ceil(30 × 16.0%) = 5`）；**Ex1** → 不发（`delta 0`）；**Ex9** → `{delta: 17}`。

### 4.12 阶段与输入（**战斗中只用 2 个 `ActionId`**）

| 输入 | `ActionId`（S6 §4.11，**同一绑定表**，可重绑） | 键鼠默认 | 手柄默认 | 说明 |
|---|---|---|---|---|
| 释放 | `ACT_RELEASE` | `Space` | 十字 → `RELEASE_BTN` 聚焦 + `A`（与 S6 一致） | 战斗中简化为单键：`ACT_RELEASE` |
| 切线 | `ACT_SWITCH_LINE` | `Q` / `E` | `LT` / `RT` | 冷却中亦可切（只是不能放） |

- 战斗中**不新增 `ActionId`**：复用 S6 的 15 个里的 2 个（另 `ACT_SAVE` / `ACT_PLACE` 等战斗中无效）。
- **输入缓冲 `INPUT_BUFFER_MS 120`**：顿帧 / 硬直期间按下 → 入队；到 `dueAt` 时若仍不可施放 → 丢弃（`reject`）。
- **与 S6 的衔接（协议 §7.6）**：
  1. S6 `RELEASE` → `CastRequest` → S7 `beginCast`。
  2. **成功** → 立刻 `ACK(ACCEPTED, castId)` → S6 置 `mode = RELEASING`（S6 §4.9）。
  3. **失败** → `ACK(REJECTED, reason)` → S6 撤 `outstanding`、显示 `template.hint.cooling`（S6 §7.5 第 5 条）；S7 **不改任何数据**。
  4. `finishCast` → `ACK(DONE, castId)` → S6 回 `IDLE` / `EDITING`（S6 §4.9）。
- **战斗中不驱动编辑器**：S7 不写 `EditorState`、不调 S6 的 `reduce`（I1 / S7-A02）。

### 4.13 可访问性（S7 侧读设置；**降级执行在 ART/工程**）

| 设置 | S7 怎么读 | 效果 |
|---|---|---|
| `reduceMotion`（减弱闪烁 / 震动） | 读 `settings.reduceMotion`（与 S6 `SET_REDUCE_MOTION` 同源） | 号令级事件仍发 `fx.command.clash`（落印层）；**白闪 / 顿帧**由 ART/工程按此设置降级（ART §4.3「必须可降级为边缘微光 + 落印」） |
| `reduceShake` | 同上 | S7 **不产生**震动（震屏归 ART/工程）；S7 不做震屏事件 |
| `locale` | `request.locale` | `S7_KEY_SET` 8 键取 zh / en |
| `hintsEnabled`（字幕 / 提示可关） | 读 `settings.hintsEnabled` | 关 → 不发 `template.combat.*` 的 HUD 文案 4 条（`cooling`/`stunned`/`ready`/`rejectBusy`）；`fx` / `sfx` 不受影响 |
| 号令频次闸（**S7 内部**） | `FLASH_MIN_GAP_MS 200` | 同一 `castId` 内多条 `CLASH` → **只发 1 条 `fx.command.clash`**（`fx.clash.<formId>` 仍每条发）；跨 cast 亦受 200 ms 闸（ART：闪白 ≤3 次/秒、顿帧 200ms 不叠加） |
| 不靠颜色 | — | S7 的 `fxEvent` 只给「事件类型 + `formId`」；形码 / 双编码 / 文案由 ART 与 S5 负责 |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

### 5.1 `beginCast(request, world, now) → {runtime|null, reject}`（**v0.2 · R-18**：删去从未使用的 `run` 参数 —— S7 不读 `RunState`）

```
 1  if activeCast != null:  return (null, BUSY)
 2  if now < chargeReadyAt[request.lineId]:  return (null, COOLING)
 3  if now < stunUntilMs:  return (null, STUNNED)
 4  if !world.casterAlive():  return (null, DEAD)
 5  if request.resolved == null:  return (null, REQ_INCONSISTENT)       # R2
 6  if request.segments !== request.resolved.segments:  return (null, REQ_INCONSISTENT)   # R1
 7  if request.tokenSig != tokenSig(request.tokens):     return (null, REQ_INCONSISTENT)   # R2（S6 §5.1；v0.2 R-08 用 tokens）
 8  r = new CastRuntime{ castId: ++castSeq, request, phase: STARTUP, tMs: 0,
          order: buildExecPlan(request.segments), segStates: buildSegStates(...),
          shots: [], areas: [], backfire: null, events: [] }
 9  emit r.events: fx.cast.start, sfx.cast.start
10  if request.resolved.form.technique != null && request.resolved.form.technique.kind == 合体:
11      emit r.events: fx.command.dualMain
12  if request.resolved.form.inverseLaws 含 LAW_FIRE:
13      r.backfire = new BackfirePool{ pool: 0, firstHitAtMs: null, lastHitAt: null }
14  activeCast = r ; emit ACK(ACCEPTED, r.castId)
15  return (r, null)
```

- `buildSegStates`: `plannedAt` 按 §4.1 递推；`dueAt = plannedAt`；`shotsTotal = shotsTotal(seg)`（§4.4）；`state = PENDING`。
- **无副作用被拒**：第 1–8 行任何 `return` 之前都**没有**改 `chargeReadyAt` / `stunUntilMs` / `events`（S7-A10）。
- `tokenSig` **引用** S6 §5.1（`runeId`/`modifierId` 用 `"/"` 连接）——S7 **不重写**该函数，只调用同一实现。

### 5.2 `buildExecPlan(segments)`

```
 1  order = [0..n−1]          # 段序 = 线序（S4 §4.5）；恒等排列，不改
 2  return order
```

- 「引」不改 `order`（只改 `dueAt`，§4.2）→ 该函数**恒返回恒等排列**（S7-A03 的一部分）。

### 5.3 `scaleOf(seg)`（= §4.3 的逐行实现）

```
 1  mulPpm  = resolved.scale.multPpm
 2  basePpm = seg.e100 × mulPpm div 1000
 3  chainPpm= chainOf(seg)                                   # §4.4
 4  codaPpm = seg.isCoda ? codaMultiplierPpm : 1000
 5  intPpm  = (basePpm × chainPpm div 1000) × codaPpm div 1000
 6  techPpm = techOf(seg)                                    # §4.3.1
 7  balPpm  = 1000 + resolved.form.panBalancePpm
 8  vrtPpm  = virtualFactorPpm(seg.index)                    # §4.7.4
 9  return ((intPpm × techPpm div 1000) × balPpm div 1000) × vrtPpm div 1000
```

- `intPpm` 单独可读（断言用）：`CastResult.segScales[]` 只存 `scalePpm`；`intPpm` 可由 `assert` 侧按上式的 1–5 行重算（同一函数、同一顺序）。

### 5.4 `applyModChain(seg, scalePpm) → {shots, perShotMilliSU, rows}`

```
 1  s = scalePpm ; count = 1 ; extra = []
 2  for m in seg.modifiers (order 升序):
 3      switch m.modifierId:
 4        MOD_SPLIT  : s = s × params.perShotScalePpm div 1000 ; count = min(count × params.splitCount, 9)
 5        MOD_DELAY  : （时序已由 plannedAt 处理，此处不动）
 6        MOD_PIERCE : pierce = pierce + params.pierceAdd
 7        MOD_PULL   : （§4.2，命中时改 dueAt）
 8        MOD_RETURN : extra.push(RETURN{ scalePpm × params.returnScalePpm div 1000 })
 9        MOD_BURST  : extra.push(BURST{ radiusCells: params.radiusCells, scalePpm })
10        MOD_QUENCH : log("QUENCH 属 S8，S7 忽略")      # §4.4
11  return { shots: count, perShotScalePpm: s, extra }
```

- `perShotMilliSU` 由 `图样（§4.6 的家族行基准） × perShotScalePpm div 1000` 得（`§4.5` 通道再套 `absAdd/pctAdd`）。
- **`count` 截断**：`SPLIT_STACK_MAX_SHOTS = 9`（`[占位]`，附录 C-9）→ 超过则截断 + 日志（`flags` 记 `splitClamped`）。

### 5.5 `fireSegment(rt, i)`

```
 1  st = rt.segStates[i] ; st.state = FIRED ; st.firedAtMs = rt.tMs
 2  seg = rt.request.segments[i]
 3  sc  = scaleOf(seg) ; st.shotsSpawned = 0
 4  dir = world.casterFacing()                       # 朝向（格向量）
 5  for k in 0..st.shotsTotal−1:
 6      d = k == 0 ? dir : FAN_DIR[dir][k]   # 3 发：中间直飞、左右 ±15°（查 8 向定点表；v0.2 R-20）
 7      shot = pool.acquire() ; fill: segIndex=i, sub=k, origin=world.casterPos(), dir=d,
 8             speed=SHOT_SPEED_CELLS_PER_S×10, pierceLeft=pierce,
 9             bounceLeft=(family==TECH_WATER ? params.bounceCount : 0) + 凝露 等计数加算,
10             milliSU = rowBase × sc div 1000（经 §4.5 通道）, damageType = damageTypeOf(seg),
11             channelSet = channelSetOf(seg), rowIds = rowOf(seg, i)
12      rt.shots.push(shot) ; emit fx.shot.spawn.<ELEM>
13      st.shotsSpawned += 1
14  按 seg.reactionMarks 里的 GENERATE（sink ON_TARGET）→ 登记「命中时生成」钩子（不立即生成）
```

### 5.6 `resolveHit(rt, shot, targetId, at, milliSU, kind)`

```
 1  hit = HitEvent{ segIndex: shot.segIndex, sub: shot.sub, targetId, at,
                   milliSU, damageType: shot.damageType, channel: kind, order: ++hitSeq }
 2  if rt.backfire != null && kind == "HIT":
 3       rt.backfire.pool += milliSU                                   # 不落地（§4.7.2）
 4       if rt.backfire.firstHitAtMs == null: rt.backfire.firstHitAtMs = rt.tMs
 5       rt.backfire.lastHitAt = at
 6       emit fx.law.LAW_FIRE
 7  else:
 8       world.applyHit(targetId, hit)                                 # 结算在 S9（抗性 / 易伤 / 护体）
 9  applyChannelStatuses(shot, targetId)                               # SHRED/SLOW/VULN/BIND/BURN/WARD
10  if 该段首命中: 触发 reactionMarks 的 CLASH（EVENT） 与 GENERATE（ON_TARGET）    # §4.8
11  emit fx.shot.hit.<ELEM> / sfx.shot.hit.<ELEM> ; if damageType == PHASELESS: fx.hit.phaseless
12  emit fx.clash.<formId> / fx.gen.<formId>（§4.8 表；号令闸见 §4.13）
13  accumulate: rt.result.hitCount / damageMilliSU / dotMilliSU（理论值）
```

- 第 2–5 行是**逆燃**的唯一分叉点（`D-3`）；`kind == "TICK"`（域跳）与 `"BURST"`（逆燃爆发）永远走第 8 行 → **不二次进 pool**（否则自循环）。
- `applyChannelStatuses` 只做**读通道终值 → 调 `world.applyStatus/applyWard`**，不判「是否生效」（S9 去判）。

### 5.7 `tick(rt, dtMs, world)`

```
 1  rt.tMs += dtMs
 2  if rt.phase == STARTUP && rt.tMs >= CAST_STARTUP_MS: rt.phase = EMIT
 3  if rt.phase == EMIT:
 4      for i in rt.order:
 5          st = rt.segStates[i]
 6          if st.state == PENDING && rt.tMs >= st.dueAtMs: fireSegment(rt, i)
 7      if 全部 segStates.state != PENDING: rt.phase = RESOLVE
 8  if rt.phase == RESOLVE:
 9      stepShots(rt, world)                               # §4.9 的固定步进（SIM_STEP_MS 对齐）
10      tickAreas(rt, world)                               # 每 500 ms 1 跳（TICK_GRID_MS 对齐）
11      if rt.backfire != null && rt.backfire.firstHitAtMs != null
12         && rt.tMs >= rt.backfire.firstHitAtMs + BACKFIRE_DELAY_MS: burstBackfire(rt, world)
13      if 无活跃 shot && (rt.backfire == null || rt.backfire 已爆 || rt.backfire.pool == 0):
14          rt.phase = DONE
15  flushEvents(rt)                                       # 按 order 升序外发（I10）
```

- **顺序固定**：`tMs 累加 → 相位推进 → 段发射 → 弹步进 → 域跳 → 逆燃爆发 → 相位收口 → 发事件`。
- `stepShots` / `tickAreas` 用**累计步进**（`simAcc += dtMs; while simAcc >= SIM_STEP_MS: step(); simAcc -= SIM_STEP_MS`）→ 帧率无关（I9）。
- `burstBackfire`：`pool == 0` → 跳过；否则 `GROUND_RING`（`BACKFIRE_RADIUS_TENTHS`）内 `world.query` 全部目标各 `applyHit(pool, damageType)`（`kind = "BURST"`，**不再进 pool**）。

### 5.8 `finishCast(rt)`（`phase == DONE` 时调一次）

```
 1  c = rt.request.resolved.casting
 2  chargeReadyAt[rt.request.lineId] = rt.castStartMs + c.finalCooldownMs
 3  if c.overloaded:
 4       stunUntilMs = rt.castStartMs + CAST_SETTLE_MS + c.overloadStunMs
 5       emit fx.stun.overload, sfx.stun.overload, OVERLOAD_EVENT
 6  r = rt.request.resolved
 7  rt.result = CastResult{ castId, lineId, tokenSig, rejected: null, mainState: r.mainState,
        spellName: r.spellName, techniqueLabel: r.form.technique?.label ?? null,
        segCount: r.segments.length, shotCount: Σ shotsSpawned, hitCount, segScales: scaleOf 逐段,
        damageMilliSU, dotMilliSU, backfireMilliSU: rt.backfire?.pool ?? 0,
        entropyDelta: r.ext.entropyDelta, overloaded: c.overloaded, stunMs: c.overloadStunMs,
        cooldownMs: c.finalCooldownMs, durationMs: rt.tMs, counts, fxEvents, sfxEvents, flags }
 8  if r.ext.entropyDelta > 0: emit ENTROPY_ADD{ castId, lineId, delta: r.ext.entropyDelta }
 9  emit ACK(DONE, rt.castId) ; activeCast = null ; rt.request = null   # 释放引用（不持有）
```

### 5.9 对象池与热路径

| 池 | 容量 | 复用方式 | 说明 |
|---|---|---|---|
| `Shot` | `SHOT_POOL_CAP 64` | 环形取用 + `alive` 标记 | 不 new / 不 free；`fireSegment` 只 `acquire()` 填字段 |
| 命中代理 | `HIT_PROXY_POOL_CAP 128` | 同上 | `world.query` 结果写进预分配数组（或引擎侧 `PhysicsDirectSpaceState2D` 纯数组） |
| `Area` / 留场物 | `AREA_POOL_CAP 32` | 同上 | 域、`ZONE`、`CELL`、`BLOCKER`、`BUFF` 共用 |
| 事件缓冲 | `EVENT_BUFFER_CAP 128` | 定长数组 + `count` | 每帧 `flush` 后 `count = 0` |

- **热路径分配口径（v0.2 · R-11，三条可测；「0 堆分配」在 GDScript 下不可断言，已拆开）**：① **帧内容器扩容 0 次** —— 弹体池用 **SoA `PackedInt32Array` 并行列**（`shotSegIdx[] / shotSub[] / shotState[] / shotMillisU[] / shotDirX[] / shotDirY[] / shotSpeed[] / shotRem[] / shotPierce[] / shotBounce[]`；`Shot.rowIds` / `channelSet` 改为「段下标 → 静态查表」）；② **新建对象 0 个**（`acquire / release` 只改下标与 `alive` 标记）；③ **帧内 string 拼接 0 次**（`fxEvent` / `sfxEvent` 用 `int` 枚举 ID；`S7_KEY_SET` 的 HUD 串只在 `hint` 变化时取，不在 tick 内）。**超出 `1.0 ms` → 把 `tick` / `resolveHit` 下沉 C# / GDExtension（Spike 口径，AR-002 R-11）**。
- **渲染**：弹体用「数据数组 + 实例化渲染」（`MultiMeshInstance2D` 或等效，ART §4.6）→ S7 **不建节点**（I1 / S7-A15）。
- **S14 离线表可选**：S7 不在运行时读「锚点表」；效果量级只读 S5 `params`（`Dictionary`）。离线表（S14）供测试/标定用，不属 S7 运行时依赖。

---

## 6. 边界情形（逐条给结果）

| # | 情形 | 结果（写死） |
|---|---|---|
| B-01 | `segments.length == 1`（单段） | `isCoda = true` → 该段吃 `codaPpm 1200`；`plannedAt = [0]`；`shotsTotal` 1（或 3 若 裂） |
| B-02 | 段全带 `延` | `plannedAt = [0, 120+500, 620+500, …]`（**逐段相加，不合并**）→ `dueAt` 同 |
| B-03 | `延` 在末段（`isCoda`） | 时间后移，`isCoda` 不变（仍 ×1.20） |
| B-04 | `裂` 在末段 | 3 发**都**吃 `codaPpm 1200`（perShotScale 先乘、coda 后乘）→ 合计 = 3×0.4×1.2 = 1.44× |
| B-05 | 同段 `裂 × 2` | `shotsTotal = 9`（`SPLIT_STACK_MAX_SHOTS`），`perShotScalePpm = 160`（0.4×0.4）；日志记 `splitClamped`（若 3 枚 → 27 > 9 截断）〔附录 C-9〕 |
| B-06 | 同段 `穿 × 2` | `pierceLeft = 4`（+2+2，**加算**）→ 最多 5 个目标 |
| B-07 | 空线 / 0 段 | **不可达**（S1 `E-01/E-02` 已拦；S6 的 `EMPTY` 不能 `RELEASE`）→ S7 收到则 `REQ_INCONSISTENT` |
| B-08 | `technique == null` 且 有五行段且 有虚段 | 五行段 → 裸击；虚段 → 无相直击（两者同 cast 各自成立）；仅出现在 用于「圆满 + 虚」这种不可达态（`虚显` 不满足圆满条件）→ 仍按段分别处理 |
| B-09 | 纯泛（`PURE_PAN`，`technique == null`、`panBalancePpm != 0`） | 裸击 + `balPpm 1100`；**无**五行轮（夹具 S7-A12） |
| B-10 | 全虚（`VOID_ONLY`） | 全段 无相直击（450/450/300/180 对 `[虚3][虚3][虚2][虚1]`）；无逆法、无术式、无域；`entropyDelta 30` 照发 |
| B-11 | 虚主（`VOID_MAIN`） | 虚段 `techPpm = technique.coeffPpm (1000+20k)`；非虚段 `techPpm = 1000`（不吃虚术式系数） |
| B-12 | 虚 + 火（`LAW_FIRE`） | 逆燃：直击进 `pool`；`pool` 只在 `firstHitAt + 1200` 爆 1 次（1.0 格）；`DOT`/状态/相激 即时 |
| B-13 | 虚但同显无火（`INFO_LAW_NOT_PRESENT`，如 W7） | 无 LAW 行、无 `fx.law.*`；`entropyDelta` 照发（5）；不发任何「逆法」事件 |
| B-14 | `virtualSeed == 0`（S8 未接） | `vrtPpm` 恒 1000（**不浮动**）；`flags.virtualScrolled = false` |
| B-15 | `virtualSeed != 0` 但 非虚显 | `vrtPpm` 恒 1000（虚性种子只在虚显时生效） |
| B-16 | 弹体全程无命中（空放） | `SHOT_MAX_MS` 后 `EXPIRE`；段 `DONE`；`CLASH`（EVENT）仍触发；`GEN`（ON_TARGET）**不触发** |
| B-17 | 同帧多段同时到 `dueAt`（`引` 提前后与后段撞点） | 按 `segIndex` 升序 `fireSegment`；`HitEvent.order` 升序（I10） |
| B-18 | 冷却中 / 硬直中 / 施法中 再 `RELEASE` | `COOLING` / `STUNNED` / `BUSY`；**无副作用**（S7-A10） |
| B-19 | 逆燃 未爆时 已过 1.2 s 但 无命中（`pool==0`） | 不爆发、不发 `fx.law.LAW_FIRE.burst`；`RESOLVE → DONE` |
| B-20 | `finalCooldownMs` 为 0（未来 1.0 可能） | `chargeReadyAt = castStartMs` → 下帧即可再施（S7 不特判） |
| B-21 | 同 cast 多次 `CLASH`（如 2 条 激 边界） | `fx.clash.<formId>` **每条都发**；`fx.command.clash`（号令级）受 `FLASH_MIN_GAP_MS` → **只 1 条** |
| B-22 | 截流（`CLASH_EARTH_WATER`）后 水段弹体 追至 土堤 | `world.hasBlocker(at)` → 弹体 `EXPIRE`（不命中）；已结算过的命中不回滚 |
| B-23 | `world == NullWorld`（单测 / CI） | `query` 恒 `[]` → 全部 `EXPIRE`；`CastResult` 仍可算（`hitCount 0`）；`CLASH` 仍触发（EVENT） |
| B-24 | 施法者死亡（`casterAlive == false`） | `beginCast` 拒 `DEAD`；已 in-flight 的 `activeCast` 照常跑完（不因死亡中断；`[占位]`，归 S9 裁定） |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 给什么 | S7 怎么用 | 备注 |
|---|---|---|---|
| **S6** | `CastRequest{lineId, tokenSig, resolved, segments, locale}` | §3.1；三查（R1–R3） | **同引用**，不复制（S7-A02） |
| **S2** | `resolved.{scale, mainState, form, adjacency, casting, ext, spellName}` | 只读字段（§3.1 表） | **不读** `effective.*` / `warnings` / `nextTierGap` / `verdictTrace` |
| **S3** | `segments[].e100` / `c` | `scaleOf` 的 `e100` | 不读 `C`（不重算 `E`） |
| **S4** | `segments[]`（`modifiers` / `isCoda` / `pulls` / `pulledBy` / `reactionMarks`）+ `SegmentList.codaMultiplierPpm` | §4.2 / §4.3 / §4.4 / §4.8 | 不重算段 / 不重算 `pulls` |
| **S5** | `formView.entries[].params` + `coeffPpm`（`S5 §7.2`） | 各家族行 / 相激行 / 逆法行 的**量级** | `params` 全 `[占位·待 S14 标定]`；S7 不写数 |
| **工程 / 设置** | `settings.{reduceMotion, reduceShake, hintsEnabled}`、`ActionId` 绑定表 | §4.13 / §4.12 | 只读 |
| **S9/S10（`CombatWorld`）** | `now` / `casterPos` / `casterFacing` / `casterAlive` / `query` / `applyHit` / `applyStatus` / `applyWard` / `spawnArea` / `bindToken` / `grantBuff` / `hasBlocker` | §3.7 | 接口占位；`null` → `NullWorld` |
| **S8（可选）** | `virtualFactorPpm(seed, segIdx)` | §4.7.4 | 未接 → 1000 |

### 7.2 输出（给谁）

| 消费者 | 拿什么 | 备注 |
|---|---|---|
| **S6** | `ACK(ACCEPTED / REJECTED(reason) / DONE, castId)` | §7.6；S6 据此切 `RELEASING → IDLE/EDITING`（S6 §4.9） |
| **S8** | `ENTROPY_ADD{castId, lineId, delta}` / `OVERLOAD_EVENT{castId, lineId, totalCost, stunMs}` | §4.11；S8 负责累计 / 失真 / `distortInRuns` |
| **S9 / S10** | `HitEvent{segIndex, sub, targetId, at, milliSU, damageType, channel, order}`、`StatusApply`、`AreaSpec`、`TokenSpec`、`BuffSpec` | 结算在 S9（抗性 / 易伤 / 护体） |
| **S10（HUD）** | `template.combat.*` 4 条状态串（`cooling` / `stunned` / `ready` / `rejectBusy`）+ `CastResult` | HUD 位置归 ART §5.5 |
| **S14** | `CastResult`（含 `segScales[]` / `damageMilliSU` / `dotMilliSU` / `backfireMilliSU` / `counts`）+ §8.3 占位清单 | §4 的逐值向量作**锚点表** |
| **ART / 音频** | `fxEvent` / `sfxEvent` 的 **int 枚举 ID**（§3.6） | 画法 / 音源归 ART 与音频 |
| **工程** | `CastRuntime`（tick 驱动）、对象池、`CombatWorld` 宿 | §5.7 / §5.9 |

### 7.3 不变量（跨系统）

| # | 不变量 |
|---|---|
| I1 | S7 **不写** `CastRequest` / `ResolvedSpell` / `Segment` 的任何字段（只读；`:=` 写入编译期禁止） |
| I2 | `runtime.request.resolved === runtime.request.segments`，且 === S6 的 `preview.resolved`（**同引用贯穿**） |
| I3 | `scalePpm` 的**乘序固定**：`base → chain → 结 → 系数 → 均衡 → 种子`（顺序不可换） |
| I4 | `segments.length` 恒不变；`shotsTotal` 只由 `裂` 决定（`1` 或 `3`，叠乘 ≤ 9） |
| I5 | `codaPpm` 只作用于 `seg.isCoda`；`引` / `延` **不改** `isCoda` |
| I6 | `technique == null` ⇒ 裸击；`seg.element == 虚` ⇒ 无相直击；二者**互不叠加**（虚段不吃裸击，裸击不用于虚段） |
| I7 | 逆燃：`HIT` 只进 `pool`（不 `applyHit`）；`TICK`/`BURST`/状态/相激 **不进** `pool` |
| I8 | `chargeReadyAt = castStartMs + finalCooldownMs`；`stunUntilMs = castStartMs + CAST_SETTLE_MS + overloadStunMs`（**原值，不乘不改**） |
| I9 | 同 `CastRequest` + 同 `world` 状态 + **同 `dtMs` 序列** ⇒ 两次跑 `CastResult` **byte-level 相同**；**不同 `dtMs` 序列只可能改演出时刻**（`durationMs` / `firstHitAtMs` / 爆发时刻按帧粒度；`pool` 总量与命中序不变）—— v0.2 · R-19 措辞收敛（不再说「与帧率无关」） |
| I10 | 同帧事件按 `order`（`segIndex → sub → targetId`）升序外发；每条 `reactionMark` 恰 1 次 |
| I11 | S7 源码不出现 `THRESHOLDS` / `tierOf` / `diffWarnings` / `buildName` / `resolveRatio` / `resolveFormView`（静态 lint，S7-A01） |
| I12 | S7 的数值只有两类来源：**S5 `params`（`coeffPpm` 读 S2）** 与 **§3.9 的占位常量**（9 个量级/节奏 + 工程阈值）；无第二套数值表 |
| I13 | `rejected != null` ⇒ `CastResult` 全统计 0 / `null`，且 `chargeReadyAt` / `stunUntilMs` 不变 |

### 7.4 性能 / 对象池（**预算表**）

| 项 | 指标 |
|---|---|
| `tick` 单帧 | ≤ **1.0 ms** @参考机（`[占位]`；含 ≤ 18 发步进 + ≤ 8 域 tick + ≤ 12 命中）**只算 S7 自身算术**；**v0.2 · R-23**：`world.query` 归 S9 / 工程（参考值**单次 ≤ 0.2 ms**、每帧 ≤ 18 次 → ≤ 3.6 ms，须与 ART 帧预算合算 → 进引擎 Spike）；UI 树重建不在 S7 预算内 |
| 单次施法 | ≤ **2 ms**（`beginCast` + 全部 `fireSegment` 摊到帧；`NullWorld` 下 CI 测） |
| 同屏玩家弹体 | ≤ **36**（`[占位]`；1 cast 12 发 + 余量；ART §4.2「~80 实体」的玩家侧子集） |
| 同屏地面域 | ≤ **16**（`[占位]`；ART Z2 层） |
| 热路径分配 | **三条可测（v0.2 · R-11）**：帧内容器扩容 0 次（SoA 并行列）· 新建对象 0 个（`acquire/release` 只改下标）· 帧内 string 拼接 0 次（事件 int ID）；「0 堆分配」不再是断言口径 |
| 每 `castId` 的 `fxEvent` | ≤ 96（`[占位]`） |
| `sfxEvent` | ≤ 48（`[占位]`） |
| 池上限 | `SHOT 64` / `HIT_PROXY 128` / `AREA 32` / `EVENT 128`（§3.9） |
| 复算量 | `scaleOf` 6 次乘法 6 次 `div`（每段 1 次，**不是每帧**：结果缓存在 `segScales[]`） |

### 7.5 与 **S8** 的接口清单（**双向**）

**S7 需要 S8 提供（S7 只"读"，未接即有 fallback）**

| # | 接口 / 字段 | 形态 | 未接时 S7 的行为 |
|---|---|---|---|
| S8-1 | `virtualFactorPpm(seed, segIdx) → int` | 600..1400（0.6–1.4×），由 `virtualSeed` 派生 | 恒 1000（**不浮动**；`flags.virtualScrolled = false`）—— S7-A17 |
| S8-2 | `RunState.entropyNow` / `distortInRuns` | S8 的 HUD / 预览面（**S7 不读**） | S7 不依赖；S6 的「再 N 次失真」由 S8 填（S6 C-3） |
| S8-3 | 失真触发后的行为（自伤 8% / 乱序 / 乱流 / 敌增益，MVP 只有自伤 8%） | **S8 执行**；S7 不订阅、不实现 | S7-A07 的反向断言：S7 不比较 100、不抽失真 |
| S8-4 | `MOD_QUENCH`（镇）的泄熵 | S4 `implementer = S8`；V1 才进 MVP 之后的版本 | S7 忽略 `QUENCH` 修饰 + 日志（§4.4） |

**S7 提供 S8 的（S7 发事件 / 字段）**

| # | 事件 / 字段 | 形态 | 说明 |
|---|---|---|---|
| S7-1 | `ENTROPY_ADD{castId, lineId, delta}` | 每次 `finishCast` 且 `delta > 0` 发 1 条 | `delta = resolved.ext.entropyDelta`（**原值**，S2 已算） |
| S7-2 | `OVERLOAD_EVENT{castId, lineId, totalCost, stunMs}` | `overloaded == true` 时 1 条 | `totalCost` 读 `base.totalCost`，`stunMs` 读 `casting.overloadStunMs` |
| S7-3 | `CastResult.entropyDelta` / `backfireMilliSU` / `counts` | 结果对象 | S8 做统计 / 回归 |
| S7-4 | `CastResult.overloaded` / `cooldownMs` | 回显（不重算） | 供 S8/S14 对齐 |

> **分界线一句话**：**S7 负责「这一次施放发生了什么」，S8 负责「这些事累积起来会怎样」**。S7 不持有 `RunState`，S8 不持有 `CastRuntime`。

### 7.6 与 S6 的 ACK 协议 + 下游

```
S6 --CastRequest--> S7.beginCast()
S7 --ACK(ACCEPTED, castId)--> S6      # 成功：立即回（同帧）
S7 --ACK(REJECTED, reason)--> S6      # 失败：无副作用；S6 撤 outstanding、显 template.hint.cooling
S7 --ACK(DONE, castId)--> S6          # finishCast：S6 回 IDLE / EDITING（S6 §4.9）
```

| 规则 | 说明 |
|---|---|
| ACK 只发 1 次 | 每次 `beginCast` 恰 1 条 `ACCEPTED` 或 1 条 `REJECTED`（S7-A10） |
| `ACCEPTED` 之后必有 `DONE` | `activeCast` 一定走到 `DONE`（除非被 `cancelAll`——只测场用） |
| S6 不重复检查 | 冷却 / 硬直 / 施法中 的拒绝**只在 S7**（S6 只用 `canCast` 做预览灰显，§7.5 第 2 条） |
| S7 不代保存 | S7 不写 `LineState` / `savedSig`（S6 §7.5 第 3 条） |
| 下游 S14 | §8.3 的 9 类占位 + §4 的逐值向量 → 锚点表（改数不改 S7 规则） |
| 下游工程 | `CombatRuntime` 宿主：每帧 `tick(activeCast, dtMs)`；池与 `CombatWorld` 实现 |

---

## 8. 验收标准（可自动化）

### 8.1 断言清单（**20 条**）

| # | 断言（给定输入 → 期望） | 类型 |
|---|---|---|
| **S7-A01** | **只读 / 零重算**：S7 源码不出现 `THRESHOLDS`、`tierOf`、`diffWarnings`、`buildName`、`resolveRatio`、`resolveFormView`、`LOG`（静态 lint）；**v0.2 增**：不出现 `CLASH_*` / `GEN_*` 的 name→formId 字面映射（用 `reactionMarks[].formId`）、不出现 `0.60 / 0.80 / 0.20 / 0.10 / 1.00` 等量级字面量（除 §3.9 占位常量与 `params` 读取）；一次 `beginCast` + 全程 `tick` 后，`validateLine` / `adjacencyOf` / `compileSegments` / `resolveRatio` / `resolveFormView` 的调用计数 **均 +0** | 静态 + 运行期 |
| **S7-A02** | **快照一致**：`runtime.request.resolved === request.resolved`、`=== request.segments`、`=== S6 的 preview.resolved`（**同引用**，3 处相等）；`CastResult.tokenSig == request.tokenSig`；`beginCast` 前后 `resolved` 的字段做**只读快照比对**（深度相等且地址不变） | 运行期 |
| **S7-A03** | **段序与发数**：`order == [0..n−1]`（恒等）；`segments.length` 全程不变；`shotsTotal = 1` 或 `3`（叠 `裂` → ≤ `SPLIT_STACK_MAX_SHOTS`）；Ex13A → 段 3 / 发 5；`[裂][裂][火3][裂][火3]` → 段 2 / 发 12 | 运行期 |
| **S7-A04** | **逐值**：§4.3 表 11 行 × 每段 `scalePpm` **逐值相等**（Ex1 `669/837/837/1004`、Ex13A `223/696/277`、Ex4a `270/270/337/405`、Ex4b `437/583/349/874`、Ex7 `198/198/247/198/123/237`、Ex8 `360/450/360/360/180/270`、Ex10 `297/99/247/99/123/108/237`、W7 `626/783/783/432`、Ex14 `648/810/810/540/216`、圆满 `137/171/171/171/205`、全虚 `450/450/300/180`） | 运行期 |
| **S7-A05** | **结 + 通道算术**：Ex1 末段 `810×1240 div 1000 = 1004` vs 同段无结 `675×1240 div 1000 = 837`（≈ +20.0%）；夹具 CH-1 → `HIT 1004`、`BURN 189 mSU/跳`、`RADIUS 20（2.0 格）`（§4.5 三式逐值） | 运行期 |
| **S7-A06** | **三个 MVP 修饰**：`裂` → Ex13A 段 0 发 3 × 223（合计 669）；`延` → `plannedAt` 逐段 +500（`[裂][火3][延][火3][火1]` → `dueAt = [0, 620, 740]`）；`穿` → `pierceLeft = 2` → 最多 3 目标、**每目标不衰减** | 运行期 |
| **S7-A07** | **逆燃 / 逆法未现**：Ex7 / Ex8 / Ex10 / Ex14 的 `backfireMilliSU = 1201 / 1980 / 1210 / 3024`；延后窗口内 `applyHit(kind=HIT)` **调用 0 次**，`BURST` 调用 1 次；DOT / 状态 / 相激 **当帧即时**；W7（逆法未现）→ `backfire == null`、无 `fx.law.*`、`entropyDelta` 仍 5；S7 源码无「失真 / `distortInRuns` / 熵 ≥ 100」判定 | 运行期 + 静态 |
| **S7-A08** | **熵 / 过载事件**：Ex1 → `ENTROPY_ADD` 0 条 + `OVERLOAD_EVENT` 1 条；W7 → 1 条（`delta 5`）+ 1 条；Ex9 → 1 条（`delta 17`）+ **0 条过载**；圆满 → 0 条 `ENTROPY_ADD`、0 条 `OVERLOAD_EVENT` | 运行期 |
| **S7-A09** | **冷却 / 硬直原值**：`chargeReadyAt` 逐例 = `3600`（Ex1/Ex13B/Ex4a/Ex4b）、`2250`（Ex13A/Ex7/Ex8/Ex10）、`2700`（Ex14）、`2475`（W7）、`1575`（Ex9 / 全虚）、`1250`（圆满）、`3000`（P06 的 `totalCost 10`）；`stunUntilMs = 1200`（过载例）或 **0**（Ex13A/圆满/Ex9）；`CastResult.cooldownMs === resolved.casting.finalCooldownMs`（**无乘改**） | 运行期 |
| **S7-A10** | **状态机与拒绝**：`READY → STARTUP → EMIT → RESOLVE → DONE` 单调（不回退）；`COOLING` / `STUNNED` / `BUSY` / `DEAD` 四种拒绝**零副作用**（`chargeReadyAt` / `stunUntilMs` / `events` 三者前后相等）；每次 `beginCast` 恰 1 条 `ACCEPTED` 或 1 条 `REJECTED`；`ACCEPTED` 后必 1 条 `DONE` | 运行期 |
| **S7-A11** | **相激由 `reactionMarks` 驱动**：S7 源码不读 `relation` / `clashTag` / `generateTag`；10 个夹具（对撞 5 + 生 tag 5）**各触发 1 次**、`counts.clash = 1` / `counts.gen = 1`；每条 mark 恰 1 次（不重复、不遗漏）；`蒸爆 HIT = 600×377 div 1000 = 226 mSU`、`焦土 tick = 50×629 div 1000 = 31 mSU × 4 跳` | 运行期 + 静态 |
| **S7-A12** | **无术式三态**：圆满 → 裸击 `[137,171,171,171,205]` 且 `counts.wheel = 1`（第 5 段，`500×205 div 1000 = 102 mSU`）；纯泛（夹具）→ 裸击、`counts.wheel = 0`、`WARN_PURE_PAN` 不进 S7；全虚 → 全段 `UNMAKE`（`450/450/300/180`）、`counts.law = 0`、`entropyDelta 30` | 运行期 |
| **S7-A13** | **并主两行**：Ex4a 每段 2 条行（`TECH_FIRE` + `TECH_WATER`），爆 `[270,270,337,405]` + 流 `[162,162,202,243]`；`coeffPpm = 500` 且 **不再额外 ×0.5**（若把 500 当 50% 再乘一遍 → 逐值 fail）；`fx.command.dualMain` 恰 1 条 | 运行期 |
| **S7-A14** | **无相**：虚显（`chargeModPct == −30`）→ **全段** `damageType = PHASELESS`；非虚显 → `damageType = 段的五行`；**虚段恒 `PHASELESS`**（无论虚显）；`chargeModPct == −30` 与 `entropyDelta > 0` 两读法逐例一致（Ex7/8/9/10/14/W7/全虚 true；Ex1/4a/4b/13A/圆满 false） | 运行期 |
| **S7-A15** | **性能 / 池**：`tick` 单帧 ≤ 1.0 ms（参考机；不含 `world.query`，R-23）；单 cast `shotCount ≤ 12`（`MAX_SHOTS_PER_CAST 18` 是形式上界）；`shoot` 用池（`acquire/release` 次数 == `shotsSpawned`）；**热路径三条（v0.2 · R-11）**：帧内容器扩容 0 次（SoA `PackedInt32Array`）· 新建对象 0 个 · 帧内 string 拼接 0 次；`fxEvent ≤ 96` / `sfxEvent ≤ 48` | 运行期（perf arena） |
| **S7-A16** | **文本闭合**：`S7_KEY_SET` 8 键 zh / en 齐备、无空串；`zh ≤ 18 字` / `en ≤ 44 字符`；键集与 `S5_KEY_SET` / `S6_KEY_SET` **不相交**；`template.combat.*` 串内**不含数字字面量**（`{0}` 占位由 `formatSec7` 传入） | 静态（构建期 lint） |
| **S7-A17** | **虚性种子**：`ext.virtualSeed == 0` → `vrtPpm ≡ 1000`、`flags.virtualScrolled = false`（Ex1/Ex7… 全表在默认 0 下逐值成立）；`seed != 0` 且虚显 → `vrtPpm ∈ [600, 1400]` 且逐段取 S8 序列（夹具 `[700, 1300, 1000, 1000]` → `scalePpm = round(…×700 div 1000)` 等）；`seed != 0` 但**非虚显** → 恒 1000；S7 源码无 `rand()` / `time()` / `hash()` | 运行期 + 静态 |
| **S7-A18** | **S14 锚点可替换**：§8.3 的 9 个量级占位逐项有 owner + 期望量纲；把 `PAN_WHEEL_TICK_MILLISU` 500→600 后**只有** 五行轮 那行的 `HIT` 变（其余断言逐值不变）；把 S5 `TECH_FIRE` 的 `1.00`→`1.2` 后只有火段 `HIT` 变（`segScales` 不变）；**v0.2 增（C2-7）**：改 S5 `TECH_VOID.params.hitBaseMilliSU`（1000→1200）→ 只有虚段 `HIT` 变、`segScales` 不变，且 `appliesFamilyEffects == false` 时不吃家族行 | 运行期 |
| **S7-A19** | **虚主 `techPpm`（v0.2 · R-02 验收）**：`form.technique.kind == 虚主` 且 `coeffPpm = 1060`（Ex9 型 `k=3`；S2 v0.5 起 `VOID_MAIN` 的 `kind` 记 `虚主`）→ `techOf` 返 **1060**（`1000 + 20k`），`scalePpm` 该段按 1060 参与；非虚主虚段（如 Ex8/W7/Ex10 的虚段）→ `techPpm = 1000`；`SINGLE_MAIN` 的 `主` 分支仍 `1000 + 20k`；`kind == 主` 不再用于虚主 | 运行期 |
| **S7-A20** | **实现级三条（v0.2）**：① **DOT 叠加（R-04）**：CH-1 的 `BURN` 终值 `189 mSU/跳` 且**恒 6 跳 / 3.0 s**（`AFF_FIRE.tickCount 4` 不改跳数）；② **并主计数（R-05）**：P09 两行共享 1 发 → `bounceLeft == max(爆 0, 流 3) == 3`、`rowIds == [爆, 流]`（两行都进）；③ **步进（R-12）**：`speed 120`（12 格/s）走 100 步（2 s）→ 位移恰 **2400**（格×10）；`rem` 每步 `mod 1000` | 运行期 |

### 8.2 可执行用例（**20 组**：`操作序列` → `预期执行结果` → `预期事件 / UI 反馈`）

> 记号：`CO(elem×w …)` = 施放这条线（`beginCast` + `tick` 到 `DONE`），`ADV(ms)` = 推进时钟，`RE()` = `ACT_RELEASE`；「scale」= `segScales[]`；`hit` 列按各家族 `HIT` 基准算（`TECH_FIRE`/`TECH_WATER` 等见 §4.6.1）。

| # | 操作序列 | 预期执行结果（关键字段逐值） | 预期事件 / UI 反馈 |
|---|---|---|---|
| **P01** | `CO(火3 火3 火3 火3)`，`CastRequest` 取自 S6 的 Ex1 `RELEASE` | R1–R3 全过；`runtime.request.resolved === preview.resolved`；`order = [0,1,2,3]`；`dueAt = [0,120,240,360]`；`tokenSig` 回验通过 | 1 条 `ACK(ACCEPTED)`；`fx.cast.start` + `sfx.cast.start` |
| **P02** | P01 继续 `ADV` 到 `DONE` | `segScales = [669,837,837,1004]`；`hit = [669,837,837,1004]`（总 **3347 mSU**）；`BURN` = `[66,83,83,100] mSU/跳 × 6 跳`；`shotCount 4`；`durationMs` = 末发落地时刻；`entropyDelta 0`；`overloaded true`；`stunMs 1200`；`cooldownMs 3600` | `fx.shot.spawn.FIRE`×4、命中×4+域跳、`fx.stun.overload`、`OVERLOAD_EVENT` 1 条；**无** `ENTROPY_ADD`；HUD `template.combat.stunned` {0}=1200ms→`1.2` |
| **P03** | `CO(火3 火3 火3 火3)`（= Ex13B，同 Ex1 串） | 与 P02 **逐值相同**（`[669,837,837,1004]` / 3600 / 1200）；`spellName 禁·炎` 回显一致 | 同 P02（`CastResult` 除 `castId` 外 byte-level 相同） |
| **P04** | `CO(裂 火3 火3 火1)`（Ex13A） | `segScales = [223,696,277]`；`shotsTotal = [3,1,1]`；段 0 三发各 **223**（合计 669）；`shotCount 5`；`totalCost 9` → `cooldownMs 2250`、`stunMs 0`、`overloaded false`；`entropyDelta 0` | `fx.shot.spawn.FIRE`×5；**无** `fx.stun.overload` / **无** `OVERLOAD_EVENT`；HUD 冷却显 `2.2`（`formatSec7(2250)` → `2.2`）|
| **P05** | 对照：P02 末段 vs P04 段 1（同 `e100 375`、同 `techPpm 1240`、同 `multPpm` 不同 1800 vs 1500） | Ex1 末段 `675→810→1004`（结生效）；**去掉结**（把 `isCoda` 置 false 的夹具）→ `837`；**+19.95% ≈ +20%**；`裂` 段（P04 段 0）`300→450→180→223`（先链后结） | 无（数值断言） |
| **P06** | `CO(裂 火3 延 火3 火1)` | `plannedAt = [0, 620, 740]`（段 1 因 `延` +500）；`segScales = [223,696,277]`（`延` 不改 damage）；`totalCost 10` → `overloaded true` → `cooldownMs 3000`、`stunMs 1200`；`shotsTotal [3,1,1]` | `fx.shot.spawn.FIRE`×5 但段 1 在 t=620 出生；`OVERLOAD_EVENT` 1 条；HUD `stunned` |
| **P07** | `CO(穿 火3 火3 火1)` | `segScales = [558,696,277]`（无 `裂` → 段 0 `450→558`）；`pierceLeft = 2`；对 3 个目标各 1 次 `HIT 558`（**不衰减**）；`totalCost 8`（`W 7` + 穿 1）→ `cooldownMs 2000`、`stunMs 0`；`entropyDelta 0` | `fx.shot.pierce`×2；命中 3 次 `fx.shot.hit.FIRE` |
| **P08** | `CO(引 火3 火3)`（`引` 属 V1，夹具；不再施加其它修饰） | `segScales = [465,695]`（`W 6`→法 1250；`techPpm 1240`）；`dueAt` 初值 `[0,120]`；段 0 命中 `t_h` → `dueAt[1] = min(120, t_h)`、`pulled = true`；`isCoda` 仍是段 1（`695` 含结） | `fx.shot.pull` 1 条；段 1 提前出生 |
| **P09** | `CO(火3 火3 水3 水3)`（Ex4a 并主 沸） | 每段 2 条行：爆 `[270,270,337,405]` + 流 `[162,162,202,243]`；`coeffPpm 500` **只乘一次**；流带 `BOUNCE 3` + `SLOW 300‰ / 2.0 s`（原值不缩放）；`shotCount 4`；`cooldownMs 3600`、`stunMs 1200` | `fx.command.dualMain` 1 条（`beginCast`）；`fx.shot.spawn.FIRE`×2 + `fx.shot.spawn.WATER`×2；`fx.shot.bounce`×3；`OVERLOAD_EVENT` 1 条 |
| **P10** | `CO(火3 水3 火3 水3)`（Ex4b 单主 水） | `segScales = [437,583,349,874]`；`technique = TECH_WATER`（流 600）→ `hit = [262,349,209,524]`；`SLOW 300‰ / 2.0 s` 每段；`cooldownMs 3600` | `fx.command.*` **无**（单主）；命中 4 次 |
| **P11** | `CO(火2 火2 水2 木2 金1 虚1)`（Ex7 泛相 + 逆燃） | `segScales = [198,198,247,198,123,237]`（`balPpm 1100` 已含）；`backfire.pool = **1201**`；`applyHit(kind=HIT) = 0` 次直到 `t_h + 1200` → `BURST 1201`（半径 1.0 格）；虚段（段 5）**无相直击 237**（进 pool）；`entropyDelta 3`；`cooldownMs 2250`、`stunMs 1200` | `fx.law.LAW_FIRE`（记录）+ `fx.law.LAW_FIRE.burst`（爆发）；`ENTROPY_ADD{3}` 1 条；`OVERLOAD_EVENT` 1 条；HUD `template.combat.backfire` {0}=`1.2` |
| **P12** | `CO(火2 火2 虚2 水2 木1 金1)`（Ex8 单主 火） | `segScales = [360,450,360,360,180,270]`；段 2 是虚段 → `UNMAKE`（`techPpm = 1000`，非虚主）→ 直击 360 进 pool；`pool = **1980**`；`entropyDelta 6`；`cooldownMs 2250`；全段 `damageType PHASELESS` | `fx.hit.phaseless`（每次命中）；`ENTROPY_ADD{6}`；`fx.law.LAW_FIRE(.burst)` |
| **P13** | `CO(火3 火1 水2 木1 金1 土1 虚1)`（Ex10 泛相 + 逆燃） | `segScales = [297,99,247,99,123,108,237]`；`pool = **1210**`；`entropyDelta 3`；`cooldownMs 2250` | `ENTROPY_ADD{3}`；`fx.law.LAW_FIRE(.burst)` |
| **P14** | `CO(水3 水3 水3 虚2)`（W7，**逆法未现**） | `segScales = [626,783,783,432]`；`technique = TECH_WATER` → `hit = [375,469,469,432]`；`backfire == null`；`counts.law = 0`；`entropyDelta **5**`；`cooldownMs **2475**`、`stunMs 1200`；`flags.backfire = false` | **无** `fx.law.*`；`ENTROPY_ADD{5}` 1 条；`OVERLOAD_EVENT` 1 条；「逆法未现」只在 S6 的 `infoLine`（S7 不发） |
| **P15** | `CO(火3 火3 火3 火2 虚1)`（Ex14 过载 + 虚显） | `segScales = [648,810,810,540,216]`；`pool = **3024**`；`entropyDelta 3`；`cooldownMs **2700**`（`3000×90 div 100`）；`stunMs 1200` | `ENTROPY_ADD{3}`；`OVERLOAD_EVENT`；`fx.law.LAW_FIRE(.burst)` |
| **P16** | `CO(水3 火3 火3)` / `CO(火3 金3 金3)` / `CO(金3 木3 木3)` / `CO(木3 土3 土3)` / `CO(土3 水3 水3)` **以及** `CO(火3 土3 土3)` / `CO(木3 火3 火3)` / `CO(土3 金3 金3)` / `CO(金3 水3 水3)` / `CO(水3 木3 木3)` | 10 个夹具 `scalePpm` 各 **377/377/754**（前 5）或 **504/629/754**（后 5）；`counts.clash = 1`（前 5）/ `counts.gen = 1`（后 5）；蒸爆 `HIT 226 mSU` + `BLIND 800 ms`；焦土 `31 mSU/跳 × 4 跳`、2.0 s；砍/破土/截流/矿脉/凝露/抽枝 **百分比与计数照原值**（`150‰` / `200‰` / `300‰` / `+1` / `+1` / `+1`） | 前 5：`fx.command.clash` + `fx.clash.<formId>`；后 5：`fx.gen.<formId>`（无号令） |
| **P17** | `CO(木1 火1 土1 金1 水1)`（圆满）与 `CO(虚3 虚3 虚2 虚1)`（全虚） | 圆满：`segScales = [137,171,171,171,205]`、`hit` 同值、`counts.wheel = 1`（`102 mSU` @ 段 4）、`cooldownMs 1250`、`stunMs 0`、`entropyDelta 0`；全虚：`[450,450,300,180]`、`counts.law = 0`、`counts.wheel = 0`、`entropyDelta 30`、`cooldownMs 1575`、`stunMs 0` | 圆满：`fx.wheel` 1 条；全虚：`fx.hit.phaseless`×4、`ENTROPY_ADD{30}` 1 条、**无** `OVERLOAD_EVENT`（`totalCost 9`） |
| **P18** | `CO(火3 火3 火3 火3)` → 立刻 `RE()` → `ADV(1200)` → `RE()` → `ADV(2400)` → `RE()` → `ADV` 到 3600 → `RE()` | 第 1 次 `RE` 起于 `DONE` 之前 → `REJECTED(BUSY)`；`ADV(1200)` 后 `RE` → `REJECTED(COOLING)`（且 `stun` 已过：`stunUntil 1200`）；`ADV(2400)`（t=3600）→ `RE` **接受**（`ACCEPTED`）→ 新 `castId`；`chargeReadyAt` 在 t=3600 变为 ready → `fx.cooldown.end` 1 条 | 3 条 `ACK`（1 `ACCEPTED` + 2 `REJECTED`）在首轮；`fx.cooldown.end` 1 条；`sfx.reject`；HUD `template.combat.stunned` {0}=`1.2`（起手瞬间）/ 冷却中 `template.combat.cooling` {0}=`2.4`（t=1200 时） |
| **P19** | `CO(裂 裂 火3 裂 火3)`（最坏发数；`totalCost 12`） | `shotsTotal = [9, 3]`（段 0 两枚 `裂` → 3² = 9，**截到 9**；段 1 一枚 → 3）→ `shotCount **12**`；`segScales`：段 0 `375→60→74`、段 1 `468→187→224→277`（`W 6`→法 1250，`techPpm 1240`）；`tick` 单帧 ≤ 1.0 ms；`shotCount ≤ MAX_SHOTS_PER_CAST(18)` | `fx.shot.spawn.FIRE`×12；`flags.splitClamped = true`（段 0 的 3²=9 未截；若 3 枚 → 27 截 9）；池 `acquire/release` 各 12 |
| **P20** | 文本 lint（构建期） | `S7_KEY_SET` 8 键：zh / en 齐备；与 `S5_KEY_SET`、`S6_KEY_SET` 无交集；串内无数字字面量（`{0}` 由 `formatSec7` 填）；`template.combat.*` 只出现在 HUD（不进 `fxEvent`） | lint 0 err；`S7_KEY_SET` 计数 == 8 |

### 8.3 占位数值清单（**S14 锚点表入口**）

| # | 占位 | 当前值 | 量纲 | 归属 / 可替换方式 |
|---|---|---|---|---|
| 1 | `SEG_GAP_MS` | 120 | ms | 节奏（S7）；改它只改 `plannedAt` 递推 → P02/P04 的 `dueAt` 重算，`segScales` 不变 |
| 2 | `SPLIT_FAN_MILLIRAD` | 262（≈15°） | mrad | 手感（S7）；只改 `fireSegment` 的方向 |
| 3 | `SHOT_SPEED_CELLS_PER_S` | 12 | 格/s | 手感（S7）；改它改 `durationMs`，不改 `hit` |
| 4 | `SPLIT_STACK_MAX_SHOTS` | 9 | 发 | 上界（S7）；`[裂][裂]` 的截断点（附录 C-9） |
| 5 | `PAN_WHEEL_CYCLE` | 5 | 段 | 频率（CN-002 §6.4 `[占位]`） |
| 6 | `PAN_WHEEL_TICK_MILLISU` | 500 | mSU | 量级（S7 占位；附录 C-5） |
| 7 | `PAN_WHEEL_RADIUS_TENTHS` | 20 | 格×10 | 尺寸（S7 占位；附录 C-5） |
| 8 | `BARE_HIT_MILLISU` | 1000 | mSU | 量级（S7 占位） |
| 9 | `UNMAKE_HIT_MILLISU` | 1000 | mSU | **fallback**（v0.2 · C2-7：S5 v0.3 §4.7.7 已落 `TECH_VOID.params.hitBaseMilliSU = 1000`；S7 优先读 `params.hitBaseMilliSU`，缺键才用本常量；S14 标定改 S5 的 `params`，**本行不再单独标定**；附录 C-2 已关闭） |

> 其余 §3.9 常量（`TICK_GRID_MS` / `SHOT_MAX_MS` / `BOUNCE_RANGE_TENTHS` / `SIM_STEP_MS` / 池与缓冲 / `FLASH_MIN_GAP_MS` / `HIT_REPEAT_GUARD_MS` / `INPUT_BUFFER_MS`）属**工程阈值**，不交 S14 锚点表。
> S5 §4.7 的 47 条 `params` 全为 `[占位·待 S14 标定]` —— **它们不在本表**（S7 不改 S5 的数）；S14 标定 `params` 后，S7 的断言按新值重算（S7-A18 已验「改数不改规则」）。

### 8.4 穷举 / CI 断言（交 S14）

| # | 穷举 | 期望 |
|---|---|---|
| **X1** | 全部 `(段数 1..6) × 权重 {1,3} × 属性 {5+虚}` 的可构造线（`totalCost ≤ 12`）→ 算 `scalePpm` | 与 §4.3 公式逐值一致；`scalePpm ∈ [0, 1800×1240 div 1000 ×…]` 不溢出（int32 安全：上界 `1500×1800 div 1000 = 2700 → ×1240 div 1000 = 3348`） |
| **X2** | 7 主态（`SINGLE_MAIN` / `DUAL_MAIN` / `VOID_MAIN` / `PAN` / `PERFECT` / `PURE_PAN` / `VOID_ONLY`） | 与 §4.6 的 6 个分支一一对应：`technique != null` → §4.6.1–4.6.3；`== null` → §4.6.4/4.6.5/4.6.6；无遗漏、无双重 |
| **X3** | 修饰组合（3 修饰 × 位置 × 类型 3 种）→ `chainPpm` / `shotsTotal` / `plannedAt` | `shotsTotal ∈ {1,3,9}`；`chainPpm ∈ {1000,400,160}`；`延` 只改 `plannedAt`；`穿` 只改 `pierceLeft` |
| **X4** | 36 个有序属性对 → 5 激 + 5 生 的边界 | 每条 `激` 边界恰 1 条 `CLASH` mark、每条 `生` 边界恰 1 条 `GEN` mark（`抚/乱/役/叠/承` 0 条）→ S7 的 `counts.clash/gen` 逐边界一致 |
| **X5** | 全部含 `LAW_FIRE` 的 MVP 线 → `backfire.pool` | `pool == Σ hit`（单目标）；`pool ≤ 6 段 × 3 发 × 最大值`；`BURST` 恰 1 次；`pool == 0` → 0 次 |
| **X6** | 随机 10⁵ 步 op 序列（`RELEASE` / `ADV` / `SWITCH_LINE` / `REJECT` 混合） | 不变量：`canRelease` 互斥（`chargeReady` + `stun` + `activeCast`）；每 `beginCast` 恰 1 条 `ACK`；`ACCEPTED` 后必 `DONE`；`CastResult` 统计非负；无 `REJECTED` 副作用 |

### 8.5 文本 lint（`S7_KEY_SET`，8 键）

| 检查 | 规则 |
|---|---|
| 闭合 | 8 键 zh / en 齐备、无空串、无未替换 `{0}` |
| 长度 | `zh ≤ 18 字` / `en ≤ 44 字符`（`[占位]`；与 S6 的 22/52 同量级，HUD 更紧） |
| 互斥 | `S7_KEY_SET ∩ S5_KEY_SET = ∅`、`S7_KEY_SET ∩ S6_KEY_SET = ∅`；`template.combat.*` 前缀专属 S7 |
| 无数字 | 串内**不得**出现任何数字字面量（`1.2` / `1200` / `0.6` 等）；秒数一律经 `{0}` + `formatSec7`（S7 §4.10，向下取整 0.1 s） |
| 禁用词 | 建筑 / 地点专名不得出现（S5 §2.4） |
| 不重复 S5 | 法相名 / 逆法名 / 对撞名 / 生 tag 名 **不得**在 S7 另建键（用 `form.<formId>.name`） |

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.2** | 2026-12-23 | **AR-002 回修（T25）+ 改读 S5 v0.3 `params.<键>` + S2 v0.5 `虚主` kind**（数值 / 11 行复算表 / 20 用例逐值不变）：① **R-04** §4.5 加「DOT 叠加规则」（同通道每跳量 `absAdd`、跳数/时长取家族基准 → CH-1 = 6 跳）；② **R-05** §4.6.2 共享 `Shot` 计数字段取 `max`、`rowIds` 两行都进、P09 锁 `bounceLeft = 3`；③ **R-08** `tokenSig(request.tokens)` 回验（§1.4 R2 / §5.1，S6 v0.2 的 `CastRequest.tokens`）；④ **R-11** §5.9 / §7.4 / S7-A15 改「三条可测」（SoA 并行列扩容 0 次 / 新建对象 0 个 / 帧内 string 拼接 0 次）+ 超 1.0 ms 下沉 C#；⑤ **R-12** §4.9 步进改余数累加（`rem += speed × SIM_STEP; pos += dir × (rem div 1000); rem = rem mod 1000`；120 → 100 步 = 2400）；⑥ **R-18** `beginCast(request, world, now)`（删 `run`）；⑦ **R-19** 措辞「同 `dtMs` 序列确定（I9）；帧长只改演出时刻」；⑧ **R-20** `FAN_DIR[dir][k]` 8 向定点表（`SPLIT_FAN_MILLIRAD` 仅文档值）；⑨ **R-23** `world.query` 切分（单次 ≤ 0.2 ms、每帧 ≤ 18 次）归 S9/工程、UI 树重建不在 S7；⑩ **R-25** `LAW_FIRE` 爆发恒 `PHASELESS`（§4.7.2）；⑪ **R-03** §4.8 改读 `reactionMarks[].formId`（删自建反查表）；⑫ **R-01 / C2-7** 全表改读 `S5 v0.3 §4.7.7 params.<键>`（47 条落值；`UNMAKE_HIT_MILLISU` 降 fallback，§8.3 第 9 项）；⑬ **S2 v0.5 R-02** 虚主段 `techPpm = 1060` → 新增 **S7-A19**；新增 **S7-A20**（DOT 189/6 跳、并主 `bounceLeft 3`、步进 2400）；断言 18 → **20**；附录 C 的 C-2 / C-4 / C-6 / C-7 / C-9 / C-10 / C-11 标关闭（或登记） |
| **v0.1** | 2026-12-23 | **首版**（T23）：§1 职责边界与入参读取契约（R1–R3）· §2 目标与体验映射（P1–P6 / 6 目标 / MV P 分层 / 战场口径）· §3 数据契约（`CastRequest` 消费契约 / `CastRuntime` / `SegmentRuntime` / `CastResult` / `Shot`·`HitEvent` / `fxEvent`·`sfxEvent` ID / `CombatWorld` 占位 / 枚举 / 常量表）· §4 规则（时序模型 §4.1 · `execOrder` 与 `引` §4.2 · **段强度合成式 + 11 行复算表** §4.3 · 修饰链（裂/延/穿 + V1 引/返/爆 + 镇→S8）§4.4 · 通道表 + CH-1 例 §4.5 · 6 家族/并主/代主/圆满/纯泛/**虚段（`TECH_VOID` 原型决策 D-1）** §4.6 · **逆燃** §4.7 · 相激 10 夹具 §4.8 · 命中与形状 §4.9 · 冷却/硬直 §4.10 · 熵接口 §4.11 · 输入 §4.12 · 可访问性 §4.13）· §5 算法与流程（`beginCast`·`buildExecPlan`·`scaleOf`·`applyModChain`·`fireSegment`·`resolveHit`·`tick`·`finishCast`·对象池）· §6 边界 B-01..B-24 · §7 契约（输入/输出/不变量 I1–I13/性能/与 S8 双向接口清单/与 S6 ACK 协议）· §8 验收（**18 断言** + **20 用例** + 9 占位 + **6 穷举** + 文本 lint）· 附录 B 条款对照 · 附录 C 缺口 C-1..C-11 · 附录 D `S7_KEY_SET` 8 键 |

---

## 附录 B · 与 CN-002 v2.4 的条款对照

| CN-002 条 | 内容 | S7 落点 | 一致性 |
|---|---|---|---|
| §4.1 | 五基础属性 → 五术式家族 | §4.6.1（6 家族执行形态） | 一致（只加「怎么执行」，不加数值） |
| §4.3 | 修饰（不占权重，附其后最近爻） | §4.4（裂/延/穿 执行；V1 引/返/爆；镇→S8） | 一致（`镇` 口径见附录 C-1） |
| §4.4 | 虚：五逆法 / 反 4 条通用规则 / 熵 | §4.7（逆燃 / 无相 / 虚性种子）；§4.11（熵只发事件） | 一致（`全虚` 细节见附录 C-10） |
| §4.4 逆燃 | 「伤害不立刻结算：延迟 1.2 秒后按累计全额爆发」 | §4.7.2（`pool` + `BACKFIRE_DELAY_MS 1200` + 半径 1.0 格） | 一致（读法见附录 C-3） |
| §6.4 并主 | 两术式各 50% 共享段序 | §4.6.2（每段 2 行、`coeffPpm 500`、共用段序/命中集） | 一致（叠序/合并归 S7，附录 C-6） |
| §6.4 泛相 | 代主 50%、附性/痕味 ×0.5、全段 +10% | §4.6.3 + §4.3 的 `balPpm 1100` | 一致（附性/痕味 系数由 S2 给） |
| §6.4 圆满 | 每 5 段 1 次「五行轮」 | §4.6.4（`PAN_WHEEL_*` 三占位） | 骨架一致（数值 S7 立占位，附录 C-5） |
| §6.5 段与节奏 | 每爻 = 一段、段强度 ∝ E × 势、结末段 +20%、引提前 | §4.1（段 = 时间单位）/ §4.3（式）/ §4.2（引） | 一致 |
| §6.6 冷却/过载 | `finalCooldownMs`、过载硬直 1200、虚显 −30% | §4.10（只读、原值、只此一处用） | 一致 |
| §6.2 相激 | 对撞 5 名 / 生 tag 5 名（文本 + 范围效果） | §4.8（10 行执行表 + `boundaryScalePpm` D-6） | 一致 |
| §7 示例 | 14 组 + W7 | §4.3 复算表（11 行）+ §8.2 P02–P17 | 一致（`e100`/`T`/`p` 与 S2 §8.2 逐值） |
| §13.1 MVP | 5+虚、3 修饰、2 线 × 12 念、九档全上、虚 只 1 条逆法 | §2.3（分层）/ §4.4（3 修饰）/ §4.7（只 `LAW_FIRE`） | 一致 |
| §9.3 预览 | 一次性显示 念费/冷却/过载·熵/距下一档差 | **不属 S7**（S6 的 `PreviewView`） | 边界清楚 |
| §4.4 反抗性 | 无相：抗性半效 / 易伤不生效 | §4.7.3（S7 只设 `damageType`，结算在 S9） | 一致（分工写明） |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 发现 | 位置（上游） | 影响 | S7 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | **「镇」的语义**：任务卡写「`镇` 定身」，但 S4 v0.2 §3.1/§3.3 定义 `MOD_QUENCH`（镇）= **1.0 泄熵修饰**，`implementer = S8`、`scope = V1` | S4 §3.1 / §3.3（vs 任务卡口径） | 若按「定身」实现 → 与 S8 的泄熵冲突 | S7 **依 S4（权威）**：`QUENCH` 不实现（忽略 + 日志），MVP 不进（S1 `E-09` 已拦） | 若用户原意是「控制类定身」→ 需回改 **S4**（并牵动 S5 §3.3 / S14）；否则 S4 不必改 |
| **C-2** | **`TECH_VOID` 无原型**（S5 C-4）：§4.7.1 行写「无原型〔C-4，待 S7/S8 补〕」、`params` 只给 `1.00`、`触发=施法即起`、`作用域=段属性由虚性种子定(S8)` | S5 §4.7.1 `TECH_VOID` 行 / S5 C-4 | 虚主 / 全虚 的段「做什么」无人写 | **〔v0.2：已关闭 — S5 v0.3 §4.7.7 已落 `TECH_VOID.params.{hitBaseMilliSU: 1000, appliesFamilyEffects: false}`；S7 改读 `params`，`UNMAKE_HIT_MILLISU` 降 fallback（C2-7）〕** **S7 补 MVP 可执行原型（D-1）：虚段 = 无相直击 1.00 × `scalePpm`**（不新增数值，量级读该行已有的 `1.00`；无 DOT/域/状态/相激）；理由见 §4.6.6；`UNMAKE_HIT_MILLISU` 作 fallback | 建议 **S5 v0.3** 给 `TECH_VOID` 的 `params` 补 2 个字段（`hitBaseMilliSU: 1000`、`appliesFamilyEffects: false`）并销 C-4；S7 届时改读该字段 |
| **C-3** | **`LAW_FIRE` 数值列的「`1.00 SU × 段数累计`」读法歧义**：若按字面（每段固定 1.00 SU、不吃段强度/术式系数）则与 S4 §4.4「段强度 = E100 × 势」双轨 | S5 §4.7.5 `LAW_FIRE` 数值列 | 「累计」可能是「固定 1.00×段数」或「Σ 段直击」 | S7 取 **Σ 段直击**（`pool = Σ hit.milliSU`，已含 势/链/结/系数/均衡/种子）—— 避免对同一段二次缩放；`CastResult.backfireMilliSU` 记 `pool` | 建议 **S5 v0.3** 把该句改为「累计 = Σ 各段直击量（口径见 GDD-S7 §4.7.2）」；或 S14 裁定后回写 |
| **C-4** | **「念点」未定义基数**：S5 §4.7.1「护体 `0.20 × 念点`」、§4.7.3「护体 `0.10 × 念点`」——「念点」是**总念费**还是**该段 `w`**？ | S5 §4.7.1 / §4.7.3 | 护体量级差 4–10 倍 | **〔v0.2：已关闭 — S5 v0.3 §4.7 表头 + §3.1.1 已定「念点 = 该线 `totalCost`（含修饰）」（R-24）；S7 保持 D-4〕** S7 取 **`resolved.base.totalCost`（总念费）**（同线一致；与 S1 的「念点 = 基础权重」词义一致，但取**整线**口径，D-4） | 建议 S5 v0.3 加 1 句定义（「念点 = 该线 `totalCost`」）；S14 若要按段 `w` → 改 S5 + S7 各 1 处 |
| **C-5** | **「五行轮」无数值行**：CN-002 §6.4 只写「每 5 段触发 1 次「五行轮」范围效果 `[占位]`」，S5 §4.7 无对应 `params` 行（`technique == null` → 无 `TECH_*` 行） | CN-002 §6.4；S5 §4.7 | 圆满 的「范围效果」无 owner 也无量级 | S7 立 3 个占位常量：`PAN_WHEEL_CYCLE 5` / `PAN_WHEEL_TICK_MILLISU 500` / `PAN_WHEEL_RADIUS_TENTHS 20`（`[占位·待 S14]`），交锚点表 | 建议 **S5 v0.3** 或 **CN-002 §6.4** 补 1 行（把三值搬进 `params`），S7 改读表；或 S14 直接在锚点表定 |
| **C-6** | **并主的「叠加次序 / 范围合并 / 段序」S5 明确归 S7**，但无既有约定 | S5 §4.7.2 第 2 条 | 无约定 → 实现各异 | **〔v0.2：已关闭 — S5 v0.3 §4.7.2 已引 GDD-S7 §4.6.2；S6 v0.2 §4.6 落 `entries[].boundaryIdx` 供对齐〕** S7 定 **D-2**：① 次序 = 属性升序 `A → B`（固定）；② 半径**不合并**（各生成各的 `Area`）；③ **共用**段序 / 命中集 / `shotsTotal`（`裂` 不按家族翻倍）；④ `coeffPpm 500` 只乘一次 | 建议 **S5 v0.3** 在 §4.7.2 加 1 句引用 GDD-S7 §4.6.2（不改数值） |
| **C-7** | **「施法后硬直」的起算点未写**：S1/CN-002 说「施法后硬直 1200 ms」——从**起手**还是**施法结束**？逆燃 会把施法拉长 1.2 s → 两种读法差 1.2 s | S1 §5.3 `castingOf`；CN-002 §6.6 | 硬直挡后续施放的时间点不同 | **〔v0.2：已登记 — CN-002 v2.4 §6.6 补 1 句「硬直自起手计时」（`stunUntilMs = castStartMs + CAST_SETTLE_MS(0) + overloadStunMs`）；S1 未改〕** S7 取 **`castStartMs + CAST_SETTLE_MS + overloadStunMs`**，`CAST_SETTLE_MS = 0`（占位）；即 MVP 施法瞬时 → 从起手计；逆燃 不顺延硬直/冷却 | 建议 **S1 v0.4** 或 CN-002 §6.6 补 1 句「硬直自起手计时」；若用户要「自施法结束」→ 只改 S7 §4.10 的 `CAST_SETTLE_MS`（1 个常量） |
| **C-8** | **对撞 / 生 tag 的「落点」无定义**：S3 §3.3 只给名字与效果标签，S5 §4.7.6 只给「落点」，未定「后段未命中时落点在哪」 | S3 §3.3；S5 §4.7.6 | 空放（B-16）/ 无目标 时，域放哪 | S7 定：落点 = **该段命中点**；无命中 → **射程末端 / `RECT` 前缘**（`[占位]`）；`CLASH`（`sink EVENT`）空放仍触发；`GEN`（`sink ON_TARGET`）不触发 | 建议 S3/S5 各加 1 句（「落点由 S7 的命中点定，空放取射程末端」） |
| **C-9** | **同爻多修饰的叠乘 vs 正交**：S4 §4.2 说「按链序叠乘、顺序有意义（`[裂][延][火3] ≠ [延][裂][火3]`）、数值行为由 S7 定义」，但 S4 没给「多枚同种修饰」的规则；S5 只有单枚 `params` | S4 §4.2 / §5.3；S5 §3.3 | ① 链序是否有数值差 ② `裂 × 2` 是 9 发还是 3 发 | **〔v0.2：已关闭 — S4 v0.3 §4.2 已改写为「同种叠乘、异种正交」（`裂` 同种 `3^k` / `400^k`，截 `SPLIT_STACK_MAX_SHOTS 9`）〕** S7 定：① **`裂`/`延`/`穿` 三类效果正交**（`裂` 只改发数与每发量、`延` 只改时刻、`穿` 只改目标数）→ **三类互不干扰，链序不产生数值差**（`[裂][延][火3]` ≡ `[延][裂][火3]`）；② 同种叠乘：`裂` = `shotsTotal = 3^k`、`chainPpm = 400^k`，**截断 `SPLIT_STACK_MAX_SHOTS 9`**；`穿` = 加算；`延` = 加算（`500×k`） | 建议 **S4 v0.3** 把 §4.2 改写为「同种叠乘、异种正交」，并给「多枚 `裂`」上限（或判为构建期 warning 禁止同种重复）；S14 定 `SPLIT_STACK_MAX_SHOTS` |
| **C-10** | **全虚（`VOID_ONLY`）的 `虚显` 自相矛盾**：S5 §4.7.5 称全虚「`虚显 == false`、不出 `INFO_LAW_NOT_PRESENT`」；但 S2 §4.4/§4.9 的 `虚显 = (A[虚] > 0) && (A[虚]×100 ≥ 5×T)` 在全虚（`A[虚] == T`）**成立** → `chargeModPct = −30`、`entropyDelta = 30`（S2 §6-#8 亦写 `entropyDelta=30`）、且 S2 §5.8 第 6 行 `visVoid && inverseLaws == []` 会出 `INFO_LAW_NOT_PRESENT` | S5 §4.7.5（vs S2 §4.9 / §5.8 / §6-#8） | 全虚的冷却（1575 或 2250）、熵（30 或 0）、是否显 info 三处口径打架 | **〔v0.2：已定向 — 主理人 2026-12-23：全虚 `虚显 = true`（S2 为唯一判定源）；S5 v0.3 已改 4 处并关 S5 C-4；S7 的 P17 / §4.10 无需改〕** S7 **依 S2**：`虚显 = (casting.chargeModPct == −30)` → 全虚 = 虚显 → `cooldownMs 1575`、`stunMs 0`、`entropyDelta 30`（P17 锁定）；info 是否显示属 S6 的渲染，S7 不涉 | 需 **S5 v0.3** 改 §4.7.5 该句，**或 S2 v0.5** 在 §5.8 给 `VOID_ONLY` 加例外（二选一，**请用户/主理人裁定**） |
| **C-15** | **§4.3 逐值表 `Ex10` 行是 7 段线**（`火3 火1 水2 木1 金1 土1 虚1`，7 段）——DEF-05 后 S1 `MAX_ELEMENT_RUNES = 6`，该行**不可构造**，逐值无法锁定 | 本文件 §4.3 表 | S7-A04 逐值锁定的可复算性 | **〔v0.3：已关闭 — 换成 6 爻线 `木1 火1 土1 金2 水2 虚3` 并按 §4.2 实算：`W=10` / `multPpm=1800` / `PAN 禁·泛妄·妄` / `panBalancePpm=100` / `代主(虚,500)` / `e100 100·125·125·250·250·300` / `intPpm 180·225·225·450·450·648` / `scalePpm 99·123·123·247·247·712`〕** |
| **C-16** | **§4.7.4 的 `virtualFactorPpm` 需要「虚显」标志位**，但 S2 的 `ext` 只给 `{entropyDelta, virtualSeed}`，无 `virtualVisible` 布尔 | S2 §4.4/§4.9（`ext` 输出）；本文件 §4.7.4 | 逆燃 池的虚种子是否参与（有虚段但 `虚显 == false` 时的取整路径） | S7 实现取「有虚段即取种子」（§4.7.4 现行读法）；**建议 S2 在 `ext` 补 `virtualVisible`**（待 S2/S8 定口径） |
| **C-17** | **§4.6 家族 DOT / 域 / 状态（`BURN` / `SLOW` / `WARD` / `BLIND`）的逐 tick 落地**未纳入 S7 参考实现：文档给「每跳量 `absAdd`、跳数/时长取家族基准」，但逐 tick 的 `hitMilliSU` 拆分与 `HIT_REPEAT_GUARD_MS` 交互未逐值锁定 | 本文件 §4.5 / §4.6；S5 §4.7.7 `TECH_*` / `GEN_*` | S7-A20 的 189 / 6 跳只有总量断言，无逐跳断言 | 交 **S14 锚点表**（§8.3）逐项标定；S7 实现只做总量 + 跳数 + 间隔三项 |
| **C-19** | **§4.4 字面 `3^k` / `400^k` 与 `SPLIT_STACK_MAX_SHOTS 9` 的截断不自洽**：`k = 3` 时 `400^3 = 64`（`chainPpm`），但 `3^3 = 27` 被截到 9 → 「每发 6.4% × 9 发」与「每发 6.4% × 27 发」两条读法并存；X3 判据只允许 `chainPpm ∈ {1000, 400, 160}` | 本文件 §4.4；S4 §4.2 | `裂 × 3` 的实际伤害总量差 3 倍 | **〔v0.3：已关闭 — §3.9 新增 `SPLIT_STACK_MAX_COUNT = 2`；§4.4 改为 `kEff = min(kSplit, 2)` 后再叠乘，链与发数同封顶（`chainPpm ∈ {1000,400,160}`、`shotsTotal ∈ {1,3,9}`）〕** |
| **C-20** | **`sfxEvent ≤ 48` 的占位上界与「每次命中都配音」的 3-hit 口径不自洽**：§3.6 注把 `fxEvent` 按「12 发 ×（1 spawn + 3 hit）」算，同口径下 sfx 为 `cast.start + cast.finish + stun + cooldown.end`（4）+ 12 `spawn` + 36 命中 + 相激 6 = **58 > 48** | 本文件 §3.6（数量上界注） | 音频侧事件预算差 10 条；实现若按 3-hit 配音即破 48 | **〔v0.3：已登记 — spike1 实测（ADR-004 §5.1 V1）：表内可达模板 **34** 条（12 spawn + 12 落地命中 + start/finish/stun/cooldown 4 + 相激 6）≤ 48 **过门**；严格 3-hit 界 **58** 记 `sfx_events_strict_bound`，**待 design 裁定**〕** 建议二选一：① 上界改 **64**（不动实现）；② 给 `sfx.shot.hit` 加 `SFX_HIT_MIN_GAP_MS 200` 合并闸（与 `FLASH_MIN_GAP_MS` 同式）→ 最坏 34 |
| **C-11** | **S6 的 `formatSec` 位值错 10 倍**：S6 v0.1 §4.7 定义 `formatSec(ms) = (ms div 100) + "." + ((ms mod 100) div 10) + " s"` → `3600 → "36.0 s"`、`2475 → "24.7 s"`、`525 → "5.2 s"`（正确应为 `3.6 s` / `2.4 s` / `0.5 s`——把 ms 当成「百分秒」了） | S6 §4.7 / §4.3 的 `rows.cooldown` | 织台三行数字的冷却读数 ×10；若 S7 沿用则 HUD 同样 ×10 | **〔v0.2：已关闭 — S6 v0.2 已把 `formatSec` 改为 `(ms div 1000) + "." + ((ms mod 1000) div 100)`（与 S7 `formatSec7` 同式同串；18 行 / 21 处示例串同步，S6-A19）〕** S7 自持 **`formatSec7`**（§4.10：`(ms div 1000)` + `((ms mod 1000) div 100)`，向下取整 0.1 s）→ `3.6 / 2.4 / 2.2 / 2.7 / 1.5 / 1.2`；**不改 S6**，只在附录登记 | 建议 **S6 v0.2** 只改 §4.7 一行（`div 100` → `div 1000`、`mod 100 div 10` → `mod 1000 div 100`），并把 §4.3 / §8.2 的示例串同步；**键不变**，S6 与 S7 的 `{0}` 同为秒数字符串 |

---

## 附录 D · S7 自持文本键（`S7_KEY_SET`，8 键 × zh / en）

| `textKey` | args | zh | en | 用途 / 何时出现 |
|---|---|---|---|---|
| `template.combat.cooling` | 0 `sec`（`formatSec7`，1 位小数） | `{0} s 后可再施` | `Ready in {0} s` | 该线冷却中（HUD 充能环旁）；`cooldownMs` 倒数由 S10 传值 |
| `template.combat.stunned` | 0 `sec` | `过载硬直 · {0} s` | `Overloaded · stunned {0} s` | `stunUntilMs` 生效期间（全局） |
| `template.combat.ready` | — | `可施` | `Ready` | `canRelease == true` 时 |
| `template.combat.rejectBusy` | — | `施法中 · 稍候` | `Casting · hold on` | `REJECTED(BUSY)` 的即时提示（也用于 `STUNNED` 外的通用拒绝） |
| `template.combat.backfire` | 0 `sec`（= `BACKFIRE_DELAY_MS` 的秒） | `逆燃 · 延迟 {0} s 爆发` | `Backfire · bursts in {0} s` | 逆燃 池未爆期间（`1.2`） |
| `template.combat.bareHit` | — | `无术式 · 仅直击` | `No technique · bare hit only` | 圆满 / 纯泛 的裸击（1 行、常显、不报警） |
| `template.combat.phaseless` | — | `无相 · 抗性减半` | `Phaseless · resistance halved` | 虚显 / 虚段（1 行，随 `damageType` 出现） |
| `template.combat.panWheel` | 0 `beatNo`（第几段，1 起） | `五行轮 · 第 {0} 段` | `Fivefold Wheel · beat {0}` | 圆满 的五行轮触发时（`5`） |

> 键名文法同 S5/S6（`template.<组>.<码>`）；`组 = combat` 专属 S7（与 `S5_KEY_SET` 22 键、`S6_KEY_SET` 14 键**均不相交**）。en 侧换词复用 S5 `arg.*` 词表；长度上限 zh ≤ 18 字 / en ≤ 44 字符（§8.5）。
