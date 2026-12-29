# 《织咒》GDD-S12 篆码与种子（Share Code & Seed）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S12** |
| 系统编号 | **S12**（照 CN-002 §16.1） |
| 版本 | **v0.1**（波 3 第 2 份 · 首版；**S12 是「一局怎么被复现与分享」的唯一规格**——拥有 **① 咒线编码 / 解码（`LineShareCode`）**、**② `runSeed` 生成与三处同值传递**、**③ 虚性种子复现**（只读 S8 `virtualSeedFor`，**不派生**）、**④ 每日种子挑战 / `RunShareCode`**、**⑤ 规范化字节流与校验位**（对齐 S14 `canonicalBytes`）、**⑥ 与 S11 / S13 / S14 的接口**；`S12_KEY_SET` 12 键（附录 D）） |
| 变更记录 | 见 **附录 A**（v0.1 首版） |
| 上游 | **CN-002 v2.5**（§9.5 篆码与种子：「一条线的**完整可复现**编码 = `爻符 id 序列 + 顺序 + 虚性种子` → 短串（base32，约 8–12 字符）`[占位]`；用途 = 分享构筑 / 社区晒盘 / 每日种子挑战；**不泄露配方**（码是「线」不是「答案」）；局内同 run seed 下虚性可复现」 / §3.2 单局循环 / §4.4 虚·反数值 / §9.4 秘传 / §13.1 MVP / §16.1 **S12 行**（P1｜依赖 S11｜下游 S13））；**GDD-S8 v0.2**（**§4.6.1 `virtualSeedFor(runSeed, lineId)`：S8 是唯一派生源**，`runSeed == 0` → 0 中性、`v == 0 → 1`；§4.6.2 `mix32` / `virtualFactorPpm(seed, segIdx)` 值域 600..1400；§3.1 `RunState.voidSeed{A,B}` 每线一支；§7.2 输出「`voidSeed{A,B}` / `virtualSeedFor` 给 S12，篆码用」；§4.4.4 / 附录 C-8「S12 只编码不派生」）；**GDD-S14 v0.2**（**§4.2 / §5.2 `canonicalBytes(line)`**：`u16 attrIdx / u8 weight / u8 modCount / u8[] modifierIdx / 0xFF`，整集按 `(len, ordinal)` 全序；`digest = sha256(canonicalBytes)` hex64；4 套枚举集 **1,224,561 / 7,544,865 / 11,102,666 / 22,132,782**；**`anchorsVersionHash` 进篆码**（§4.4 注 / §7.2）；`HASH_ALGO sha256`）；**GDD-S1 v0.3**（§3.3 爻符 11 MVP / 18 V1、6 属性、权重 1–3、§3.5 `W ≤ 12`）、**GDD-S4 v0.3**（修饰目录 MVP 3 / V1 7）、**GDD-S2 v0.5**（§3.6 `ext.virtualSeed` 注「per-line；派生 = S8 §4.6.1；0 = 中性」）、**GDD-S10 v0.1**（§3.1 `RunStructureState.runSeed` / `Settlement.shareCode` 槽位 / `Settlement.runSeed`·`scope`·`roomSeqEnd`；§3.7 消费者表「S12 读 `runSeed` / `scope` / `roomSeqEnd` / `shareCode` 槽位，**不定义编码**」；附录 C-6「`shareCode` 格式未定 → **S12**」）、**GDD-S11 v0.1**（`CodexState.engravedFormId` / 已发现集合只读上下文；附录 C-7「篆码里要不要带已发现集合 → S12」）、**GDD-S9 v0.1**（`EnemyDirectorState.runSeed` 只读）、**本索引 v1.4**（§2 S12 行「待写」、§4.2 波 3、§7 术语表、§9.4 S10 C-6 / AR-003 §5）、**AR-003 v0.1**（§4 回修清单 / §5 遗留） |
| 依赖 | **S8**（`virtualSeedFor` / `voidSeed{A,B}` / `mix32` **只读**）、**S14**（`canonicalBytes` / 枚举集 ordinal / `anchorsVersionHash` **只读**）、**S1 / S4**（爻符与修饰目录只读）、**S10**（`Settlement` 字段只读）、**S11**（已发现集合只读上下文）、**S13**（码历史持久化由 S13 落盘，S12 只给字段清单） |
| 被依赖 | **S13**（`SeedHistory` 可序列化字段清单 / `anchorsVersionHash` 入档 / 成就只读联动）、**S6**（构筑 UI 的「导入码 / 复制码」入口）、**工程**（剪贴板 / 每日种子 / 社区晒盘） |
| 作者 / 日期 | 主理人代笔（原派 design-strategist，429 频率限制未重置）/ 2026-12-24 |
| 状态 | 首版 **v0.1**（**主理人代笔落盘**，见附录 A 注），待 engineering-lead 可实现性评审、用户审阅；**P1**（MVP 不做篆码 UI，只保留 `runSeed` 夹具模式） |
| 数值约定 | 码长 8–12 字符、校验位数、样本量等均为**概念期占位值**，标 `[占位]`；**规则本身（谁派生、谁编码、怎么判非法码、边界怎么处理）是定稿内容** |
| 主题口径 | **「织法」**：篆码 = 把织成的纹样折成可传的签记、种子 = 经线起头的记号；**建筑 / 地点专名不进任何键 / 码字段 / 断言名 / 报告字段**（GDD-S5 §2.4 `BANNED_TERMS`） |
| 语言 | **中英双语**（`textKey` + zh + en）；zh ≤16 字 / en ≤40 字符，英文宽度预留 ×1.35、2 行、12/24/40 字符 |
| 可访问性 | **Standard 起步**：导入成功 / 失败用**文字 + 形码**双编码（不只靠红绿）；码串可复制为纯文本、可粘贴、字号 100/125/150% 可读；不依赖悬停 |
| 最低规格 | **Steam Deck 1280×800**；码串 UI 沿用 ART-001 v0.9 §5.1 字号下限（20/16/14 px），不引入新下限 |

> **怎么读这份 GDD**：S8 说「虚性种子怎么来」，S14 说「一条线怎么变成规范化字节流与序号」，**S12 说「这些东西怎么折成一个能发出去、能读回来、还能原样重跑的短串」**。S12 **不派生任何种子**（`virtualSeedFor` 是 S8 唯一派生源）、**不定义枚举集**（用 S14 现成的 4 套与 `(len, ordinal)` 全序）、**不做判定**（档位 / 法相名是 S2 的）、**不落盘存档**（S13 的）；只做四件事：**① `runSeed` 的生成与三处同值传递**；**② `LineShareCode` 编码 / 解码 + 校验**；**③ 虚性种子与 `anchorsVersionHash` 的入码 / 出码**；**④ 每日种子挑战与 `RunShareCode`**。**码是「线」不是「答案」**——不泄露配方（CN-002 §9.5）；发现上游口径问题只登记（附录 C），不擅改。

---

## 1. 职责边界

### 1.1 S12 拥有什么

