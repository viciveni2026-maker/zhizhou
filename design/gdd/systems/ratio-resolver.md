# 系统 GDD · S2 配比判定器（Ratio Resolver，九档）

| 字段 | 内容 |
|---|---|
| 系统编号 | **S2** |
| GDD 编号 | **GDD-S2** |
| 版本 | **v0.5.2**（Phase 2 首波 · 补 DEF-05 的 Ex10 同步与 DEF-07 的代主键修正；规则语义与 v0.5 同义，只把自相矛盾处改直）｜**v0.5**（Phase 2 首波 · 核心卖点引擎；**v0.5 = AR-002 回修（R-02 `虚主` kind / R-14 全虚 `N` 兜底 / R-15 `trace.scale.args[3]` / §6-#8 补句）+ S8 附录 C 的 C-3（`V1_AVAILABLE_LAWS`）/ C-8（`virtualSeed` per-line 注）+ 硬直起算注（C2-8）**；**v0.4 = 修 C-1 浓度步长（`CONC_STEP_PPM` 200 → 20，`concPpm = 20×k`）+ 冻结 `Warning.args[]` 8 码顺序（C-2，新增 §4.12 / S2-A19）+ 同步 CN-002 v2.3 / S3 v0.4 / S5 v0.2**；v0.3 = AR-001 回修 R-01/R-02/R-03/R-04/R-06/R-07/R-08/R-09） |
| 上游 | **CN-002 v2.3** §5.3 Step 4–8（判定流程与 `ResolvedSpell`）、§5.3 九档表、§6.3（边界）、§6.4（并主/泛相/圆满）、§6.6（冷却/过载/虚显，读）、§7（14 组示例）、§9.3（预览与悬崖警告）、§13、§15.1、§17.1 / §17.6 |
| 依赖系统 | **S1**（`w`/`W`/`totalCost`/势/枚举/字表）、**S3**（`E100`/`C`/关系）、**S4**（`segments` 槽位，仅装配；S2 不实现段表） |
| 被依赖系统 | **S5**（法相字表/效果表）、**S6**（预览/警告）、**S7**（执行）、**S8**（逆法/熵消费）、**S11**（初现键）、**S14**（穷举与锚点） |
| 作者 / 日期 | 文策渊（design-strategist） / 2026-12-22 |
| 状态 | 首波产出 **v0.5**（**v0.5 = AR-002 R-02 / R-14 / R-15 + §6-#8 补句 + `V1_AVAILABLE_LAWS` + `virtualSeed` per-line 注 + 硬直起算注**；v0.3 = AR-001 回修 8 条；**v0.4 = 修 C-1 浓度步长 + 冻结 `Warning.args` 8 码（§4.12）+ 与 CN-002 v2.3 / S5 v0.2 对齐**），待用户审阅 |
| 数值约定 | 8 阈值（5/10/…/40%）已由用户裁定；系数（1.1/1.0/0.9/0.8、1.3/1.0、×0.5、+2%/5% = `+20‰/5%`、+24%）、警告边距（2.0pp）、熵系数（30）均为 `[占位]`；规则为定稿口径，逐字对齐 CN-002 v2.3 |

> **与 CN-002 v2.3 的位置关系**：本 GDD 是 `ResolvedSpell`（CN-002 §5.3 Step 8）的**契约所有者**与判定实现者。数值示例（§8.2）逐条复算 CN-002 §7 的 14 组，全部一致；v0.1 登记的口径缺口（附录 C）已由用户 2026-12-22 裁定回写 CN-002 v2.1（C-1/C-2/C-3 已决）。**v0.4 修 C-1**（`CONC_STEP_PPM 200 → 20`，`concPpm = 20×k`、`coeffPpm = 1000 + 20×k`；CN-002 v2.3 已写明同期口径）+ **冻结 `Warning.args[]`**（§4.12，与 GDD-S5 v0.2 §4.8.4 同序）。

---

## 1. 系统概述与职责边界

### 1.1 一句话职责

**读 S3 的 `E100` → 有效占比 `p` → 九档（8 阈值）→ 席位（tie-break）→ 主态（单主/并主/泛相/纯泛/圆满/虚主/全虚）→ 法相（术式/附性/痕味/微相/逆法/命名/浓度）→ `ResolvedSpell` 的其它字段（冷却/过载/熵增量/虚性种子/警告元数据）。**

### 1.2 本系统负责（in scope）

| # | 负责内容 | 对应 CN-002 |
|---|---|---|
| 1 | 有效占比聚合与显示（`p_attr` 1 位小数），**交叉相乘判定**（不受显示舍入影响） | §5.3 Step 4 |
| 2 | **九档**（主/次一~四/痕一~二/染/未成，8 阈值，`≥` 含） | §5.3 Step 5 |
| 3 | **席位**：主 1 / 次 2 / 痕 2 / 染 1（并主 次 ≤1；泛相 代主占主 1 席）与超载 **tie-break（① 虚优先 ② 相生序）** | §5.3 Step 5、§6.3 |
| 4 | **主态**：单主 / 并主 / 泛相 / 纯泛 / 五行圆满 / 虚主 / 全虚 | §6.4、§6.3 |
| 5 | **法相组装**：术式（含合体字 10 组）、附性（×1.1/1.0/0.9/0.8）、痕味（×1.3/1.0）、微相（×0.5）、逆法（`1+⌊p虚/10⌋` 条，≤同显基础数）、浓度加成（每 +5% 超 40 → +2%） | §5.3 Step 7、§4.4、§6.4 |
| 6 | **命名**（文法 + 主字/次字/合体字/痕字表 + 虚显后缀 + 虚主/纯泛/圆满/全虚特例） | §5.3 Step 7、§6.4、§7 |
| 7 | `ResolvedSpell` 其它字段：`cooldownMs`、`overloaded`、`overloadStunMs`、**`chargeModPct`**（S2 独占产出）、**`finalCooldownMs`**（S2 独占合成）、`entropyDelta`、`virtualSeed` | §5.3 Step 8、§6.6 |
| 8 | **警告元数据**：`nextTierGap`（逐属性距下一档差）、8 阈值 + 虚显的悬崖 diff（黄/红）、席位截断信息 | §9.3（第 5–6 条） |
| 9 | `verdictTrace`（判定说明，逐行：谁进档、为什么、修正来源摘要） | §8.3、§9.2 |

### 1.3 本系统不负责（out of scope → 谁管）

| 不负责的事 | 归属 | 说明 |
|---|---|---|
| `C`、`E100`、关系、相激标记 | **S3** | S2 只读 `e100` / `c` |
| `w`、`W`、`totalCost`、势、冷却/过载的原始计算 | **S1** | S2 只把它们**写进** `ResolvedSpell`（`casting` 块读 S1 输出） |
| **段表与修饰链、结式标记、`引` 提前触发** | **S4** | S2 只声明 `segments` 槽位类型；由 S4 填充（见 §3.6） |
| 逆法/熵的**执行**（失真表、熵条、虚性种子序列、0.6–1.4× 浮动） | **S8** | S2 只算 `entropyDelta` 与 `inverseLaws[]` |
| 效果文本、效果数值、系数/阈值/边距的**标定** | **S5 / S14** | S2 用常量表（`[占位]`） |
| 预览 UI 布局、相机/动画、警告配色实现 | **S6 / ART** | S2 只给 `level`（red/yellow/info）与 `code`；配色引 ART-001 |
| 图鉴/初现持久化 | **S11** | S2 输出 `form`（供 S11 生成初现键） |

---

## 2. 设计目标与体验映射

| 支柱 | S2 的承担 | 可验证标准 |
|---|---|---|
| **P1 比例即法** | 任意合法线**必出法相**（零空结果）；法相由 `规则组合` 生成（不手写配方表） | §8.5 穷举：所有合法线 `tierOf` 有定义、`mainState` 有定义、`name` 非空且合文法 |
| **P2 顺序不是装饰** | 档位/主态只读**有效权重**（S3 的 `E100`） | 同基础配比异序 → 档位分布/主态改变（Ex2a↔2b、Ex4a↔4b、Ex12A↔B） |
| **P4 强必有代价、代价当场可见** | `nextTierGap`（距下一档差）+ 悬崖 diff（红=已掉档 / 黄=可挽回）+ 席位截断提示 | §8.4：diff 警告与判定**同源**（同一次 `resolveRatio` 输出直出） |
| **P3 深度来自规则交互** | 内容量恒定：术式 5 + 附性 5 + 痕味 5 + 逆法 5 + 合体字 10 + 字表 + 9 档表 + 系数表；**无逐条配方** | 法相名 100% 由 `buildName` 生成（测试：随机 10 万线，名空间可拼、无硬编码表） |
| **认知负荷（§14.1 复杂度墙）** | 主数字**只有** `p_attr`（有效占比）；**不显示"基础占比"**；`nextTierGap` 用 1 位小数；判定说明给修正明细 | `ResolvedSpell` 无 baseRatio 字段（S1-A09）；`p_attr` 唯一进 UI |

---

## 3. 数据契约

### 3.1 `Tier`（九档枚举，顺序 = 由高到低）

| 枚举 | 中文 | 判定（整数交叉相乘，`T>0`） | `rank` | 席位类别 `seatKind` | 席位容量 | 对法相的贡献（`[占位]`） |
|---|---|---|---|---|---|---|
| `T_MAIN` | **主** | `A×100 ≥ 40×T` | 8 | `MAIN` | 1（并主 2） | 术式家族（§3.4）+ 浓度加成（§4.6） |
| `T_NEXT1` | **次一** | `A×100 ≥ 35×T` 且 `< 40×T` | 7 | `NEXT` | 2（并主 1） | 附性，系数 `1100‰`（×1.10） |
| `T_NEXT2` | **次二** | `≥ 30×T` 且 `< 35×T` | 6 | `NEXT` | 同上 | 附性，`1000‰` |
| `T_NEXT3` | **次三** | `≥ 25×T` 且 `< 30×T` | 5 | `NEXT` | 同上 | 附性，`900‰` |
| `T_NEXT4` | **次四** | `≥ 20×T` 且 `< 25×T` | 4 | `NEXT` | 同上 | 附性，`800‰` |
| `T_TRACE1` | **痕一** | `≥ 15×T` 且 `< 20×T` | 3 | `TRACE` | 2 | 痕味，`1300‰` |
| `T_TRACE2` | **痕二** | `≥ 10×T` 且 `< 15×T` | 2 | `TRACE` | 同上 | 痕味，`1000‰` |
| `T_STAIN` | **染** | `≥ 5×T` 且 `< 10×T` | 1 | `STAIN` | 1 | **微相**：痕味 `×0.50`（`500‰`）；**不占成分、不入名** |
| `T_NONE` | **未成** | `< 5×T` | 0 | `NONE` | 0 | 舍 |

- 阈值表（**唯一定义处**）：`THRESHOLDS = [5, 10, 15, 20, 25, 30, 35, 40]`（%）；判定一律 `A×100 ≥ th×T`（**恰等于 → 算入该档**）。
- `A` = 该属性 `A_attr = ΣE100_i`（S3 `eAttrSum[a]`）；`T` = `ΣA_attr`（S3 `eTotal`）。

### 3.2 `SeatKind` / 席位与 `SeatResult`

| 字段 | 类型 | 范围 | 说明 |
|---|---|---|---|
| `seats.main[]` | int[] | ≤1（并主 2；虚主 1） | 主字/合体字 来源 |
| `seats.next[]` | int[] | ≤2（并主 ≤1） | 附性 来源（按 `A` 降序） |
| `seats.trace[]` | int[] | ≤2 | 痕味 来源（按 `A` 降序） |
| `seats.stain[]` | int[] | ≤1 | 微相 来源；**不计成分** |
| `dropped[]` | `{attr, tier, reason}`[] | — | `reason ∈ {SEAT_FULL, PERFECT_STATE, VOID_COMAIN}` |
| `compositionCount` | int | ≤5 | `|main| + |next| + |trace|` |

**席位超载取谁（tie-break，逐字 CN-002）**：候选属性按 **`A_attr` 降序**；并列 → **① 虚优先；② 余按 相生序（木 → 火 → 土 → 金 → 水）**。
排序键（整数可比的单一键，实现直接照抄）：`sortKey(a) = (−A[a], 0 if a==VOID else 1, a)` 升序。

### 3.3 `MainState`（主态枚举）

| 枚举 | 中文 | 判定（按此顺序，先中先得） | 名 |
|---|---|---|---|
| `VOID_ONLY` | 全虚（无相） | `A[VOID] == T` | `势·无相·妄` |
| `VOID_MAIN` | 虚主 | `虚显 && A[VOID]×100 ≥ 40×T`（**含"虚 + 一基础 ≥40%"的双主**，见 §6-#10）；**`technique.kind = 虚主`**（v0.5 · R-02） | `势·虚妄` |
| `DUAL_MAIN` | 并主 | `count(a: A[a]×100 ≥ 40×T) == 2` | `势·{合体字}` |
| `SINGLE_MAIN` | 单主 | `count(...) == 1` | `势·{主字}…` |
| `PERFECT` | 五行圆满 | 无主 且 `¬虚显` 且 `∀a∈0..4: A[a]×100 ≥ 15×T` | `势·圆满` |
| `PAN` | 泛相（有代主） | 无主 且 `max rank ≥ 4`（最高档 ≥ 次四/≥20%） | `势·泛{代主字}…` |
| `PURE_PAN` | 纯泛（无代主） | 无主 且 `max rank ≤ 3`（最高档 < 20%） | `势·泛` |

### 3.4 常量表（系数与加成，全部 `[占位]`）

| 常量 | 值（整数，‰ = 千分比） | 说明 |
|---|---|---|
| `AFFINITY_COEFF` | 次一 `1100` / 次二 `1000` / 次三 `900` / 次四 `800` | 附性系数；泛相 再 `//2`（550/500/450/400） |
| `TRACE_COEFF` | 痕一 `1300` / 痕二 `1000` | 痕味系数；泛相 再 `//2`（650/500） |
| `STAIN_COEFF` | `500` | 微相 = 痕味 ×0.5（**不因泛相再减半**，见 §6-#22） |
| `PAN_HALF` | `50`（%） | 泛相态 附性/痕味 减半的乘数 |
| `PAN_BALANCE_PPM` | `+100`（+10%） | 泛相 / 纯泛 / 圆满：全段 +10% 均衡 |
| `CONC_STEP_PPM` | `20`（‰ = **+2%**） | 主（单主/虚主）：每 `+5%` 超 `40%` 加 `+2%` = **`+20‰`** → `concPpm = 20 × k`（`k=0..12`），`technique.coeffPpm = 1000 + 20×k`（100% → `k=12` → `+240‰` = +24%、`coeffPpm = 1240`）。**v0.4 修 C-1**：原 `200` 与 `+2%` 自相矛盾（200‰ = 20%） |
| `VOID_VISIBLE_PCT` | `5`（%） | 虚显：**有虚爻 且** `A[VOID]×100 ≥ 5×T`（v0.2：标准权重下 虚在场恒 ≥6.78% → **虚在场即显**；5% 只在 1.0 微爻 0.5 / 极端稀释边界生效） |
| `VOID_LAW_STEP_PCT` | `10`（%） | 逆法条数步长：`N = 1 + ⌊p虚/10⌋`（**1.0 全量规则**；MVP 只 逆燃，见 §4.7） |
| `MVP_AVAILABLE_LAWS` | `[LAW_FIRE]` | MVP 可实现的逆法集合（1.0 = 5 条）；无可用 → `INFO_LAW_NOT_PRESENT` |
| `V1_AVAILABLE_LAWS` | `[LAW_FIRE, LAW_WATER, LAW_METAL, LAW_WOOD, LAW_EARTH]` | **v0.5 补（S8 附录 C-3）**：1.0 可实现的逆法集合（**5 条**）。`LAW_FULL_HEX` 不是第 6 条 law，而是「5 条同开」的合成标记（`form.fullHex`，§4.7 步 4） |
| `ENTROPY_K` | `30` | `entropyDelta = ceil(p虚 × 30)` |
| `OVERLOAD_COST` | `10` | 过载阈值（`totalCost ≥ 10`），来自 S1 |
| `COOLDOWN_MS_PER_COST` | `250` | 冷却（ms/念），来自 S1 |
| `VOID_CHARGE_MOD_PCT` | `−30` | 虚显 充能 −30%（**S2 独占**写入 `casting.chargeModPct`） |
| `OVERLOAD_COOLDOWN_MOD_PCT` | `+20` | 过载 冷却 +20%（**S2 独占**合成 `casting.finalCooldownMs`，见 §4.9） |
| `YELLOW_MARGIN_TENTHS` | `20`（= 2.0pp） | 悬崖"黄"判定边距（整数式 `10·num ≤ YELLOW_MARGIN_TENTHS·T`，见 §4.10） |

