# AR-002 · 下一波 GDD（S5 / S6 / S7）可实现性评审

| 字段 | 内容 |
|---|---|
| 文档编号 | **AR-002** |
| 版本 | **v0.1**（2026-12-23） |
| 作者 | engineering-lead（程基岩）· 游戏技术与引擎工程师 |
| 评审对象 | `design/gdd/systems/spell-form-registry.md`（**S5 v0.2**，1034 行）· `design/gdd/systems/line-editor-preview.md`（**S6 v0.1**，930 行）· `design/gdd/systems/cast-combat.md`（**S7 v0.1**，1282 行） |
| 上游基线 | `design/gdd/game-concept.md`（**CN-002 v2.3**，1006 行）· `design/gdd/systems-index.md`（**v0.8**，366 行）· `design/art/art-bible.md`（**ART-001 v0.8**）· `docs/architecture/2026-12-21-engine-selection-preliminary.md`（**v0.4**） |
| 已回修首波（本次只对照、不复审） | S1 **v0.3**（490 行）· S2 **v0.4**（921 行）· S3 **v0.4**（463 行）· S4 **v0.2**（444 行） |
| 姊妹文档 | `docs/architecture/2026-12-22-gdd-review-wave1.md`（**AR-001 v0.1**，首波 S1–S4 评审；本次**不改**） |
| 状态 | 待主理人 / 用户审阅 |
| 边界 | **只评审与登记**：不改任何 GDD、不改 AR-001、不写可执行代码文件（推演脚本全部 inline，不落盘） |

---

## 0. 评审对象、口径与方法

### 0.1 评审对象清单

| 文件 | 版本 | 行数 | 读法 | 角色 |
|---|---|---|---|---|
| `design/gdd/systems/spell-form-registry.md` | S5 v0.2 | 1034 | **通读**（§1–§8 + 附录 A–D） | 玩家可见层：47 条 `FormEntry`、146/189 文本、9+8+5 模板 |
| `design/gdd/systems/line-editor-preview.md` | S6 v0.1 | 930 | **通读**（§1–§8 + 附录） | 织台：`EditorState` / `PreviewView` / `reduce` / 缓存 / 释放交接 |
| `design/gdd/systems/cast-combat.md` | S7 v0.1 | 1282 | **通读**（§1–§8 + 附录 C/D） | 战斗层：`CastRuntime` → `Shot` → `HitEvent` → `CastResult` |
| `design/gdd/systems-index.md` | v0.8 | 366 | 读 §6 产出清单 / §7 常量唯一出处 / §9.1–§9.5 | 索引与用户裁定登记 |
| `design/gdd/systems/ratio-resolver.md` | S2 v0.4 | 921 | **按需 grep + 定点读**：§3.5/§3.6/§3.7、§4.4、§4.7、§4.9、§4.10、§4.11、§4.12、§5.3–§5.8 | 冷却/熵/虚显/`args` 唯一源 |
| `design/gdd/systems/attribute-weight-model.md` | S1 v0.3 | 490 | 定点读：§3.7 势、§3.6 常量、§4.3 `LineErrorCode`、§5.3 `castingOf` | 势 / `cooldownMs` / E-04 |
| `design/gdd/systems/adjacency-effective-weight.md` | S3 v0.4 | 463 | 定点读：§3.2 贡献表、§4.2 夹紧 | 复算 PURE_PAN 用 |
| `design/gdd/systems/modifier-syntax.md` | S4 v0.2 | 444 | 定点读：§3.3 修饰表、§3.4 `Segment`/`reactionMarks`、§4.5、§5.3 | 段表 / 相激标记 |
| `docs/architecture/2026-12-21-engine-selection-preliminary.md` | v0.4 | 339 | 定点读：§4.1 结论、§5 性能/内存、§6 假设 | 引擎口径（Godot 4.x + GDScript 主） |

**本次不审**：S8–S14（尚未落盘）、ART-001（只作引用）、CN-002 v2.3（只作基线）。

### 0.2 评审口径

1. **契约闭环**：S6/S7 消费的每个字段，必须在 S1–S5 里**唯一产出**，且类型 / 单位 / 空值语义一致；跨系统键（`tokenSig`、缓存键、`textKey`、`formId`）可拼接且无碰撞。
2. **红线可守**：S6 的只读管道（R1–R7）与「被拒 op 0 次调 S2」能否由伪代码直接守住；S7 的「0 重算 + 只读」能否由静态 lint 守住。
3. **逐值复算**：S5/S6/S7 里**凡是写死的数字**，我用 inline Python 按 S1–S5 的公式独立重算一遍；对不上就登记。
4. **落地判据**：以 **Godot 4.x + GDScript 为主**（引擎初评 §4.1）为准绳，判性能预算、分配断言、数据/资产落点是否现实。
5. **结论干脆**：每个系统一个 verdict（PASS / CONCERNS / FAIL），不分「既对也错」。

### 0.3 我实际做了哪些复算（结论先给）

| 复算项 | 规模 | 结果 |
|---|---|---|
| S7 §4.3 **段强度 11 行 × 每段 `scalePpm`** | 11 行（含 `intPpm` 中间量） | **全对**（Ex1 `669/837/837/1004`、Ex13A `223/696/277`、Ex4a `270/270/337/405`、Ex4b `437/583/349/874`、Ex7 `198/198/247/198/123/237`、Ex8 `360/450/360/360/180/270`、Ex10 `297/99/247/99/123/108/237`、W7 `626/783/783/432`、Ex14 `648/810/810/540/216`、圆满 `137/171/171/171/205`、全虚 `450/450/300/180`） |
| S7 §4.8 **相激 10 夹具** `scalePpm` / 量 | 10 条 | **全对**（`377/377/754`、`504/629/754`；蒸爆 `600×377 div 1000 = 226`；焦土 `50×629 div 1000 = 31`） |
| S7 §4.7.2 **逆燃 `pool`** | 4 例 | **全对**（Ex7 **1201** / Ex8 **1980** / Ex10 **1210** / Ex14 **3024**） |
| S7 §4.10 **冷却 / 硬直** 7 行 | 7 例 | **全对**（`cooldownMs = totalCost×250` → Ex1 3600 / Ex13A 2250 / Ex4a·Ex4b 3600 / Ex14 2700 / W7 2475 / Ex7·Ex8·Ex10 2250 / Ex9 1575；`stunUntil = castStart + 0 + 1200`） |
| S7 §4.5 **CH-1 通道算术** | 4 值 | **全对**（`HIT 1004` · `BURN 189 mSU/跳` · `RADIUS 20` · `BURN_PCT 144`） |
| S7 §4.6.2 / P09 **并主 两行** | 6 值 | **全对**（爆 `[270,270,337,405]` + 流 `[162,162,202,243]`） |
| S7 §8.2 **P02/P10/P14/P16 家族 `hit`** | 16 值 | **全对**（`[669…]/[262,349,209,524]/[375,469,469,432]/226/31`） |
| S5 §4.8.4 **8 码 `template.warn.*` ↔ S2 §4.12 `args`** | 8 码 × 长度/顺序/类型 | **逐码一致**（`4/1/3/2/4/2/0/0`，同序） |
| S5 §4.8.1 **9 key `template.trace.*` ↔ S2 §4.11 `args`** | 9 key（含 `mainState` 7 行） | **对齐**（唯 1 处口径含糊：`trace.scale.args[3]`，见 **R-15**） |
| S5 §4.8.1 / §4.8.4 与 S2 示例串一致性 | — | `trace.scale` 例 `["禁","10","10","180"]` ↔ S5 读 `multPpm/10` ✓ |
| S6 §8.2 **快照数值**（T/p/名/总念费/冷却 ms） | P02·P03·P07·P12·P20 | **ms 与 T 全对**；**P08 错**（见 **R-09**）；秒串 21 处全 ×10（见 **R-10**） |
| **PURE_PAN 可达性小穷举** | MVP 集 **1,224,561** 条 · 1.0 集 **11,102,666** 条 | MVP **0 命中**（可信）；1.0 **990 命中**（详见 §4.1） |

---

## 1. 结论

> 合计 **25 条 findings**：**高 2 · 中 12 · 低 11**。三个系统都是 **CONCERNS**（无 FAIL：核心结构与数值都站得住，问题集中在「一个上游缺 schema」「一处上游枚举口径打架」「两处下游一致性/断言口径」）。