| # | 拥有 | 一句话 |
|---|---|---|
| 1 | `runSeed` 口径 | int32 生成、三处同值（S8 `RunState` / S9 `EnemyDirectorState` / S10 `RunStructureState`）、`0` = 夹具中性 |
| 2 | `LineShareCode` 编解码 | base32 短串 + 校验位；**编码单条咒线**（不是整局） |
| 3 | `RunShareCode` | 每日种子挑战用的局级码（`runSeed` + `scope` + 锚点指纹） |
| 4 | `SeedHistory` | 最近用过的码 / 每日种子记录（S13 落盘，S12 给字段清单） |
| 5 | 校验与错误 | `decode` 的 6 类拒绝原因、不崩、不猜码 |
| 6 | 复现接口 | `applyDecodedLine()` 把解码结果交给 S6 编辑器 / S8 取 `virtualSeed` |
| 7 | `S12_KEY_SET` | 12 键自持玩家文本（附录 D） |

### 1.2 S12 不拥有什么

| 不拥有 | 归谁 | 依据 |
|---|---|---|
| `virtualSeedFor` / `virtualFactorPpm` / `mix32` 的实现 | S8 v0.2 §4.6 | S8 §7.2「S8 是 `virtualSeed` 唯一派生源；S12 只编码」；S8 附录 C-8 已关闭 |
| 枚举集规模 / `canonicalBytes` / `sha256` / `(len, ordinal)` 全序 | S14 v0.2 §4.2 / §5.2 | 4 套规模 1,224,561 / 7,544,865 / 11,102,666 / 22,132,782；S12 只读 ordinal |
| `anchorsVersionHash` 的计算 | S14 v0.2 §3.5 / §4.4 | = `sha256(canonicalBytes(AnchorTable 去本字段))`；**S12 只读入码** |
| 爻符 / 修饰目录内容 | S1 v0.3 / S4 v0.3 | `attrIdx` / `modifierIdx` 只读目录序 |
| 档位 / 席位 / 法相名 / `ResolvedSpell` | S2 v0.5 | 索引 §5.1–§5.4 唯一口径 |
| 构筑编辑器的判定与预览 | S6 v0.2 | S12 只给解码后的 `tokens` 与 `virtualSeed` |
| 局结构 / `Settlement` 结构 / `shareCode` 槽位语义 | S10 v0.1 | S10 §3.7「S12 读槽位，**不定义编码**」——本文件定义编码，但**不改 S10 结构** |
| 图鉴 / 铭刻 / 秘传语义 | S11 v0.1 | S11 附录 C-7 只把「要不要带已发现集合」交 S12 决定 |
| 存档文件 / 云同步 / 成就上报 | S13 | S12 只给 `SeedHistory` 字段清单 |
| 码长 / 校验位数的最终平衡值 | S14 锚点 / 试玩标定 | CN-002 §9.5 `8–12 字符 [占位]` |

### 1.3 入参三对（R1–R3）

| # | 对子 | 口径 |
|---|---|---|
| **R1** | `runSeed` 三处同值 | S8 `RunState.runSeed` ≡ S9 `EnemyDirectorState.runSeed` ≡ S10 `RunStructureState.runSeed`（S10 R1）；**S12 只生成 / 传递，不在局中改写**；差异 → `SEED_MISMATCH`（S10 已定为 `BEGIN_RUN_REJECTED`，S12 只记 `S12_NOTE`） |
| **R2** | `ext.virtualSeed` 与 `virtualSeedFor(runSeed, lineId)` | 必须相等（S8 R2）；`0` = 中性（`virtualFactorPpm` 恒 1000）；**S12 不派生**，只把 S8 给的值写进码 / 从码里读出交回工程填 `ctx.virtualSeed` |
| **R3** | `canonicalBytes(line)` 与 `ordinal` | 同一条线在 S14 的枚举集中有唯一 `(len, ordinal)`；**S12 用 ordinal 编码，不自己数线**（避免第二份枚举）；`ordinal` 越界 → `CODE_ORDINAL_OUT_OF_RANGE` |

> **红线**：S12 不得实现第二份 `mix32`、第二份 `canonicalBytes`、第二份枚举集、第二份 `virtualSeedFor`。**码只编码「序号 + 种子 + 指纹」，不编码「答案」**（不泄露配方）。

### 1.4 与 S8 / S14 / S11 / S13 的分工（四句钉死）

1. **S8 → S12**：给 `voidSeed{A,B}` 与 `virtualSeedFor` 的结果；**S12 只编码**（S8 §7.2）。
2. **S14 → S12**：给 4 套枚举集、`(len, ordinal)` 全序、`anchorsVersionHash`；**S12 只读**（S14 §7.2）。
3. **S12 → S6 / 工程**：解码后交 `tokens` + `virtualSeed`，由工程在 `resolveRatio` 前填 `ctx.virtualSeed`（S8 §4.6.1 注）；**S12 不调 `resolveRatio`**。
4. **S12 → S13**：只给 `SeedHistory` 字段清单；**不定义存档格式**（S13）。

---

## 2. 目标与体验映射

### 2.1 支柱对照（CN-002 §2 的 P1–P6）

| 支柱 | S12 怎么承担 | 验证 |
|---|---|---|
| **P1 比例即法** | 码是「线」不是「答案」：码里无档位 / 法相名 / 配方；导入后仍需 S2 现判 | A04 / A11 |
| **P2 顺序不是装饰** | 用 `ordinal`（含爻位顺序的全序）编码，不是属性 multiset | A03 |
| **P3 深度来自规则交互** | 4 套枚举集随 `scope` 切换，码带 `setId` | A05 |
| **P4 强必有代价** | 虚性种子入码 → 同码同 `runSeed` 才完全复现；换 seed 只换浮动、不换线 | A06 |
| **P5 探索即内容** | 分享构筑 / 社区晒盘 / 每日种子挑战（CN-002 §9.5） | A07 / A08 |
| **P6 每次按键都能看到** | 导入成功 / 失败双编码（文字 + 形码），码串纯文本可复制 | A10 |

### 2.2 目标（G1–G8）

| # | 目标 | 可测 |
|---|---|---|
| **G1** | **完整可复现**：同码 + 同 `runSeed` → 同 `tokens`、同 `virtualSeed`、同虚性序列 | A01 / A06 |
| **G2** | **不泄露配方**：码字段不含档位 / 名 / 权重序列明文 / 答案 | A04 |
| **G3** | **单源**：`mix32` / `canonicalBytes` / 枚举集 / `virtualSeedFor` 全借上游 | A11 / A14 |
| **G4** | **短串**：base32 + 校验，8–12 字符为 `[占位]` 目标（实测张力登记附录 C-1） | A02 |
| **G5** | **非法码不崩**：6 类拒绝原因、no-op + 事件 | A09 |
| **G6** | **`runSeed` 三处同值、`0` 中性** | A06 / A12 |
| **G7** | **锚点指纹入码**：换锚点版本的码被明确标注（不静默套用） | A05 / A13 |
| **G8** | `S12_KEY_SET` 12 键自持、Standard 双编码 | A10 |

### 2.3 MVP / 1.0 / 愿景

| 范围 | 内容 |
|---|---|
| **MVP** | **不做篆码 UI**（P1）：只保留 `runSeed` 夹具模式（`0` = 中性）与 `Settlement.shareCode = null` 槽位（S10 §3.7）；`LineShareCode` / `RunShareCode` 的编解码函数可先实现并单测 |
| **1.0** | 复制 / 导入 UI（S6 入口）、每日种子挑战、社区晒盘、`S12_KEY_SET` 全键、`SeedHistory` 落盘（S13） |
| 愿景 | 榜单 / 幽灵回放（S13 云，S12 只给复现输入） |