**字表（命名用；与 S1 §3.1 一致）**

| 表 | 值 |
|---|---|
| `MAIN_CHAR`（主字 = 次字）`[占位]` | 木=`苍`、火=`炎`、土=`垒`、金=`锋`、水=`渊`、虚=`妄`（虚主名固定合写 `虚妄`） |
| `COMBINE_CHAR`（合体字 10 组；unordered pair） | 木火=`炽`、木土=`芽`、木水=`滋`、火土=`焦`、火金=`熔`、火水=`沸`、土金=`矿`、土水=`泥`、金水=`淬`、金木=`伐` |
| `TRACE_CHAR`（痕字 5） | 木=`缠`、火=`烈`、土=`厚`、金=`锐`、水=`润`（虚无痕字） |
| `PAN_PREFIX` | `泛` |
| `PERFECT_NAME` | `圆满` |
| `VOID_ONLY_NAME` | `无相` |
| `VOID_SUFFIX` | `·妄`（虚显且非虚主时追加） |

> 附性名（锐/缠/润/烈/厚）与痕字同字，**不进法相名**（只进 S5 效果表与判定说明）：名里的「次字」永远来自 `MAIN_CHAR`，名里的「痕字」永远来自 `TRACE_CHAR`。字表逐字对齐 CN-002 §4.1、§5.3、§6.4、§7。

### 3.5 逆法表（S2 负责计数与选谁；效果执行在 S8）

| 同显基础 | `lawId` | 逆法名 | 反哪条规则（效果 `[占位]`，见 CN-002 §4.4） |
|---|---|---|---|
| 火 | `LAW_FIRE` | **逆燃** | 反「即时结算」：延迟 1.2s 后按累计全额爆发 |
| 水 | `LAW_WATER` | **凝滞** | 反「流动/弹射」：弹道停驻 1.5s 成障碍/陷阱 |
| 金 | `LAW_METAL` | **折锋** | 反「穿透/直行」：命中后折返二次命中 |
| 木 | `LAW_WOOD` | **瞬生** | 反「持续/生长」：持续合并为一次瞬发 |
| 土 | `LAW_EARTH` | **崩解** | 反「护体/垒」：护体值转伤害输出 |
| （虚主 + 五基础全同显） | `FULL_HEX` | **全逆·六合** | 5 条全开 |

### 3.6 `ResolvedSpell`（与 CN-002 §5.3 Step 8 **逐字段对齐** + 警告元数据）

```
ResolvedSpell {
  spellName: string,                      // S2  buildName()
  scale: { scale: 术|法|宗|禁, multPpm: int, overloaded: bool },
  mainState: MainState,                   // S2
  base: {                                 // S1
    wSum: int, elementCost: int,          // W；== wSum
    modifierCost: int, totalCost: int,
    elementCount: int,
    runes: [ { tokenIdx, runeId, element, w } ]
  },
  adjacency: {                            // S3（原样搬运）
    boundaries: [ { boundaryIdx, prevElemIdx, nextElemIdx, prevAttr, nextAttr,
                    relation, cPrev, cNext, clashTag, generateTag } ],
    runes: [ { elemIdx, cLeft, cRight, cRaw, c, e100 } ],
    clashEvents: [...], generateEvents: [...]
  },
  effective: {                            // S2（eAttrSum/eTotal 来自 S3）
    A_attr: int[6], T: int,
    pPermille: int[6],                    // 显示用：round(A×1000/T)，1 位小数 = pPermille/10
    tier: Tier[6],                        // T_NONE 表示该属性 0 或 <5%
    seats: { main:[], next:[], trace:[], stain:[] },
    dropped: [ { attr, tier, reason } ],
    compositionCount: int
  },
  form: {                                 // S2
    technique: { kind: 主|虚主|合体|代主|无, attrs:[], label: string(术式名/合体字/代主术式/虚主="妄"),   # v0.5 加 `虚主`（R-02）
                 coeffPpm: int, concPpm: int } | null,
    affinities: [ { attr, tier, label: 附性名, coeffPpm } ],
    traces:     [ { attr, tier, label: 痕字, coeffPpm } ],
    stain:      { attr, label: 痕字, coeffPpm: 500 } | null,
    inverseLaws:[ { lawId, name, baseAttr } ],
    fullHex: bool,
    panBalancePpm: int,                   // 100 或 0
    nameSlots: { mainSlot, nextSlot, traceSlot, voidSuffix }
  },
  segments: Segment[],                    // **S4 填充**（槽位在此声明；S2 不生成）
  casting: { cooldownMs: int, overloaded: bool, overloadStunMs: int,
             chargeModPct: int, finalCooldownMs: int },   // 后两项 S2 独占
  ext: { entropyDelta: int, virtualSeed: int },
  warnings: [ Warning ],
  nextTierGap: [ { attr, upThresholdPct: int|null, gapTenths: int } ],   // 1 位小数 pp ×10
  verdictTrace: [ { key: string, args: string[] } ]
}
```

| 块 | 字段 | 类型 | 单位 | 取值 / 枚举 | 默认 | 产出方 |
|---|---|---|---|---|---|---|
| `spellName` | `spellName` | string | — | 见 §4.8 文法 | — | S2 |
| `scale` | `scale` | enum | — | `SHU/FA/ZONG/JIN` | — | S1→S2 搬运 |
| | `multPpm` | int | ‰ | `1000/1250/1500/1800` | — | S1 |
| | `overloaded` | bool | — | `totalCost ≥ 10` | `false` | S1 |
| `mainState` | `mainState` | enum | — | 7 值（§3.3） | — | S2 |
| `effective` | `A_attr[6]` | int[6] | E100 | `0..1500` | 0 | S3 |
| | `T` | int | E100 | `1..1500` | — | S3 |
| | `pPermille[6]` | int[6] | ‰ | `0..1000`（1 位小数：`/10`） | 0 | S2 |
| | `tier[6]` | Tier[6] | — | 9 值 | `T_NONE` | S2 |
| | `seats.*` / `dropped` | — | — | 见 §3.2 | 空 | S2 |
| `form` | `technique.coeffPpm` | int | ‰ | 单主 `1000+concPpm`；并主 `500`；代主 `500`；虚主 `1000+concPpm` | — | S2 |
| | `technique.concPpm` | int | ‰ | `20 × k`（k=0..12；`= CONC_STEP_PPM × k`；v0.4 修 C-1） | 0 | S2 |
| | `affinities[].coeffPpm` | int | ‰ | `1100/1000/900/800`（泛相 `//2`） | — | S2 |
| | `traces[].coeffPpm` | int | ‰ | `1300/1000`（泛相 `//2`） | — | S2 |
| | `stain.coeffPpm` | int | ‰ | `500` | — | S2 |
| | `inverseLaws[]` | — | — | `LAW_*` / `FULL_HEX` | `[]` | S2（执行 S8） |
| `casting` | `cooldownMs` | int | ms | `totalCost × 250` | — | S1 |
| | `overloaded` / `overloadStunMs` | bool / int | ms | `true→1200` | `false/0` | S1 |
| | `chargeModPct` | int | % | `−30`（虚显：有效占比 `A[VOID]×100 ≥ 5×T`）/`0` | 0 | **S2 独占**（v0.3；S1 不再产出） |
| | `finalCooldownMs` | int | ms | `cooldownMs × (100 + chargeModPct + (overloaded ? 20 : 0)) div 100` | — | **S2 独占**（v0.3，R-04） |
| `ext` | `entropyDelta` | int | 熵 | `0..30`（`ceil(30·A虚/T)`） | 0 | S2（累计 S8） |
| | `virtualSeed` | int | — | **per-line**：`virtualSeedFor(runSeed, lineId)`（**GDD-S8 §4.6.1 / §5.2；S8 唯一派生源**；派生值不落 0；**`0` 只表中性** / `runSeed == 0` 夹具；S12 只编码不派生） | 0 | S8/S12（v0.5 · S8 C-8） |
| `warnings[]` | 见 §3.7 | — | — | — | `[]` | S2 |
| `nextTierGap[]` | `gapTenths` | int | 0.1pp | `≥0` 或 `null`（主无上档） | — | S2 |

### 3.7 `Warning` 结构（S2 拥有的警告码）

```
Warning {
  code: WarnCode, level: "red" | "yellow" | "info",
  attr?: ElementType, thresholdPct?: int,        // 8 阈值之一（5..40）
  pBeforePermille?: int, pAfterPermille?: int,   // 仅 diff 类
  gapTenths?: int,                               // 仅"接近"类（0.1pp 单位）
  messageKey: string,                            // v0.4 冻结：= "template.warn." + code
  args: string[]                                 // 长度与顺序按 §4.12 表（v0.4 冻结；全 string）
}
```

| 码 | `level` | 触发规则（用规则写死） | 文案模板（示例） |
|---|---|---|---|
| `WARN_CLIFF_DROP` | **red** | 存在属性 `a`：`rank(after) < rank(before)`（跨过任一阈值向下，含 主→次/次→痕/染→未成） | 「「火」失去主档（48.9% → 39.0%）」 |
| `WARN_VOID_LOST` | **red** | `虚显(before) == true && 虚显(after) == false`（v0.2：= **虚爻被删 / 虚被舍**；标准权重下 虚 不会因 `<5%` 失显） | 「移除虚爻 → 虚显失效、逆法全失」 |
| `WARN_NEAR_UP` | **yellow**（可挽回） | 存在属性 `a`：`rA == rB` 且 `10·numUp(after) ≤ YELLOW_MARGIN_TENTHS·T_after`（= 2.0pp）且 `numUp(after)·T_before < numUp(before)·T_after`（在逼近下一档） | 「火距「主」还差 0.5 个百分点（再 +1 念即跨档）」 |
| `WARN_NEAR_DOWN` | **yellow**（可挽回） | 存在属性 `a`：`rA == rB` 且 `rA ≥ 1`，且 `10·numDn(after) ≤ YELLOW_MARGIN_TENTHS·T_after` 且 `numDn(after)·T_before < numDn(before)·T_after`（在贴近本档下界） | 「土距掉出「痕一」还差 0.8 个百分点」 |
| `WARN_SEAT_FULL` | info | 属性 `tier ≠ T_NONE` 但 `dropped` 且 `reason == SEAT_FULL`（席位超载截断） | 「痕席已满（2/2）：金 被舍」 |
| `WARN_OVERLOAD` | info | `overloaded == true`（`totalCost ≥ 10`） | 「总念费 10 ≥ 10：施法后硬直 1.2s」 |
| `WARN_PURE_PAN` | info | `mainState == PURE_PAN`（无术式） | 「最高档未到 20%：无术式（纯泛）」 |
| `INFO_LAW_NOT_PRESENT` | info（**普通提示，不报警、不称截断**） | `虚显` 且 `inverseLaws == []`（同显基础中无 `availableLaws` 内条目；MVP = 同显不含火 → 「逆法未现」）。`entropyDelta` 照计 | 「逆法未现（需 虚+火 同显）」 |

- **整数有理式（v0.3 · R-02：取消 `pp/‰/E100` 单位混用，比较全程交叉相乘、不先除）**
  - `th↑(a) = 最小的 th ∈ THRESHOLDS 使 th×T > 100×A[a]`（无 → `null`）；`numUp(a) = th↑(a)×T − 100×A[a]`（≥ 0，单位 = `E100·%`）。`gapUp(a)` 的 pp 值 = `numUp(a)/T` → **「≤ 2.0pp」写作 `10·numUp(a) ≤ YELLOW_MARGIN_TENTHS × T`**（`YELLOW_MARGIN_TENTHS = 20`）。
  - `lb(tier) = 该档下界阈值`（主 40 / 次一 35 / 次二 30 / 次三 25 / 次四 20 / 痕一 15 / 痕二 10 / 染 5 / 未成 0）；`numDn(a) = 100×A[a] − lb(tier[a])×T`（≥ 0）。
  - **before/after 的 `T` 可能不同 → 一律交叉相乘**：`gap(after) < gap(before)` ⇔ `num(after)×T_before < num(before)×T_after`（`before` 侧用自己的 `th↑`/`A`/`T`；`th↑(before) == null` → 不报 UP 黄）。**禁止**先做除法再比。
- **`nextTierGap[a]`**（常显，不是警告）：`{ upThresholdPct: th↑(a), gapTenths: (20×numUp(a) + T) div (2×T) }`（= round-half-up(`10·numUp/T`)，0.1pp 单位）；`th↑ == null`（主档之上无阈值 / 100%）→ `null`。
- **"黄 = 可挽回"语义**：`rank` 未变的临界状态（往上一格就能进档 / 往下一格就掉档），玩家仍能通过回退一步恢复；**"红 = 已掉档"**：`rank` 已经下降。二者由**同一次 diff 的 `rank` 比较**得出，无第二套判定。
- **同源要求**：`warnings` 只能由 `diffWarnings(before, after)` 产出（S6 在每次编辑时调用 `resolveRatio` 两次）；禁止 S6 自己再写阈值判断（S2-A12）。

---

## 4. 规则与判定细则（逐字对齐 CN-002 v2.1）

### 4.1 有效占比（整数做法）

- `A_attr = Σ E100_i`（该属性所有爻）；`T = Σ A_attr`（= S3 `eTotal`）。
- **判定**：`p_attr ≥ th%` ⇔ **`A_attr × 100 ≥ th × T`**（`th ∈ THRESHOLDS`）。
- **显示**：`pPermille = round(A_attr × 1000 / T)`（半进一：`(2×A×1000 + T) div (2T)`），显示为 `pPermille / 10`（1 位小数 + `%`）。
- **判定永不受显示舍入影响**（`70.0%` 的显示值不参与任何比较；比较只用 `A×100 vs th×T`）。

### 4.2 九档（照 §3.1 表）

- `tierOf(A, T)`：从 `40,35,30,25,20,15,10,5` 依次比较，**第一个满足**（`≥` 含）即该档；全不满足 → `T_NONE`。
- 档位是**属性**的属性（每属性一个 `tier`），不是席位的属性。**档位 ≠ 入席**：入席还要过容量与 tie-break（§4.3）。

### 4.3 席位分派

1. **分类候选**：`kind(tier) ∈ {MAIN, NEXT, TRACE, STAIN}`；`T_NONE` 不入任何候选。
2. **容量**（按主态）：

| 主态 | MAIN | NEXT | TRACE | STAIN | 成分上限 |
|---|---|---|---|---|---|
| 单主 | 1 | 2 | 2 | 1 | 1+2+2 = 5 |
| 并主 | 2（两主合体=1 个术式） | **1** | 2 | 1 | 2+1+2 = 5 |
| 虚主 | 1（虚） | 2 | 2 | 1 | 1+2+2 = 5 |
| 泛相 | 1（代主） | 2 | 2 | 1 | 1+2+2 = 5 |
| 纯泛 | 0 | 2 | 2 | 1 | 4 |
| 圆满 | 0 | 0 | 0 | 0 | 0（**不分配席位**，无附性/痕味/微相） |
| 全虚 | 1（虚） | 0 | 0 | 0 | 1 |