| 系统 | 版本 | 结论 | 一句话理由 | findings（高/中/低，**按主责**） |
|---|---|---|---|---|
| **S5** 法相名册 | v0.2 | **CONCERNS** | 查表闭合 / 名 / 文案 / 8 码 `args` 与 S2 逐字对齐（我逐码核过）；**但** 47 条 `params` 只有散文表、**没有字段 schema**（S7 读不了、S14 标不了）→ 高 1；`§4.7.5` 关于全虚的一句同时与 S2、与 S5 自家 §6-#10 矛盾 → 中 1（C-10 复核见 §2-C2-1） | 高 1 / 中 1 / 低 1（R-01 · R-13 · R-24） |
| **S6** 织台 | v0.1 | **CONCERNS** | 只读管道、单源、S1 否决权、被拒 op 0 次调上游、G12 配额（只排序不分级判定）、手柄焦点环 —— **结构与伪代码逐行核过，可守**；但 4 处会落到测试里的错：`formatSec` ×10（C-11 成立）、P08 冷却 ms 错、`key2` 缓存键缺 `scope`、`UNDO/REDO` 绕过缓存 | 高 0 / 中 5 / 低 3（R-06..R-10 · R-16 · R-17 · R-22） |
| **S7** 施法战斗 | v0.1 | **CONCERNS** | **§4.3 11 行 / §4.8 10 夹具 / §4.7.2 四 pool / §4.10 七行 / CH-1 由我独立复算逐值通过（0 错）**，D-1/D-2/D-3 口径清楚、三层接口（S8 双向、S6 ACK、S14 占位）自洽；**但** 它依赖的 S5 `params` 无 schema（R-01，S5 主责）+ 虚主 `technique.kind` 口径打架会让虚主 段低 6%（R-02，S2 主责），另有 4 处实现级缺口（marks→formId、DOT 跳数、并主计数、步进截断）与 1 条 GDScript 下不可达的断言（「0 堆分配」） | 高 0 / 中 4 / 低 5（R-04 · R-05 · R-11 · R-12 · R-18..R-20 · R-23 · R-25） |

**按主责汇总（25 条，每条只记 1 个主责）**：S2 **3**（1 高 / 1 中 / 1 低：R-02 · R-14 · R-15）· S4 **1**（中：R-03）· S5 **3**（1 高 / 1 中 / 1 低：R-01 · R-13 · R-24）· S6 **8**（中 5 / 低 3）· S7 **9**（中 4 / 低 5）· ART/S11 **1**（低：R-21）。多项同时牵动两个系统（R-02 牵 S5/S7、R-03 牵 S6/S7、R-08 牵 S6/S7、R-13 牵 S5/S2、R-23 牵 S6/S7/工程），已在表内「归属」列写明。

**为什么没有 FAIL**：三份 GDD 的「规则结构」都是定稿级的 —— 没有第二套判定、没有把上游数值抄进下游、没有一个数值需要推翻；所有高/中问题都是**加 schema / 改 1 行 / 补 1 句 / 改断言口径**即可闭环的。

---

## 2. 工程确认项（需主理人 / 用户拍板，或需 S1–S4 补 1 句）

> 每条给「谁拍板 · 工程建议 · 不做的后果」。

| # | 事项 | 需谁 | 工程建议 | 不做的后果 |
|---|---|---|---|---|
| **C2-1** | **C-10 全虚 虚显**（复核结论见下） | 主理人已定向「以 S2 为唯一判定源」→ 落字：**S5 v0.3 改 §4.7.5 1 句 + §6-#6 措辞**；**S2 v0.5 §6-#8 补 1 句**（明写「全虚 → 虚显 = true → 亦出 `INFO_LAW_NOT_PRESENT(info)`」） | 认可定向。全虚 → 虚显 true → `chargeModPct −30`、`entropyDelta 30`、`finalCooldownMs 1575`、`stun 0`（S7 P17 已锁，**不用改**）；`INFO_LAW_NOT_PRESENT` 会 emit（S2 §5.6 `lawNotPresent = (laws == [])` → true，§5.8 第 6 行 `visVoid && inverseLaws == []`） | 不改：S5 与 S2 长期矛盾、S6 的 `inverse.infoLine` 在 全虚 时行为两份文档各说一套 |
| **C2-2** | **全虚 的 `trace.void` 会渲染 `N=11`**（R-14，C-10 裁定的连带） | 用户（UX）/ S2 | 建议 **S2 v0.5 给 全虚 一个 N 兜底**（clamp ≤ 5，或 N 出 `"—"`）；或接受「全虚 显示 `虚显 100.0% · N=11 · 逆法：— · 熵 +30`」 | 玩家在 全虚 的明细里看到一个超过逆法上限（≤5）的 `N`，语义噪音 |
| **C2-3** | **R-02 虚主 `technique.kind`** 口径（S2 产 `主`，S5/S7 期待 `虚主`） | 主理人（1 行 S2 改动） | 推荐 **①**：S2 v0.5 把 `VOID_MAIN` 的 `technique.kind` 记作 **`虚主`**，§3.6 schema 值集改为 `主｜合体｜代主｜虚主｜无`（S5 §4.1#4 与 S7 §4.3.1 已按此写 → 零改动）。备选 ②：S2 明文「虚主 的 kind 仍是 `主`，下游看 `attrs[0]==5`」，S7 §4.3.1 改条件、S5 虚主 分支标等价 | 不改：**S7 的 `techOf` 对 虚主 段返回 1000 而非 `1000+20k`**（Ex9 = 1060）→ 虚主 全段强度低 6%，B-11 断言必挂（S5 靠 `ELEM[5]="VOID"` 侥幸不炸） |
| **C2-4** | **R-01 `params` schema 授权**（S5 v0.3 的 authoring 窗口） | 主理人 / 用户 | 给 S5 v0.3 一个明确窗口，只做两件事：① 47 条 `params` 的**字段名 + 单位 + 类型**（按 kind 分组，见 R-01 建议表）；② C-10 改句。**在此之前，S7 不得把 §4.6/§4.7 的数字抄进代码**（会变成第二套数值，破 I12 / S7-A18） | 不授权：S7 只能停在「框架可写、数值不可写」；S14 也无从标定 |
| **C2-5** | **S6 C-2（E-04 的 `attemptCost` 是否要 S1 带）** | 主理人 | **不必改 S1**。`attemptCost = lastGood.totalCost + catalog[item].cost` 是**只读字段的加法**、只用于念费条预映与红字（S6 §4.1 R6 已显式限定「仅文案」），否决权仍在 `validateLine`。建议把 S6 附录 C-2 关闭为「**S6 自算**」 | 若改成 S1 带：S1 要多一个只服务 UI 的参数，且 S1 需知道「候选」概念 → 耦合上升、收益为零 |
| **C2-6** | **C-11 复核**（详见下） | 主理人 | 认可。**S6 v0.2 只改 §4.3 L377 一行公式** + 同步 §4.7 L431 与 §8.2 的 21 处示例串（清单见 R-10）；**键不变**、`{0}` 传值不变、S7 的 `formatSec7` 不用改 | 不改：织台三行数字的冷却读数 ×10，与 S7 HUD 打架 |
| **C2-7** | **S7 C-2**（S5 v0.3 给 `TECH_VOID` 补 `hitBaseMilliSU` / `appliesFamilyEffects`） | 主理人 | 认可；**建议与 R-01 的 `params` schema 合并一次做完**，并把 S7 的 `UNMAKE_HIT_MILLISU` 从「常量」降为「fallback」；再加 1 条断言：「改 S5 `TECH_VOID` 的 hit 值 → `segScales` 不变、`hit` 变」（S7-A18 现只锁了 `TECH_FIRE`） | 不改：`1000` 双源（S5 `1.00` + S7 常量），S14 改 S5 时 S7 不变 → 静默漂移 |
| **C2-8** | **S7 C-7（硬直起算点）** | 主理人 | 认可 `stunUntilMs = castStartMs + CAST_SETTLE_MS(0) + overloadStunMs`；建议 S1 v0.4 或 CN-002 §6.6 补 1 句「硬直自起手计时」——否则「施法后硬直」四个字的常识读法（自结束）与实现差 1.2 s（逆燃） | 不改：S7 实现与文本读法不一致，验收时容易各执一词 |
| **C2-9** | **S7 C-9（`裂` 叠乘 / 异种正交）** | 主理人 | 认可：`裂` 同种叠乘（`shotsTotal 3^k`、`chainPpm 400^k`，截 `9`）、`延/穿/裂` 三类正交 → 链序无数值差。建议 S4 v0.3 把 §4.2 改写成「同种叠乘、异种正交」；或判「同种重复」为构建期 warning | 不改：S4 §4.2「顺序有意义」与 S7「正交」字面相冲突，读者会以为 `[裂][延]` ≠ `[延][裂]` |
| **C2-10** | **S6 C-6（同级警告排序）** | 用户 | **不改 S2**。S2 的 `warnings[]` 终序 = `staticWarnings`(info) + `diffWarnings`(red/yellow, `a` 升序)；S6 只做「级别分区（red 先）+ 同级保 S2 序」，P15 已锁。请用户接受「同级按属性序」 | 若要真「更严重优先」：S2 要加排序（会改 S2 既有测试与 S5 `warnLines` 顺序断言），收益很小 |
| **C2-11** | **PURE_PAN 可达性**（复核结论见 §4.1） | 主理人 / 用户 | 接受「**MVP 0 命中（1,224,561 条）→ 保留实现 + 夹具；1.0 权重 2 解锁后可达（990 例）**」；**不要求** CN-002 加读表注；由 S14 锚点表记 1 句即可 | 不记：S14 标定时会再问一遍「纯泛到底有没有」 |
| **C2-12** | **引擎 / 语言口径**（回应任务卡第 5 问） | 主理人 | 维持 **Godot 4.x + GDScript 主**（引擎初评 §4.1，团队语言仍待复核）。结论：**S6 的 16 ms / S7 的 1.0 ms 在 GDScript 下都极宽**（本链是 O(12 token) 整数 + ≤25 行字符串，微秒级量级），真正要量的不是数学而是 **UI 控件树重建 / 双语换行 layout** 与 **池化实现形态**。→ 把 S7-A15 的「0 堆分配」按 **R-11** 改口径，并把两条预算放进 Spike | 不改：S7-A15 在 GDScript 下字面不可达 → 断言会变成「永远红」 |