### 2.4 口径与禁用词

- 「篆码」= 单条咒线的分享短串；「种子」= `runSeed`（int32）；「虚性种子」= 每线一支 `virtualSeed`（S8）。
- **码 ≠ 配方**：码里不写 `spellName` / `tier` / `mainState` / `recipe`；导入后由 S2 现判（CN-002 §9.5）。
- 禁用词照 GDD-S5 §2.4 `BANNED_TERMS`：建筑 / 地点专名不进任何键 / 码字段 / 断言名 / 报告字段。
- 玩家文本一律 `textKey` + zh + en；**串内不写数字字面量**（数字走 `args` / `{0}`）。

---

## 3. 数据契约

> 全部结构为**纯数据**；S12 长驻状态只有一份 `SeedHistory`（由 S13 落盘）。S12 **不写** `RunState`（S8）/ `AnchorTable`（S14）/ `CodexState`（S11）/ `RunStructureState`（S10）。

### 3.1 `LineShareCode`（单线码，编码结果）

```
LineShareCode {
  code: String,                 # base32 大写 + 校验位（§4.2）
  schemaVersion: int,           # 1
  setId: int,                   # S14 4 套枚举集的编号（0..3）
  ordinal: int,                 # 该线在 (len, ordinal) 全序中的序号（S14 §4.2）
  lineId: LineId,               # A / B（S8 `virtualSeedFor` 的 salt 选择）
  virtualSeed: int,             # S8 `virtualSeedFor(runSeed, lineId)` 结果（只读入码；0 = 中性）
  anchorsTag: String,           # anchorsVersionHash 的短标记（§4.4）
  checksum: int                 # 校验位（§4.2 第 3 步）
}
```

- **编码对象 = 一条线**（CN-002 §9.5「一条线的完整可复现编码」）；整局用 `RunShareCode`（§3.2），**两者不混**。
- `ordinal` 上界 = 对应枚举集规模 − 1（最大 `22,132,782 − 1`，S14 §4.2），< `2^25`。

### 3.2 `RunShareCode` / `SeedHistory`

```
RunShareCode { code: String, schemaVersion: int, runSeed: int, scope: enum{MVP,V1},
               anchorsTag: String, dayKey: String | null, checksum: int }
SeedHistory { schemaVersion: int, recentLineCodes: String[8], recentRunCodes: String[8],
              dailySeed: {dayKey, runSeed, played} | null,
              lastAnchorsVersionHash: String, events: S12Evt[64] }
```

- `dayKey` 由工程给（形如 `YYYYMMDD` 的纯文本，**S12 不读墙钟、不自己算日期**）。
- `anchorsTag` = `anchorsVersionHash` 的前 `ANCHORS_TAG_CHARS`(4) 个 base32 字符（**只作版本标记，不作完整性校验**；完整性靠 `checksum` + S13 存档里的全哈希）。

### 3.3 枚举

| 枚举 | 值 |
|---|---|
| `LineId` | `A` / `B`（与 S8 `voidSeed{A,B}` 一致） |
| `SetId` | `0` = MVP 11 爻符集（1,224,561） / `1` = 5 属性 15 爻符集（7,544,865） / `2` = 1.0 权重 2 集（11,102,666） / `3` = 6 属性 18 爻符集（22,132,782） |
| `DecodeError` | `CODE_BAD_CHAR` / `CODE_BAD_LENGTH` / `CODE_BAD_CHECKSUM` / `CODE_ORDINAL_OUT_OF_RANGE` / `CODE_SET_UNKNOWN` / `CODE_VERSION_UNKNOWN`（6 类） |
| `S12Evt` | 8 类（§3.5） |

### 3.4 常量表

| 常量 | 值 | 性质 | 来源 |
|---|---|---|---|
| `BASE32_ALPHABET` | `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`（去 `I/O/0/1`，32 字符） | 工程契约 | §4.2；**不含易混字符**（可访问性） |
| `CODE_SCHEMA_VERSION` | 1 | 规则 | §3.1 |
| `CODE_TARGET_LEN` | 8–12 字符 | `[占位]` 目标 | CN-002 §9.5；**实测张力见附录 C-1** |
| `CHECKSUM_MOD` | 32 | 规则 | §4.2 第 3 步（1 个 base32 字符） |
| `ANCHORS_TAG_CHARS` | 4 | 规则 | §3.2 / §4.4 |
| `SET_COUNT` | 4 | 规则（S14 独占） | S14 §4.2 |
| `SEED_HISTORY_CAP` | 8（每类）/ 64（events） | 工程上限 | §3.2 |
| `MIX32_MUL_1` / `_2` | `0x7FEB352D` / `0x846CA68B` | **只读引用，不实现** | S8 §4.6.2 |
| `HASH_ALGO` | `sha256`（hex 小写 64） | **只读引用** | S14 §3.6 / §4.4 |

> **禁止**：S12 源码不得出现 `mix32` 的函数体、`canonicalBytes` 的函数体、4 套枚举集的生成逻辑、或 `virtualSeedFor` 的函数体（A11 / I3）。

### 3.5 `S12Evt`（8 类，工程消费）

| 事件 | 载荷 | 何时 |
|---|---|---|
| `CODE_ENCODED` | `{code, setId, ordinal, lineId}` | `encodeLine` 成功 |
| `CODE_DECODED` | `{code, setId, ordinal, lineId, virtualSeed, anchorsTag}` | `decodeLine` 成功 |
| `CODE_REJECTED` | `{code, reason: DecodeError}` | 6 类拒绝任一（**不崩、不猜码**） |
| `CODE_IMPORTED` | `{tokens, lineId, virtualSeed}` | 解码结果交给 S6 / 工程 |
| `SEED_GENERATED` | `{runSeed, source}` | `newRunSeed` 成功 |
| `SEED_MISMATCH` | `{expected, actual}` | R1 不成立（只记，不自动纠正） |
| `ANCHORS_TAG_MISMATCH` | `{codeTag, currentTag}` | 码的锚点标记与当前 `anchorsVersionHash` 不同 |
| `S12_NOTE` | `{code, detail}` | 非法迁移 / 上限溢出 / 未知 setId |

> `events` 环形上限 64，溢出丢最旧；**不进码**。

---

## 4. 规则

### 4.1 `runSeed` 的生成与传递

```
newRunSeed(source) → int:
 0  src = (source == DAILY) ? daySeedOf(dayKey) : (source == SHARED) ? decodeRunCode(code).runSeed
                            : mix32Input(工程给的 uint32 熵源)       # 工程给，不读墙钟 / 不读 rand
 1  v = src mod 2^32
 2  return (v == 0) ? 1 : v        # 0 保留给「夹具中性」（S8 §4.6.1）
```

| 规则 | 说明 |
|---|---|
| 三处同值 | 工程在 `beginRun` 前把 `runSeed` 同时填入 S8 `RunState` / S9 `EnemyDirectorState` / S10 `RunStructureState`（R1 / S10 R1）；S12 不逐处写 |
| `0` = 中性 | 夹具模式：`virtualSeedFor(0, ·) = 0` → `virtualFactorPpm` 恒 1000、`flags.virtualScrolled = false`（S8 §4.6.1 / S7 §4.7.4）；**`newRunSeed` 永不返回 0** |
| 局中不改写 | `runSeed` 在 `beginRun` 后冻结；`RUN_END` 后不变（S10 §4.7） |
| 派生唯一源 | `voidSeed{A,B}` = `virtualSeedFor(runSeed, A/B)`（S8）；**S12 只编码**（R2） |