3. **取满规则**：每个类别内按 `sortKey(a) = (−A[a], vote, a)`（`vote=0` 若虚，否则 1）升序取前 `capacity` 个；其余进 `dropped[reason=SEAT_FULL]`。
4. **代主（泛相）**：`panLeader = argmax_{a: A[a]>0} (rank(tier[a]), A[a], vote=1-if-虚, −a)`（v0.5.2 · DEF-07：`argmax` 取最大，故 vote 须 1 才等于下文「虚优先」；原写 `0-if-虚` 是「升序取前」的写法，误用到 `argmax`） —— 先比档位 rank（最高档），同档比 `A`，再并列 → **虚优先**，再并列 → **相生序**。`panLeader` 占 `MAIN` 1 席，并**从 NEXT/TRACE/STAIN 候选中剔除**（不重复占席）。
5. **虚主（含"虚+一基础双主"）**：`MAIN = [虚]`；另一个 `≥40%` 的基础属性记 `coMainBase`（`dropped[reason=VOID_COMAIN]`），它**不占成分席**，只进「同显基础」（逆法取用）与 `verdictTrace`。其余属性按各自档位正常进 NEXT/TRACE/STAIN 候选。
6. **并列必胜**：三人以上同 `A` 抢 2 席 → 相生序靠前者（`index` 小者）先得；虚参与并列 → 虚先得。

### 4.4 主态判定（照 §3.3，顺序敏感）

```
1  虚显 := (A[VOID] > 0) && (A[VOID]*100 >= 5*T)
2  if A[VOID] == T:                                  → VOID_ONLY
3  if 虚显 && A[VOID]*100 >= 40*T:                   → VOID_MAIN          # 含与基础的双主
4  nMain = count(a in 0..5: A[a]*100 >= 40*T)        # 虚已排除在上
5  if nMain == 2:                                    → DUAL_MAIN
6  if nMain == 1:                                    → SINGLE_MAIN
7  if !虚显 && ∀a in 0..4: A[a]*100 >= 15*T:          → PERFECT（五行圆满）
8  if max(rank(tier[a])) >= 4:                       → PAN（泛相，有代主）
9  else:                                             → PURE_PAN（纯泛，无代主）
```
- **`nMain` 不可能 ≥3**（三个 ≥40% 之和 >100%）→ 断言 `nMain ≤ 2`。
- 五行圆满 = 泛相**命名特例**：无代主、无附性、无痕味、无微相；`panBalancePpm = 100`（沿用泛相 ④ 全段 +10% `[占位]`）；每 5 段 1 次「五行轮」（S7 执行，`[占位]`）。
- **虚显 与 席位无关**：只要 `虚显`（**有虚爻 且** `p虚 ≥ 5%`；v0.2：标准权重下 = **虚在场即显**）就成立（即使 虚 在 染 席被截断）；`WARN_VOID_LOST` 只看 `虚显`（触发 = 虚爻被删 / 虚被舍）。

### 4.5 法相组装（`form`）

| 分量 | 来源 | 规则 | 系数 |
|---|---|---|---|
| **术式 `technique`** | `seats.main` | 单主：主属性术式名（§S1 §3.1）；并主：两属性**合体**（各 50%，`COMBINE_CHAR` 提供名字）；虚主：虚（妄）；泛相：代主术式 50%（`kind=代主`）；纯泛/圆满：无（`null`） | 单主 `1000 + concPpm`；并主 `500`；代主 `500`；虚主 `1000 + concPpm`；无 `0` |
| **附性 `affinities[]`** | `seats.next` | 每个非虚属性 → 附性名（锐/缠/润/烈/厚，**不进名**）+ 系数；泛相/纯泛 ×0.5 | `AFFINITY_COEFF[tier]`（泛相 `//2`）；**虚占 NEXT 席 → 无附性**（占席不产出） |
| **痕味 `traces[]`** | `seats.trace` | 每个非虚属性 → 痕字（锐/缠/润/烈/厚）+ 系数；泛相/纯泛 ×0.5 | `TRACE_COEFF[tier]`（泛相 `//2`）；**虚占 TRACE 席 → 无痕味** |
| **微相 `stain`** | `seats.stain` | 1 个非虚属性 → 痕字 + `500‰`；**不入名、不计成分**；不因泛相再减半。**`seats.stain` 恒为非虚**（虚不入 STAIN 候选，§5.4，R-03） | `500` |
| **逆法 `inverseLaws[]`** | `虚显` | 见 §4.7 | — |
| **均衡 `panBalancePpm`** | 主态 | `PAN / PURE_PAN / PERFECT` → `100`；其余 `0` | `+10%` |
| **浓度 `concPpm`** | 主态 | 单主 / 虚主：`20 × k`（`k=0..12`）；并主 / 代主 / 无：`0` | 见 §4.6 |

> **显式取舍（CN-002 未写死，本 GDD 定口径，见附录 C）**：① `虚` 占 NEXT/TRACE 席时"占席不产出"（占容量、拉高 `dropped`）；② `STAIN` 的 `500‰` 不再因泛相减半；③ 并主/代主 **不享**浓度加成（照 CN-002 Step 7「并主 各 0.5、代主 0.5」）。

### 4.6 浓度加成（整数式，`[占位]`）

- 条件：`A[a]×100 ≥ 40×T`（主档；**仅单主与虚主**）。
- `k = (100×A[a] − 40×T) div (5×T)`（`div` = 向下取整）；`concPpm = CONC_STEP_PPM × k = 20 × k`（`k=0..12`）；`technique.coeffPpm = 1000 + concPpm`（= `1000 + 20×k`）。
- 校验：`p = 40% → k=0（+0%）`；`45% → +2%`；`50% → +4%`；`100% → k=12 → +24%`（照 CN-002 §5.3 表）。
- 例：Ex3 火 68.1% → `k=5` → `concPpm=100` → `coeffPpm=1100`（×1.10，+10%）；Ex6a 火 94.3% → `k=10` → `200` → `1200`（+20%）；Ex1 火 100% → `k=12` → `240` → `1240`（+24%）。

### 4.7 逆法（`虚显` 时）

```
1  同显基础 = [a in 0..4 : A[a]*100 >= 5*T]            # 染及以上（"同显"）
2  sort 同显基础 by (−A[a], a)                          # 有效权重降序；并列 → 相生序
3  N = 1 + (10 × A[VOID]) div T                         # = 1 + ⌊p虚/10⌋（1.0 全量口径）
4  若 VOID_MAIN 且 len(同显基础) == 5 → laws = 5 条全取 + fullHex = true（「全逆·六合」，1.0）
5  否则 n = min(N, len(同显基础))                        # 1.0 全量：前 n 个同显基础
6  picked = 同显基础[0..n−1]
7  laws = [LAW[a] for a in picked if LAW[a] in availableLaws]   # MVP availableLaws = [LAW_FIRE]
8  若 虚显 且 laws == [] → 输出 info 提示 INFO_LAW_NOT_PRESENT（「逆法未现」）
   # 普通提示：不报警、不称截断；entropyDelta 照计
```
- **`availableLaws`（v0.2 口径）**：由运行范围决定（`ctx.availableLaws`）。**MVP = `[LAW_FIRE]`**（只实现「虚+火 = 逆燃」）：`picked` 含火 → `inverseLaws` 含逆燃（例 Ex7/Ex8/Ex10/Ex14；Ex10 为 DEF-05 后 6 爻线）；**`picked` 不含火 → `inverseLaws = []` 且输出 `INFO_LAW_NOT_PRESENT`（「逆法未现」，普通 info，不报警、不称截断）**，`entropyDelta` 照计（例：`[水3][水3][水3][虚2]` → 水 84.0% 主、虚 16.0% 痕一 → `picked=[水]` → 逆法未现、熵 `ceil(30×16%)=5`）。
- 条数上限 `≤ 同显基础数`（也 ≤ 5）——保证"缺哪一属性 → 缺它对应那条逆法"（CN-002 §6.3）。
- `entropyDelta`（`虚显` 时）：`ceil(30 × A[VOID] / T) = (30×A[VOID] + T − 1) div T`；否则 `0`。例：9.3%→3、18.6%→6、56.5%→17。

### 4.8 命名文法（`buildName`，规则拼、不手写）

```
name      := scalePrefix "·" core suffix?
scalePrefix := "术" | "法" | "宗" | "禁"                       # S1 势
core      :=
    单主   → MAIN_CHAR[主属性]  nextPart  tracePart
    并主   → COMBINE_CHAR[{两主}]  nextPart  tracePart
    虚主   → "虚妄"                                            # 固定合写；不再拼次/痕字；不再加 ·妄
    泛相   → "泛" MAIN_CHAR[代主]                               # 不拼次/痕字
    纯泛   → "泛"
    圆满   → "圆满"
    全虚   → "无相"                                            # 必带 ·妄（suffix）
nextPart  := nextChar?                                         # 次字：次席中 A 最高者；虚占槽 → 空
tracePart := (nextChar 非空 ? "·" : "") + traceChar?            # 痕字：痕席中 A 最高者；虚占槽 → 空
suffix    := (虚显 且 core ≠ "虚妄") ? "·妄" : ""
```

**槽位取谁（逐条，已被 §8.2 的 14 组用例锁定）**

| 槽 | 取值 | 例证 |
|---|---|---|
| `mainSlot` | 单主主字 / 合体字 / 虚主 "虚妄" / 泛相 "泛+代主字" | Ex3「炎」、Ex4a「沸」、Ex9「虚妄」、Ex12A「泛炎」 |
| `nextChar` | `seats.next` 中 `A` 最高者（虚占则该槽为**空，不递补**） | Ex12B：次席 水(125)、金(110) → 「渊」；Ex3：土 → 「垒」 |
| `traceChar` | `seats.trace` 中 `A` 最高者（虚占则该槽为**空，不递补**） | Ex8：痕席 虚(200)、水(200) → 虚优先 → 槽空 → 「禁·炎·妄」（**不出现"润"**） |
| `suffix` | `虚显` 且非虚主 → `·妄`；虚主已含"虚妄"，**不重复** | Ex7/Ex8/Ex10/Ex14「·妄」；Ex9「宗·虚妄」 |

**文法要点（易错点）**

- 有 `nextChar` + 有 `traceChar` → `主字+次字"·"痕字`：`禁·炎垒·锐`（Ex3）、`禁·炎渊·锐`（Ex5）、`法·锋炎·缠`（§8.3-B15）。
- 无 `nextChar` + 有 `traceChar` → **不加"·"**：`宗·炎厚`（Ex6b-1）、`禁·炎厚`（Ex6b-2）、`宗·熔缠`（§8.3-B10）。
- 有 `nextChar` + 无 `traceChar` → `禁·渊炎`（Ex4b）、`宗·炎渊`（Ex11A）。
- 泛相/纯泛 → **永不**拼次/痕字：`禁·泛炎·妄`（Ex7）、`禁·泛妄·妄`（Ex10 · DEF-05 后 6 爻线）、`法·泛炎`（Ex12A）。
- 虚主 → 固定 `势·虚妄`（例：`宗·虚妄`，Ex9）；不再拼痕字（Ex9 的 火 16.9 痕一**不进名**）。
- 全虚 → `势·无相·妄`。
- 染/微相 **永不入名**（Ex6a「禁·炎」含 染金 微相；名不变）。

### 4.9 冷却 / 过载 / 虚显（**S2 独占产出 `chargeModPct` 与 `finalCooldownMs`**）

- 基准三字段（**读 S1**，原样搬运）：`cooldownMs = totalCost × 250`；`overloaded = totalCost ≥ 10`；`overloadStunMs = overloaded ? 1200 : 0`。
- **`chargeModPct`（S2 独占，v0.3 · R-06）**：`chargeModPct = 虚显 ? VOID_CHARGE_MOD_PCT : 0`（`−30 / 0`）。**S1 不再产出该字段**（S1 §5.3 `castingOf(totalCost)` 只给基准三字段）；判定口径 = **有效占比** `A[VOID]×100 ≥ 5×T`。
- **`finalCooldownMs`（S2 独占，v0.3 · R-04）**——过载 `+20%` 与虚显 `−30%` 的叠加**只此一处**：

  ```
  finalCooldownMs = cooldownMs × (100 + chargeModPct + (overloaded ? OVERLOAD_COOLDOWN_MOD_PCT : 0)) div 100
  ```

  - **一次取整**（`div` = floor）；被除数非负（括号内 ∈ `{70, 90, 100, 120}`）。
  - **加法叠加，不是连乘**：无虚无过载 → `×100/100`；仅过载 → `×120/100`；仅虚显 → `×70/100`；两者同时 → `×90/100`。
  - 例：Ex13A（`totalCost 9`、无虚）`2250`；Ex13B（`12`、过载）`3000 × 120 div 100 = 3600`；Ex14（`12`、过载 + 虚显）`3000 × 90 div 100 = 2700`；W7（`11`、过载 + 虚显）`2750 × 90 div 100 = 2475`。
- **虚显判定（同 §4.4）**：`虚显 = (A[VOID] > 0) && (A[VOID]×100 ≥ 5×T)`；标准权重 1–3、W≤12 下虚在场 `p虚 ≥ 6.78%` → **虚在场即显**（MVP 虚权 2 → `p虚 ≥ 13.8%`）；5% 只在 1.0 微爻（0.5）/ 极端稀释边界生效。`chargeModPct`、`finalCooldownMs`、`entropyDelta`、逆法 四者共用同一个 `虚显`。
- **`overloadStunMs` 只是「时长」**：起算点归 **S7**（`stunUntilMs = castStartMs + CAST_SETTLE_MS(0) + overloadStunMs`，**自起手计时**；CN-002 v2.4 §6.6 已补 1 句对齐；S2 不出 `stunUntilMs`）。
- **`C`/`E`/`p`/档位 对 `cooldownMs`/`overloaded`/`overloadStunMs` 零影响**（S1-A08）；`chargeModPct` / `finalCooldownMs` 只经 `虚显` 与 `overloaded` 两处受上游影响（`overloaded` 只看 `totalCost`，与 `C`/`E` 无关）。

### 4.10 警告元数据（`nextTierGap` / `diffWarnings`）

**`nextTierGap[a]`（常显，不做 diff）**

```
1  thUp = 最小的 th ∈ THRESHOLDS 使 th×T > A[a]×100       # 无 → null（主档之上无阈值 / 100%）
2  若 thUp 存在: num = thUp×T − 100×A[a];  gapTenths = (20×num + T) div (2×T)   # = round-half-up(10·num/T)
3  例：Ex12A 火 39.0%（T=385, A=150）→ thUp=40 → num=400 → gapTenths=(8000+385) div 770 = 10（"距主档差 1.0pp"）
4  thUp == null → null（不显示箭头；不再使用"下个 50"之类不存在的阈值）
```

**`diffWarnings(before, after)`（悬崖：红/黄）**