### 2.1 对 C-10 的复核意见（**成立，且 S5 自相矛盾**）

- **S2 侧（唯一源，三处一致）**：§5.1 步 10 `visVoid = (A[5] > 0) && (A[5]*100 >= 5*T)`；§5.6 `voidLaws`：`if !(A[5]*100 >= 5*T) return {laws:[], lawNotPresent:false}`（全虚 不早退）→ `same = []` → `N = 1 + 10 = 11` → `n = 0` → `laws = []` → `lawNotPresent = true`；§5.8 步 6 `if visVoid && form.inverseLaws == [] → INFO_LAW_NOT_PRESENT(info)`。§4.9 再给 `chargeModPct = 虚显 ? −30 : 0`、`entropy = visVoid ? (30*A[5]+T−1) div T : 0`＝**30**。
- **S5 侧（自相矛盾）**：§4.7.5 L552 写「全虚 `虚显 == false`、不出 `INFO_LAW_NOT_PRESENT`」；**但 S5 自家 §6-#10（L836）写全虚有 `trace.void`（5 args）** —— `trace.void` 的行数规则是「**恰在 `虚显` 时 1 行**」（S2 §4.11 #8），所以 S5 自己承认 全虚 虚显 = true。→ §4.7.5 那一句是 v0.1 的误记（还夹了「实测 S2…」的说法）。
- **结论**：**以 S2 为唯一判定源正确**；S7 的 P17（`1575` / `stun 0` / `entropyDelta 30` / 无 `OVERLOAD_EVENT`）与 S2 一致，**不必改**；要改的只有 S5 §4.7.5 / §6-#6 两处文字 + S2 §6-#8 补 1 句；另有 R-14（`N=11` 显示）需 S2 兜底或接受。

### 2.2 对 C-11 的复核意见（**成立，且影响面比 S7 登记的更大**）

- **公式错**：S6 §4.3 **L377** `formatSec(ms) = (ms div 100) + "." + ((ms mod 100) div 10) + " s"` —— 把 ms 当「百分秒」，**整体 ×10**：`3600 → "36.0 s"`、`2475 → "24.7 s"`、`525 → "5.2 s"`、`750 → "7.5 s"`。
- **正确式**（与 S7 `formatSec7` 同）：`(ms div 1000) + "." + ((ms mod 1000) div 100) + " s"`（向下取整 0.1 s）→ `3600 → 3.6 s`、`2475 → 2.4 s`、`2250 → 2.2 s`、`3000 → 3.0 s`、`1750 → 1.7 s`、`1250 → 1.2 s`、`1000 → 1.0 s`、`750 → 0.7 s`、`525 → 0.5 s`。
- **影响面（S6 共 18 行 / 21 处字符串）**：§4.3 L377（4 例）+ §4.7 L431（2 例）+ §8.2 的 P02 / P03 / P07 / P08 / P09 / P11 / P12 / P13 / P14 / P15 / P16 / P17 / P18 / P19 / P20 / P25（15 处）。逐处正确值列在 **R-10** 的修法列。
- **另注（非 C-11）**：`750 ms → 0.7 s` 是向下取整的结果（0.75 更接近 0.8）。为了与 S7 的 `formatSec7` 完全同串，**建议保持 floor、两边都不改成 round-half-up**（否则要同时改两个系统 + 断言）。
- **S7 侧**：`formatSec7` 的 6 个示例（`3.6 / 2.4 / 2.2 / 2.7 / 1.5 / 1.2`）我复算过，**全对**；S6 修一行即可对齐，键不变、`{0}` 传值同为「秒数字符串」。

---

## 3. Findings 表（R-01 … R-25）

> 严重度：**高** = 不修就写不出 / 写错代码或数值；**中** = 会落到测试或实现分叉；**低** = 文案/口径/预算注记。