### 4.2 `encodeLine` / `decodeLine`（核心）

```
encodeLine(tokens, lineId, runSeed, setId) → LineShareCode:
 0  cb   = S14.canonicalBytes(tokens)                 # 只读调用，不实现（R3）
 1  ord  = S14.ordinalOf(setId, cb)                   # (len, ordinal) 全序（S14 §4.2）；越界 → S12_NOTE
 2  vseed= S8.virtualSeedFor(runSeed, lineId)         # 只读调用，不派生（R2）
 3  tag  = anchorsTag(S14.anchorsVersionHash)          # 前 4 个 base32 字符（§4.4）
 4  body = packBits({ver:1, setId:2b, lineId:1b, ord:25b, vseed:32b, tag:20b})
                                                       # 定长 81 bit（§4.2 注）
 5  cs   = checksum32(body)                            # mod 32 → 1 个 base32 字符
 6  code = base32(body) + base32(cs)                   # 82 bit → 17 字符（附录 C-1 登记）
 7  evt CODE_ENCODED; return LineShareCode{...}

decodeLine(code) → {ok, result | reason}:
 0  if code 含非 BASE32_ALPHABET 字符:      return CODE_BAD_CHAR
 1  if code.length != CODE_LEN:              return CODE_BAD_LENGTH
 2  body, cs = 拆末位; if checksum32(body) != cs:  return CODE_BAD_CHECKSUM
 3  ver = unpack.ver;  if ver != 1:          return CODE_VERSION_UNKNOWN
 4  setId = unpack.setId; if setId > 3:       return CODE_SET_UNKNOWN
 5  ord = unpack.ord;  if ord >= S14.setSize(setId): return CODE_ORDINAL_OUT_OF_RANGE
 6  tokens = S14.tokensOf(setId, ord)                 # 只读反查（S14 canonicalBytes 的逆）
 7  vseed  = unpack.vseed; tag = unpack.tag
 8  if tag != anchorsTag(S14.anchorsVersionHash): evt ANCHORS_TAG_MISMATCH（**不拒绝**，只标注）
 9  evt CODE_DECODED; return {ok:true, result:{tokens, lineId, virtualSeed, setId, ord, tag}}
```

- **不泄露配方**：`body` 只含 `ord`（线在规范化枚举集里的序号）/ `vseed` / `tag` / 版本 / 集合 / 线号；**不含** `spellName` / `tier` / `mainState` / `recipe` / 权重序列明文（A04）。
- **顺序被保留**：`ordinal` 来自含**爻位顺序**的 `canonicalBytes` 全序（S14 §5.2），不是属性 multiset（P2 / A03）。
- **校验位**：`checksum32(body) = (Σ 每 5-bit 组 × 位置权) mod 32`，纯整数、无浮点；1 个 base32 字符，能查单字符错与多数换位（**不作密码学完整性**，S13 存档另有全哈希）。
- `CODE_LEN` = `ceil(81/5) + 1 = 17` 字符（v0.1 实测）；**与 CN-002 §9.5「约 8–12 字符」的张力登记附录 C-1，不改上游**。

### 4.3 `encodeRun` / `decodeRun`（每日种子 / 局级码）

```
encodeRun(runSeed, scope, anchorsVersionHash, dayKey) → RunShareCode:
 0  tag = anchorsTag(anchorsVersionHash)
 1  body = packBits({ver:1, scope:1b, runSeed:32b, tag:20b, hasDay:1b, dayKey: (hasDay?24b:0)})
 2  code = base32(body) + base32(checksum32(body))
 3  return RunShareCode{...}

decodeRun(code) → {ok, result|reason}: 同 §4.2 第 0–4 步的校验 + scope 合法性；
   dayKey 非空 → 每日种子挑战模式（同 dayKey 的玩家用同 runSeed）
```

- **每日种子挑战**：`daySeedOf(dayKey) = mix32(dayKey 的规范化字节流)`，`mix32` **借 S8 §4.6.2**（不实现第二份）；`dayKey` 由工程给，S12 不读墙钟。
- `RunShareCode` **不含线**，只含种子 / 范围 / 锚点标记；复现一条线仍要 `LineShareCode`（两者不混）。

### 4.4 `anchorsTag` 与锚点换版

```
anchorsTag(anchorsVersionHash) = base32(前 20 bit of sha256-hex → uint32)
```

| 规则 | 说明 |
|---|---|
| 只作标记 | 4 个 base32 字符，**不作完整性 / 不作版本兼容性保证**；完整性靠 `checksum` + S13 存档的全哈希 |
| 换版 | `decodeLine` 第 8 步发现 `tag != 当前 tag` → `ANCHORS_TAG_MISMATCH` 事件（**不拒绝导入**，只标注「此码出自不同锚点版本，实战数值可能不同」） |
| 不静默套用 | 工程不得把旧码的 `vseed` 直接当新锚点下的值算（只作复现输入，判定仍走 S2 / S7 / S14） |
| 只读 | `anchorsVersionHash` 由 S14 v0.2 §3.5 计算；**S12 不算哈希**（A13 / I3） |

### 4.5 导入与复现（交 S6 / 工程）

```
applyDecodedLine(decoded, runSeed):
 0  if decoded.ok == false: evt CODE_REJECTED{reason}; return false    # 不崩、不猜码
 1  R2 校验：decoded.virtualSeed == S8.virtualSeedFor(runSeed, decoded.lineId)
        → 不等：S12_NOTE VSEED_MISMATCH（**仍导入线**，只标注虚性浮动不可复现）
 2  evt CODE_IMPORTED{tokens, lineId, virtualSeed}
 3  工程把 tokens 交给 S6 编辑器；在调 resolveRatio 前填 ctx.virtualSeed = decoded.virtualSeed
        （S8 §4.6.1 注 / S2 §3.6）；**S12 不调 resolveRatio、不写 LineState**
```

- **码不改判定**：导入后档位 / 法相名 / 冷却仍由 S2 现判（A04 / I5）。
- **`vseed` 与 `runSeed` 解耦**：码内 `vseed` 是分享时的值；若当前局 `runSeed` 不同，只影响虚性浮动的复现，**不改变线本身**（P4 / A06）。

### 4.6 与 S11 / S13 / S14 的边界

| 边界 | 口径 |
|---|---|
| S11 | **决定：码里不带已发现集合 / 铭刻**（S11 附录 C-7 交 S12 裁）：码是「线」不是「玩家进度」；带进度会让码变长且泄露元进度。S11 只提供只读上下文，不入码 |
| S13 | S12 只给 `SeedHistory` 可序列化字段清单（§3.2 全字段；`events` 不序列化）；**不写存档、不做云同步、不上报成就** |
| S14 | 4 套枚举集 / `canonicalBytes` / `ordinalOf` / `tokensOf` / `anchorsVersionHash` 全只读；**不定义枚举、不算哈希、不改锚点** |
| S10 | `Settlement.shareCode` 槽位由 S12 填（V1）；**S10 结构不改**（S10 §3.7 / 附录 C-6 已关闭） |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