```
 1  A_after = after.effective.A_attr;  T_after = after.effective.T
 2  A_before = before.effective.A_attr; T_before = before.effective.T
 3  W = []
 4  for a in 0..5:                                      # 固定 a 升序 → 输出顺序确定
 5      rB = rank(before.effective.tier[a]);  rA = rank(after.effective.tier[a])
 6      if rA < rB:
 7          emit WARN_CLIFF_DROP(red, attr=a, thresholdPct=lb(before.tier[a]),
 8                                 pBefore=before.pPermille[a], pAfter=after.pPermille[a])
 9      elif rA == rB:
10          numUpA = numUp(A_after[a], T_after);  numUpB = numUp(A_before[a], T_before)   # §3.7；null → 跳过
11          if numUpA != null && numUpB != null
12             && 10*numUpA <= YELLOW_MARGIN_TENTHS*T_after            # ≤ 2.0pp
13             && numUpA*T_before < numUpB*T_after:                     # 交叉相乘，不先除
14              emit WARN_NEAR_UP(yellow, attr=a, thresholdPct=thUp(after,a),
15                                 gapTenths=(20*numUpA + T_after) div (2*T_after))
16          if rA >= 1:
17              numDnA = numDn(A_after[a], T_after, rA);  numDnB = numDn(A_before[a], T_before, rB)
18              if 10*numDnA <= YELLOW_MARGIN_TENTHS*T_after
19                 && numDnA*T_before < numDnB*T_after:
20                  emit WARN_NEAR_DOWN(yellow, attr=a,
21                                      gapTenths=(20*numDnA + T_after) div (2*T_after))
22  if 虚显(before) && !虚显(after): emit WARN_VOID_LOST(red, attr=VOID)
23  return W
```
- **"跨过 8 阈值"= `rank` 变化**（`rank` 是档位序号，单调对应 8 个阈值 → 等价且无浮点）；`thresholdPct = lb(before.tier[a])`（例：主→次一 跨 40 ✓ 与 W1 的 `thr=40` 一致）。
- 例（红）：`before = Ex12B`（火 48.9% 主）→ `after = Ex12A`（火 39.0% 次一）→ `WARN_CLIFF_DROP(red, attr=火, thr=40)`「火失去主档（48.9% → 39.0%）」（与 CN-002 §9.3 文案示例一致；实测该对只出这一条警告）。
- 例（黄）：`before = [木3][木3][火3]`（火 35.7% 次一，T=1050）→ `after = [木2][木3][火3]`（火 39.5% 次一，T=950）→ `rA == rB`；`numUp(after)=40×950−37500=500`、`numUp(before)=40×1050−37500=4500`；`10×500 ≤ 20×950` ✓、`500×1050 < 4500×950` ✓ → `WARN_NEAR_UP(yellow, attr=火, thr=40, gapTenths=5)`「火距「主」还差 0.5 个百分点」（**可挽回**）。
- **升档不报黄**：`rA > rB` 不进 `elif`（升档本身是改善，不需要"可挽回"提示）。v0.2 的旧例（`[火1][水1][金1]` → Ex12A）既跨档上升、又同时对 水/金 各出一条 `WARN_CLIFF_DROP`（`thr=40` / `thr=35`），并非黄标样例 —— **v0.3 自查作废**，已换成上例（随 R-02 一并修正，见附录 A）。
- `WARN_*` 的 `level` 映射：红/黄/信息；**S6 只负责渲染**（配色引 ART-001）。`nextTierGap` 是常显数字，**不进 `warnings`**。

### 4.11 判定说明 `verdictTrace`（逐行，来自同一份中间量）

**schema 已冻结（v0.3 · R-07）**：`TRACE_KEY_SET` 共 **9 个 key**（`trace.scale / trace.tier / trace.affinity / trace.trace / trace.stain / trace.correction / trace.mainState / trace.void / trace.seatFull`）；**`args` 长度与顺序按 Key 固定、全为十进制字符串**（无嵌套、无对象），S5/S6 只按 key+下标取本地化模板，不自造第二套计算。

| 顺序 | `key` | 行数（每次 `resolveRatio`） | `args` schema（长度 · 逐位含义 · 示例） |
|---|---|---|---|
| 1 | `trace.scale` | 恰 1 | **4**：`[势名, W, totalCost, multPpm div 10]` — `["禁","10","10","180"]`；**`args[3]` 是「强度百分数字符串」= `multPpm div 10`**（`multPpm ∈ {1000,1250,1500,1800}` → `"100" / "125" / "150" / "180"`；S5 `template.trace.scale` 的 `{3}%` 直接代入；**v0.5 · R-15**：原字段名写 `multPpm` 而例值 `180` 会让人传 `1800` → 渲 `1800%`） |
| 2 | `trace.tier` | 恰 **6**（`a = 0..5` 升序，**每属性 1 行，含 `T_NONE`**） | **4**：`[档名, 属性名, p(1 位小数), 该档阈值%]` — `["主","火","68.1","40"]`；未成 → `["未成","水","4.3","5"]` |
| 3 | `trace.affinity` | `= │affinities│`（0..2） | **3**：`[属性名, 附性名, coeffPpm]` — `["土","厚","800"]` |
| 4 | `trace.trace` | `= │traces│`（0..2） | **3**：`[属性名, 痕字, coeffPpm]` — `["金","锐","1000"]` |
| 5 | `trace.stain` | 0 或 1 | **3**：`[属性名, 痕字, "500"]` — `["金","锐","500"]` |
| 6 | `trace.correction` | `= boundaries.length`（0..5，`boundaryIdx` 升序，**含「乱」边界**） | **4**：`[前属性名, 关系名, cPrev(带符号), cNext(带符号)]` — `["火","叠","0","+25"]`（`火→火` = `STACK`）、`["火","生","0","+25"]`（`火→土` = `GENERATE`）；**`args[1]` 取 S3 `Relation` 的中文名（叠 / 生 / 承 / 役 / 激 / 乱，6 值），不是属性名** |
| 7 | `trace.mainState` | 恰 1 | **变长但按主态定死**（见下表） — `["并主","火","水","沸"]` |
| 8 | `trace.void` | 0 或 1（**恰在 `虚显` 时 1 行**） | **5**：`["虚显", p虚(1 位小数), N, 逆法名串, entropyDelta]` — `["虚显","18.6","2","逆燃+凝滞","6"]`；逆法名串 = `"+"` 连接实际 `inverseLaws` 名，**空 → `"—"`**（MVP 逆法未现即此形）；`N = 1 + (10·A[VOID] div T)`（1.0 口径）；**`VOID_ONLY`（全虚）→ `args[2] = "—"`**（**v0.5 · R-14 兜底**：`N` 为 `11` 但逆法恒 0 条，渲 `N=11` 是语义噪音；S5 / S6 按 args 代入即可，不改模板） |
| 9 | `trace.seatFull` | `= dropped(reason == SEAT_FULL)` 行数（0..5，按 `a` 升序） | **4**：`[席位类名, 该类容量, 属性名, p(1 位小数)]` — `["痕","2","金","11.6"]` |

**`trace.mainState` 的 `args` 表（`args[0]` = 主态名，长度按此表定死）**

| `args[0]` | 长度 | `args` |
|---|---|---|
| `单主` | 2 | `["单主", 主属性]` |
| `并主` | 4 | `["并主", 主1, 主2, 合体字]` |
| `虚主` | 3 | `["虚主", "虚", coMainBase 或 "—"]` |
| `泛相` | 2 | `["泛相", 代主]` |
| `纯泛` | 1 | `["纯泛"]` |
| `五行圆满` | 1 | `["五行圆满"]` |
| `全虚` | 1 | `["全虚"]` |

- **顺序固定**：1 → 9（同一次性按此顺序 append）；同 key 内按 `a` / `boundaryIdx` 升序。
- **唯一 owner**：`buildTrace` 在 S2 内部读同一次 `resolveRatio` 的中间量生成（**不含 UI 文案**）；S5/S6 只做 key → 模板替换（断言 S2-A17）。警告码的 `args[]` 同理由 S2 填 → **§4.12**（v0.4）。
- 示例（Ex3 `[火3][火3][火1][土2][金1]`）：`trace.scale ["禁","10","10","180"]` → `trace.tier ×6`（`["主","火","68.1","40"]`、`["未成",…]`…）→ `trace.affinity ["土","厚","800"]` → `trace.trace ["金","锐","1000"]` → `trace.correction ×4`（`["火","叠","0","+25"]`、`["火","叠","0","+25"]`、`["火","土","0","+25"]`、`["土","金","0","+25"]`）→ `trace.mainState ["单主","火"]`；无 `trace.void` / `trace.seatFull`。渲染后即「势 禁(W=10, 总念费 10, ×1.80)｜主 火 68.1%（≥40）→ 爆 ×1.10（浓度 +10%）｜次四 土 21.3% → 附性 厚 ×0.80｜痕二 金 10.6% → 痕味 锐 ×1.00｜修正：火 叠 +25…｜名：禁·炎垒·锐」。

### 4.12 `Warning.args[]` 与 `messageKey` 冻结（v0.4 · C-2；与 **GDD-S5 v0.2 §4.8.4** 逐字同序）

`warnings[]` 的每条 `Warning` 由**本系统（S2）emit 时按此表填 `args[]`**（全 string、长度固定）；`messageKey` 固定 = **`"template.warn." + code`**。S5/S6 只做 `messageKey → 模板` + `args` 按下标代入；**不得**自取 `ResolvedSpell` 字段重填、不得自行判阈值（S2-A12 / S5-A03）。

| `code` | `level` | `args` 长度 | `args` 逐位（下标 · 含义 · 取值来源） | 可为空 |
|---|---|---|---|---|
| `WARN_CLIFF_DROP` | red | **4** | 0 属性名（`attr`，zh 字如 `火`）· 1 `thresholdPct`（`= lb(before.tier[a])`）· 2 `pBefore`（`pPermille[before]` 的 1 位小数字符串）· 3 `pAfter`（同） | 否 |
| `WARN_VOID_LOST` | red | **1** | 0 `attr`（恒 `虚`） | 否 |
| `WARN_NEAR_UP` | yellow | **3** | 0 `attr` · 1 `thresholdPct`（`= thUp(after, a)`）· 2 `gapText`（`formatTenths(gapTenths)`，如 `"0.5"`） | 否 |
| `WARN_NEAR_DOWN` | yellow | **2** | 0 `attr` · 1 `gapText`（`formatTenths(gapTenths)`） | 否 |
| `WARN_SEAT_FULL` | info | **4** | 0 席位类名（`主 / 次 / 痕 / 染` 之一，zh）· 1 `capacity`（`caps[kind(tier)]`，如 `"2"`）· 2 `attr` · 3 `p`（`pPermille[attr]` 的 1 位小数字符串） | 否 |
| `WARN_OVERLOAD` | info | **2** | 0 `totalCost`（`base.totalCost`）· 1 `overloadStunMs`（`casting.overloadStunMs`，如 `"1200"`） | 否 |
| `WARN_PURE_PAN` | info | **0** | `[]` | 是（恒 `[]`） |
| `INFO_LAW_NOT_PRESENT` | info | **0** | `[]` | 是（恒 `[]`） |

- **`formatTenths(t) = (t div 10) + "." + (t mod 10)`**（纯位值换算，不是再判定）；`p` 串同法（`pPermille div 10` + `"."` + `pPermille mod 10`）。
- 8 行与 **GDD-S5 §4.8.4** 的模板表**同序同长**（S5 的模板以 `{0}`..`{3}` 占位，本表的下标即模板的 `{n}`）→ S6 只按 `messageKey` 取模板、按 `args` 位置填。
- 发出方/条数不变：`WARN_SEAT_FULL` 按 `dropped`（`SEAT_FULL`）顺序可多条；`WARN_OVERLOAD` / `WARN_PURE_PAN` / `INFO_LAW_NOT_PRESENT` 各 ≤1；`WARN_CLIFF_DROP` / `WARN_NEAR_*` 按 `a` 升序；`WARN_VOID_LOST` 最后且触发时恒 1 条（§5.8 / §4.10）。
- **断言 S2-A19**：`∀ w ∈ warnings: len(w.args) == ARGLEN[w.code]`（上表）且 `w.messageKey == "template.warn." + w.code`；`WARN_NEAR_UP.args[1] == thUp(after, a)`、`WARN_NEAR_DOWN.args[0]` 为 `attr`；`w.args` 全为 string；`WARN_PURE_PAN` / `INFO_LAW_NOT_PRESENT` 的 `args == []`。

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

### 5.1 主流程 `resolveRatio(lineVerdict, adjacency, ctx) → ResolvedSpell`

```
 1  W = lineVerdict.W;  totalCost = lineVerdict.totalCost
 2  A[0..5] = adjacency.eAttrSum;  T = adjacency.eTotal          # S3 产出
 3  for a in 0..5:  tier[a] = tierOf(A[a], T)
 4  for a in 0..5:  pPermille[a] = (2*A[a]*1000 + T) div (2*T)   # round half-up
 5  state   = detectMainState(A, T, tier)
 6  alloc   = allocateSeats(state, A, T, tier)                  # {seats, dropped, coMainBase, compositionCount}
 7  form    = assembleForm(state, alloc.seats, A, T, tier, ctx)
 8  name    = buildName(lineVerdict.scale.scale, state, alloc.seats, A, tier, form)
 9  scale   = lineVerdict.scale
10  visVoid = (A[5] > 0) && (A[5]*100 >= 5*T)                   # 唯一定义处（§4.4）；下面四行共用
11  chargeModPct = visVoid ? VOID_CHARGE_MOD_PCT : 0            # S2 独占（§4.9）
12  casting = { cooldownMs:      lineVerdict.casting.cooldownMs,
                overloaded:      lineVerdict.casting.overloaded,
                overloadStunMs:  lineVerdict.casting.overloadStunMs,
                chargeModPct:    chargeModPct,
                finalCooldownMs: lineVerdict.casting.cooldownMs
                                 * (100 + chargeModPct + (lineVerdict.casting.overloaded ? OVERLOAD_COOLDOWN_MOD_PCT : 0)) div 100 }
13  entropy = visVoid ? (30*A[5] + T - 1) div T : 0
14  gaps    = [ nextTierGap(A[a], T) for a in 0..5 ]
15  warnings = staticWarnings(state, alloc.dropped, casting, form, visVoid)   # info 级，定义见 §5.8
16  if ctx.before != null: warnings += diffWarnings(ctx.before, this)        # 红的排序见 §5.8 注
17  trace   = buildTrace(...)                                                  # 行集/顺序见 §4.11
18  return ResolvedSpell{ spellName:name, scale, mainState:state,
        base:{ wSum:W, elementCost:W, modifierCost:lineVerdict.modifierCost, totalCost,
               elementCount, runes:lineVerdict.elementRunes },
        adjacency, effective:{ A_attr:A, T, pPermille, tier, seats: alloc.seats,
                               dropped: alloc.dropped, compositionCount: alloc.compositionCount },
        form, segments: ctx.segments /* S4 填 */, casting,
        ext:{ entropyDelta:entropy, virtualSeed:ctx.virtualSeed ?? 0 },
        warnings, nextTierGap:gaps, verdictTrace:trace }
```
> 注（v0.3）：主流程只调 `allocateSeats` 一次并**解构其完整返回**（R-09）；`chargeModPct` / `finalCooldownMs` 在此一处算出（R-04 / R-06）；`staticWarnings` 的入参与定义见 §5.8（R-08）。

### 5.2 `tierOf(A, T)`

```
 9  if A*100 >= 40*T → T_MAIN
 8  if A*100 >= 35*T → T_NEXT1
 7  if A*100 >= 30*T → T_NEXT2
 6  if A*100 >= 25*T → T_NEXT3
 5  if A*100 >= 20*T → T_NEXT4
 4  if A*100 >= 15*T → T_TRACE1
 3  if A*100 >= 10*T → T_TRACE2
 2  if A*100 >=  5*T → T_STAIN
    else             → T_NONE
```
（全整数；`A == 0` 也落 `T_NONE`。）

### 5.3 `detectMainState(A, T, tier)`

```
1  visVoid = (A[5] > 0) && (A[5]*100 >= 5*T)
2  if A[5] == T && A[5] > 0 → VOID_ONLY
3  if visVoid && A[5]*100 >= 40*T → VOID_MAIN
4  nMain = count(a in 0..5 : A[a]*100 >= 40*T)
5  if nMain == 2 → DUAL_MAIN
6  if nMain == 1 → SINGLE_MAIN
7  allBase15 = ∀a in 0..4: A[a]*100 >= 15*T
8  if !visVoid && allBase15 → PERFECT
9  if max(rank(tier[a])) >= 4 → PAN
10 → PURE_PAN
```

### 5.4 `allocateSeats(state, A, T, tier)` → `{ seats, dropped, coMainBase, compositionCount }`