| ID | 严重度 | 文件 · 小节 · 行 | 问题 | 建议修法 | 归属 |
|---|---|---|---|---|---|
| **R-01** | **高** | S5 §3.1 L121 / L137 · §4.7 L497–568 ↔ S7 §4.3 L453–471、§4.5 L508–532、§4.6 L541–608、§4.7 L610–655 | **`FormEntry.params` 是自由 `Dictionary`，只有散文表**：47 条的「触发 / 数值 / 持续 / 形状·作用域」写在 §4.7 表格里，**没有字段名、单位、可选值**。S7 §4.6 说「数值列全读 S5 §4.7.1 的 `params`」、§5.5 伪代码写 `rowBase × sc div 1000`，却没有一个 `params.xxx` 键名可用 → 1.0 的实现只能把 §4.7 的数字**抄进 S7 代码** → 直接破 S7 的 I12（「数值只有两类来源」）与 S7-A18（「改数不改规则」）；S14 也无键可标 | S5 v0.3 给**按 kind 分组的 `params` 字段字典**（建议，单位统一 `mSU / ‰ / 格×10 / ms / 计数`）：<br>· `TECH_*`：`hitBaseMilliSU`（即时/每发）· `tickMilliSU` · `tickCount` · `tickIntervalMs` · `durationMs` · `radiusTenths` · `bindMs` · `wardPerCostMilliSU` · `knockbackTenths` · `pierceAdd` · `bounceCount` · `bounceRangeTenths` · `multiHitCount` · `multiHitGapMs` · `slowPpm` · `burnMilliSU` · `burnCount`<br>· `AFF_*` / `TRACE_*` / `STAIN_*`：`{mode: ADD_MILLISU｜ADD_PPM, value, durationMs}`（数值在 `coeffPpm=1000` 基准）<br>· `CLASH_*` / `GEN_*`：`{hitMilliSU?, tickMilliSU?, tickCount?, durationMs, radiusTenths?...}`<br>· `LAW_*`：`{delayMs, radiusTenths, tieCount?}`（`LAW_FIRE`：`delayMs 1200 / radiusTenths 10`）<br>· 另有 `scope` 门：MVP 条目不得出现 V1 键；**未知键 = 构建期 lint fail**；同 kind 的键集一致（新增 S5-A16 / A17） | **S5**（S7 / S14 依赖） |
| **R-02** | **高** | S2 §5.5 **L627**（`VOID_MAIN` → `technique = { kind: 主, attrs:[5], …}`）· §3.6 **L183**（`kind: 主｜合体｜代主｜无`）↔ S5 §4.1 **L353**（#4 `kind == 虚主 → TECH_VOID`）、§5.1 **L698**（`elif t.kind == 虚主`）↔ S7 §4.3.1 **L442**（`kind == 虚主 ? coeffPpm : 1000`）、B-11 **L1011** | **虚主 的 `technique.kind` 三方口径打架**：S2 **实际产出 `主`**（schema 里甚至没有 `虚主` 这个值），S5/S7 的代码都按 `kind == 虚主` 判别。后果：**S7 `techOf` 对虚主 的段落到 `return 1000`**（应为 `1000 + 20k`，Ex9 = `1060`）→ 虚主 全段强度低 6%，B-11 与 A04 的虚主 行必挂；S5 因为 `ELEM[5] = "VOID"` → `TECH_` + `VOID` = `TECH_VOID` 才**侥幸**查对（§4.1#4 那条分支是死码） | 二选一，**推荐 ①**：<br>① S2 v0.5：`VOID_MAIN` 的 `kind` 记作 **`虚主`**，§3.6 schema 值集补 `虚主`（S5/S7 零改动）；并加 S2-A0x 断言「`VOID_MAIN ⇒ technique.kind == 虚主 && attrs == [5]`」<br>② 维持 S2 的 `主`：S7 §4.3.1 改 `(kind == 主 && attrs[0] == 5 && mainState == VOID_MAIN)`；S5 §5.1 的 `虚主` 分支标「等价分支，可删」；S2 明文「`attrs == [5]`」 | **S2**（+ S5/S7 各 1 行） |
| **R-03** | 中 | S4 §3.4 **L126–127 / L145**（`reactionMarks: [{kind, tag: string, boundaryIdx, sink}]`）↔ S7 §3.1 **L150**、§4.8 **L657–696**、§5.6 L930；S5 §7.2 **L867**（`entries` 无 `boundaryIdx`）↔ S6 §3.4 **L231**（`tagText 名取 formView.entries 对应条目`） | **「标记 → 条目」映射缺键**：① `reactionMarks[].tag` 是**中文名**（`"蒸爆"` / `"焦土"`），但 S7 要 `formId`（发 `fx.clash.<formId>` / `fx.gen.<formId>`、查 S5 `params`、判 `CLASH` 落点）→ S7 只能**自建一张 10 行 name→formId 反查表**（与 S5 §4.5.4 双源；「伐」的歧义正是靠 S5 的「反查表只含相激 10 行 + technique 走 kind+attrs」消解的，S7 自建表很容易把 `伐` 误查成合体字）；② S6 要把边界的 `tagText` 取到「对应条目名」，但 `FormView.entries` **没有 `boundaryIdx`**，只能依赖「entries 尾部 CLASH/GEN 与 boundaries 同序、同边界 clashTag 先于 generateTag」这一隐式约定 | ① **S4 v0.3** 在 `reactionMarks` 加 `formId`（由 S3 的 tag 名映射后写入，或直接让 S3 给 `clashTagFormId`）；或 **S5 §7.2** 提供 `FormView.lookupByTag(tag)`（S7 不建第二张表）<br>② **S5 §7.2** 在每个 `FormEntry` 视图上补 `boundaryIdx: int`（非边界条目 `−1`）；S6 直接按下标取 `tagText`；S7 可用 `boundaryIdx` 对齐 `reactionMarks` | **S4 / S5**（S6/S7 消费） |
| **R-04** | 中 | S7 §4.5 **L509–512 / L534–539（CH-1）**、§4.6.1 L550 ↔ S5 §4.7.1 L506、§4.7.3 L523、§4.7.4 L532–538 | **DOT 通道合并时把「跳数 / 持续」也吞了**：`BURN` 通道把 `AFF_FIRE` 的 `0.06 SU/跳` 加进每跳，却按家族基准 **6 跳 / 3.0 s** 结算（CH-1 明写 `166 × 1144 div 1000 = 189 mSU/跳（× 6 跳）`）；而 S5 给 `AFF_FIRE` 的持续是 **4 跳 / 2.0 s**，`TRACE_* / STAIN_*` 是 **3.0 s / 2.0 s** —— 这些「持续」在 S7 无落点 → 实际是「AFF 被延长到 6 跳」，与 S5 表不符 | S7 v0.2 §4.5 加 1 条**「DOT 叠加规则」**：同一目标同一 DOT 通道 → **每跳量加算（`absAdd`）**；**跳数与时长取家族基准**（AFF 只加每跳、不减跳）；`TRACE/STAIN` 的持续只作用于其自身的百分比通道；并加 1 条断言（CH-1 的 6 跳） | **S7**（S5 如不同意则 S5 补注） |
| **R-05** | 中 | S7 §4.6.2 **L562–573**、§5.5 **L908–911**、P09 **L1168** | **并主（两行）共享同一个 `Shot` 时，计数字段取谁未定**：`Shot.bounceLeft / pierceLeft / rowIds / channelSet` 是**每发一份**，而并主每段跑两行（Ex4a = 爆 + 流）——P09 期望 `BOUNCE 3` 来自「流」行、「爆」行无 bounce；若两行都带计数（如 `COMBINE_WATER_*` 或 V1 的 返/爆）取 `max` 还是 `sum` 没写 | S7 §4.6.2 补 1 句：**两行的计数字段取并集（`max` 或 `sum` 二选一写明，建议 `max`）、通道字段按 §4.5 逐字段加算、`rowIds` 两行都进**；P09 锁 `bounceLeft = 3` | **S7** |
| **R-06** | 中 | S6 §5.1 **L557–562**、§5.3 **L604–614** ↔ B-14 **L700**、S6-A14 **L799** | **`cache.resolved[key2]` 的键缺 `scope`**：`key2 = lineId + "#" + sig`，但 `resolveRatio` 的 `ctx.availableLaws`（→ `inverseLaws` / `INFO_LAW_NOT_PRESENT` / `warnings`）**随 scope 变**（S6 §4.1 R4）。切 scope 时 `k5` 变了会重建 FormView，但 `cache.resolved[k2]` 直接命中旧对象 → **B-14 写的「重建」不会发生**，S6-A14 也会因 `resolved` 旧值而对不上 | `key3 = key2 + "#" + scope` 用于 `cache.resolved`（`formView` 仍用 k5 = key3 + locale），或切 scope 时清空 `cache.resolved`；S6-A14 加一条「切 scope → `resolved` 重建（S2 +1）」 | **S6** |
| **R-07** | 中 | S6 §5.2 **L573–575**（UNDO/REDO 分支）↔ §4.2 **L348**（「然后重建（可命中缓存）」）、P22 **L832**（「`resolved` 同引用命中缓存，S2 +0」）、S6-A14 | **UNDO/REDO 绕过了缓存**：伪代码里 `UNDO/REDO` 只把 `tentative` 设成旧 tokens，然后**照样落到第 14–24 行的全链**（`validateLine → adjacencyOf → compileSegments → resolveRatio → resolveFormView`）→ 每次撤销都 **S2 +1**，与 §4.2 的「可命中缓存」和 P22 的「S2 +0」直接冲突 | `UNDO/REDO` 恢复 tokens 后走 `previewFor(state)`（`sig` 命中 → 只 `projectPreview`，S2 +0；未命中才全链）；S6-A13/A14 各加一条 UNDO 路径断言 | **S6** |
| **R-08** | 中 | S7 §1.4 **L64（R2）**、§5.1 **L837**、§5.1 **L852** ↔ S6 §3.6（`CastRequest` 无 `tokens`）、S6 §5.1 **L551–555**（`tokenSig(tokens)`） | **`tokenSig(request.resolved)` 算不出来**：S6 §5.1 的 `tokenSig` 是 **tokens 序列**的函数（放序敏感、含修饰 `MOD_*`），而 `CastRequest` 只有 `{lineId, tokenSig, resolved, segments, locale}`；`ResolvedSpell` 里能拿到的只有 `base.elementRunes[{tokenIdx,runeId,…}]`（**只有元素爻、没有修饰**）→ 重建不出含修饰序的签名。R2 的「签名回验」按字面**不可实现**，S7-A02 的相关断言也无从落 | 二选一：① `CastRequest` 加 `tokens`（**同引用、只读**，S6 §5.7 doRelease 顺手带上）→ S7 可调同一 `tokenSig` 实现做回验；② 删 R2 的回验，改为「`request.tokenSig` 与 `outstanding` 的签名由 S6 保证一致」，S7 只做 `CastResult.tokenSig == request.tokenSig` 回显（A02 已够） | **S6 / S7** |
| **R-09** | 中 | S6 §8.2 **P08 L818** | **P08 的冷却 ms 算错**：`[延][裂][火3][火3][火1]` 写 `total=10（元素 7 + 修饰 3）`，却给 `hud.cooling = 冷却 2100 ms（基准 1750 ms）` —— `1750 = 7×250`（只算元素）＋过载 `×120/100`。按 S1 §4.5/§5.3（`cooldownMs = totalCost × 250`）与 S2 §4.9：**`基准 2500`、`final 3000`**。且与 P07（`total 9 → 2250`）自相矛盾 | 改 P08 为 `冷却 3000 ms（基准 2500 ms）`，秒串按 R-10 为 `3.0 s`；建议 S6 §8.2 注加「冷却 ms 一律 `totalCost×250` 再按 S2 §4.9 合成」 | **S6** |
| **R-10** | 中 | S6 §4.3 **L377**、§4.7 **L431**、§8.2 **L812/813/817/818/819/821/822/823/824/825/826/827/828/829/830/835** | **C-11 成立**：`formatSec` 位值 ×10（见 §2.2）。18 行 / 21 处字符串：`§4.3` 4 例（`36.0 / 24.7 / 5.2 / 7.5`）、`§4.7` 2 例（`36.0 / 5.2`）、`§8.2` 15 处 | 公式改 `(ms div 1000) + "." + ((ms mod 1000) div 100)`；示例串同步：**P02 `7.5→0.7`**、**P03 `36.0→3.6`**、P07 `22.5→2.2`、**P08 `21.0→3.0`**（连同 R-09）、P09 `36.0→3.6`、P11 `30.0→3.0`、P12 `24.7→2.4`、P13 `22.5→2.2`、P14 `10.0→1.0`、P15 `10.0→1.0`、P16 `17.5→1.7`、P17 `17.5→1.7`、P18 `12.5→1.2`、P19 `10.0→1.0`、**P20 `5.2→0.5`**、P25 `36.0→3.6` | **S6** |
| **R-11** | 中 | S7 §5.9 **L984–993**（「热路径 0 堆分配（目标）」）、§7.4 **L1081**、§8.1 **S7-A15 L1149**（「分配计数 0」）；`Shot`/`HitEvent` **L235–249**（`channelSet` 对象 + `rowIds: int[]`） | **「0 堆分配 / 分配计数 0」在 GDScript 下字面不可达、也不可断言**：GDScript 的 `Array` / `Dictionary` 字面量、`String` 拼接、`RefCounted` 实例化都分配；而且 `Shot` 每发带 `channelSet` 对象与 `rowIds: int[]` 子数组（64 枚池 × 子数组 = 池自身就带 64 个数组）。引擎初评 §5 已把「热循环避免每帧分配」列为 GDScript 的已知注意点，处置是「必要时 C#/GDExtension 下沉」 | 把「分配」拆成**可测的三条**并改断言口径：① 帧内 **容器扩容 0 次**（池用 **SoA `PackedInt32Array` 并行列**：`shotSegIdx[] / shotSub[] / shotMillisU[] / shotDirX[] / shotSpeed[] / shotPierce[] / shotBounce[] / shotState[]`）；② **新建对象 0 个**（`acquire/release` 只改下标）；③ **帧内 string 拼接 0 次**（`fxEvent` 用 int 枚举 ID）。`Shot` 的 `rowIds/channelSet` 改为「段下标 → 静态查表」；若 Spike 量到 1.0 ms 超预算 → 把 `tick/resolveHit` 下沉 C# | **S7** + 工程 |
| **R-12** | 中 | S7 §4.9 **L713–714**（`pos += dir × speedUnitsPerS × SIM_STEP_MS div 1000`） | **步进每步向下取整会吞速度**：`speed = 12 格/s = 120`（格×10/s）、`SIM_STEP = 20` → `120 × 20 div 1000 = 2`（每步）→ 实际 **10 格/s**（非 12），偏差 16.7%；而且不同速度值偏差不成比例（不可用「调大速度」补偿） | 改**余数累加**：`rem += speedUnitsPerS * SIM_STEP_MS; pos += rem div 1000; rem = rem mod 1000`（累计仍为整数、无浮点）；或把 `speed` 直接定义为「每步 tenths」。加 1 条断言：「12 格/s 走 100 步（2 s）→ 位移恰 `2400`（格×10）」 | **S7** |
| **R-13** | 中 | S5 §4.7.5 **L552**、§6-#6 **L832**（「`虚显 == false` 且 `inverseLaws == []`（**含全虚**）→ 无 `INFO`」）↔ §6-#10 **L836**（「全虚：`trace.void`（5 args）」）↔ S2 §4.9 L403 / §5.6 L651–657 / §5.8 L690 | **C-10 复核结论：以 S2 为唯一源成立，S5 §4.7.5 错（见 §2.1）**；而且 S5 自己两处互相矛盾（§6-#10 承认全虚有 `trace.void`，而 `trace.void` 只在 虚显 时出现） | S5 v0.3：§4.7.5 改成「全虚：`inverseLaws == []`、`虚显 == true` → `chargeModPct −30`、`entropyDelta 30`、`INFO_LAW_NOT_PRESENT(info)` 照发；名 `势·无相·妄`」；§6-#6 把「含全虚」删掉（只留「无虚线」）；S2 v0.5 §6-#8 补出 INFO 一句 | **S5**（+ S2 1 句） |
| **R-14** | 中 | S2 §4.11 **L463**（`trace.void` args `N = 1 + (10·A[VOID] div T)`）· §5.6 L650 | **全虚 的 `trace.void` 会渲染 `N = 11`**：`A[虚] == T` → `N = 1 + 10 = 11`（逆法条数上限 ≤ 5，`picked` 为空）→ 明细里出现 `"虚显 100.0% · N=11 · 逆法：— · 熵 +30"`，`N` 是个无意义的数（C2-1 裁定后的必然连带） | S2 v0.5 在 §4.11 #8 给兜底：`VOID_ONLY → N` 出 `"—"`（或 `clamp(N, 1, 5)`）；或在 §4.11 注「N 仅作参考，实际条数 ≤ 同显基础数」；S6/S5 不改（按 args 代入） | **S2** |
| **R-15** | 低 | S2 §4.11 **L456**（`trace.scale` args「`[势名, W, totalCost, multPpm]` — `["禁","10","10","180"]`」）↔ S5 §4.8.1 **L578**（「3 强度（`multPpm/10`）」） | `args[3]` 的**字段名写 `multPpm`，示例值却是 `"180"`**（`multPpm = 1800` 的十分位）。S5 模板 `{3}%` 要求 `180`，S2 的字面说明会让人传 `"1800"` → 渲出 `1800%` | S2 v0.5 把该列写成「`multPpm div 10`（强度百分数字符串）」；S2-A17 加 1 条「`args[3] ∈ {"100","125","150","180"}`」 | **S2** |
| **R-16** | 低 | S6 §3.3 **L161**（「`EditOp`（编辑动作枚举，**14 值**）」但下方列了 **19** 个 kind：12 个编辑 + 7 个 UI-only）· §3.8 **L308**（`ActionId` 14 个）↔ S7 §4.12 **L804**（「复用 S6 的 **15 个**里的 2 个」） | 计数三处不一致：`EditOp` 写了 14 实列 19；`ActionId` 实列 14（S7 说 15）；且键盘表里的 `CLEAR_LINE`（`Ctrl+Del`）**没有对应 `ACT_*`**（可重绑集不覆盖全部编辑 op） | S6 写成「**12 编辑 + 7 UI-only = 19**」；`ActionId` 数写死 **14**（或补 `ACT_CLEAR` 变 15 并同步 S7）；S6 §4.11 注明「哪些 op 不可重绑」 | **S6**（+ S7 1 字） |
| **R-17** | 低 | S6 §4.10 **L471**（「只存签名……回放用 `tokenSig` 反查不了 tokens → **故实际存 `tokensBefore`/`tokensAfter` 两个浅数组，实现取其一**」）· §4.11 **L441**（乱码「所属散 **đỉnh**」） | 草稿残留（自我更正句，前后矛盾）+ 一处越南语乱码混入正文 | §4.10 改写为定稿一句：`EditorAction { tokenSigBefore, tokenSigAfter, tokensBefore, tokensAfter }`（签名用于比较、浅数组用于恢复，**以数组为准**；长度 ≤ 12）；§4.11 改「所属**散点**」或删该词 | **S6** |
| **R-18** | 低 | S7 §5.1 **L828**（`beginCast(request, world, run, now)`）↔ §4.11 **L794**（「S7 不读 `RunState`（S12）」） | 签名里的 `run` **从未被使用**（伪代码 1–14 行不出现 `run`；`virtualSeed` 来自 `resolved.ext`）→ 与「S7 不读 RunState」的口径相冲，读者会以为 S7 读运行态 | 删 `run` 参数（`beginCast(request, world, now)`），或注释「保留位、不读」 | **S7** |
| **R-19** | 低 | S7 §2.1 **L83（P6）/ §7.3 I9 L1067**（「同 `CastRequest` + 同 `dtMs` 序列 ⇒ byte-level 相同」）↔ §4.1 **L391–392**、§2.1 **L78（G2）**（「与帧率无关」） | **「帧率变化不改结果（只改画面）」过头**：段发射（`tMs >= dueAt`）、逆燃起算（`firstHitAtMs`）都在 `tick` 里按**帧粒度 `tMs`** 判定 → 同快照、不同 `dtMs` 序列会得到不同的 `durationMs / firstHitAtMs / 爆发时刻`（`pool` 总量与命中序不变） | 措辞收敛为「**同 `dtMs` 序列确定（I9）；帧长只改演出时刻**」；若要求跨帧长一致 → 把 `dueAt` / 爆发判定也量化到 `TICK_GRID_MS(100)` | **S7** |
| **R-20** | 低 | S7 §4.4 **L488**、§4.9 **L713**；§5.5 **L906**（`rotate(dir, ±SPLIT_FAN_MILLIRAD)`）· §3.9 L336（`SPLIT_FAN_MILLIRAD 262`） | 全整数 + `dir: Vec2i` 下做 `±15°` 旋转需要**定点三角**（`cos/sin 262 mrad`），热路径现算会引入定点表与精度口径 | 预置 **8 向 × (0, ±15°) 的定点方向表**（`const` 数组，`dir ↔ 旋转` 查表），热路径只查表；`SPLIT_FAN_MILLIRAD` 只作表生成期的文档值 | **S7** + 工程 |
| **R-21** | 低 | S5 §3.3 / §3.6（`iconKey = "icon.form." + formId`，47 条）↔ ART-001 | 47 条 `iconKey` 意味着 **47 张图标资产**（MVP 42 + V1 5）—— 命名没问题，但这是 ART / S11 的资产预算，GDD 里没有一处汇总 | S11/ART 侧登记：MVP 42 张（V1 5 张可后置）；未发现态用 `template.codex.unknown` 不占图标；S14 锚点表不涉 | **ART / S11**（登记） |
| **R-22** | 低 | S6 §4.6 **L421**（「S5 的 `textLint()`（其 **22 键**）」）↔ S5 §3.5（`TEXT_ROW_ZH 146 / EN 189`）· S6 §3.8 L308 | 措辞歧义：S5 的「22」是**模板数**（9 trace + 8 warn + 5 misc），`textKey` 全集是 **146/189**；另 S6 自持的 `template.hud.cost` / `template.hud.distort` 落在 S5 的 **`hud` 组前缀**内（**键名不相交**，仍满足 `S6 ∩ S5 = ∅`，只是「组前缀专属」的直觉会被打破） | S6 v0.2 注「22 = 模板数；键集不相交按**全键**比对（146 + 14）」；`template.hud.cost` 保留不改名（组前缀不是契约） | **S6** |
| **R-23** | 低 | S6 §5.8 **L671–679** / §7.4 **L760–768**（P50 16 ms / P99 33 ms）；S7 §7.4 **L1077**（`tick ≤ 1.0 ms`，含 `world.query`）· §3.7 L301 | **预算的口径与归属不够切**：① S6 的 16 ms 在 GDScript 下对「O(12 token) 整数 + ≤25 行字符串」是**百倍余量**，真实大头是 **Control 控件树重建 / 枚举双语换行（ART ×1.35）**；② S7 的 1.0 ms 里 `world.query` 是**外部实现**（S9/工程），S7 说「不锁物理引擎」= `query` 形状判定归工程，预算没切出来 | ① S6 写明「**数据层 ≤ 2 ms（GDScript 实测目标）**，UI 只做 diff（改 `Label.text`，不重建子树）」，16/33 ms 作为**帧内整 op 上限**（含 UI）；② S7 §3.7 加一条「`query` 单次 ≤ 0.2 ms（参考机）；每帧 ≤ 18 次 → ≤ 3.6 ms 需与 ART 的帧预算合算」；把这两项写进引擎 Spike | **S6 / S7** + 工程 |
| **R-24** | 低 | S7 §4.5 **L520**（`WARD` 基准「护体 `0.20 × 念点`」）· D-4 / C-4 ↔ S5 §4.7.1 L507（「护体 `0.20 × 念点`」，**念点未定义**） | 「念点」的基数仍只在 S7 的 D-4 里选成 `base.totalCost`（总念费），S5 侧没写 → S14 若想改成「该段 `w`」，要同时改 S5 + S7 两处 | S5 v0.3 §4.7 表头加 1 句：「**念点 = 该线 `totalCost`**（含修饰）」；S7 保持 D-4；加断言 `WARD = 0.20 × totalCost` 的 1 个逐值例 | **S5** |
| **R-25** | 低 | S7 §4.7.2 **L621**（爆发的 `damageType` 未写死）↔ S2 §4.7（逆法只在 `虚显` 时产出） | 逆燃 是 `pool` 跨段汇聚、爆发在落点：爆发该用哪个 `damageType`？—— 可由上游推出：**`LAW_FIRE` 只可能出现在 `虚显` 的线上**（S2 §4.7 步 1）且 `虚显 ⇒ 全段 PHASELESS`（S7 §4.7.3）→ **爆发恒 `PHASELESS`**，但 S7 没写 | S7 §4.7.2 加 1 句：「`LAW_FIRE ⇒ 虚显 ⇒ 全段（含爆发）` `damageType = PHASELESS`」；省掉一个实现期的分支猜测 | **S7** |