> 全部函数 pure（除显式传 `state` 的写者）；无浮点、无 `rand`；`div` 一律 floor；`now` / `dayKey` 由工程提供，**不读墙钟**。

### 5.1 `packBits` / `base32`（全整数位打包）

```
packBits(fields) → uint[]（5-bit 组序列）:
 0  acc = 0; bitCount = 0; out = []
 1  for (name, value, width) in fields（按 §4.2 第 4 步的固定序）:
        acc = acc × 2^width + value;  bitCount += width
        while bitCount >= 5: out += [ (acc >> (bitCount-5)) mod 32 ]; bitCount -= 5
 2  if bitCount > 0: out += [ (acc << (5-bitCount)) mod 32 ]     # 末组补 0
 3  return out
base32(groups) = concat(BASE32_ALPHABET[g] for g in groups)
checksum32(groups) = (Σ_{i=0}^{n-1} groups[i] × (i+1)) mod 32     # 位置权，纯整数
```

- **固定字段序**：`ver(3b) → setId(2b) → lineId(1b) → ord(25b) → vseed(32b) → tag(20b)` = 83 bit → 17 组（末组补 0）；`checksum` 另 1 字符 → **17 + 1 = 18 字符**（v0.1 精确值，附录 C-1 登记）。
- `ord` 25 bit 可容 `22,132,781`（最大枚举集 − 1）✓。

### 5.2 `checkS12Invariants(state)`（CI 用，纯只读）

```
checkS12Invariants(state) → violations[]:
 0  recentLineCodes.length <= 8 && recentRunCodes.length <= 8 && events.length <= 64
 1  for c in all codes: c 只含 BASE32_ALPHABET 且 length == CODE_LEN   # A02
 2  S12 源码无 mix32 / canonicalBytes / virtualSeedFor 的函数体        # A11 / I3
 3  LineShareCode schema 无 spellName / tier / mainState / recipe       # A04
 4  newRunSeed(·) != 0 恒成立；runSeed 三处同值（R1）                   # A06 / A12
```

### 5.3 文件落点建议（**只建议，不强制**）

| 项 | 建议路径 |
|---|---|
| 实现 | `res://src/meta/share_code_s12.gd`（`encodeLine` / `decodeLine` / `encodeRun` / `decodeRun` / `packBits` / `checksum32`）、`res://src/meta/seed_s12.gd`（`newRunSeed` / `daySeedOf`） |
| 只读依赖 | `res://src/combat/void_chaos_s8.gd`（`virtualSeedFor` / `mix32`）、`res://src/tools/balance/canonical_s14.gd`（`canonicalBytes` / `ordinalOf` / `tokensOf`） |
| 码历史 | `res://user/seed_history.json`（**由 S13 写**；S12 只给 schema） |

---

## 6. 边界与不变量（B-01..B-20）

| # | 边界 | 期望 |
|---|---|---|
| **B-01** | 码含 `I/O/0/1` 或其他非字母表字符 | `CODE_BAD_CHAR`，no-op + 事件 |
| **B-02** | 码长不等于 `CODE_LEN` | `CODE_BAD_LENGTH` |
| **B-03** | 校验位不符 | `CODE_BAD_CHECKSUM`（不猜码、不纠错） |
| **B-04** | `ver != 1` | `CODE_VERSION_UNKNOWN` |
| **B-05** | `setId > 3` | `CODE_SET_UNKNOWN` |
| **B-06** | `ord >= setSize(setId)` | `CODE_ORDINAL_OUT_OF_RANGE` |
| **B-07** | 码的 `anchorsTag` 与当前不同 | `ANCHORS_TAG_MISMATCH`，**仍可导入**（只标注） |
| **B-08** | `vseed != virtualSeedFor(runSeed, lineId)` | `S12_NOTE VSEED_MISMATCH`，**仍导入线**，虚性浮动不可复现 |
| **B-09** | `runSeed == 0`（夹具） | `virtualSeedFor = 0` → 中性 1000；`newRunSeed` 永不返回 0 |
| **B-10** | 三处 `runSeed` 不一致 | `SEED_MISMATCH`（只记；S10 已定 `BEGIN_RUN_REJECTED`） |
| **B-11** | 同码 + 同 `runSeed` 两次导入 | `tokens` / `virtualSeed` 逐值相等（A01） |
| **B-12** | 同码 + 不同 `runSeed` | `tokens` 相等；`virtualSeed` 按新 seed 由 S8 派生；线不变 |
| **B-13** | `RunShareCode` 当作 `LineShareCode` 解码 | 长度 / 校验不符 → `CODE_BAD_CHECKSUM` 或 `CODE_BAD_LENGTH`（不混用） |
| **B-14** | `dayKey` 为空 | `hasDay = 0`，不算每日种子；不读墙钟补日期 |
| **B-15** | `recentLineCodes` 超 8 / `events` 超 64 | 环形丢最旧；不影响编解码 |
| **B-16** | 导入后调用 `resolveRatio` | **S12 不调**；由工程填 `ctx.virtualSeed` 后调（S8 §4.6.1 注） |
| **B-17** | `scope = MVP` | 无篆码 UI；`Settlement.shareCode = null`；`runSeed` 仍可夹具 0 |
| **B-18** | 码里出现 `spellName` / `tier` / `recipe` | 构建期 lint fail（A04 / I5） |
| **B-19** | 锚点版本升级后读旧码 | 标注不拒绝；**不静默套用旧 `vseed` 算新数值** |
| **B-20** | 与 S11 / S13 / S14 交互 | 只读 / 只给字段清单 / 只发事件，不写其状态 |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 不成立时 |
|---|---|---|
| **S8 v0.2** | `virtualSeedFor(runSeed, lineId)` / `voidSeed{A,B}` / `mix32`（**借** `daySeedOf`） | `0` = 中性；不等 → `VSEED_MISMATCH` |
| **S14 v0.2** | `canonicalBytes` / 4 套枚举集规模 / `ordinalOf` / `tokensOf` / `anchorsVersionHash` | ordinal 越界 → `CODE_ORDINAL_OUT_OF_RANGE`；hash 不算，只读 |
| **S1 v0.3 / S4 v0.3** | `attrIdx` / `modifierIdx` 目录序（经 S14 canonicalBytes） | S12 不读目录本身 |
| **S10 v0.1** | `Settlement.shareCode` 槽位 / `runSeed` / `scope` / `roomSeqEnd` | 槽位由 S12 填（V1），**不改 S10 结构** |
| **S11 v0.1** | `engravedFormId` / 已发现集合（只读上下文，**不入码**） | 附录 C-7 已裁定 |
| **工程** | uint32 熵源 / `dayKey` / `now` / 剪贴板文本 | 不读墙钟、不读 `rand` |
| **S13** | `SeedHistory` 落盘（S12 给 schema） | 不定义存档格式 |

### 7.2 输出（给谁）

| 给谁 | 给什么 | 形式 |
|---|---|---|
| **S6 / 工程 UI** | `CODE_IMPORTED{tokens, lineId, virtualSeed}` / `LineShareCode.code` / `RunShareCode.code` / `S12_KEY_SET` 12 键 | 只读结构 + 事件 |
| **S10** | `Settlement.shareCode` 的**值**（V1；MVP `null`） | 字符串槽位（不改结构） |
| **S13** | `SeedHistory` 可序列化字段清单 / `anchorsVersionHash` 入档上下文 | 字段清单 |
| **S14** | `anchorsTag` 只读比对（不回写） | 事件 |
| **工程** | `S12Evt` 8 类 / `DecodeError` 6 类 | 事件队列 |