```
 1  sortKey(a) = (-A[a], (a==5 ? 0 : 1), a)                # A 降序; 虚优先; 相生序（全序，§3.2）
 2  empty = {main:[], next:[], trace:[], stain:[]}
 3  if state == PERFECT:                                   # 不分配席位；早退也返回「完整结构」
 4      dropped = [ {attr:a, tier:tier[a], reason:PERFECT_STATE} for a in 0..5 if tier[a] != T_NONE ]
 5      return { seats: empty, dropped: dropped, coMainBase: null, compositionCount: 0 }
 6  if state == VOID_ONLY:
 7      return { seats: {main:[5], next:[], trace:[], stain:[]}, dropped: [],
                 coMainBase: null, compositionCount: 1 }
 8  caps = {MAIN:1, NEXT:2, TRACE:2, STAIN:1}
 9  if state == DUAL_MAIN:  caps.MAIN = 2;  caps.NEXT = 1    # 并主：恰 2 主各占 1 席（R-01）
10  seats = {main:[], next:[], trace:[], stain:[]}
    cand  = {MAIN:[], NEXT:[], TRACE:[], STAIN:[]}
    dropped = [];  coMainBase = null
11  if state == VOID_MAIN:  caps.NEXT = 2;  seats.main = [5] # 虚主：MAIN 恒 [虚]
12  for a in sorted([a in 0..5 : A[a] > 0], by sortKey):
13      if state == VOID_MAIN && a == 5:   continue         # 虚已入 MAIN
14      k = kind(tier[a]);  if k == NONE:  continue
15      if state == VOID_MAIN && a != 5 && tier[a] == T_MAIN:
16          coMainBase = a
17          dropped.append({attr:a, tier:tier[a], reason:VOID_COMAIN});  continue
18      if k == STAIN && a == 5:           continue         # 微相 = 1 个非虚属性（R-03）
19      cand[k].append(a)
20  if state == PAN:
21      leader = argmax(a in 0..5 : A[a] > 0, key=(rank(tier[a]), A[a], (a==5 ? 1 : 0), -a))   # v0.5.2 · DEF-07：argmax 取最大 → 虚取 1 才是「虚优先」，原 0 与 §4.3-4 文字相反
22      seats.main = [leader]
23      for a in cand.MAIN minus {leader}:  dropped.append({attr:a, tier:tier[a], reason:SEAT_FULL})
24      for k in (NEXT, TRACE, STAIN):
25          c = cand[k] minus {leader}                      # 代主不重复占席
26          seats[k] = c[:caps[k]];  dropped += c[caps[k]:] as SEAT_FULL
27  else:
28      for k in (MAIN, NEXT, TRACE, STAIN):
29          seats[k] = cand[k][:caps[k]];  dropped += cand[k][caps[k]:] as SEAT_FULL
30  if state == PURE_PAN:  seats.main = []                  # 无代主
31  if state == DUAL_MAIN:  assert len(seats.main) == 2 && ∀m in seats.main: tier[m] == T_MAIN   # R-01
32  compositionCount = len(seats.main) + len(seats.next) + len(seats.trace)     # ≤ 5
33  return { seats, dropped, coMainBase, compositionCount }
```

- **所有分支返回同一结构**（四字段俱全，含两个早退分支；R-09）——实现不得只返回半截对象（如漏 `seats`/`compositionCount` 默认值）。
- **`dropped` 追加顺序固定**：`VOID_COMAIN`（至多 1 条）→ 再按类别 `MAIN, NEXT, TRACE, STAIN` 追加 `SEAT_FULL`（类内按 `sortKey`）→ 输出确定性（S2-A12 / byte-level）。
- **并主（R-01）**：`caps.MAIN = 2` 且 `caps.NEXT = 1`；两名主属性 `tier == T_MAIN`、各占 1 席 → `assembleForm` 的 `attrs: seats.main` 才拿得到 2 个（合体字）；`assert` 见 step 31 与 S2-A03。
- **虚不入染候选（R-03）**：`k == STAIN && a == 5 → continue`（虚既不占染席、也不进 `dropped`）；`虚显` 由 `suffix`（`·妄`）表达，与席位无关。

### 5.5 `assembleForm(state, seats, A, T, tier, ctx)`

```
technique = null; concPpm = 0
if state == SINGLE_MAIN:
    m = seats.main[0]; k = (100*A[m] - 40*T) div (5*T); concPpm = 20*k    # v0.4：CONC_STEP_PPM=20（C-1）
    technique = { kind: 主, attrs:[m], label: 术式名[m], coeffPpm: 1000+concPpm, concPpm }
if state == VOID_MAIN:
    k = (100*A[5] - 40*T) div (5*T); concPpm = 20*k          # 虚主：同规则（[占位]）；v0.4 C-1
    technique = { kind: 虚主, attrs:[5], label: "妄", coeffPpm: 1000+concPpm, concPpm }   # v0.5 R-02：kind = 虚主（不是 主）
if state == DUAL_MAIN:
    technique = { kind: 合体, attrs: seats.main, label: COMBINE_CHAR[pair], coeffPpm: 500, concPpm: 0 }
if state == PAN:
    technique = { kind: 代主, attrs:[seats.main[0]], label: 术式名[代主], coeffPpm: 500, concPpm: 0 }
affinities = [ {attr:a, tier:tier[a], label: 附性名[a], coeffPpm: AFFINITY_COEFF[tier[a]] * (pan?50:100) div 100}
               for a in seats.next if a != 5 ]
traces    = [ {attr:a, tier:tier[a], label: TRACE_CHAR[a], coeffPpm: TRACE_COEFF[tier[a]] * (pan?50:100) div 100}
               for a in seats.trace if a != 5 ]
stain     = (seats.stain 非空 && seats.stain[0] != 5)
              ? { attr: seats.stain[0], tier: tier[seats.stain[0]],
                  label: TRACE_CHAR[seats.stain[0]], coeffPpm: STAIN_COEFF }
              : null
          # v0.3（R-03）：虚不入 STAIN 候选（§5.4 step 18）→ seats.stain[0] 恒 ≠ 5；
          # 此处再守一层（防实现绕过 §5.4），并杜绝 TRACE_CHAR[5] 这类越界查表
pan = (state == PAN) || (state == PURE_PAN)
panBalancePpm = (pan || state == PERFECT) ? 100 : 0
inverseLaws = voidLaws(A, T, state, ctx.availableLaws)
```

### 5.6 `voidLaws(A, T, state, availableLaws)`

```
if !(A[5]*100 >= 5*T): return { laws: [], fullHex: false, lawNotPresent: false }
same = sorted([a in 0..4 : A[a]*100 >= 5*T], key=(-A[a], a))
N = 1 + (10*A[5]) div T
if state == VOID_MAIN && len(same) == 5:
    return { laws: [LAW[a] for a in same], fullHex: true, lawNotPresent: false }   # 全逆·六合（1.0）
n = min(N, len(same))                                             # 1.0：前 n 个同显基础
picked = same[0..n-1]
laws = [LAW[a] for a in picked if LAW[a] in availableLaws]        # MVP availableLaws = [LAW_FIRE]
lawNotPresent = (laws == [])                                      # 只打标记 → 由 §5.8 staticWarnings 统一 emit
return { laws, fullHex: false, lawNotPresent }
```
> 注（v0.2）：可把 `pickedCount=n` 与 `listed=laws` 两个字段分别输出；**不再有 `WARN_MVP_LAW_CAPPED`**（v0.1 的截断警告语义作废）。
> 注（v0.3 · R-08）：本函数**只返回 `lawNotPresent` 标记、不 emit**；`INFO_LAW_NOT_PRESENT(info)` 由 §5.8 `staticWarnings` 统一产出（`虚显 && form.inverseLaws == []`），避免同一提示两处发。语义不变：**普通 info，不报警、不称截断、`entropyDelta` 照计**。

### 5.7 `buildName(scale, state, seats, A, tier, form)`（照 §4.8 文法）

```
nextChar  = (seats.next 非空) ? (seats.next[0]==5 ? "" : MAIN_CHAR[seats.next[0]]) : ""
traceChar = (seats.trace 非空) ? (seats.trace[0]==5 ? "" : TRACE_CHAR[seats.trace[0]]) : ""
core = switch(state):
   SINGLE_MAIN → MAIN_CHAR[main] + nextChar + (nextChar!="" ? "·" : "") + traceChar
   DUAL_MAIN   → COMBINE_CHAR[main pair] + nextChar + (nextChar!="" ? "·" : "") + traceChar
   VOID_MAIN   → "虚妄"
   PAN         → "泛" + MAIN_CHAR[seats.main[0]]
   PURE_PAN    → "泛"
   PERFECT     → "圆满"
   VOID_ONLY   → "无相"
suffix = (虚显 && state != VOID_MAIN) ? "·妄" : ""
return scale + "·" + core + suffix
```
> 注：`seats.next` / `seats.trace` 已按 `sortKey` 排好，`[0]` 即 A 最高者 → 与 §4.8 规则一致；`虚` 占首位 → 槽空（Ex8 锁定）。

### 5.8 `staticWarnings(state, dropped, casting, form, visVoid)` → `Warning[]`（info 级；v0.3 补，R-08）

```
1  W = []
2  for d in dropped where d.reason == SEAT_FULL:         # 按 dropped 表内既定顺序（§5.4）
3      W.append(WARN_SEAT_FULL(info, attr=d.attr, tier=d.tier, capacity=caps[kind(d.tier)]))
4  if casting.overloaded:        W.append(WARN_OVERLOAD(info))
5  if state == PURE_PAN:         W.append(WARN_PURE_PAN(info))
6  if visVoid && form.inverseLaws == []:   W.append(INFO_LAW_NOT_PRESENT(info))
7  return W
```

- **顺序固定**：`SEAT_FULL`（可多条，按 `dropped` 序）→ `OVERLOAD` → `PURE_PAN` → `INFO_LAW_NOT_PRESENT`。
- **归属**：`dropped` 里 `reason ∈ {PERFECT_STATE, VOID_COMAIN}` **不产** `WARN_SEAT_FULL`；`WARN_VOID_LOST` / `WARN_CLIFF_DROP` / `WARN_NEAR_UP` / `WARN_NEAR_DOWN` **只由 `diffWarnings` 产出**（§4.10）；`INFO_LAW_NOT_PRESENT` **只由本函数产出**（§5.6 只给 `lawNotPresent` 标记，不 emit）。
- **`warnings` 终表顺序**：`staticWarnings`（info）在前 → `diffWarnings`（red/yellow，按 `a` 升序，`WARN_VOID_LOST` 在最后）追加在后；**不去重**（同码可多条）。
- `visVoid` 用 §4.4 的唯一定义（`A[5] > 0 && A[5]*100 >= 5*T`），与 `chargeModPct`、逆法、`entropyDelta` 同源。
- **`args[]` 与 `messageKey`（v0.4）**：本函数与 `diffWarnings` emit 的每条 `Warning` 均**按 §4.12 表填 `args[]`**、`messageKey = "template.warn." + code`（8 码，断言 S2-A19）。

---

## 6. 边界情形（逐条给结果）

| # | 情形 | 判定结果 | 依据 |
|---|---|---|---|
| 1 | `p` 恰为 40.0% | **主**（`≥` 含）→ 如 `[木2][土3]`：木 40.0% 主、土 60.0% 主 → **并主**「法·芽」（§8.3-B40） | §4.2 |
| 2 | `p` 恰 35.0 / 30.0 / 25.0 / 20.0 / 15.0 / 10.0 / 5.0% | 依次落 次一 / 次二 / 次三 / 次四 / 痕一 / 痕二 / 染（`≥` 含；§8.3-B35…B05 各 1 例） | §4.2 |
| 3 | `p < 5%`（未成） | `T_NONE` → 舍；**可达**：`[木1][木3][木3][木1][土1][木3]` → 土 60/1385 = **4.33%** → 未成（§8.3-M1） | 附录 C-3 |
| 4 | `p` 恰 100%（纯相） | 主 → 浓度 `+24%`（`k=12`）；单主；无次/痕 | Ex1/Ex13B |
| 5 | 3 个属性都 `≥40%` | **不可能**（`>100%`）→ 断言 `nMain ≤ 2`；若实现出现即 bug | §4.4 |
| 6 | 2 个 `≥40%` | `DUAL_MAIN` 并主：两术式各 50%、主席 2、次 ≤1、**名用合体字**；**不享浓度** | Ex4a「禁·沸」 |
| 7 | 含虚 且 虚 `≥40%` | `VOID_MAIN`（虚主）：`MAIN=[虚]`；若另有一基础 `≥40%` → `coMainBase`（不占席，进同显）；名固定 `势·虚妄` | §4.3-5、§8.3-VD |
| 8 | 全虚（`A[虚]==T`） | `VOID_ONLY`：无术式（`technique = null`）、无逆法（无同显基础）、名 `势·无相·妄`；**`虚显 = true`**（`A[虚]×100 = 100·T ≥ 5·T`，**v0.5 补句 · 主理人定向**）→ `chargeModPct = −30`、`entropyDelta = 30`、`finalCooldownMs` 按 S2 §4.9 实算（9 念 1575 / 12 念 2700）；`inverseLaws == []` → **仍 emit `INFO_LAW_NOT_PRESENT(info)`**（§5.8 行 6）；`trace.void` 仍 1 行、`args[2] = "—"`（R-14）；每段属性由虚性种子决定（S8/S7） | §3.3、§4.9、§5.6、§5.8、§8.3-VO |
| 9 | 无主 + 五基础全 `≥15%` + 无虚显 | `PERFECT` 五行圆满：**不分配席位**（无附性/痕味/微相）、无代主、全段 `+10%`、每 5 段五行轮 | Ex2a/Ex2b、§8.3-ALLJIA |
| 10 | 无主 + 最高档 `≥20%` | `PAN` 泛相：代主 = 最高档属性（同档比 `A`，并列 → 虚优先 → 相生序）；代主占 MAIN；余 附性/痕味 ×0.5；全段 +10%；名 `势·泛{代主字}`（不拼次/痕字） | Ex7/Ex10/Ex12A |
| 11 | 无主 + 最高档 `<20%` | `PURE_PAN` 纯泛：无术式；名 `势·泛`（+`·妄` 若虚显）；附性/痕味 仍 ×0.5 | §3.3 |
| 12 | 席位超载（如 4 属性同落 次四） | `NEXT` 取 `A` 降序前 2；并列 → 相生序；落选 → `dropped(SEAT_FULL)` + `WARN_SEAT_FULL` | Ex2a/2b（圆满豁免）、MINSE（火被舍） |
| 13 | 4 个 `痕一/痕二` 争 2 席 | 取 `A` 前 2（虚优先）；余舍 | Ex2b（圆满豁免）、ALLJIA（圆满豁免） |
| 14 | 痕席含虚 | 虚 按 `A` + 虚优先 入席（**占容量**），但不产出痕味；若虚为痕席最高 → `traceChar` 槽**空**（不递补） | Ex8「禁·炎·妄」 |
| 15 | 次席含虚 | 同 #14：占席、无附性；若虚为次席最高 → `nextChar` 槽空 | §4.5 |
| 16 | 染席并列（虚 vs 基础） | **虚不入染候选（v0.3 · R-03）**：`A` 相同时（虚 9.2 vs 木 9.2，同在 5–10%）→ **木 得微相（500‰）**，虚 不占染席、也不进 `dropped`；虚显 由后缀 `·妄` 表达 | Ex10（v0.5.2 后名「禁·泛妄·妄」，染席仍落木）；1.0 用例 **STV**（§8.3） |
| 17 | 虚显（5–10% → 1 条；10–20% → 2；20–30% → 3；30–40% → 4；≥40% → 同显全取） | `N = 1 + (10·A虚 div T)`；**生效条数 = `min(N, 同显基础数)` ≤ 5**（**`N` 本身可 > 5**：Ex9 `N=6`→生效 3、VO `N=11`→生效 0；v0.5 明确） | Ex7(1)/Ex8(2)/Ex9(6→3)/Ex14(1) |
| 18 | 虚主 + 五基础全同显 | `fullHex = true`「全逆·六合」；`inverseLaws` = 5 条 | §4.7 |
| 19 | 缺某基础属性 | 同显基础少 1 → 对应逆法缺 1 条（如无 水 → 无 凝滞） | Ex9（缺 木/土 → 3 条） |
| 20 | 虚在 5–10%（染）但同显基础全为 0 | 不可能（虚 100% → `VOID_ONLY`） | — |
| 21 | 虚显 但 `picked` 中无 `availableLaws` 内条目（MVP = 不含火） | `inverseLaws = []` + `INFO_LAW_NOT_PRESENT`（「逆法未现」，info 普通提示，不报警、不称截断）；`entropyDelta` 照计（例 `[水3][水3][水3][虚2]`：熵 5） | 附录 C-1（已决） |
| 22 | 泛相 + 痕席（非虚） | 痕味系数 `//2`；微相（染席）**不再减半** | §4.5（附录 C-5） |
| 23 | 主态 `VOID_MAIN` 且有次/痕席（非虚） | 照常；名仍为 `势·虚妄`（不拼次/痕字） | §4.8 |
| 24 | 显示舍入：多个属性合计 `100.01`/`99.99` | 只影响显示；判定全用交叉相乘 | §4.1 |
| 25 | 两线各自 12 念、各自结算 | 互不影响（同一函数各调一次） | S1-U19 |
| 26 | `T == 0`（0 元素爻） | 不可能进入 S2（S1 E-02）→ 断言防御性返回 `null` | S1 §5.1 |
| 27 | 席位截断在 `PERFECT` 态 | 不分配席位；`dropped` 全标 `PERFECT_STATE`（仅信息用） | §4.3-6 |
| 28 | 主 100% 且 带 1 枚染色属性（如 Ex6a 金 5.7%） | 金 = 染 → 微相（500‰）；名不带金；不计成分 | Ex6a |
| 29 | 虚在场（任意 w ≥ 1） | 标准权重 1–3、W≤12 下 `p虚 ≥ 6.78%` → **虚在场即显**（v0.2）；「虚未显」只在 1.0 微爻（0.5）/ 虚被舍 语境；`WARN_VOID_LOST` 触发 = 虚爻被删 / 虚被舍 | §4.9、§4.4 |