---

## 3.1 契约闭环核对（S6/S7 消费字段 × 唯一产出方）

> 任务卡 1) 的逐字段核对。**结论：唯一产出方清楚、类型/单位/空值一致；两处需补键（R-03 / R-08）、一处需补 scope（R-06）。**

| 消费字段 | 唯一产出 | 类型 · 单位 | 结论 |
|---|---|---|---|
| `effective.pPermille[a]` / `.tier[a]` | S2 §5.1 步 4–5 | int ‰ / enum 9 档 | ✓（S6 `pTenths` 逐值 = `pPermille`，I3） |
| `effective.A_attr` / `T` | S3 → S2 | int（E100 单位） | ✓（S7 不读：D-7 用 `chargeModPct`） |
| `nextTierGap[{attr, upThresholdPct, gapTenths}]` | S2 §3.6 L198 / §4.10 | int｜int\|null｜int(0.1pp) | ✓（S6 §3.4 用到 3 字段全在） |
| `boundaries[].relation / clashTag / generateTag / cPrev / cNext` | S3 §3.4 | enum / string\|null / int | ✓ |
| `form.{technique, affinities, traces, stain, inverseLaws, fullHex, panBalancePpm, nameSlots}` | S2 §5.5 | 见 S2 §3.6 | ✓（`panBalancePpm` 100/0 对上 S7 的 `balPpm = 1000 + x`） |
| `casting.{cooldownMs, overloaded, overloadStunMs, chargeModPct, finalCooldownMs}` | S1 三基准 + **S2 独占**两派生 | int ms / bool / int% / int ms | ✓（S6 读 finalMs+baseMs；S7 只读 5 字段、**只在一处**用 `finalCooldownMs`） |
| `ext.{entropyDelta, virtualSeed}` | S2 §5.1 步 13 / ctx | int / int | ✓（S7 只发不判） |
| `warnings[{code, level, attr?, messageKey, args[]}]` | S2 §4.12（8 码、`args` 长度 4/1/3/2/4/2/0/0） | 全 string | ✓（S5 8 码模板**同序同长**；前后顺序 = S2 终序，S5/S6 都不重排） |
| `warnLines[{code, token, text}]`（S5 → S6） | S5 §5.4 | string | ✓（S6 `placeWarnings` 只用 `level` 分区；`text` 取 S5，不重写模板） |
| `verdictTrace[{key, args}]`（9 key） | S2 §4.11 | string[] | ✓（除 `trace.scale.args[3]` 口径，R-15） |
| `FormView.{entries, nameZh, nameEn, traceLines, hud, miss}` | S5 §7.2 | — | ✓；**缺 `boundaryIdx`（R-03）** |
| `entries[].params / coeffPpm`（S7） | S5 §3.1 | `Dictionary` / int ‰ | **✗ 缺 schema（R-01）** |
| `segments[]`（`index, elemIdx, element, w, e100, c, modifiers[], isCoda, pulls, pulledBy, reactionMarks[], index`） | S4 §3.4 | — | ✓（字段全在 S4 L124–132）；**`reactionMarks` 缺 `formId`（R-03）** |
| `SegmentList.codaMultiplierPpm` | S4 §3.4 | int（1200） | ✓（S6/S7 都读它，不硬写 1200） |
| `tokenSig` / `key2` / `key5` | S6 §5.1 | string，`"/"` 分隔、`"#"` 拼键 | ✓ 无碰撞（`runeId`/`modifierId` 不含 `/`、`#`）；**key2 缺 scope（R-06）** |
| `CastRequest{lineId, tokenSig, resolved, segments, locale}` | S6 §3.6 / §5.7 | — | ✓ 对 S7 够用；**R2 回验缺 `tokens`（R-08）** |
| `S5_KEY_SET(22 模板/146+189) ∩ S6_KEY_SET(14) ∩ S7_KEY_SET(8)` | S5/S6/S7 各自附录 | — | ✓ 两两不相交；`hud` 组前缀 S5/S6 分持但不撞名（R-22） |