### 7.3 不变量（I1–I12）

| # | 不变量 | 可测 |
|---|---|---|
| **I1** | **只读上游**：不写 S1–S11 / S14 任何状态；运行前后其 `.tres` 与源码 `sha256` 不变 | A11 |
| **I2** | **全整数 / 无浮点 / 无 `rand`**；`packBits` / `checksum32` 纯整数；同输入两次跑逐值相等 | A14 |
| **I3** | **单源**：S12 源码无 `mix32` / `canonicalBytes` / `virtualSeedFor` / 枚举集的函数体 | A11 / A14 |
| **I4** | **顺序保留**：`ordinal` 来自含爻位顺序的 `(len, ordinal)` 全序，不是属性 multiset | A03 |
| **I5** | **码是线不是答案**：`LineShareCode` schema 无 `spellName` / `tier` / `mainState` / `recipe` | A04 |
| **I6** | **短串 + 校验**：base32（去易混字符）+ 1 位 `checksum32`；码长固定 `CODE_LEN` | A02 |
| **I7** | **6 类拒绝**：非法码 no-op + `CODE_REJECTED`，不崩、不猜码 | A09 |
| **I8** | **`runSeed` 三处同值**：`newRunSeed != 0`；`0` 只表中性 | A06 / A12 |
| **I9** | **虚性种子只读**：`vseed` = S8 `virtualSeedFor` 结果，S12 不派生 | A06 / A11 |
| **I10** | **锚点标记**：4 字符 tag，换版标注不拒绝、不静默套用 | A05 / A13 |
| **I11** | **键集自持**：`S12_KEY_SET` 12 键（`template.code.*`）、与上游键集不相交 | A10 |
| **I12** | **S13 边界**：只给 `SeedHistory` 字段清单，不写存档 / 不上报成就 | A11 |

### 7.4 性能 / 确定性

| 项 | 规则 |
|---|---|
| 帧预算 | `encodeLine` / `decodeLine` ≤ `CODE_BUDGET_US`（提案 100 µs / 次，`[占位·待工程实测]`）；非逐帧路径（只在复制 / 导入时） |
| 确定性输入 | 只依赖 `(tokens / code, lineId, runSeed, setId, anchorsVersionHash)`；**不读墙钟、不读随机数** |
| 顺序 | `packBits` 字段序固定（§5.1）；`ordinalOf` 用 S14 全序；`S12Evt` 按入列序 |
| 整数安全 | 83 bit 位打包用 `uint64` 累加器分片（每 5 bit 出组即清），**不用浮点**；`ord < 2^25`、`vseed < 2^32` |
| 幂等 | `decodeLine` 同码逐值相等；`SeedHistory` 环形丢最旧 |

---

## 8. 验收

### 8.1 断言（S12-A01..A15）

| # | 断言 | 类型 | 期望 |
|---|---|---|---|
| **S12-A01** | **完整可复现**：`decode(encode(tokens, A, seed, 3))` → `tokens` 逐值相等、`virtualSeed` = `S8.virtualSeedFor(seed, A)`；同码同 seed 两次跑 byte-equal | 夹具重放 | 相等 |
| **S12-A02** | **短串与校验**：码只含 `BASE32_ALPHABET`、`length == CODE_LEN(18)`、末位 `checksum32` 相符；单字符篡改 → `CODE_BAD_CHECKSUM` | lint + 运行期 | 18 / 1 条 |
| **S12-A03** | **顺序保留**：`[木2][水2]` 与 `[水2][木2]` 的 `ordinal` 不同（来自 `canonicalBytes` 爻位序），两码不同 | 运行期 | 2 码 |
| **S12-A04** | **不泄露配方**：`LineShareCode` schema 与源码无 `spellName` / `tier` / `mainState` / `recipe` / 权重序列明文字段 | CI lint | 0 命中 |
| **S12-A05** | **4 套集合**：`setId 0..3` 逐套 `setSize` = 1,224,561 / 7,544,865 / 11,102,666 / 22,132,782；`ord == setSize` → `CODE_ORDINAL_OUT_OF_RANGE` | 运行期 | 4 / 4 |
| **S12-A06** | **虚性种子只读**：`vseed` 恒等于 S8 `virtualSeedFor` 结果；`runSeed = 0` → `vseed = 0`（中性 1000）；换 `runSeed` 不改 `tokens` | 运行期 | 逐值 |
| **S12-A07** | **每日种子**：`daySeedOf(dayKey)` 同 key 恒等、不同 key 不同；`encodeRun` / `decodeRun` 往返 `runSeed` / `scope` / `dayKey` 相等 | 运行期 | 相等 |
| **S12-A08** | **局级码不混**：`RunShareCode` 当 `LineShareCode` 解 → `CODE_BAD_LENGTH` 或 `CODE_BAD_CHECKSUM`；`Settlement.shareCode` 槽位 V1 填值 / MVP `null` | 运行期 | 拒绝 |
| **S12-A09** | **6 类拒绝**：`CODE_BAD_CHAR` / `BAD_LENGTH` / `BAD_CHECKSUM` / `ORDINAL_OUT_OF_RANGE` / `SET_UNKNOWN` / `VERSION_UNKNOWN` 各恰 1 条 `CODE_REJECTED`，无崩溃 | 运行期 | 6 / 6 |
| **S12-A10** | **文本 lint**：`S12_KEY_SET` 12 键、与上游键集不相交、串内无 0–9 字面量、zh ≤16 字 / en ≤40 字符；成功 / 失败双编码 | CI lint | 0 告警 |
| **S12-A11** | **单源 / 只读上游**：S12 源码无 `mix32` / `canonicalBytes` / `virtualSeedFor` 函数体；S1–S11 / S14 / ART-001 的 `.tres` 与源码 `sha256` 前后相等 | CI lint + 哈希 | 0 变更 |
| **S12-A12** | **`runSeed` 三处同值**：`newRunSeed` 永不返回 0；三处填值相等；差异 → `SEED_MISMATCH`（只记） | 运行期 | 3 / 3 |
| **S12-A13** | **锚点标记**：`anchorsTag` = `anchorsVersionHash` 前 20 bit 的 base32（4 字符）；换版 → `ANCHORS_TAG_MISMATCH` 且**仍可导入**；S12 不算 sha256 | 运行期 | 4 字符 |
| **S12-A14** | **确定性**：同 `(code, runSeed, anchorsVersionHash)` 两次 `decode` → 逐值相等；无浮点、无 `rand`；`packBits` 全整数 | 夹具重放 | 相等 |
| **S12-A15** | **导入边界**：`applyDecodedLine` 只发 `CODE_IMPORTED`、不调 `resolveRatio`、不写 `LineState`；`VSEED_MISMATCH` 仍导入线 | 运行期 | 0 越界 |

### 8.2 用例（P01–P16）