---

## 7. 接口契约

### 7.1 输入

| 来源 | 字段 | 备注 |
|---|---|---|
| S1 `LineVerdict` | `W`、`modifierCost`、`totalCost`、`elementCount`、`elementRunes`、`scale`、`casting{cooldownMs, overloaded, overloadStunMs}` | 只读 |
| S3 `AdjacencyResult` | `eAttrSum[6]`、`eTotal`、`runes[]`（`c`、`e100`）、`boundaries[]`、`clashEvents[]`、`generateEvents[]` | 只读；原样进 `ResolvedSpell.adjacency` |
| S4 `SegmentList` | `segments[]`、`modifierCost` | **由外层装配**填进 `ResolvedSpell.segments`（S2 不调用 S4） |
| `ctx` | `before?: ResolvedSpell`、`availableLaws: LawId[]`、`virtualSeed?: int`、`segments?` | `availableLaws`：MVP=`[LAW_FIRE]`，1.0=5 条 |

### 7.2 输出（下游怎么用）

| 下游 | 用哪些字段 |
|---|---|
| **S5** | `spellName` 的 `nameSlots` / `mainState` / `seats` / `tiers` / `form.*`（生成效果表与图鉴文本） |
| **S6** | `effective`（占比条/档位）、`form`（法相）、`nextTierGap`、`warnings`、`verdictTrace`（按 §4.11 schema 渲染）、`casting`（**冷却显示读 `casting.finalCooldownMs`**，R-04；`overloaded` / `overloadStunMs`） |
| **S7** | `spellName`、`scale.multPpm`、`form.technique/affinities/traces/stain/inverseLaws/panBalancePpm`、`segments`（S4）、`casting` |
| **S8** | `form.inverseLaws`、`ext.entropyDelta`、`ext.virtualSeed`、`effective.pPermille[VOID]` |
| **S11** | `spellName` + `mainState` + `tier` 签名（初现键） |
| **S14** | 全部字段（穷举断言、锚点对表） |

### 7.3 性能 / 确定性

- 纯函数；`O(6)` 之后的主要成本是排序（≤6 元素的三次排序）；单次调用可忽略（微秒级）。
- **单一真相源**：S6 预览 / S7 战斗 / S14 穷举**必须**调用同一个 `resolveRatio`；**禁止**任何下游再算阈值/档位/名（S2-A12）。
- 无浮点判定（只用整数比较与 `div`）。

---

## 8. 验收标准（可自动化）

### 8.1 断言清单

| ID | 断言 | 类型 |
|---|---|---|
| **S2-A01** | `tierOf` 完备互斥：对全部 `(A,T)`（`0≤A≤T≤1500`，步长 1 抽样 + 边界等值）返回唯一档；`A×100 == th×T` 恰落该档（8 个等值点各 1 例）；`A==0 → T_NONE` | 穷举 |
| **S2-A02** | `mainState` 完备：7 值全覆盖且互斥；`nMain ≤ 2` 恒成立；`VOID_ONLY ⇒ nMain` 不适用（虚 100%） | 穷举 |
| **S2-A03** | 席位：`|main| ≤ 1（并主 `== 2`、且两名 `tier == T_MAIN`；虚主 1）`、`|next| ≤ 2（并主 1）`、`|trace| ≤ 2`、`|stain| ≤ 1`、`compositionCount ≤ 5`；**`seats.stain` 恒非虚**（R-01 / R-03） | 穷举 |
| **S2-A04** | tie-break：同 `A` 时 虚先于基础（仅在 `NEXT`/`TRACE` 候选内，`STAIN` 虚不入）；同为基数时 相生序（index 小者先）→ 用 **Ex8**（痕席 虚 200 vs 水 200 → 虚先得槽、槽空）/ **MINSE**（代主并列 木/土/水 → 相生序取 木）/ **STV**（1.0：虚与基础同在染档 → 基础得微相、虚不占席）三例锁定 | 用例 |
| **S2-A05** | 浓度：`p=40→0%、45→+2%、50→+4%、68.1→+10%（Ex3）、94.3→+20%（Ex6a）、100→+24%（Ex1）`；**`concPpm == 20×k`、`technique.coeffPpm == 1000 + 20×k`（v0.4 C-1：Ex3 1100 / Ex6a 1200 / Ex1 1240 / Ex13B 1240）**；并主/代主 `concPpm == 0` | 用例 |
| **S2-A06** | 逆法条数：`N = 1 + (10·A虚 div T)`；上限 `≤ 同显基础数`；Ex7=1、Ex8=2、Ex14=1、Ex9=3（虚主 全取 3/3）（`N` 为 1.0 口径）；**MVP：`inverseLaws ⊆ {LAW_FIRE}`，为空时必有 `INFO_LAW_NOT_PRESENT`**（W7 锁定） | 用例 |
| **S2-A07** | 命名：§8.2 的 14 组 `spellName` 与 CN-002 §7 **逐字相等**；§8.3 的 13 组与本文表格相等 | 用例 |
| **S2-A08** | 文法：任意抽样 10 万名 非空 且匹配 `^(术|法|宗|禁)·…` 正则；不含 `·妄·` / 连续两个 `·`；泛相名不含次字/痕字 | 穷举 |
| **S2-A09** | `entropyDelta`：`ceil(30·A虚/T)`；Ex7=3、Ex8=6、Ex9=17、Ex14=3、**Ex10=8**（v0.5.2 换 6 爻线后重算）；无虚 → 0 | 用例 |
| **S2-A10** | `nextTierGap`：Ex12A 火 `gapTenths=10`（1.0）、`thUp=40`；主档 `null`；`gapTenths ≥ 0`；恒整 | 用例 |
| **S2-A11** | 悬崖（**整数交叉相乘式，§4.10**）：`diffWarnings` 红/黄/信息分级照 §4.10；**红**：Ex12B→Ex12A 必出 `WARN_CLIFF_DROP(red, 火, thr=40)`（且该对**只出这一条**）；**黄**：`[木3][木3][火3]`（火 35.7% 次一）→ `[木2][木3][火3]`（火 39.5% 次一）必出 `WARN_NEAR_UP(yellow, 火, thr=40, gapTenths=5)`；**升档（`rA > rB`）不出黄** | 用例 |
| **S2-A12** | 同源：`warnings` 只可能由 `resolveRatio` 产出（`staticWarnings` + `diffWarnings`）；S6/S7 不得 import 阈值常量（架构 lint）；同一 `(line, before)` 两次调用 `warnings` 逐字段相等（同序、不去重） | 架构 + 用例 |
| **S2-A13** | 零空结果：合法线（S1 校验通过）经 S2 必得 `spellName ≠ ""` 且 `mainState` 有定义（穷举） | 穷举 |
| **S2-A14** | `ResolvedSpell` 字段集 ⊇ CN-002 Step 8 全部字段（名/势/主态/基础/相邻/有效/法相/段表/冷却/过载/熵增量/虚性种子）+ v0.3 增补的 `casting.finalCooldownMs` | 契约 |
| **S2-A15** | 只读与合成：`A_attr`/`T` 与 S3 输出一致；`casting.cooldownMs == totalCost×250`、`overloaded == (totalCost ≥ 10)`；**`finalCooldownMs == cooldownMs × (100 + chargeModPct + (overloaded ? 20 : 0)) div 100`**（Ex13A 2250 / Ex13B 3600 / Ex14 2700 / W7 2475）；`chargeModPct == (A[5]*100 ≥ 5*T ? −30 : 0)` 且**由 S2 独占写入**（S1 无此字段） | 用例 |
| **S2-A16** | 完备性：穷举（抽样）所有被席位截断的属性必有 `dropped` 且 `WARN_SEAT_FULL`；被舍者不出现在 `form`（附性/痕味/微相）；**`dropped` 不含 虚**（虚不入 `STAIN` 候选，R-03） | 穷举 |
| **S2-A17** | `verdictTrace` schema（R-07）：`∀ t ∈ verdictTrace: t.key ∈ TRACE_KEY_SET`（9 个 key，§4.11）；`len(t.args) == SCHEMA_LEN[t.key]`；`trace.scale` 恰 1、`trace.tier` 恰 6（`a=0..5` 升序）、`trace.mainState` 恰 1 且 `args[0] ∈ 7 主态名`、`trace.void` ⇔ `虚显`、`trace.correction` 行数 == `boundaries.length`、`trace.seatFull` 行数 == `dropped(SEAT_FULL)` 数；`args` 全为 string | 用例 |
| **S2-A18** | 早退结构完整（R-09）：`PERFECT` / `VOID_ONLY` 两分支返回 `{seats, dropped, coMainBase, compositionCount}` 四字段俱全（`PERFECT`: `seats` 全空、`compositionCount == 0`、`coMainBase == null`；`VOID_ONLY`: `seats.main == [5]`、`compositionCount == 1`）；对任意合法线 `allocateSeats(...)` 返回字段集恒等 | 用例 |
| **S2-A19** | `Warning.args[]` / `messageKey` 冻结（v0.4 · C-2，§4.12）：`∀ w ∈ warnings: len(w.args) == ARGLEN[w.code]`（8 码 = 4/1/3/2/4/2/0/0）且 `w.messageKey == "template.warn." + w.code`；`WARN_NEAR_UP.args[1] == thUp(after, a)`；`args` 全为 string；`WARN_PURE_PAN`/`INFO_LAW_NOT_PRESENT` 的 `args == []` | 用例 |
| **S2-A20** | **`虚主` kind（v0.5 · R-02）**：`VOID_MAIN ⇒ technique.kind == "虚主" && technique.attrs == [5] && technique.label == "妄"`；`koeff` 仍 `1000 + concPpm`（`concPpm = 20k`，`k = (100·A[虚] − 40·T) div (5·T)`）；`SINGLE_MAIN / DUAL_MAIN / PAN` 的 `kind` 仍为 `主 / 合体 / 代主`；`kind == "虚主"` ⇔ `mainState == VOID_MAIN`；`technique.kind ∈ {主, 虚主, 合体, 代主}`（或 `technique == null`） | 用例 |
| **S2-A21** | **`trace` 两处口径（v0.5 · R-14 / R-15）**：`trace.scale.args[3] ∈ {"100","125","150","180"}`（= `multPpm div 10`）；`trace.void.args[2]` 在 `VOID_ONLY` 时 == `"—"`，否则 == `str(1 + (10·A[VOID] div T))`；`trace.void` 行数规则不变（恰在 `虚显` 时 1 行，含 `VOID_ONLY`） | 用例 |

### 8.2 CN-002 §7 的 14 组判定向量（复算一致，逐字锁定）

> 全部经整数复算：`T`、`p(1 位小数)`、`tier`、`mainState`、`spellName` 与 CN-002 §7 表**完全一致**。

| # | 线（线序） | `W`/`T` | `p%`（档位） | 主态 | `spellName` | 其它 |
|---|---|---|---|---|---|---|
| Ex1 | `[火3][火3][火3][火3]` | 12 / 1425 | 火 100.0（主） | 单主 | **禁·炎** | 浓度 +24%；ΣE/W 1.1875 |
| Ex2a | `[木2][火2][土2][金2][水2]` | 10 / 1200 | 木 16.7（痕一）· 火/土/金/水 20.8（次四） | **五行圆满** | **禁·圆满** | 席位不分配；ΣE/W 1.200 |
| Ex2b | `[金2][木2][水2][火2][土2]` | 10 / 870 | 金/木/火 17.2（痕一）· 水 19.5（痕一）· 土 28.7（次三） | **五行圆满** | **禁·圆满** | 对撞：伐、蒸爆；ΣE/W 0.870 |
| Ex3 | `[火3][火3][火1][土2][金1]` | 10 / 1175 | 火 68.1（主）· 土 21.3（次四）· 金 10.6（痕二） | 单主 | **禁·炎垒·锐** | 浓度 +10%；ΣE/W 1.175 |
| Ex4a | `[火3][火3][水3][水3]` | 12 / 1350 | 火 44.4（主）· 水 55.6（主） | **并主** | **禁·沸** | 次 ≤1；ΣE/W 1.125 |
| Ex4b | `[火3][水3][火3][水3]` | 12 / 1080 | 火 37.5（次一）· 水 62.5（主） | 单主(水) | **禁·渊炎** | 浓度 水 +8%；夹紧 −40；ΣE/W 0.900 |
| Ex5 | `[火3][火2][火2][水3][金2]` | 12 / 1345 | 火 55.8（主）· 水 27.9（次三）· 金 16.4（痕一） | 单主 | **禁·炎渊·锐** | 浓度 +6%；ΣE/W 1.121 |
| Ex6a | `[火3][火3][火3][火2][金1]` | 12 / 1325 | 火 94.3（主）· 金 5.7（染） | 单主 | **禁·炎** | 微相 染金（500‰）；浓度 +20%；ΣE/W 1.104 |
| Ex6b-1 | `[火3][火3][土1]` | 7 / 800 | 火 84.4（主）· 土 15.6（痕一） | 单主 | **宗·炎厚** | 势 宗（W7）；浓度 +16%；ΣE/W 1.143 |
| Ex6b-2 | `[火3][火3][火3][土1]` | 10 / 1175 | 火 89.4（主）· 土 10.6（痕二） | 单主 | **禁·炎厚** | 稀释；浓度 +18%；ΣE/W 1.175 |
| Ex7 | `[火2][火2][水2][木2][金1][虚1]` | 10 / 1075 | 火 37.2（次一）· 水 23.3（次四）· 木 18.6（痕一）· 金 11.6（痕二）· 虚 9.3（染） | 泛相（代主 火） | **禁·泛炎·妄** | 虚显→逆法 1=逆燃；熵 3；ΣE/W 1.075 |
| Ex8 | `[火2][火2][虚2][水2][木1][金1]` | 10 / 1075 | 火 41.9（主）· 虚 18.6（痕一）· 水 18.6（痕一）· 金 11.6（痕二→**舍**）· 木 9.3（染） | 单主 | **禁·炎·妄** | 逆法 2=逆燃+凝滞；熵 6；痕席 虚占槽 → 无痕字 |
| Ex9 | `[虚3][虚2][火2][水1][金1]` | 9 / 885 | 虚 56.5（主）· 火 16.9（痕一）· 水 14.1（痕二）· 金 12.4（痕二→舍） | **虚主** | **宗·虚妄** | 逆法 3=逆燃+凝滞+折锋（缺木/土）；熵 17；势 宗 |
| Ex10 | `[木1][火1][土1][金2][水2][虚3]` | 10 / 1150 | 虚 26.1（次三）· 金 21.7（次四）· 水 21.7（次四）· 火 10.9（痕二）· 土 10.9（痕二）· 木 8.7（染） | 泛相（代主 虚） | **禁·泛妄·妄** | **v0.5.2 · DEF-05 同步：原线 7 爻超 S1 `MAX_ELEMENT_RUNES=6`（应被 `E-05` 拒放），改 6 爻顶格线；被测意图不变 = 席位全满（代主1+次2+痕2+染1）+ 微相落木 + 虚显最强**；代主 虚、NEXT=[金,水]、TRACE=[火,土]、STAIN=[木]、`dropped` 空；逆法 1=逆燃；熵 8；GEN 4 条（薪火/焦土/矿脉/凝露） |
| Ex11A | `[火3][火2][水2]` | 7 / 750 | 火 66.7（主）· 水 33.3（次二） | 单主 | **宗·炎渊** | 浓度 +10% |
| Ex11B | `[火3][水3][水2]` | 8 / 850 | 水 73.5（主）· 火 26.5（次三） | 单主(水) | **宗·渊炎** | 浓度 +12% |
| Ex12A | `[火2][水1][金1]` | 4 / 385 | 火 39.0（次一）· 水 32.5（次二）· 金 28.6（次三） | 泛相（代主 火） | **法·泛炎** | `nextTierGap[火] = 1.0`（th 40） |
| Ex12B | `[火3][水1][金1]` | 5 / 460 | 火 48.9（主）· 水 27.2（次三）· 金 23.9（次四） | 单主 | **法·炎渊** | 浓度 +2%；次席 水/金 → 次字 渊 |
| Ex13A | `[裂][火3][火3][火1]` | 7 / 800（总念费 9） | 火 100.0（主） | 单主 | **宗·炎** | 浓度 +24%；冷却 2250ms、不过载 |
| Ex13B | `[火3][火3][火3][火3]` | 12 / 1425 | 火 100.0（主） | 单主 | **禁·炎** | 浓度 +24%；冷却 3000ms、过载 |
| Ex14 | `[火3][火3][火3][火2][虚1]` | 12 / 1400 | 火 92.9（主）· 虚 7.1（染） | 单主 | **禁·炎·妄** | 虚显 染 → 逆法 1=逆燃；熵 3；浓度 +20% |