## 3.2 红线可守性（任务卡第 2 问）

- **S6 §4.1 R1–R7 可守**：伪代码 `reduce` 第 14 行一次 `validateLine` 是唯一闸门；`!ok` 分支只 `renderError / log` + `blockedPreview`（**0 次** S3/S4/S2/S5）；`ok` 分支依次 `adjacencyOf → compileSegments → resolveRatio → resolveFormView → projectPreview`，**各恰 1 次**（与 S6-A02 一致）。`buildSegStates` 无环、`reduce` 无回调 → 与 AR-001 的「facade 单向」一致。
- **两处会破「0 次」**：`UNDO/REDO` 落回全链（**R-07**，P22 自己期望 S2 +0 → 现在的伪代码做不到）；切 `scope` 命中旧 `resolved`（**R-06**）。
- **E-04 预映加法（S6 C-2 / R6）与 S1 否决权不漂移**：`attemptCost` 只进 `EDITOR_ERROR.args` 与念费条预映；`元数据` 是否合法只由 `validateLine` 决定（S6 §4.2 原子性：只有 `ok` 才写回 `LineState`）。→ **不漂移**，且不需要 S1 带 `attemptCost`（C2-5）。
- **S6-A11 够不够**：够（`tokens 不变 + error.key/args 正确 + 无新 ResolvedSpell + E-06/07/09 不构造 EditorErrorView`），但**建议补 1 条「UNDO 后 S2 调用 +0（sig 命中）」**（R-07），否则 A11 + A14 之间有空档。
- **S7 的「0 重算」可守**：S7-A01 的静态 lint 名单（`THRESHOLDS / tierOf / diffWarnings / buildName / resolveRatio / resolveFormView`）+ 只读清单（§3.1 表）是双保险；**但** R-02 让 §4.3.1 的判别失效 → A04 的虚主 行会挂（修 R-02 后恢复）；R-03 的 10 行反查表是「表」不是「函数」，lint 抓不到 → 建议把「S7 不得出现 `CLASH_*`/`GEN_*` 的 name→formId 字面映射」也写进 A01 的 lint。