| # | 场景 | 关键值 / 期望 |
|---|---|---|
| **P01** | `encodeLine([木2][水2][金1], A, 20261223, 3)` | `ord` 由 S14 全序给；`vseed = virtualSeedFor(20261223, A) = 2287170060`（S8 §4.6.1 夹具）；码 18 字符 |
| **P02** | 同线换 `lineId = B` | `vseed = 4038475290`（`0xF0B63E1A`）；码不同、`tokens` 相同 |
| **P03** | 顺序敏感 | `[木2][水2]` vs `[水2][木2]` → 两个 `ordinal`、两个码（A03） |
| **P04** | 单字符篡改 | `CODE_BAD_CHECKSUM`，`CODE_REJECTED{code, reason}`，无崩溃 |
| **P05** | 非字母表字符 `O` / `0` / `I` | `CODE_BAD_CHAR` |
| **P06** | `ord` 越界 | `setId=0` 且 `ord=1,224,561` → `CODE_ORDINAL_OUT_OF_RANGE` |
| **P07** | `setId=4` / `ver=2` | `CODE_SET_UNKNOWN` / `CODE_VERSION_UNKNOWN` |
| **P08** | `runSeed=0` 夹具 | `virtualSeedFor(0,A)=0` → `vseed=0`；导入后 `virtualFactorPpm` 恒 1000 |
| **P09** | 换 seed 导入 | 同码 + `runSeed=7` → `tokens` 不变、`virtualSeedFor(7,A)` 新值、`VSEED_MISMATCH` 1 条 |
| **P10** | 三处同值 | `beginRun` 前 S8 / S9 / S10 三处 `runSeed` 相等；人为改一处 → `SEED_MISMATCH` |
| **P11** | 每日种子 | `dayKey="20261224"` → `daySeedOf` 恒定；`encodeRun` 往返 `runSeed` / `scope` / `dayKey` 相等 |
| **P12** | 局级码误当线码 | `decodeLine(runCode)` → `CODE_BAD_LENGTH`（或校验失败），不混用 |
| **P13** | 锚点换版 | `anchorsTag` 变 → `ANCHORS_TAG_MISMATCH`，`decode.ok == true`，只标注不静默套用 |
| **P14** | 不泄露配方 | 码字段逐项检查：只有 ver / setId / lineId / ord / vseed / tag / checksum；无 `spellName` / `tier` |
| **P15** | 导入边界 | `applyDecodedLine` 后 `resolveRatio` 调用计数 0（S12 不调）；工程填 `ctx.virtualSeed` 后再调 |
| **P16** | MVP / 环形 | `scope=MVP` → `Settlement.shareCode = null`、无篆码 UI；`recentLineCodes` 9 条 → 剩 8 |

### 8.3 占位清单（交 S14 锚点表 / 试玩标定 / 工程实测）

| # | 占位 | 值 | 归属 |
|---|---|---|---|
| 1 | `CODE_TARGET_LEN` | 8–12 字符 | CN-002 §9.5；**实测 18 字符 → 附录 C-1** |
| 2 | `CODE_BUDGET_US` | 100 µs | 工程实测 |
| 3 | `CHECKSUM_MOD` / 位置权 | 32 / `(i+1)` | 工程（可换更强检错，需重跑 A02） |
| 4 | `ANCHORS_TAG_CHARS` | 4 | 工程 |
| 5 | `daySeedOf` 的 `dayKey` 规范化字节流 | `[占位]` | S14 canonicalBytes 口径 / 工程 |
| 6 | `SEED_HISTORY_CAP` | 8 / 64 | 工程 |
| 7 | `BASE32_ALPHABET` 是否需本地化 | 去 `I/O/0/1` 固定 | 工程 / 可访问性 |
| 8 | 是否带已发现集合入码 | **不带**（S11 附录 C-7 已裁） | S12（已决，非占位） |

### 8.4 覆盖自查

① 八节（§1–§8）+ 附录 A–D 齐全；② 头部信息表含 GDD-S12 / 系统编号 / 版本 / 上游（CN-002 v2.5 + S8 v0.2 / S14 v0.2 / S10 v0.1 / S11 v0.1 / 索引 v1.4 / AR-003）/ 依赖·被依赖 / 题材口径「织法」/ 双语 / Standard / Steam Deck 1280×800；③ **15 断言 + 16 用例 + 20 边界 + 12 不变量**；④ 编解码往返 / 4 套枚举集 / 25-bit ordinal 逐值可算（P01–P07）；⑤ **未改上游**：CN-002 v2.5 / S1–S11 / S14 v0.2 / ART-001 v0.9 未动（8 条缺口只登记 → 附录 C）；⑥ **单源**：无第二份 `mix32` / `canonicalBytes` / `virtualSeedFor` / 枚举集；⑦ `S12_KEY_SET` 12 键自持、与上游键集不相交；⑧ 全整数 / 无 `rand` / 幂等；⑨ **S13 / S11 / S14 边界**：只给字段清单 / 只读上下文 / 只读锚点，不定义存档、图鉴、平衡数值语义。

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.1** | 2026-12-24 | **首版**：§1 职责边界（拥有 7 项 / 不拥有 11 项 / 入参 R1–R3 / 四句分工）· §2 目标与体验（P1–P6 / G1–G8 / MVP·1.0·愿景 / 口径与禁用词）· §3 数据契约（`LineShareCode` / `RunShareCode`·`SeedHistory` / 4 枚举 / 常量表 / `S12Evt` 8 类）· §4 规则（`runSeed` 生成与传递 / **`encodeLine`·`decodeLine` 核心** / `encodeRun`·`decodeRun` / `anchorsTag` 与锚点换版 / 导入与复现 / 与 S11·S13·S14 边界）· §5 算法（`packBits`·`base32` / `checkS12Invariants` / 文件落点）· §6 边界 B-01..B-20 · §7 接口（输入 / 输出 / I1–I12 / 性能与确定性）· §8 验收（**15 断言 S12-A01..A15 + 16 用例 P01–P16 + 8 占位 + 覆盖自查**）· 附录 B（CN-002 对照 + 决策 D-1..D-9）· 附录 C 缺口 C-1..C-8 · 附录 D `S12_KEY_SET` 12 键。**落版注**：波 3 原派 design-strategist，该成员遇 429 频率限制（重置 2026-12-24 21:30:57）失败；**本文件由主理人按既定任务卡与上游落盘版本代笔完成**，未虚构成员评审结论；**关闭上游缺口** S10 附录 C-6（`shareCode` 格式）、S11 附录 C-7（已发现集合是否入码） |

---

## 附录 B · 上游对照与 GDD 内决策

### B.1 CN-002 v2.5 对照（10 行）

| CN-002 | S12 落点 |
|---|---|
| §9.5 一条线完整可复现编码 = 爻符 id 序列 + 顺序 + 虚性种子 | §4.2 `encodeLine`（`ordinal` 保序 + `vseed`） |
| §9.5 base32 约 8–12 字符 `[占位]` | §3.4 `CODE_TARGET_LEN` / 实测 18 字符 → 附录 C-1 |
| §9.5 分享构筑 / 社区晒盘 / 每日种子挑战 | §2.3 / §4.3 `RunShareCode` |
| §9.5 **不泄露配方**（码是线不是答案） | §4.2 / A04 / I5 |
| §9.5 同 run seed 下虚性可复现 | §4.1 / §4.5 / A06 |
| §4.4 虚·反数值 / 护栏 | §4.1 `0` = 中性 1000 |
| §3.2 单局循环 / §13.1 MVP | §2.3 MVP 不做篆码 UI |
| §16.1 S12 行（P1 / 依赖 S11 / 下游 S13） | 头部 / §1.2 / §7.2 |
| §16.1 依赖图 `S11 → S12 → S13` | §4.6 / §7.2 |