> **v0.3 复核（AR-001 回修后重算）**：14 组 `T/p/tier/mainState/spellName` **逐值不变**（与 CN-002 §7 逐字一致）；唯二受 v0.3 影响的是：① **Ex4a 并主**（`caps.MAIN=2` 修复后 `seats.main = [火,水]` 两席，名「禁·沸」不变）；② **Ex10 染席**（虚不入候选 → 木 得微相，`dropped` 由 1 条变 0 条）。**该行后经 v0.5.2 换成 DEF-05 的 6 爻顶格线，`T/p/主态/名` 已按参考实现重算。**
> **`finalCooldownMs`（v0.3 新增，§4.9）逐例复核**：Ex1 3600｜Ex2a/Ex2b 3000｜Ex3 3000｜Ex4a/Ex4b/Ex5/Ex6a 3600｜Ex6b1 1750｜Ex6b2 3000｜Ex7 2250｜Ex8 2250｜Ex9 **1575**（`totalCost=9` 未过载、虚显 → `2250×70 div 100`）｜Ex10 2250（v0.5.2 6 爻线同值：`2500×90 div 100`）｜Ex11A 1750｜Ex11B 2000｜Ex12A 1000｜Ex12B 1250｜Ex13A 2250｜Ex13B 3600｜Ex14 2700。
> **`technique.coeffPpm` v0.4 复核（修 C-1 后：`coeffPpm = 1000 + 20×k`；受影响 16 例，旧值 → 新值）**：Ex1 3400→**1240**（k=12）｜Ex3 2000→**1100**（k=5）｜Ex4b 1800→**1080**（k=4）｜Ex5 1600→**1060**（k=3）｜Ex6a 3000→**1200**（k=10）｜Ex6b-1 2600→**1160**（k=8）｜Ex6b-2 2800→**1180**（k=9）｜Ex9（虚主）1600→**1060**（k=3）｜Ex11A 2000→**1100**（k=5）｜Ex11B 2200→**1120**（k=6）｜Ex12B 1200→**1020**（k=1）｜Ex13A 3400→**1240**（k=12）｜Ex13B 3400→**1240**（k=12）｜Ex14 3000→**1200**（k=10）｜W7 2600→**1160**（k=8）｜STV 2600→**1160**（k=8）；**不变**：Ex8 1000（k=0）｜Ex4a / Ex7 / Ex10 / Ex12A 500（并主 / 代主）｜Ex2a / Ex2b 无术式。**`T / p / tier / seats / mainState / spellName / finalCooldownMs` 逐值不变**（浓度只改 `technique.coeffPpm` 与 `concPpm`）。

### 8.3 新档位 / 边界 / 截断 / 特殊态用例（专门落在边界上）

| # | 线 | `T` | `p%`（档位） | 主态 | `spellName` | 这一例锁定什么 |
|---|---|---|---|---|---|---|
| **B40** | `[木2][土3]` | 375 | 木 **40.0（主）** · 土 60.0（主） | 并主 | **法·芽** | 40.0 恰等于阈值 = **主**；两主 → 并主；木土=芽 |
| **B35** | `[木1][土1][土1][木2]` | 500 | 木 65.0（主）· 土 **35.0（次一）** | 单主 | **法·苍垒** | 35.0 恰 = 次一 |
| **B30** | `[木2][金1][火2]` | 500 | 木 **30.0（次二）** · 火 50.0（主）· 金 **20.0（次四）** | 单主 | **法·炎苍** | 30.0/20.0 恰在阈值；两次席 → 次字取 `A` 高者（木 150 > 金 100）|
| **B25m** | `[木1][木1][火3][水3]` | 900 | 木 **25.0（次三）** · 火 33.3（次二）· 水 41.7（主） | 单主(水) | **宗·渊炎** | 25.0 恰 = 次三 |
| **B25s** | `[木1][土3]` | 300 | 木 **25.0（次三）** · 土 75.0（主） | 单主 | **法·垒苍** | 25.0 恰 = 次三（另一构造） |
| **B20s** | `[木1][木2][土1]` | 375 | 木 80.0（主）· 土 **20.0（次四）** | 单主 | **法·苍垒** | 20.0 恰 = 次四（不降痕一） |
| **B15s** | `[木1][金3][火1]` | 500 | 木 **15.0（痕一）** · 火 25.0（次三）· 金 60.0（主） | 单主(金) | **法·锋炎·缠** | 15.0 恰 = 痕一；痕字用痕字表（缠） |
| **B10s** | `[木1][金3][火3]` | 750 | 木 **10.0（痕二）** · 火 50.0（主）· 金 40.0（主） | **并主** | **宗·熔缠** | 10.0 恰 = 痕二；并主 + 痕 → 无次字时痕字不加"·"（文法） |
| **B05s** | `[木1][水1][火1][水2][木3][水3]` | 1200 | 木 39.6（次一）· 火 **5.0（染）** · 水 55.4（主） | 单主(水) | **禁·渊苍** | 5.0 恰 = 染（微相 火 500‰，不入名） |
| **M1** | `[木1][木3][木3][木1][土1][木3]` | 1385 | 木 95.7（主）· 土 **4.3（未成）** | 单主 | **禁·苍** | **未成 可达**（夹紧 −40 → 60/1385）；被舍不入名 |
| **VD** | `[虚3][虚2][火3][火2]` | 1050 | 火 52.4（主）· 虚 47.6（主） | **虚主**（含虚双主） | **禁·虚妄** | 含虚双主 → 归 `VOID_MAIN`；`coMainBase=火`；逆法 1=逆燃（同显 1）；熵 15 |
| **VO** | `[虚3][虚3][虚2][虚1]` | 900 | 虚 100.0（主） | **全虚** | **宗·无相·妄** | 全虚：无术式、无逆法、熵 30 |
| **MINSE** | `[火1][金1][木3][土3][水3][火1]` | 750 | 木 24.0 · 火 20.0 · 土 24.0 · 金 8.0（染）· 水 24.0（均 次四/染） | 泛相（代主 木） | **禁·泛苍** | 代主并列（木/土/水 同 180）→ 相生序 → 木；NEXT 2 席（土/水）→ 火 舍；ΣE/W=0.625（附录 C-1） |
| **STV**（**1.0 scope**，`w虚=1`） | `[火3][火3][火3][虚1][土1]` | 1250 | 火 84.0（主）· 虚 **8.0**（染档）· 土 **8.0**（染） | 单主 | **禁·炎·妄** | **虚不入染候选（R-03）**：土 得微相（500‰）、虚 不占席且不进 `dropped`；`seats = {main:[火], next:[], trace:[], stain:[土]}`；`picked=[火]` → 逆法 1=逆燃；熵 3；`W=11` → `finalCooldownMs = 2750×90 div 100 = 2475`（过载 + 虚显）。（MVP 不触发：`w虚=2` → `p虚 ≥ 13.8%`，虚落不了染档） |

### 8.4 警告元数据用例

| # | before → after | 期望 `warnings` |
|---|---|---|
| W1 | Ex12B（火 48.9 主）→ Ex12A（火 39.0 次一） | `WARN_CLIFF_DROP(red, attr=火, thr=40)`；文案「火失去主档（48.9% → 39.0%）」；**该对只出这一条**（实测无黄） |
| W2 | **`[木3][木3][火3]`（火 35.7 次一，T=1050）→ `[木2][木3][火3]`（火 39.5 次一，T=950）** | `WARN_NEAR_UP(yellow, attr=火, thr=40, gapTenths=5)`（0.5pp）；`rA == rB` 且 `10·numUpA ≤ 20·T_after`、`numUpA·T_before < numUpB·T_after`；**无红**。（v0.3 换例：v0.2 的旧例 `[火1][水1][金1]`→Ex12A 实为跨档上升且另出两条 `WARN_CLIFF_DROP`，已作废） |
| W3 | `[木3][木3][火3]`（火 35.7 次一）→ **`[木1][木3][火3]`**（火 44.1 主、木 55.9 主 → 并主） | **无红/黄**（`rA > rB` 升档 → 不进 `elif`，不报黄）；`nextTierGap[火] = null`（已主）。（v0.3 换例：v0.2 的 Ex12A→Ex12B 会出 水/金 两条红，非「无警告」样例） |
| W4 | 任意线加 1 点修饰导致 `totalCost` 从 9 → 10（如 Ex13A 加 1 枚 `延`） | 增 `WARN_OVERLOAD(info)`；`overloaded=true`；势不变（仍看 `W`）；`finalCooldownMs` 由 `×100/100` 变 `×120/100`（修饰不改 `E/p/tier/name`，故无红/黄） |
| W5 | Ex8 反向去掉 虚2（虚爻被删）→ `[火2][火2][水2][木1][金1]` | `WARN_CLIFF_DROP(red, attr=虚, thr=15)`（虚 18.6% 痕一 → 0 未成）+ `WARN_VOID_LOST(red, attr=虚)`（文案「移除虚爻 → 虚显失效、逆法全失」）+ **`WARN_NEAR_UP(yellow, attr=金, thr=15, gapTenths=7)`**（金 11.6% → 14.3%，痕二内逼近 15；v0.3 复核补记） |
| W6 | MINSE 的 火（次四，舍） | `WARN_SEAT_FULL(info, args=["次","2","火","20.0"])`（席位类 / 该类容量 2 / 属性 / p） |
| W7 | `[水3][水3][水3][虚2]`（`T=1250`、`W=11`） | 水 84.0 主（浓度 +16%）、虚 16.0 痕一；名 **禁·渊·妄**（虚占痕槽 → 槽空不递补）；虚显；`picked=[水]` 无可用条目 → `inverseLaws=[]` + **`INFO_LAW_NOT_PRESENT(info)`**（「逆法未现」，不报警）；另有 `WARN_OVERLOAD(info)`（totalCost 11 ≥ 10）；无红/黄；`entropyDelta=5`；`finalCooldownMs = 2750×90 div 100 = 2475` |

### 8.5 穷举断言清单（交 S14 / CI）

| # | 断言 | 说明 |
|---|---|---|
| E1 | **零空结果**：任意合法线（S1 校验通过）→ `resolveRatio` 返回非空 `spellName`、`mainState ∈ 7 值`、每属性 `tier` 有定义 | 穷举 |
| E2 | **九档互斥完备**：任意线 `Σ 属性 p = 100%`（有理数意义）；8 阈值两侧各 1 例落相邻档 | 穷举 |
| E3 | **席位上限**：`|main| ≤ 1`（**并主 `== 2` 且两名 `tier == T_MAIN`**）、`|next| ≤ 2`（并主 1）、`|trace| ≤ 2`、`|stain| ≤ 1`（且 `seats.stain` 恒非虚）、`compositionCount ≤ 5` | 穷举 |
| E4 | **无冗余锁死**：`PERFECT` 态 `seats` 全空；`PURE_PAN` 无 `technique`；`VOID_ONLY` 无 `inverseLaws` | 穷举 |
| E5 | **逆法界（分 scope 两套，AR-001 §6.3）**：**MVP scope**（`availableLaws = [LAW_FIRE]`）→ `inverseLaws ⊆ {LAW_FIRE}`，且「`虚显` 且 `inverseLaws == []` ⇔ 存在 `INFO_LAW_NOT_PRESENT`」（`entropyDelta` 照计）；**1.0 scope**（5 条）→ `1 ≤ N ≤ 同显基础数`、`虚主 ⇒ N == 同显基础数`（或 `全逆·六合` 当 5 同显）；`N` 用 `1 + (10·A虚 div T)` 独立复算比对 | 穷举 |
| E6 | **警告同源**：`warnings` 仅由 `staticWarnings`（info）+ `diffWarnings`（red/yellow）产出；`rank` 不变的 before/after 不可能出现 `WARN_CLIFF_DROP`；**升档（`rA > rB`）不产黄**；`(before, after)` 取单步变异邻域（删/加 1 爻、改 1 权重、加/删 1 修饰），**不做笛卡尔积** | 穷举 |
| E7 | **句法**：任意线 `spellName` 匹配 §4.8 文法（正则 + 字表）；虚主 名 `势·虚妄`（不含 `·妄·`、不拼次/痕字）；泛相/纯泛/圆满 不拼次/痕字；`·妄` 仅当 `虚显 且 非虚主`；痕字前无次字时**不加 `·`** | 穷举 |
| E8 | **基线统计**（与 S3 共用，`[占位]`）：随机 10 万合法线 → 主态分布、单主率、并主率、泛相率、圆满率、`虚显`率、平均 `entropyDelta` 记回归基线（**分 5 属性 / 6 属性两套口径**；数值变动须显式 diff） | 回归 |

### 8.6 占位数值清单（S2）