## 3.3 G12 配额 / 缓存 / 输入（任务卡第 4–5 问的直答）

- **G12（`placeWarnings`）能否只由 S2 `warnings[]` 过滤得到**：**能**，且不需要 S2 加排序：`level→分区`、`stable_partition(red 先)`、`banner=ordered[0]`、`ring=ordered[0..2)`、`rowTags 每属性首条`（`attr ?? VOID`）、`overflow = 未入 1/3/5 者`、`info 按 code 落 III 槽`、`升档不报黄`（S2 本就不产）——**8 步逐条可判、可断言（A09 的「并集覆盖全部下标」）**。同级多红时按 S2 的 `a` 序取首个（C2-10，工程建议不改 S2）。
- **缓存 / 性能（Godot 4.x）**：
  - `tokenSig` 作键：✓（注入式字符串、无歧义）；`UNDO_DEPTH=32` ✓（浅数组 12 × 2 × 32 极轻）。
  - **S6 16/33 ms**：GDScript 下极宽（数据层应在 2 ms 内）；**真正的风险是 Control 树重建**（见 R-23）→ 要求 UI 只做 diff。
  - **S7 `reduce` 纯函数 + UI 解耦**：✓ 可行 —— S6 的 `PreviewView` 是纯数据；Godot 侧只需把「`PreviewView → Control`」写成一次性绑定层（`Label.text = view.xxx.text`），不把 `resolved` 传进节点树（I11 的只读纪律对 GDScript 无编译期保护 → 建议运行期 `assert` + `get_script()` 级 lint，或把 `ResolvedSpell` 用 `RefCounted` + 只读封装）。
  - **15（14）ActionId 重绑 + 手柄焦点环**：✓ 无鼠标依赖（S6 §4.11 L530 + §4.8 的聚焦弹出）；重绑落 `InputMap` 归工程；`ACT_*` 计数与 `CLEAR_LINE` 无 `ACT_` 见 R-16。
  - **`previewFor` 是否 GC 友好**：**中等**——命中时只 `projectPreview`（复用 `PreviewView` 缓冲）；未命中时新建 `resolved/formView`（正常，每 op 至多 1 份）。建议把 `PreviewView` 的 6 行 `ratio` / `warnings` 子数组也放进固定容量池（每线 2 套），避免每 op 重新分配小数组。
- **S7 1000 ms tick / 池**：见 R-11（改为 SoA + 三条可测口径）与 R-12（步进余数）。

## 3.4 数据 / 资产落点（任务卡第 6 问）

| 资产 | 体量 | 建议落点（Godot 4.x） |
|---|---|---|
| 47 条 `FormEntry` | 47 条（MVP 42 + V1 5） | `res://data/forms/<formId>.tres`（`Resource` 子类）或单 `res://data/forms/forms.tres`（`Array[FormEntry]`，启动期建 `Dictionary<formId, FormEntry>`）；`params` 用 `Dictionary` 或 `@export` 的 `FormParams` 子资源（**R-01 的 schema 落地后**） |
| 文本 146 zh / 189 en | 335 行 | **CSV → `.translation`**（Godot 官方 i18n 管线；首列 `keys`，列 `zh`/`en`；`arg.*` 43 行 zh 留空即可）；**不要用 `tr()`**（依赖全局 `TranslationServer.locale` → 破 S5 的「同 `ResolvedSpell` + 同 `locale` 纯函数」口径）→ 载入 zh/en 两份 `Translation`，用 `get_message(key)` 显式取列 + `String.format(args)`（`{0}` 语法 Godot 4 原生支持） |
| 模板 22 条（9+8+5）+ S6 14 + S7 8 | 44 条 | 同上 CSV（同一张表即可；构建期 lint 按三张键集分片检查） |
| `iconKey` 47 | 47 张 | `res://art/icons/form/<formId>.png`（或 `AtlasTexture` 图集）；**MVP 只做 42**（R-21） |
| `FxEvent` / `SfxEvent` 的 int 枚举 | fx ~20 / sfx ~14 | 生成期脚本（CSV → 枚举/常量表），**字符串键只在编辑器**（对应 S7 的「热路径 0 字符串」） |

- **翻译流程建议**：zh 为源（S5 §4.9 上限 zh ≤ 22 字 / en ≤ 52 字符，warn 行）；en 为工作译文；CI 跑 `textLint()`（三张键集分片）+ 长度上限 + 禁用词 + 无 `{n}` 泄漏（S5-A12/A13/A15、S6 §8.5、S7 §8.5 已有）。
- **`S6_KEY_SET` 14 键自持 vs S5 收编**：**工程意见 = 保持 S6 自持（S6 附录 C-1 的「可选后续」可无限期后置）**。理由：① 14 键是编辑器/校验层文案，与「法相展示」生命周期不同（S6 会跟着校验码长）；② 键集不相交已可断言（S6-A10、S7-A16 同法）；③ 收编会牵 S5 的 146/189 宿量断言（S5-A09），纯属工程噪音。若用户坚持单一文案层，S5 v0.3 原样搬入即可（键名不变，S6 只改取键处）→ **不阻塞**。

## 3.5 示例覆盖（任务卡第 8 问）

- S6 C-5 称「MVP 只能复现 9 组 Ex」——S6 §8.2 的 P01–P25 覆盖到：`Ex1/Ex13B`(P03)、`Ex13A`(P07)、`Ex4a`(P09)、`Ex4b`(P10)、`Ex6b-1→Ex6b-2`(P11)、`W7`(P12)、`Ex4b` 反向(P10)、`圆满`(P18)、`泛相`(P19)、`虚主`(P20)。**仍缺的 MVP 可复现 Ex**：`Ex3`、`Ex5`、`Ex8`（含 虚2 的 单主 火 + 虚段）、`Ex6a`（微相不入名）、`Ex11A/11B`、`Ex12A/12B`。
  - 建议 S6 §8.2 加一张 **`Ex → 用例` 覆盖表**（把缺的 3–4 组做成 P26–P29 或标「由 S2 向量覆盖，S6 取 P0x 代替」），避免「MVP 可复现 9 组」这句话在验收时对不上；**不必改 CN-002 §7**。
  - S7 侧同理：**§4.3 表不含 `Ex9`（虚主）** → 建议 S7 v0.2 补 1 行 虚主（它与 R-02 直接相关，见 §4.2）。

---

## 4. 穷举 / 验证建议

### 4.1 PURE_PAN 可达性（任务卡第 9 问；我独立穷举过）

**口径**：爻符集 = MVP 11 枚（木/火/土/金/水 ×{1,3} + 虚 2）；有序 token 序列，长度 1..6，`totalCost ≤ 12`（允许同 `runeId` 重复，取**超集**）；关系与 `C` 夹紧按 S3 §3.2/§4.2；判据按 S2 §5.3 的 `detectMainState`（`PURE_PAN` = 非主、非圆满、`max p < 20%`）。

| 集 | 序列总数 | 主态分布 | **PURE_PAN** | 最低 `max p`（非单主态） |
|---|---|---|---|---|
| **MVP**（元素 1/3，虚 2） | **1,224,561** | SINGLE 718,930 · DUAL 45,045 · VOID_MAIN 44,025 · PAN 416,180 · PERFECT 375 · VOID_ONLY 6 | **0** | **20.37%**（且是 PERFECT 态 → PAN 的 `≥20%` 门槛**恒被满足**） |
| **1.0**（元素 1/2/3，虚 2） | **11,102,666** | SINGLE 6,605,110 · DUAL 422,985 · VOID_MAIN 169,395 · PAN 3,887,770 · PERFECT 16,410 · VOID_ONLY 6 · **PURE_PAN 990** | **990** | 17.19%（例：`[木2][水2][金2][土2][火2][虚2]` → p `15.6/17.2×4/15.6`，`W=12`，名 `禁·泛·妄`） |

- **结论**：`WARN_PURE_PAN` / 纯泛 在 **MVP 不可达**（0 命中，可信：连最近的边界 20.37% 都高于 20% 门槛）；**1.0 打开权重 2 后自然出现**（990 例）。→ S6-A18 / S7-A12 的「构造夹具」是**唯一**触达途径，保留实现是对的；**不需要** CN-002 加读表注；由 S14 锚点表记 1 句即可（C2-11）。
- 附带发现（供 S14）：MVP 的 PERFECT 仅 **375** 例（都是 5 基础各 1 点这种极轻线），1.0 为 16,410 例；`VOID_ONLY` 6 例（`[虚2]×1..2` 等轻线），可作 全虚 的极简夹具。

### 4.2 TECH_VOID / 虚段 复算建议