### B.2 GDD 内决策（D-1..D-9，**不动上游**）

| # | 决策 | 理由 |
|---|---|---|
| **D-1** | **用 `ordinal` 编码，不直接编码 `canonicalBytes`** | S14 §4.2 已有 4 套枚举集与 `(len, ordinal)` 全序；直接编码字节流会达 78+ 字符，且等于自建第二份枚举（违 R3 / I3） |
| **D-2** | **码是单线，整局另用 `RunShareCode`** | CN-002 §9.5 明说「一条线」；两者混用会让码长失控且语义不清（B-13） |
| **D-3** | **`mix32` / `canonicalBytes` / `virtualSeedFor` 全部只读借上游** | S8 §7.2 / S14 §7.2 / S8 附录 C-8 已关闭 |
| **D-4** | **码里不带已发现集合 / 铭刻**（关闭 S11 附录 C-7） | 码是「线」不是「玩家进度」；带进度会变长且泄露元进度 |
| **D-5** | **base32 去 `I/O/0/1`** | 可访问性：减少手工抄码的易混字符（Standard 起步） |
| **D-6** | **1 位 `checksum32` 作检错，不作密码学完整性** | 短码够用；完整性由 S13 存档的全哈希承担（§4.4） |
| **D-7** | **锚点换版「标注不拒绝」** | 旧码仍可导入看线；只是实战数值可能不同（不静默套用） |
| **D-8** | **`vseed` 与当前 `runSeed` 不符仍导入线** | 线本身可复现，只有虚性浮动不可复现（P4 / A06） |
| **D-9** | **`Settlement.shareCode` 槽位由 S12 填值，结构不改 S10** | 关闭 S10 附录 C-6；S10 §3.7 只留槽位 |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 发现 | 位置 | 影响 | S12 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | **码长与 CN-002「约 8–12 字符」的张力**：v0.1 `packBits` 83 bit + 1 校验 = **18 字符**；直接编码 `canonicalBytes` 更会达 78+ 字符 | CN-002 §9.5；§4.2 / §5.1 | 上游短串目标是 `[占位]`，不是硬规则 | 采用 `ordinal` 方案（D-1）已把长度压到 18；**登记为 8–12 未达**，改码制（如去掉 tag / 用变长）或改上游目标值需用户 / 试玩裁定；**不改 CN-002** | **用户 / S14 锚点 / 试玩标定** |
| **C-2** | `ordinalOf` / `tokensOf` 是否为 S14 现成接口 | S14 §4.2 / §5.2 只写「规范化字节流 + 摘要」与 `(len, ordinal)` 全序，未列这两个纯函数名 | S12 §4.2 第 1 / 6 步需要只读反查 | 按 S14 现有全序推导、标 `[占位·待 S14 补接口名]`；**S12 不实现枚举生成** | S14 / 工程 |
| **C-3** | `anchorsTag` 取前 20 bit 的截断方式未在上游定义 | S14 §3.5 `anchorsVersionHash` hex64；§3.2 | 不同截断 → 同码不同 tag | S12 自定 4 字符 base32 标记（D-6 / §4.4），**只作标记不作校验**；登记 | 工程 |
| **C-4** | `daySeedOf(dayKey)` 的规范化字节流未定 | §4.3 / §8.3 第 5 项 | 每日种子可能与社区不一致 | 借 S14 `canonicalBytes` 口径 + S8 `mix32`；`dayKey` 由工程给、不读墙钟；标 `[占位]` | S14 / 工程 |
| **C-5** | `checksum32` 的位置权检错强度 | §5.1 | 不能查所有换位错 | 1 字符检错、不作完整性；更强检错需重跑 A02，交工程实测 | 工程 |
| **C-6** | `Settlement.shareCode` 在 S10 是 `String \| null` 槽位 | S10 §3.7 / 附录 C-6（**本版已关闭**） | 需明确填值时机 | **D-9**：V1 由 S12 在 `RUN_END` 后填 `LineShareCode.code`（或 `RunShareCode.code`），MVP 恒 `null`；不改 S10 结构 | S12（已决） |
| **C-7** | S11 已发现集合是否入码 | S11 附录 C-7（**本版已关闭**） | 码长 / 泄露元进度 | **D-4**：不带；S11 只提供只读上下文 | S12（已决） |
| **C-8** | 篆码与成就 / 榜单的联动 | CN-002 §9.5 社区晒盘；S13 未写 | 1.0 才用 | S12 只给 `SeedHistory` 字段清单；成就 / 云榜归 S13 | **S13** |

> **不阻塞项**：C-1 需用户 / 试玩裁定（**唯一可能改上游数值的项**）；C-2~C-5 归 S14 / 工程只读核对或实测；C-6 / C-7 本版已裁；C-8 归 S13。**S12 不据此改任何上游文件**。

---

## 附录 D · S12 自持文本键（`S12_KEY_SET`，12 键 × zh / en）

| `textKey` | args | zh | en | 用途 / 何时出现 |
|---|---|---|---|---|
| `template.code.copy` | — | `复制篆码` | `Copy Code` | 复制按钮 |
| `template.code.copied` | — | `已复制` | `Copied` | `CODE_ENCODED` 后（双编码） |
| `template.code.paste` | — | `粘贴导入` | `Paste to Import` | 导入入口 |
| `template.code.imported` | — | `已导入` | `Imported` | `CODE_IMPORTED` |
| `template.code.badchar` | — | `码含无效字` | `Invalid Character` | `CODE_BAD_CHAR` |
| `template.code.badlen` | — | `码长不符` | `Wrong Length` | `CODE_BAD_LENGTH` |
| `template.code.badsum` | — | `校验不符` | `Checksum Failed` | `CODE_BAD_CHECKSUM` |
| `template.code.badord` | — | `序号越界` | `Ordinal Out of Range` | `CODE_ORDINAL_OUT_OF_RANGE` |
| `template.code.badset` | — | `未知集合` | `Unknown Set` | `CODE_SET_UNKNOWN` |
| `template.code.badver` | — | `版本不明` | `Unknown Version` | `CODE_VERSION_UNKNOWN` |
| `template.code.anchorchanged` | — | `锚点已换版` | `Anchors Changed` | `ANCHORS_TAG_MISMATCH` |
| `template.code.daily` | 0 `name` | `每日种子 · {0}` | `Daily Seed · {0}` | 每日种子挑战 |

> 键名文法同 S5/S6/S7/S8/S9/S10/S11（`template.<组>.<码>`）；**`组 = code` 专属 S12**，与 `S5_KEY_SET` 22 / `S6_KEY_SET` 14 / `S7_KEY_SET` 8 / `S8_KEY_SET` 4 / `S9_KEY_SET` 19 / `S10_KEY_SET` 12 / `S11_KEY_SET` 16 / `S14_KEY_SET` ∅ **均不相交**（注意与 S11 的 `组 = codex` 不同）。
> **不重建**：图鉴文案（S11 `template.codex.*`）、层房进度（S10 `template.run.*`）、编辑器错误（S6 `template.err.*`）。
> 串内**无 0–9 字面量**（数字走 `{0}` / args）；zh ≤16 字 / en ≤40 字符、英文宽度预留 ×1.35；成功 / 失败用**文字 + 形码**双编码，不只靠红绿。