| 常量 | 当前值 `[占位]` | 校准 |
|---|---|---|
| 8 阈值 `5/10/15/20/25/30/35/40` | 已由用户裁定；数值变更须过用户 | — |
| 系数 `1100/1000/900/800`、`1300/1000`、`500`、`PAN_HALF=50` | `[占位]` | S14 |
| 浓度 `+20‰/5%`（`CONC_STEP_PPM = 20`；到 `+240‰` = +24%） | `[占位]`（v0.4 修 C-1：口径从 `+200‰` 更正为 `+20‰`） | S14 |
| 泛相均衡 `+10%`、圆满 `+10%`、圆满五行轮间隔 5 段 | `[占位]` | S7/S14 |
| `ENTROPY_K = 30` | `[占位]` | S8/S14 |
| `YELLOW_MARGIN_TENTHS = 20`（2.0pp） | `[占位]` | S6/S14（仅影响黄标体感） |
| `OVERLOAD_COOLDOWN_MOD_PCT = +20`（过载冷却 +20%，合成 `finalCooldownMs` 用） | `[占位]` | S14 |
| 虚主 浓度（沿用主规则） | `[占位]`（口径为推导） | 附录 C-4 |

---

## 附录 A · 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| v0.1 | 2026-12-22 | 首版；建立 9 档/8 阈值/席位/主态/法相/命名/警告/`ResolvedSpell` 契约、16 条断言、14 组 CN-002 §7 向量（复算一致）、13 组边界与特殊态向量、6 条警告用例、8 条穷举断言；登记 5 条口径缺口（附录 C） |
| v0.2 | 2026-12-22 | **同步 CN-002 v2.1 用户裁定**：① `WARN_VOID_DILUTED` → `WARN_VOID_LOST`（触发 = 虚爻被删 / 虚被舍）；虚显 = 有虚爻 且 `A[虚]×100 ≥ 5×T`（标准权重下**虚在场即显**）；② `WARN_MVP_LAW_CAPPED` → `INFO_LAW_NOT_PRESENT`（「逆法未现」普通提示，不报警、不称截断；`N=1+⌊p虚/10⌋` 为 1.0 全量规则，熵照计）；③ §4.7 / §5.6 伪代码改 `picked` 口径；§4.9 补虚显判定；§6 加 #29、改 #21；§8.4 改 W5 + 新增 W7（`[水3][水3][水3][虚2]` → 禁·渊·妄 / 逆法未现 / 熵 5）；§8.1 S2-A06、§8.5 E5 同步；附录 B/C 更新（C-1/C-2/C-3 已决） |
| v0.3 | 2026-12-22 | **AR-001 回修 R-01 / R-02 / R-03 / R-04 / R-06 / R-07 / R-08 / R-09（8 条；规则、数值、既有向量均不变）**：**R-01** §5.4 `DUAL_MAIN` 分支补 `caps.MAIN = 2`（并主恰 2 主）+ S2-A03 / E3 明文；**R-02** §3.7/§4.10 全改整数有理式（`numUp/numDn` + 交叉相乘，YELLOW 判据 `10·num ≤ 20·T`），S2-A11 同步；**R-03** 虚不入 `STAIN` 候选（§5.4 step 18）+ §5.5 守卫 + Ex10 结果修正 + 新增 1.0 用例 STV + 附录 C-6；**R-04** 新增 `casting.finalCooldownMs`（S2 独占合成：`cooldownMs×(100+chargeModPct+(overloaded?20:0)) div 100`）+ 常量 `OVERLOAD_COOLDOWN_MOD_PCT=20` + §4.9 全式 + S2-A15；**R-06** `chargeModPct` 归 S2 独占（§3.6 表改「S2 独占」）；**R-07** §4.11 冻结 `TRACE_KEY_SET`（9 key）+ `args` schema 表 + 断言 S2-A17（`trace.void` 定 5 args、`trace.tier` 定 6 行、`trace.mainState` 按主态定长）；**R-08** 新增 §5.8 `staticWarnings` 定义 + 主流程步序 + §5.6 只返 `lawNotPresent` 不 emit + 清理 §4.10 的 `下个 50` 草稿句；**R-09** §5.4 全分支统一返回 `{seats, dropped, coMainBase, compositionCount}` + S2-A18。**自查修正（随 R-02）**：§4.10 例（黄）与 W2 换为 `[木3][木3][火3]`→`[木2][木3][火3]`、W3 换为 `[木3][木3][火3]`→`[木1][木3][火3]`、W5 补记 金 的 `WARN_NEAR_UP`（旧三例在整数口径下与本文不符）；§8.2 加 v0.3 复核注（14 组逐值不变、Ex4a/Ex10 复原说明、`finalCooldownMs` 逐例值） |
| **v0.4** | 2026-12-23 | **修 C-1 + 冻结 C-2（不改任何判定/档位/名/冷却）**：① **`CONC_STEP_PPM` `+200` → `20`**（‰ = +2%/5%；旧值 200‰ = 20% 与「+2%」自相矛盾）→ 全文 `concPpm = 200×k` 改 **`20×k`**（§3.4 常量行、§3.6 字段表、§4.5、§4.6、§5.5 步 603/606、§8.6、S2-A05）；`technique.coeffPpm = 1000 + concPpm` 不变 → 实测新值 Ex3 **1100** / Ex6a **1200** / Ex1 **1240**（16 例前后值见 §8.2 v0.4 复核注）；② **新增 §4.12**「`Warning.args[]` 与 `messageKey` 冻结」（8 码 args 下标/长度/可否空，与 GDD-S5 §4.8.4 同序；`messageKey = "template.warn." + code`）+ **S2-A19** + §3.7 `Warning` 注释 + §4.11/§5.8 指针；③ 上游对齐 **CN-002 v2.3 / S3 v0.4 / S5 v0.2**（标题、状态、附录 B 标题与「§4.6 浓度」行）|
| **v0.5.1** | 2026-12-31 | **D4① 授权回修 · 附录 C 的 DEF-04 笔误（不动任何规则 / 阈值 / 档位 / 系数 / 名 / 冷却 / 示例数值）**：§4.11 `trace.correction` 的例证由 `["火","土","0","+25"]`（`args[1]` 误填**属性名**）改为 **`["火","生","0","+25"]`**（`火→土` = `GENERATE`），并在同格加注「**`args[1]` 取 S3 `Relation` 的中文名（叠 / 生 / 承 / 役 / 激 / 乱，6 值），不是属性名**」；`args` 下标 / 长度 / 语义与 S2-A17 / S2-A19 均不变 |
| **v0.5.2** | 2026-01-02 | **M0-03 移植期暴露的两处自相矛盾，按既有裁定收口（不改阈值 / 档位 / 系数 / 冷却 / 其余 20 组向量）**：① **EX10-01**：§8.2 的 Ex10 行仍是 **7 爻线** `[火3][火1][水2][木1][金1][土1][虚1]`，超 S1 §3.6 `MAX_ELEMENT_RUNES=6`（按 S1 §4.2 步 16 应被 `E-05 ELEMENT_OVER` 拒放，作 S2 用例不成立）—— 该问题 **DEF-05 已于 2026-12-30 在 GDD-S5 v0.5 裁定并改线**（`[木1][火1][土1][金2][水2][虚3]`），但 **S2 侧未同步**。本次按 DEF-05 口径把该行同步：`W=10`、`T=1150`、`p` 虚 26.1（次三）· 金/水 21.7（次四）· 火/土 10.9（痕二）· 木 8.7（染）、主态泛相（代主 虚）、名 **`禁·泛妄·妄`**、`dropped=[]`、席位全满（代主1+次2+痕2+染1）、逆法 1=逆燃、熵 **8**、`finalCooldownMs` 2250；同步 §6-#16 名、§4.8 泛相名举例、S2-A09 的 `Ex10=8`、§8.2 复核注。被测意图（虚不入染候选→木得微相、虚显最强、席位全满）不变。② **DEF-07**：§5.4 行 21 与 §4.3-4 的 `panLeader` 键写 `vote=0-if-虚`，但 `argmax` 取**最大** → 该写法使虚在并列时**靠后**，与同节文字「并列 → 虚优先」相反（`0-if-虚` 是 §3.2 **升序** `sortKey` 的写法，被误用到 `max`）。改为 **`vote=1-if-虚`**（`(a==5 ? 1 : 0)`），文字不动；§3.2 升序 `sortKey` 仍 `0-if-虚` **不变**（两者方向本就相反）。**未改**：8 阈值 / 九档 / 系数 / `CONC_STEP_PPM` / 其余代号 / Ex1–Ex9·Ex11–Ex14 的 `T/p/tier/名` |
| **v0.5** | 2026-12-23 | **AR-002 回修（R-02 / R-14 / R-15）+ S8 附录 C 的 C-3 / C-8（不改任何阈值 / 档位 / 系数 / 名 / 冷却 / 示例数值）**：**R-02** `VOID_MAIN` 的 `technique.kind` 由 `主` 改为 **`虚主`**（§3.6 schema 值集补 `虚主`；§5.5 步；§6-#7 标注）→ S5 / S7 零改动；新增 **S2-A20**；**R-14** `trace.void.args[2]` 在 `VOID_ONLY`（全虚）出 **`"—"`**（不再渲染 `N=11`）；**R-15** `trace.scale.args[3]` 写明为 **`multPpm div 10`**（`"100/125/150/180"`）；新增 **S2-A21**；**§6-#8 补句** 全虚 → `虚显 = true` → `chargeModPct −30`、`entropyDelta 30`、`finalCooldownMs` 1575 / 2700、仍 emit `INFO_LAW_NOT_PRESENT`（主理人 2026-12-23 定向）；**§4.9 硬直起算注**（`overloadStunMs` 只给时长，`stunUntilMs` 自起手计时归 S7；CN-002 v2.4 §6.6 补 1 句）；**`V1_AVAILABLE_LAWS`**（5 条；S8 附录 C-3）；**`ext.virtualSeed` 行改 per-line 派生注**（S8 附录 C-8）；**§6-#17** 写明「`N` 可 > 5、生效条数 = `min(N, 同显基础数)`」。**未改**：`CONC_STEP_PPM 20` / 8 码 `args` / 14 组 Ex 向量 / 冷却叠加式 |

## 附录 B · 与 CN-002 v2.3 的条款对照

| 本 GDD | CN-002 v2.1 | 状态 |
|---|---|---|
| §3.1 九档表 | §5.3 Step 5 表 | 逐字一致 |
| §3.2 席位/tie-break | §5.3 Step 5、§6.3 | 一致 |
| §3.3 主态 | §5.3 Step 6、§6.4 | 一致（新增 纯泛/虚主/全虚 三个枚举化） |
| §3.4 系数表 | §5.3 Step 5/7、§6.4、§13.1 | 一致（‰ 化，便于整数） |
| §3.6 `ResolvedSpell` | §5.3 Step 8 | 超集（**补齐** Step 8 未列的 `warnings` / `nextTierGap` / `verdictTrace` / `virtualSeed` 单位与默认值） |
| §4.6 浓度 | §5.3 表「浓度加成」+ §6.4 口径 | 一致（整数式化；v0.4 修 C-1：`+20‰/5%`、`coeffPpm = 1000 + 20×k`，CN-002 v2.3 已写明「每 +5% 超 40 → +2%（= +20‰）」） |
| §4.7 逆法 | §4.4、§5.3 Step 7、§6.3 | 一致 |
| §4.8 命名 | §5.3 Step 7、§6.4、§7 示例、§17.6 | 一致（文法已固化进 CN-002 v2.1，见 C-3 已决） |
| §4.10 警告 | §9.3 第 5–6 条 | 一致（补 黄/红 判定规则与码表） |
| §8.2 向量 | §7 表（14 组） | **逐字一致（复算）** |
| §4.9 冷却/虚显 | §6.6 | 一致；**补** `finalCooldownMs` 合成式（CN-002 未写叠加 → 本 GDD 落笔，AR-001 R-04） |
| §4.11 `verdictTrace` | §8.3 | 超出（CN-002 只要求"判定说明"；本 GDD 冻结 9 key + args schema，R-07） |
| §4.12 `Warning.args[]` | §9.3 | 超出（本 GDD 冻结 8 码 args 顺序 + `messageKey`，v0.4；模板在 GDD-S5 §4.8.4） |

## 附录 C · 口径缺口 / 发现与处置（v0.2：C-1 / C-2 / C-3 已决 → 已回写 CN-002 v2.1；v0.3 加 C-6；C-4 / C-5 仍为本 GDD 口径；**v0.4：C-1（浓度步长）+ C-2（`Warning.args`）为「本 GDD 侧登记 → 已修/已冻结」，见 §4.6 / §4.12**）

| # | 位置 | 现象 | 本 GDD 定下的口径 |
|---|---|---|---|
| **C-1** | §13.1 MVP「虚爻 1 个：权 2 + 只 1 条逆法 逆燃」 | `w虚=2` ⇒ `p虚 ≥ 13.8%` ⇒ `N = 1+⌊p虚/10⌋ ≥ 2`，而 MVP 只有 1 条逆法（且只对 虚+火）→ 「虚显但无对应逆法」或「N 被截断」必现；且「虚未显 (<5%)」**永不可达**（`w虚=1` 时 `p虚 ≥ 6.78%`） | **已决（2026-12-22，用户按推荐方案）→ CN-002 v2.1**：**虚显 = 虚在场即显**（有虚爻 且 ≥5%；标准权重下恒 ≥6.78%）；**MVP 仍只 1 条逆法「逆燃」**：`picked` 含火 → 逆燃；不含火 → `inverseLaws=[]` + `INFO_LAW_NOT_PRESENT`（「逆法未现」，不报警、不称截断），熵照计；`N=1+⌊p虚/10⌋` 保留为 1.0 全量规则；`WARN_VOID_DILUTED`→`WARN_VOID_LOST` |
| **C-2** | §6.3 末三行「`<5%` 未成 几乎不可达」「常规最低即染」 | 实测**可达**：`[木1][木3][木3][木1][土1][木3]` → 土 **4.33%**（M1）；理论下界 ≈ `4.18%` | **已决（2026-12-22）**：CN-002 v2.1 改「**稀有但可达**」（实测 4.33%、理论下界 ≈4.18%）；本 GDD M1 用例保留为正常边界 |
| **C-3** | §5.3 Step 7 命名 | ① 次字/痕字 各只 1 个槽，但席可有 2 个 → 未写死"取谁"；② 痕席含虚时是否递补未写死；③ 虚主 名（§7 用「宗·虚妄」/ §6.3 用「虚相·妄」/ 主字表 虚=妄 三者不一致）；④ 纯泛 / 全虚 无 `势` 前缀写法；⑤ 痕字前 "·" 的分隔规则（「禁·炎垒·锐」有，"宗·炎厚" 无） | **已决（2026-12-22）**：按本 GDD §4.8 文法固化进 CN-002 v2.1 §5.3 Step 7 + §17.6（「虚相·妄」已改「势·虚妄」）；文法原样保留在本 GDD §4.8，已用 14 组用例反向验证完全一致（B40/B35/… 13 组为新档覆盖） |
| **C-4** | §5.3 Step 7「术式 = 主属性(…) (系数: 单主 1.0+浓度; 并主 各 0.5; 代主 0.5)」 | 虚主（虚 ≥40）是否贴浓度、是否享 主 的浓度未写死 | 口径：虚主 视同单主（`1000+concPpm`）；并主/代主 不享浓度（照括号原文）。数值 `[占位]`，S14 可改 |
| **C-5** | §6.4 泛相「其余 次席 附性 ×0.5；痕席 痕味 ×0.5」 | 微相（染席）是否也 ×0.5；圆满是否享 全段 +10% | 口径：微相 **不**随泛相减半（始终 500‰）；圆满享 `panBalancePpm=100`（泛相特例继承 ④）。`[占位]` |
| **C-6** | §4.5 微相「1 个非虚属性」+ §5.5 `stain` 行 | v0.2 伪代码未滤虚：`w虚=1` 且虚落 5–10%（1.0 域）时虚会占走染席、并生成非法 `TRACE_CHAR[5]`（痕字表仅 0..4） | **v0.3（AR-001 R-03）**：虚**不入 `STAIN` 候选**（§5.4 step 18），§5.5 再加守卫；1.0-scope 用例 **STV** 锁定（土 得微相、虚不占席且不进 `dropped`）；MVP `w虚=2` 不触发（`p虚 ≥ 13.8%`） |