- D-1 的虚段公式 = `UNMAKE_HIT_MILLISU(1000) × scalePpm div 1000`，其中 `techPpm = techOf(seg)`（虚主 `1000+20k`，非虚主 `1000`）。我按 §4.3 复核了 全虚（`450/450/300/180` ✓）与 Ex8/W7/Ex10 的虚段（`360 / 432 / 108` ✓）。
- **缺 1 行**：S7 §4.3 表没有 **虚主（Ex9 型）** 行 → 无法锁 R-02 修好后的 `techPpm = 1060` 路径。建议 S7 v0.2 补 `Ex9 [虚3][虚2][火2][水1][金1]`：`e100` 取 S2 v0.4 §8.2 的 885 系向量 → 由 S7 补 `intPpm/scalePpm` 两列（我未复算 Ex9 的 `e100` 逐段，因为 S2 §8.2 没列 Ex9 的段级 `e100`——这也是个**小缺口**：S2 §8.2 对 Ex9 只给 `T/p/名`，没给 `e100` 向量；建议 S2 v0.5 补，或 S7 改用 `[虚3][虚2][火3][火2]`（S2 的 VD 例，`T=1050`）自算一行）。
- **S14 锚点表建议**：把 `TECH_VOID` 的 `hitBaseMilliSU`（当前 `1.00`）与 `appliesFamilyEffects:false` 写进 S5 v0.3 的 `params`；S7 的 `UNMAKE_HIT_MILLISU` 只作 fallback；加断言（改 S5 `TECH_VOID` 的 hit → `segScales` 不变、`hit` 变）。

### 4.3 建议补的断言 / 穷举（交 S14 / CI）

| 归属 | 建议 | 理由 |
|---|---|---|
| S5 | **A16 `params` schema 完整性**：47 条按 kind 的键集齐全、单位合法、无未知键、V1 条目不出现 MVP 键 | R-01 的落地验收 |
| S5 | **A17 同 kind 键集一致**（`TECH_*` 6 条同键集、`CLASH_*` 5 条同键集…） | 防 S7 取 `params.x` 时某条缺键 |
| S6 | **A14 增项**：切 `scope` → `resolved` 重建（S2 +1） | R-06 |
| S6 | **A13 增项**：UNDO 后 `tokenSig` 命中缓存 → S2 **+0** | R-07 / P22 |
| S6 | **A03 覆盖表**：`Ex → P` 映射（补 Ex3/Ex5/Ex8/Ex6a/Ex11/Ex12） | §3.5 |
| S7 | **A04 增 1 行**：虚主（R-02 的验收） | §4.2 |
| S7 | **A06 增项**：DOT 跳数（R-04）、并主计数（R-05）、步进 100 步 == 2400（R-12） | 三处实现级缺口 |
| S7 | **A01 lint 增项**：不得出现 `CLASH_*`/`GEN_*` 的 name→formId 字面映射；不得出现 `0.60/0.80/0.20/0.10/1.00` 等量级字面量（除 §3.9 占位常量与 `params` 读取） | R-03 / R-01 的反漂移（≥他们都用 `params` 键） |
| 跨系统 | **e2e 夹具**：`Ex1 / Ex13A / Ex4a / Ex7 / W7 / 圆满 / 全虚` 从 `tokens` 一路到 `CastResult`（`validateLine → adjacencyOf → compileSegments → resolveRatio → resolveFormView → projectPreview → beginCast → tick`），逐段 `scalePpm` 与 `CastResult` 同值 | 唯一能同时锁 S1–S7 的回归 |
| CI 分层 | 延续 AR-001 §6：`n≤4`（111,150）进 per-PR；`n=5`（1,726,272）/ `n=6`（20,295,360）夜间；**S7 的 `scalePpm` 全量穷举（X1）建议在离线脚本（Python/C#）跑**，CI 只跑 11 行逐值 + 抽样 2×10⁴ | GDScript 跑 2×10⁷ 条会超 CI 时窗 |

---

## 5. 与 AR-001 的关系

1. **不改 AR-001**：AR-001 v0.1（S1–S4 首波）原样有效。本次抽检了 S2 §4.9/§4.11/§4.12、S1 §4.5/§5.3、S3 §3.2/§4.2、S4 §3.4/§5.3 —— 与 AR-001 回修后的口径**逐条对得上**（`finalCooldownMs` 归 S2、`chargeModPct` 归 S2、8 码 `args` 冻结、`CONC_STEP_PPM=20`、`nf`/`floor` 约定、`sortKey` 全序）。
2. **25 条 findings 里，没有一条改 S1–S4 的规则数值或既有向量**：
   - R-02 只是把 S2 的 `kind` 值集**加 1 个值**（`虚主`；`VOID_MAIN` 的 `coeffPpm/concPpm/name` 全不变）；R-03 是 S4 **加 1 个字段**（`formId`）；R-13 是 S5 文字 + S2 补 1 句；R-14 是 S2 显示面兜底；R-15 是 S2 的 `args[3]` 字段说明 → AR-001 §4/§5 的复核数据继续有效。
3. **AR-001 的工程意见在 S5/S6/S7 被采纳**：`div` 一律 floor（S6/S7 的助手都是位值换算，无除法判定：S5 明确「无除法」，S6 只 `div 1000` 做位值）；facade 顺序单向（S6 的 5 段链，无回调）；`sortKey` 全序留在 S2（S6 不排序）；「MVP 不做全局缓存」的精神 —— S6 的缓存是**线内 2 条的微型缓存**（不违），但 key 要补 `scope`（R-06）。
4. **AR-001 对 S5/S6/S7 的提醒核对**：S5 守住了「不重算系数 / 不拼名 / 不改 `args`」（S5-A03/A04/A05）；S6 守住了「不自造第二套判定 / 不改 `warnings` 本体 / 不缓存 FormView 到 S5 内部」；S7 守住了「不判断规则 / 不读 `effective.*` 与 `verdictTrace`」（§3.1 的「S7 不读」清单）。
5. **AR-001 §6 的穷举基础设施复用于本文 §4.1**（同一口径的 `detectMainState` 复现）；`n≤4/5/6` 分层不变，只多了 S7 的 `scalePpm` 全量建议走离线。

---

## 6. 下次评审的触发条件

| # | 触发 | 要看的 |
|---|---|---|
| 1 | **S5 v0.3** | `params` schema（R-01）+ C-10 改句（R-13）+ 念点定义（R-24）+ C-4/C-5/C-6 收编（`TECH_VOID` 两字段、`伐` 撞名、染+痕字）+ 是否收编 S6 14 键 |
| 2 | **S6 v0.2** | R-06 / R-07 / R-09 / R-10 + R-16 / R-17 / R-22 / R-23 + C-1..C-6 关闭情况 + `Ex → P` 覆盖表 |
| 3 | **S7 v0.2** | R-01 改读 `params` 键 + R-02 修后补 虚主 行 + R-03 / R-04 / R-05 + R-11 / R-12 + R-18..R-20 / R-25 + S7-A15 的分配口径 |
| 4 | **S2 v0.5** | R-02（`kind` 加 `虚主`）+ R-14（全虚 `N`）+ R-15（`args[3]`）+ §6-#8 补 INFO 一句 + Ex9 的 `e100` 向量 |
| 5 | **S8 落盘** | `virtualFactorPpm` 值域/序列、`ENTROPY_ADD`/`OVERLOAD_EVENT` 消费、`distortInRuns`、`MOD_QUENCH` 泄熵（S7 §7.5 的 4+4 条双向清单） |
| 6 | **S9 / S10 / S11 首版** | `CombatWorld` 的 `query` 预算与口径（R-23）、`HitEvent` 的消费、`iconKey` 47/42 的资产预算（R-21） |
| 7 | **引擎 Spike 出数** | `tick ≤ 1.0 ms`（18 发 × ≤6 域）、预览 `≤ 16 ms` 数据层 + UI diff、SoA 池的分配计数、`world.query` 单次耗时 → 决定是否 C# 下沉 |
| 8 | **用户新裁定** | C2-2（全虚 info 的 UX）、C2-10（同级警告顺序）、C2-11（PURE_PAN 记法）、C2-7/C2-8/C2-9（S7 的 C-2/C-7/C-9） |

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.1** | 2026-12-23 | **首版（AR-002，T22）**：评审 S5 v0.2 / S6 v0.1 / S7 v0.1（各通读全文）+ 上游 S1 v0.3 / S2 v0.4 / S3 v0.4 / S4 v0.2 定点对照；结论 3×CONCERNS；findings **25 条（高 2 / 中 12 / 低 11）**；逐值复算（S7 §4.3 11 行 / §4.8 10 夹具 / §4.7.2 四 pool / §4.10 七行 / CH-1 / 并主两行 / S5↔S2 的 8 码 `args` 与 9 key `trace` / S6 的 P02·P03·P07·P12·P20 冷却 ms 与 T）；PURE_PAN 小穷举（MVP 1,224,561 → 0；1.0 11,102,666 → 990）；C-10 / C-11 复核成立并给落字方案；§2 工程确认项 12 条（含拍板人）；§4 穷举/断言建议；§5 与 AR-001 的关系；§6 下次触发条件。**未改任何 GDD、未改 AR-001、未写可执行代码文件。** |
