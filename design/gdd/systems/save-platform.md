# 《织咒》GDD-S13 存档与平台（Save & Platform）

| 字段 | 内容 |
|---|---|
| 文档编号 | **GDD-S13** |
| 系统编号 | **S13**（照 CN-002 §16.1） |
| 版本 | **v0.1**（波 3 第 3 份 · 首版；**S13 是「局外状态怎么被安全留下」的唯一规格**——拥有 **① 存档信封 `SaveEnvelope` 与 schema**、**② 本地原子写 / 双槽 / 损坏回退**、**③ 云存档冲突处理**、**④ 成就（Steam）只读联动**、**⑤ 三份上游快照的字段清单**（S10 `RunStructureState` / S11 `CodexState` / S12 `SeedHistory`）、**⑥ 迁移与版本兼容**、**⑦ `anchorsVersionHash` 入档 / 复现上下文**、**⑧ 与 S11 / S12 / S14 的接口**；`S13_KEY_SET` 12 键（附录 D）） |
| 变更记录 | 见 **附录 A**（v0.1 首版） |
| 上游 | **CN-002 v2.5**（§3.3 局外循环 / §9.4 秘传 / §9.5 篆码与种子「社区晒盘」 / §13.1 MVP / §16.1 **S13 行**（本地/云存档、成就、Steam 集成｜**P1**｜依赖 S11, S12｜下游 —））；**GDD-S11 v0.1**（§3.1 `CodexState` 全字段 / §4.6「S11 只给可序列化字段清单，不写文件、不做云同步、不上报成就」/ 附录 C-6「`CodexState` 存档 schema 迁移 → **S13**」/ 附录 C-8「篆码与成就 / 榜单联动 → **S13**」）；**GDD-S12 v0.1**（§3.2 `SeedHistory` 全字段 / §4.6「S12 只给 `SeedHistory` 字段清单，不写存档、不做云同步、不上报成就」/ 附录 C-8 / §7.2 输出给 S13「`SeedHistory` 可序列化字段清单 / `anchorsVersionHash` 入档上下文」）；**GDD-S10 v0.1**（§3.1 `RunStructureState` 全字段 / §7.2「**S13**：存档快照 = `RunStructureState` 可序列化字段清单（`events` 不序列化、`pendingDrop` 序列化 `DropResult`）」/ §4.7「**S10 不写存档、不写成就**」/ §3.7 `Settlement` 24 字段以内 / `anchorsVersionHash`）；**GDD-S14 v0.2**（§3.5 / §4.4 `anchorsVersionHash = sha256(canonicalBytes(AnchorTable 去本字段))` hex64 / §7.2「**S12 / S13** `anchorsVersionHash` 入档 / 复现」/ `HASH_ALGO sha256` / B-02 `FAIL(HASH_MISMATCH)` / `--release` 门）；**GDD-S8 v0.2**（§7.2 输出「**S12 / S13**：`voidSeed{A,B}` / `virtualSeedFor`」/ `RunState` 可序列化字段）、**GDD-S9 v0.1**（§7.2「**S12 / S13**：`EnemyDirectorState` 可序列化字段清单 = §3.2 全字段（`pool` 只序列化 `alive` 槽、`events` 不序列化、`pendingGroups` 序列化 `{enemyId, count, atMs, isElite, source}`）」）；**GDD-S1 v0.3 / S5 v0.3 / S6 v0.2 / ART-001 v0.9**（只读，存档不写其 `.tres`）；**本索引 v1.4**（§2 S13 行「待写」、§4.2 波 3、§9.1「之后：S11 → S12 → S13」、§9.4 各份附录 C 归 S13 项）；**AR-003 v0.1**（§5 遗留：Phase 3 正式引擎架构 ADR / 工程 Spike） |
| 依赖 | **S10**（`RunStructureState` 字段清单）、**S11**（`CodexState` 字段清单）、**S12**（`SeedHistory` 字段清单）、**S9**（`EnemyDirectorState` 字段清单）、**S8**（`RunState` 字段清单）、**S14**（`anchorsVersionHash` 只读）、**工程 / 平台**（文件系统、云存档 API、Steam 成就 API） |
| 被依赖 | **S11 / S12**（存档读回后的状态恢复）、**S6 / 工程**（开局加载）、**CI / 复现**（`anchorsVersionHash` 入档）、**社区榜单（愿景）**（只读复现输入） |
| 作者 / 日期 | 主理人代笔（原派 design-strategist，429 频率限制未重置）/ 2026-12-24 |
| 状态 | 首版 **v0.1**（**主理人代笔落盘**，见附录 A 注），待 engineering-lead 可实现性评审、用户审阅；**P1**（MVP 只做最小本地存档，云 / Steam 成就 1.0） |
| 数值约定 | 槽数、上限、超时、成就数等均为**概念期占位值**，标 `[占位]`；**规则本身（谁写、何时写、冲突怎么判、损坏怎么退）是定稿内容** |
| 主题口径 | **「织法」**：存档 = 把织到一半的经纬卷起收好、云存档 = 两处织机对账；**建筑 / 地点专名不进任何键 / 存档字段 / 断言名 / 报告字段**（GDD-S5 §2.4 `BANNED_TERMS`） |
| 语言 | **中英双语**（`textKey` + zh + en）；zh ≤16 字 / en ≤40 字符，英文宽度预留 ×1.35、2 行、12/24/40 字符 |
| 可访问性 | **Standard 起步**：保存成功 / 失败 / 云冲突用**文字 + 形码**双编码（不只靠色块）；冲突需玩家明确选择，不静默覆盖；离线可用不阻断游玩 |
| 最低规格 | **Steam Deck 1280×800**；存档提示 UI 沿用 ART-001 v0.9 §5.1 字号下限（20/16/14 px），不引入新下限 |

> **怎么读这份 GDD**：S10 说「一局里有什么」，S11 说「局外册子有什么」，S12 说「码与种子有什么」，**S13 说「这三份东西怎么被写进磁盘、读回来、在两台机器之间对账」**。S13 **不定义任何游戏状态的内容**（字段清单全由上游给）、**不做判定**（档位 / 初现 / 编码全归 S2 / S11 / S12）、**不改锚点**（S14 只读）、**不定义解锁规则**（成就只联动 S11 的 `secrets[]` / `entries[].seen`）。只做五件事：**① 定 `SaveEnvelope` 与 schema**；**② 原子写 / 双槽 / 校验 / 损坏回退**；**③ 云存档冲突处理（不静默覆盖）**；**④ 成就只读联动**；**⑤ `anchorsVersionHash` 入档与迁移**。发现上游口径问题只登记（附录 C），不擅改。

---

## 1. 职责边界

### 1.1 S13 拥有什么

| # | 拥有 | 一句话 |
|---|---|---|
| 1 | `SaveEnvelope` | 存档信封：版本 / schema 哈希 / 锚点指纹 / 载荷 / 校验和 / 时刻 / 局序号 |
| 2 | 本地写 | 原子写（tmp → rename）、双槽轮转、校验、损坏回退 |
| 3 | 云存档 | 上传 / 下载 / **冲突检测与玩家选择**（不静默覆盖） |
| 4 | 成就 | Steam 成就 ID 映射 + 只读联动（**不定义解锁规则**） |
| 5 | 快照清单 | 三份（+ 两份运行态）上游可序列化字段清单的**编排与加载顺序** |
| 6 | 迁移 | `schemaVersion` 升级 / 未知版本回退 / 不接受静默丢字段 |
| 7 | `S13_KEY_SET` | 12 键自持玩家文本（附录 D） |

### 1.2 S13 不拥有什么

| 不拥有 | 归谁 | 依据 |
|---|---|---|
| `RunStructureState` 字段定义 / `Settlement` 结构 | S10 v0.1 §3.1 / §3.7 | S10 §7.2 只给「可序列化字段清单」 |
| `CodexState` 字段定义 / 初现 / 铭刻 / 秘传语义 | S11 v0.1 §3.1 / §4 | S11 §4.6「S11 只给字段清单，不写文件」 |
| `SeedHistory` 字段定义 / 篆码编码 | S12 v0.1 §3.2 / §4.2 | S12 §4.6「S12 只给字段清单」 |
| `EnemyDirectorState` / `RunState` 字段定义 | S9 v0.1 §3.2 / S8 v0.2 §3.1 | S9 §7.2 / S8 §7.2 给字段清单 |
| `anchorsVersionHash` 的计算 | S14 v0.2 §3.5 | = `sha256(canonicalBytes(AnchorTable 去本字段))`；**S13 只读入档** |
| 成就的**解锁条件** | S11 `secrets[]` / `entries[].seen` | CN-002 §9.4 / S11 §4.5；S13 只读联动 |
| 档位 / 席位 / 法相名 / 判定 | S2 v0.5 | 索引 §5.1–§5.4 |
| 图标 / 画法 / 色票 | ART-001 v0.9 | 存档不写 `.tres` |
| 云服务商 / Steam SDK 具体调用 | 工程 / Phase 3 ADR | 本文只给契约与错误分类 |
| 存档**加密 / 防作弊** | 愿景（`[占位]`） | P1 范围外；`checksum` 只作完整性，不作防篡改 |

### 1.3 入参三对（R1–R3）

| # | 对子 | 口径 |
|---|---|---|
| **R1** | `SaveEnvelope.anchorsVersionHash` 与 S14 `anchorsVersionHash` | 只读快照（同 S11 R2 / S12 R3）；不一致 → `SAVE_ANCHORS_CHANGED`（标注、不自动改档、不重算历史） |
| **R2** | `schemaHash` 与上游字段清单 | `schemaHash = sha256(canonicalBytes(字段清单名 + 版本))`；**只作字段集合指纹**，不含玩法数值；不一致 → `SAVE_SCHEMA_MISMATCH`（走迁移或回退，不静默丢字段） |
| **R3** | `payload` 三份快照与上游 `now` | 载荷只由 S10 / S11 / S12（+ S9 / S8 运行态）字段清单拼装；`savedAtMs` / `dayKey` 由工程给，**S13 不读墙钟**；`runSeq` 单调递增由工程维护 |

> **红线**：S13 不得实现第二份 `canonicalBytes`、第二份 `sha256` 业务口径、第二份字段清单，**也不得替 S11 判初现 / 替 S12 编码 / 替 S14 算锚点**。

### 1.4 与 S10 / S11 / S12 / S14 的分工（四句钉死）

1. **S10 → S13**：给 `RunStructureState` 可序列化字段清单（`events` 不序列化、`pendingDrop` 序列化 `DropResult`）；**S10 不写存档**（S10 §4.7）。
2. **S11 → S13**：给 `CodexState` 字段清单（`events` 不序列化）；**S11 不写文件、不上报成就**（S11 §4.6 / 附录 C-6·C-8）。
3. **S12 → S13**：给 `SeedHistory` 字段清单 + `anchorsVersionHash` 入档上下文；**S12 不写存档**（S12 §4.6）。
4. **S14 → S13**：给 `anchorsVersionHash` 只读值；**S13 只读入档**（S14 §7.2 / B-02）。

---

## 2. 目标与体验映射

### 2.1 支柱对照（CN-002 §2 的 P1–P6）

| 支柱 | S13 怎么承担 | 验证 |
|---|---|---|
| **P1 比例即法** | 存档只存「线 / 状态」，不存配方答案；读回仍由 S2 现判 | A04 / A11 |
| **P2 顺序不是装饰** | 载荷按上游字段清单原序拼装，不改序、不排序 | A03 / I4 |
| **P3 深度来自规则交互** | 三份快照 + 两份运行态由一次 `save()` 编排，加载按固定序 | A05 |
| **P4 强必有代价** | 云冲突必须玩家选，不静默覆盖；损坏回退到较旧有效槽 | A07 / A08 |
| **P5 探索即内容** | `CodexState` / `SeedHistory` 持久，成就只读联动 | A06 / A09 |
| **P6 每次按键都能看到** | 保存 / 失败 / 冲突双编码（文字 + 形码） | A10 |

### 2.2 目标（G1–G8）

| # | 目标 | 可测 |
|---|---|---|
| **G1** | **不丢档**：原子写 + 双槽 + 校验和；任何一步失败都能回退到上一有效槽 | A01 / A07 |
| **G2** | **可复现**：`anchorsVersionHash` 入档；同档读回逐值相等 | A02 / A13 |
| **G3** | **字段清单单源**：三份 + 两份快照全用上游给的清单，S13 不自定义字段 | A03 / A11 |
| **G4** | **不静默覆盖**：云冲突按 `savedAtMs` + `runSeq` 判，平局/落后要玩家选 | A07 |
| **G5** | **迁移有路**：`schemaVersion` 升级 / 未知版本回退，不丢字段 | A12 |
| **G6** | **成就只读联动**：S13 不定义解锁条件 | A09 |
| **G7** | **离线可用**：云不可达不阻断本地游玩 | A08 |
| **G8** | `S13_KEY_SET` 12 键自持、Standard 双编码 | A10 |

### 2.3 MVP / 1.0 / 愿景

| 范围 | 内容 |
|---|---|
| **MVP** | **最小本地存档**：单槽 + 原子写 + 校验和 + 损坏回退；只存 `CodexState`（初现记录）与 `MetaStats`；**不做云 / Steam 成就 / 局中快照** |
| **1.0** | 双槽、完整三份快照 + 两份运行态、云存档冲突、Steam 成就、`S13_KEY_SET` 全键、`anchorsVersionHash` 入档、迁移 |
| 愿景 | 社区榜单 / 幽灵回放 / 存档加密防作弊（`[占位]`） |

### 2.4 口径与禁用词

- 「存档」= `SaveEnvelope`（含三份快照）；「槽」= 本地文件槽 `slot0` / `slot1`；「云档」= 平台侧的同一 `SaveEnvelope`。
- **不静默覆盖**是硬规则：云冲突必须玩家明确选「用本地 / 用云端」（A07）。
- 禁用词照 GDD-S5 §2.4 `BANNED_TERMS`：建筑 / 地点专名不进任何键 / 存档字段 / 断言名 / 报告字段。
- 玩家文本一律 `textKey` + zh + en；**串内不写数字字面量**（数字走 `args` / `{0}`）。

---

## 3. 数据契约

> S13 长驻状态只有 `SaveEnvelope`（落盘）与 `SaveRuntime`（进程内，不落盘）；**不写** `RunStructureState` / `CodexState` / `SeedHistory` / `AnchorTable` 的内容定义。

### 3.1 `SaveEnvelope`（存档信封）

```
SaveEnvelope {
  schemaVersion: int,            # 1（S11 / S12 / S10 三份 schemaVersion 的编排版本）
  schemaHash: String,            # = sha256(canonicalBytes(字段清单名 + 版本))，R2
  anchorsVersionHash: String,    # S14 v0.2 §3.5 只读（hex64）
  savedAtMs: int,                # 工程给（单调），不读墙钟
  runSeq: int,                   # 单调递增，工程维护（R3）
  source: enum {LOCAL, CLOUD},   # 该档来自哪一侧（冲突判定用）
  payload: SavePayload,          # §3.2
  checksum: String               # sha256(canonicalBytes(payload 去 checksum))，hex64
}
SavePayload {
  run: RunSnapshot | null,       # S10 v0.1 §3.1 字段清单（局中快照；MVP null）
  codex: CodexSnapshot,          # S11 v0.1 §3.1 字段清单（**必存**）
  seeds: SeedSnapshot,           # S12 v0.1 §3.2 字段清单
  director: DirectorSnapshot | null,  # S9 v0.1 §7.2 字段清单（局中快照；MVP null）
  entropy: EntropySnapshot | null     # S8 v0.2 §3.1 / §7.2 字段清单（局中快照；MVP null）
}
```

- **`events` 一律不序列化**（S10 / S11 / S12 / S9 四份均如此）；`pendingDrop` 序列化 `DropResult`（S10 §7.2）；`pool` 只序列化 `alive` 槽、`pendingGroups` 序列化 `{enemyId, count, atMs, isElite, source}`（S9 §7.2）。
- **`checksum` 只作完整性**（检测写入截断 / 磁盘损坏），**不作防篡改 / 不作密码学防作弊**（愿景项）。

### 3.2 `SaveRuntime`（进程内，不落盘）

```
SaveRuntime {
  activeSlot: int,               # 0 / 1（双槽轮转）
  lastGoodEnvelope: SaveEnvelope | null,
  cloudState: enum {IDLE, SYNCING, CONFLICT, OFFLINE},
  pendingConflict: CloudConflict | null,
  events: S13Evt[64]             # 环形，不落盘
}
CloudConflict { local: SaveEnvelope, cloud: SaveEnvelope, reason: ConflictReason }
```

### 3.3 枚举

| 枚举 | 值 |
|---|---|
| `SaveSource` | `LOCAL` / `CLOUD` |
| `ConflictReason` | `CLOUD_NEWER` / `LOCAL_NEWER` / `SAME_TIME_DIFF_RUNSEQ` / `SCHEMA_MISMATCH` / `ANCHORS_CHANGED` |
| `SaveError` | `IO_WRITE_FAILED` / `IO_READ_FAILED` / `CHECKSUM_FAILED` / `SCHEMA_UNKNOWN` / `SCHEMA_MISMATCH` / `CLOUD_UNREACHABLE` / `ACHIEVEMENT_FAILED`（7 类） |
| `S13Evt` | 10 类（§3.5） |

### 3.4 常量表

| 常量 | 值 | 性质 | 来源 |
|---|---|---|---|
| `SAVE_SCHEMA_VERSION` | 1 | 规则 | §3.1 |
| `SLOT_COUNT` | 2（双槽轮转） | 规则 | §4.2 |
| `HASH_ALGO` | `sha256`（hex 小写 64） | **只读引用** | S14 §3.6 / §4.4 |
| `ACHIEVEMENT_COUNT` | `[占位]`（1.0） | 目标值 | CN-002 §9.4 / S11 §3.5 |
| `SAVE_EVENT_CAP` | 64 | 工程上限 | §3.2 |
| `CLOUD_TIMEOUT_MS` | `[占位]` | 目标值 | 工程实测 |
| `ACHIEVEMENT_ID_PREFIX` | `ach_` | 工程契约 | §4.4 |
| `ANCHORS_HASH_LEN` | 64（hex） | 规则（S14 独占） | S14 §3.5 |

### 3.5 `S13Evt`（10 类，工程消费）

| 事件 | 载荷 | 何时 |
|---|---|---|
| `SAVE_COMMITTED` | `{slot, savedAtMs, runSeq, checksum}` | 原子写成功 |
| `SAVE_ROLLED_BACK` | `{fromSlot, reason}` | 校验失败 / 写失败回退 |
| `SAVE_LOADED` | `{slot, schemaVersion, anchorsVersionHash}` | 读回成功 |
| `SAVE_SCHEMA_MIGRATED` | `{from, to}` | 迁移成功 |
| `SAVE_CLOUD_CONFLICT` | `{reason, local, cloud}` | 冲突检测命中（**不自动解决**） |
| `SAVE_CONFLICT_RESOLVED` | `{choice: LOCAL / CLOUD}` | 玩家明确选择 |
| `SAVE_ANCHORS_CHANGED` | `{old, new}` | R1 不一致（标注、不重算） |
| `ACHIEVEMENT_UNLOCKED` | `{achievementId, source}` | 只读联动命中 |
| `SAVE_ERROR` | `{code: SaveError, detail}` | 7 类错误任一（**不崩**） |
| `S13_NOTE` | `{code, detail}` | 非法迁移 / 上限溢出 / 离线 |

> `events` 环形上限 64，溢出丢最旧；**不落盘、不进篆码**。

---

## 4. 规则

### 4.1 快照编排与加载顺序

```
collectPayload(upstream) → SavePayload:
 0  codex = S11.CodexState 可序列化字段（events 不序列化）          # 必存
 1  seeds = S12.SeedHistory 可序列化字段（events 不序列化）
 2  run   = (scope 允许 && 局中) ? S10.RunStructureState 字段 : null  # events 不序列化；pendingDrop → DropResult
 3  director = 同 2 ? S9.EnemyDirectorState 字段 : null               # pool 只 alive 槽；pendingGroups 5 字段
 4  entropy  = 同 2 ? S8.RunState 字段 : null
 5  return SavePayload{...}                                            # 按 run / codex / seeds / director / entropy 固定序
```

```
loadPayload(env) → bool:
 0  R2 查 schemaHash；不一致 → 走 §4.5 迁移或 SAVE_ERROR SCHEMA_MISMATCH
 1  R1 查 anchorsVersionHash；不一致 → SAVE_ANCHORS_CHANGED（**标注、不重算、不改档**）
 2  按 §3.1 固定序逐份交还上游恢复；**S13 不解释字段含义、不补默认值**
 3  evt SAVE_LOADED
```

- **固定序**（I4）：`run → codex → seeds → director → entropy`；**不排序、不改序**（P2 / A03）。
- **S13 不补默认值**：字段缺失即 `SCHEMA_MISMATCH`，不猜、不静默填 0（A12）。

### 4.2 本地原子写 / 双槽 / 回退

```
save(env, now):
 0  target = 1 - activeSlot                       # 双槽轮转，永不覆盖刚成功的槽
 1  env.checksum = sha256(canonicalBytes(env.payload))   # 借 S14 canonicalBytes 口径（只读）
 2  tmp = slotPath(target) + ".tmp"
 3  写 tmp → fsync → rename(tmp, slotPath(target))  # 原子替换；任一步失败 → SAVE_ERROR IO_WRITE_FAILED
 4  读回 target 校验 checksum；不符 → 删 target、回退 lastGoodEnvelope、SAVE_ROLLED_BACK
 5  activeSlot = target; lastGoodEnvelope = env; evt SAVE_COMMITTED
```

| 规则 | 说明 |
|---|---|
| 原子性 | **tmp → fsync → rename**；不做「先清空再写」（断电丢档） |
| 双槽 | 永不覆盖刚成功的槽；`activeSlot` 轮转；损坏时回退到另一槽 |
| 校验 | `checksum` 只覆盖 `payload`；读回不符 → 回退 + `SAVE_ROLLED_BACK`（不崩） |
| 写入时机 | **只在 `RUN_END` 后 / 局外状态变更时**由工程调；**S13 不每帧写、不自己定时**（A01 / I2） |
| 不写上游 `.tres` | 存档只写 `res://user/` 下的槽文件；S1–S14 的数据 `.tres` 恒 `read_only`（I1） |

### 4.3 云存档冲突（**不静默覆盖**）

```
syncCloud(local, cloud) → decision:
 0  if cloud == null: 上传 local; return OK
 1  if cloud.schemaVersion != local.schemaVersion: reason = SCHEMA_MISMATCH → CONFLICT
 2  else if cloud.anchorsVersionHash != local.anchorsVersionHash: reason = ANCHORS_CHANGED → CONFLICT
 3  else if cloud.savedAtMs > local.savedAtMs: reason = CLOUD_NEWER → CONFLICT
 4  else if cloud.savedAtMs < local.savedAtMs: reason = LOCAL_NEWER → CONFLICT
 5  else if cloud.runSeq != local.runSeq: reason = SAME_TIME_DIFF_RUNSEQ → CONFLICT
 6  else: return OK（同档，不重复写）
 7  CONFLICT：evt SAVE_CLOUD_CONFLICT{reason, local, cloud}；**存 pendingConflict、等玩家选**
 8  玩家选 LOCAL / CLOUD → SAVE_CONFLICT_RESOLVED{choice} → 按选中的档走 §4.2 写入
```

- **任何冲突都要玩家明确选择**（A07 / P4），包括「云端更新」这种看似可自动处理的情形；**理由要显示**（`ConflictReason` → `S13_KEY_SET` 文本）。
- `CLOUD_UNREACHABLE` → `SAVE_ERROR` + `S13_NOTE OFFLINE`，**本地游玩继续**（G7 / A08），不弹阻断式模态。
- `source` 字段标识档来自哪侧；解决冲突后按选中档重算 `savedAtMs` / `runSeq`（工程给，不读墙钟）。

### 4.4 成就只读联动

```
checkAchievements(codex):
 0  for ach in ACHIEVEMENT_MAP（静态只读表）:
        hit = (ach.sourceKind == SECRET) ? codex.secrets[ach.secretId].unlocked
            : (ach.sourceKind == CODEX)  ? codex.entries[ach.formId].seen : false
        if hit && !ach.unlocked: ach.unlocked = true; evt ACHIEVEMENT_UNLOCKED{achievementId, source}
 1  平台 API 失败 → SAVE_ERROR ACHIEVEMENT_FAILED（**只记，不回滚存档、不重复解锁**）
```

| 规则 | 说明 |
|---|---|
| 不定义解锁条件 | 只读 S11 `secrets[].unlocked` / `entries[].seen`；**S13 不判秘传条件、不判初现**（S11 §4.5） |
| ID 映射 | `ach_<sourceKind>_<secretId|formId>` 静态表，`[占位]` 条目数 1.0 定 |
| 幂等 | 同成就只上报一次；平台失败只记事件、下次进游戏可重试（不重复解锁） |
| 离线 | 平台不可达 → `ACHIEVEMENT_FAILED`，不影响本地存档与游玩 |

### 4.5 迁移与版本兼容

```
migrate(env, currentVersion):
 0  if env.schemaVersion == currentVersion: return OK
 1  if env.schemaVersion < currentVersion && 迁移链存在（v1→v2 ...）:
        逐级迁移，逐级校验 schemaHash；evt SAVE_SCHEMA_MIGRATED{from, to}; return OK
 2  if env.schemaVersion > currentVersion 或 无迁移链:
        SAVE_ERROR SCHEMA_UNKNOWN；**保留原档不动**、回退 lastGoodEnvelope（不静默丢字段）
```

- **不静默丢字段**（A12）：新版本加字段必须有迁移链；无链则用旧槽继续玩并标注，不覆盖。
- `schemaHash` 只作字段集合指纹（R2），**不含玩法数值**（玩法数值指纹是 `anchorsVersionHash`）。

### 4.6 `anchorsVersionHash` 入档与复现

| 规则 | 说明 |
|---|---|
| 入档 | `SaveEnvelope.anchorsVersionHash` = S14 v0.2 §3.5 的只读值（hex64）；**S13 不算哈希**（A13 / I3） |
| 换版 | R1 不一致 → `SAVE_ANCHORS_CHANGED`，**标注、不改档、不重算历史**（同 S11 R2 / S12 R3 / S14 B-02 口径） |
| 复现 | 复现一条线仍要 S12 的 `LineShareCode` + `runSeed`；**S13 只提供存档里的锚点指纹上下文**（S14 §7.2「S12 / S13 入档 / 复现」） |
| CI | 与 S14 B-02 `FAIL(HASH_MISMATCH)` 口径一致；存档侧不一致只标注，不阻断 |

### 4.7 与 S11 / S12 / S14 / 工程的边界

| 边界 | 口径 |
|---|---|
| S11 | 关闭其附录 C-6（schema 迁移）/ C-8（成就 / 榜单联动）：**迁移与成就归 S13**；S11 仍不写文件 |
| S12 | 关闭其附录 C-8：成就 / 云榜归 S13；S12 仍只给 `SeedHistory` 字段清单 |
| S14 | `anchorsVersionHash` 只读；`canonicalBytes` / `sha256` 口径借用，不实现业务哈希 |
| 工程 / Phase 3 ADR | 文件系统、云存档 API、Steam SDK 的具体调用与 Spike（GDScript 池化 / UI 重建 / `world.query` 预算）归工程；**本文只给契约与错误分类** |
| S6 / 开局 | `SAVE_LOADED` 后由工程把状态交还上游；**S13 不调 `resolveRatio`、不写 `LineState`** |

---

## 5. 算法与流程（编号步骤 + 伪代码，全整数）

> 全部函数 pure（除显式文件系统写者）；无浮点、无 `rand`；`div` 一律 floor；`savedAtMs` / `dayKey` 由工程给，**不读墙钟**。

### 5.1 `commitAndVerify`（原子写的校验段）

```
commitAndVerify(env, target) → {ok, error}:
 0  bytes = canonicalBytes(env.payload)                # 借 S14 口径
 1  env.checksum = sha256(bytes)                        # hex64
 2  atomicWrite(slotPath(target) + ".tmp", env) → fsync → rename
 3  back = read(slotPath(target))
 4  if back == null: return IO_READ_FAILED
 5  if sha256(canonicalBytes(back.payload)) != back.checksum: return CHECKSUM_FAILED
 6  if back.schemaHash != env.schemaHash: return SCHEMA_MISMATCH
 7  return OK
```

- 校验失败一律**删新槽 + 回退 `lastGoodEnvelope`**（§4.2 第 4 步），不把半截档留在 `activeSlot`。
- `canonicalBytes` / `sha256` **只读引用 S14 §5.2 / §3.6**；S13 不实现第二份（I3）。

### 5.2 `checkS13Invariants(runtime)`（CI 用，纯只读）

```
checkS13Invariants(runtime) → violations[]:
 0  activeSlot ∈ {0,1} && events.length <= 64
 1  lastGoodEnvelope != null ⇒ 其 checksum == sha256(canonicalBytes(payload))
 2  S13 源码无第二份 canonicalBytes / sha256 业务口径、无字段清单定义   # A11 / I3
 3  SavePayload 无 recipe / spellName / tier / 答案字段                  # A04
 4  pendingConflict != null ⇒ cloudState == CONFLICT                    # A07
 5  成就条件只读 S11 secrets[] / entries[].seen                          # A09
```

### 5.3 文件落点建议（**只建议，不强制**）

| 项 | 建议路径 |
|---|---|
| 本地双槽 | `res://user/save_slot_0.json` / `save_slot_1.json`（+ `.tmp` 中间文件） |
| 云档 | 平台 API 侧同一 `SaveEnvelope`（JSON） |
| 成就映射 | `res://data/platform/achievements.tres`（静态只读表） |
| 实现 | `res://src/platform/save_s13.gd`（`save` / `load` / `syncCloud` / `migrate` / `checkAchievements`）、`res://src/platform/achievement_s13.gd` |

---

## 6. 边界与不变量（B-01..B-20）

| # | 边界 | 期望 |
|---|---|---|
| **B-01** | 写 tmp / fsync / rename 任一步失败 | `SAVE_ERROR IO_WRITE_FAILED`，删 tmp，回退旧槽，不崩 |
| **B-02** | 读回 `checksum` 不符 | 删新槽 + `SAVE_ROLLED_BACK`，`lastGoodEnvelope` 不变 |
| **B-03** | 两槽都损坏 | `SAVE_ERROR CHECKSUM_FAILED`，开新局（不无限回退循环） |
| **B-04** | `schemaHash` 不符 | 走迁移；无链 → `SCHEMA_MISMATCH`，保留原档 |
| **B-05** | `schemaVersion > currentVersion` | `SCHEMA_UNKNOWN`，保留原档、不静默丢字段 |
| **B-06** | `anchorsVersionHash` 变了 | `SAVE_ANCHORS_CHANGED`，标注、不改档、不重算历史 |
| **B-07** | 云端更新 / 本地更新 / 同刻异 `runSeq` | 三类都 → `SAVE_CLOUD_CONFLICT`，**等玩家选** |
| **B-08** | 冲突未选就关游戏 | `pendingConflict` 不自动解决；下次进游戏再提示 |
| **B-09** | 云不可达 | `CLOUD_UNREACHABLE` + `S13_NOTE OFFLINE`，本地游玩继续 |
| **B-10** | 成就平台 API 失败 | `ACHIEVEMENT_FAILED`，不回滚存档、不重复解锁 |
| **B-11** | 同成就多次命中 | 只上报 1 次（幂等） |
| **B-12** | `scope = MVP` | 单槽、`run`/`director`/`entropy` 快照为 null、无云 / 无成就 |
| **B-13** | 载荷含 `events` | 构建期 lint fail（四份上游均不序列化 `events`） |
| **B-14** | 载荷字段顺序被打乱 | 按 `run → codex → seeds → director → entropy` 固定序；乱序 → `SCHEMA_MISMATCH` |
| **B-15** | 局中每帧调 `save()` | 工程侧约束：只在 `RUN_END` / 局外变更调；S13 不自己定时（I2） |
| **B-16** | 存档写入上游 `.tres` | 构建期 lint fail（S1–S14 数据恒 `read_only`） |
| **B-17** | `events` 超 64 | 环形丢最旧；不落盘、不影响存档 |
| **B-18** | 存档里出现配方 / 答案字段 | 构建期 lint fail（A04 / I5） |
| **B-19** | 迁移链缺一级 | `SCHEMA_UNKNOWN`，不跳级、不猜字段 |
| **B-20** | 与 S11 / S12 / S14 交互 | 只读字段清单 / 只读上下文 / 只读锚点，不写其状态 |

---

## 7. 接口契约

### 7.1 输入（**只读**）

| 来源 | 读什么 | 不成立时 |
|---|---|---|
| **S10 v0.1** | `RunStructureState` 可序列化字段清单（`events` 不序列化 / `pendingDrop` → `DropResult`） | 字段缺 → `SCHEMA_MISMATCH` |
| **S11 v0.1** | `CodexState` 字段清单（`events` 不序列化）/ `secrets[]` / `entries[].seen` | 同上；成就只读联动 |
| **S12 v0.1** | `SeedHistory` 字段清单（`events` 不序列化）/ `anchorsVersionHash` 入档上下文 | 同上 |
| **S9 v0.1 / S8 v0.2** | `EnemyDirectorState` / `RunState` 字段清单（局中快照） | `pool` 只 `alive` 槽；`pendingGroups` 5 字段 |
| **S14 v0.2** | `anchorsVersionHash` / `canonicalBytes` / `sha256` 口径（**借用**） | 不一致 → `SAVE_ANCHORS_CHANGED` |
| **工程 / 平台** | `savedAtMs` / `runSeq` / `dayKey` / 文件系统 / 云 API / Steam 成就 API | 云不可达 → `CLOUD_UNREACHABLE` |

### 7.2 输出（给谁）

| 给谁 | 给什么 | 形式 |
|---|---|---|
| **S11 / S12 / S10 / S9 / S8** | `SAVE_LOADED` 后按固定序交还各自快照 | 只读恢复（**S13 不解释字段**） |
| **S14 / CI** | `anchorsVersionHash` 入档上下文 / `SAVE_ANCHORS_CHANGED` | 事件 |
| **S6 / 工程** | 开局加载完成 / `S13_KEY_SET` 12 键 / 冲突选择 UI 契约 | 事件 + 查询 |
| **平台** | `ACHIEVEMENT_UNLOCKED` 上报（只读联动） | API 调用（工程执行） |
| **工程** | `S13Evt` 10 类 / `SaveError` 7 类 / `ConflictReason` 5 类 | 事件队列 |

### 7.3 不变量（I1–I12）

| # | 不变量 | 可测 |
|---|---|---|
| **I1** | **只读上游**：不写 S1–S12 / S14 任何状态；其 `.tres` 与源码 `sha256` 前后相等 | A11 |
| **I2** | **全整数 / 无浮点 / 无 `rand`**；`savedAtMs` / `runSeq` 由工程给；不自己定时 | A14 |
| **I3** | **单源**：无第二份 `canonicalBytes` / `sha256` 业务口径 / 字段清单 | A11 / A14 |
| **I4** | **固定序**：载荷 `run → codex → seeds → director → entropy`，不排序、不改序 | A03 / A05 |
| **I5** | **不存答案**：`SavePayload` 无 `recipe` / `spellName` / `tier` / 判定输入 | A04 |
| **I6** | **原子写 + 双槽 + 校验**：tmp → fsync → rename；失败必回退 | A01 / A07 |
| **I7** | **不静默覆盖**：5 类冲突都要玩家选 | A07 |
| **I8** | **离线可用**：云不可达不阻断本地游玩 | A08 |
| **I9** | **成就只读**：只联动 S11 `secrets[]` / `entries[].seen`，不定义条件 | A09 |
| **I10** | **迁移不丢字段**：无链 → `SCHEMA_UNKNOWN` 保留原档 | A12 |
| **I11** | **键集自持**：`S13_KEY_SET` 12 键（`template.save.*`）、与上游键集不相交 | A10 |
| **I12** | **锚点只读**：`anchorsVersionHash` 只读入档，S13 不算哈希 / 不改锚点 | A13 |

### 7.4 性能 / 确定性

| 项 | 规则 |
|---|---|
| 帧预算 | `save()` ≤ `SAVE_BUDGET_MS`（提案 20 ms，`[占位·待工程实测]`）；**非逐帧路径**，只在 `RUN_END` / 局外变更 |
| 确定性输入 | 只依赖 `(上游快照, savedAtMs, runSeq, anchorsVersionHash)`；**不读墙钟、不读随机数** |
| 顺序 | 载荷固定序（§4.1）；`S13Evt` 按入列序；冲突判定按 §4.3 的固定分支序 |
| 整数安全 | `savedAtMs` / `runSeq` int64 单调；`checksum` hex64；不涉浮点 |
| 幂等 | 同 `runSeq` 重复 `save()` 覆盖同一 `target` 槽但 `checksum` 相同 → 视为同档（不重复上报成就） |

---

## 8. 验收

### 8.1 断言（S13-A01..A15）

| # | 断言 | 类型 | 期望 |
|---|---|---|---|
| **S13-A01** | **原子写 + 双槽**：连续 3 次 `save()` → `activeSlot` 按 0→1→0 轮转；任意一次 tmp 失败 → 回退且 `lastGoodEnvelope` 不变 | 运行期 | 3 / 回退 |
| **S13-A02** | **可复现**：`save(env)` → `load()` 逐字段相等（含 `anchorsVersionHash` / `schemaHash` / `checksum`）；同档两次 `load` byte-equal | 夹具重放 | 相等 |
| **S13-A03** | **字段清单单源**：`SavePayload` 五份快照逐项与 S10 / S11 / S12 / S9 / S8 给的清单一致；S13 源码无自定义字段 | CI lint | 0 自定义 |
| **S13-A04** | **不存答案**：`SavePayload` schema 与源码无 `recipe` / `spellName` / `tier` / `E100` / 权重序列明文 | CI lint | 0 命中 |
| **S13-A05** | **固定序**：载荷按 `run → codex → seeds → director → entropy`；乱序 → `SCHEMA_MISMATCH` | 运行期 | 5 / 1 |
| **S13-A06** | **MVP 范围**：`scope=MVP` → 单槽、`run`/`director`/`entropy` 为 null、云与成就不激活 | 运行期 | 1 槽 |
| **S13-A07** | **不静默覆盖**：5 类 `ConflictReason` 各触发 1 次 `SAVE_CLOUD_CONFLICT` 且 `pendingConflict != null`；玩家选后 `SAVE_CONFLICT_RESOLVED` 恰 1 条 | 运行期 | 5 / 5 |
| **S13-A08** | **离线 / 回退**：`CLOUD_UNREACHABLE` → `SAVE_ERROR` + `OFFLINE`，本地游玩不阻断；两槽损坏 → `CHECKSUM_FAILED` 不无限循环 | 运行期 | 不阻断 |
| **S13-A09** | **成就只读联动**：`secrets[SECRET_VOID_RUNE].unlocked` / `entries[TECH_FIRE].seen` 命中 → 各 1 条 `ACHIEVEMENT_UNLOCKED`；平台失败只记 `ACHIEVEMENT_FAILED`；重复命中不重复上报 | 运行期 | 2 / 幂等 |
| **S13-A10** | **文本 lint**：`S13_KEY_SET` 12 键、与上游键集不相交、串内无 0–9 字面量、zh ≤16 字 / en ≤40 字符；成功 / 失败 / 冲突双编码 | CI lint | 0 告警 |
| **S13-A11** | **只读上游**：S1–S12 / S14 / ART-001 的 `.tres` 与源码 `sha256` 前后相等；S13 源码无第二份 `canonicalBytes` / `sha256` 业务口径 | CI lint + 哈希 | 0 变更 |
| **S13-A12** | **迁移**：`v1 → v2` 有链 → `SAVE_SCHEMA_MIGRATED`、字段不丢；`v3` 未知 / 缺链 → `SCHEMA_UNKNOWN` 且原档保留 | 运行期 | 2 分支 |
| **S13-A13** | **锚点只读**：`anchorsVersionHash` 换版 → `SAVE_ANCHORS_CHANGED`，档内容不改、不重算历史；S13 源码无 sha256 业务函数体 | 运行期 | 1 条 |
| **S13-A14** | **确定性**：同 `(快照, savedAtMs, runSeq, anchorsVersionHash)` 两次 `save()` → `checksum` 相等；无浮点、无 `rand` | 夹具重放 | 相等 |
| **S13-A15** | **事件与错误**：`S13Evt` 10 类 / `SaveError` 7 类 / `ConflictReason` 5 类齐全；`events` 超 64 → 环形丢最旧、不落盘 | 运行期 | 10 / 7 / 5 |

### 8.2 用例（P01–P16）

| # | 场景 | 关键值 / 期望 |
|---|---|---|
| **P01** | MVP 首次存档 | 单槽、`codex` + `seeds` 两份快照、`run`/`director`/`entropy = null`；`SAVE_COMMITTED` 1 条 |
| **P02** | 1.0 局末存档 | 五份快照齐；`pendingDrop` 序列化为 `DropResult`；`events` 不在载荷 |
| **P03** | 双槽轮转 | 3 次 `save` → `activeSlot` 0→1→0；`lastGoodEnvelope` 恒为最近成功档 |
| **P04** | tmp 写失败 | `IO_WRITE_FAILED`，删 tmp，`activeSlot` 与 `lastGoodEnvelope` 不变 |
| **P05** | 读回 checksum 不符 | `CHECKSUM_FAILED` + `SAVE_ROLLED_BACK`，新槽删除 |
| **P06** | 两槽都损坏 | `CHECKSUM_FAILED`，开新局，不无限回退 |
| **P07** | 往返复现 | `save(env)` → `load()` 逐字段相等；`anchorsVersionHash` / `schemaHash` / `checksum` 三项一致 |
| **P08** | 云更新 | `cloud.savedAtMs > local` → `CLOUD_NEWER` → `SAVE_CLOUD_CONFLICT`，**不自动用云** |
| **P09** | 本地更新 | `cloud.savedAtMs < local` → `LOCAL_NEWER` → 同样等玩家选 |
| **P10** | 同刻异序 | `savedAtMs` 相同、`runSeq` 不同 → `SAME_TIME_DIFF_RUNSEQ` → 冲突 |
| **P11** | 玩家选云端 | `SAVE_CONFLICT_RESOLVED{choice: CLOUD}`，按云端档走 §4.2 写入；`source = CLOUD` |
| **P12** | 云不可达 | `CLOUD_UNREACHABLE` + `OFFLINE`，本地 `save()` 仍成功（A08） |
| **P13** | 成就联动 | `SECRET_VOID_RUNE` 解锁 + `TECH_FIRE.seen` → 2 条 `ACHIEVEMENT_UNLOCKED`；API 失败 → `ACHIEVEMENT_FAILED` 且存档不回滚 |
| **P14** | 锚点换版 | `anchorsVersionHash` 变 → `SAVE_ANCHORS_CHANGED`，档内容不改、CI 侧按 S14 B-02 口径标注 |
| **P15** | 迁移 | `v1 → v2` 有链 → `SAVE_SCHEMA_MIGRATED`；`v3` → `SCHEMA_UNKNOWN` 且原档保留 |
| **P16** | 环形 / 不存答案 | `events` 65 条 → 剩 64、不落盘；载荷逐项检查无 `recipe` / `spellName` / `tier` |

### 8.3 占位清单（交工程实测 / 1.0 / 试玩标定）

| # | 占位 | 值 | 归属 |
|---|---|---|---|
| 1 | `SAVE_BUDGET_MS` | 20 ms | 工程实测 |
| 2 | `CLOUD_TIMEOUT_MS` | `[占位]` | 工程实测 |
| 3 | `ACHIEVEMENT_COUNT` / 映射表 | `[占位]`（1.0） | S11 / 工程 |
| 4 | `SLOT_COUNT` | 2（1.0）/ 1（MVP） | 规则 |
| 5 | `SAVE_EVENT_CAP` | 64 | 工程 |
| 6 | 迁移链 `v1 → v2 → …` | `[占位]` | 工程 / 后续版本 |
| 7 | 云服务商 / Steam SDK 调用 | `[占位]` | 工程 / Phase 3 ADR |
| 8 | 存档加密 / 防作弊 | 愿景 | 后续版本 |

### 8.4 覆盖自查

① 八节（§1–§8）+ 附录 A–D 齐全；② 头部信息表含 GDD-S13 / 系统编号 / 版本 / 上游（CN-002 v2.5 + S10 v0.1 / S11 v0.1 / S12 v0.1 / S9 v0.1 / S8 v0.2 / S14 v0.2 / 索引 v1.4 / AR-003）/ 依赖·被依赖 / 题材口径「织法」/ 双语 / Standard / Steam Deck 1280×800；③ **15 断言 + 16 用例 + 20 边界 + 12 不变量**；④ 双槽轮转 / 5 类冲突 / 固定序逐值可算（P03 / P08–P11）；⑤ **未改上游**：CN-002 v2.5 / S1–S12 / S14 v0.2 / ART-001 v0.9 未动（8 条缺口只登记 → 附录 C）；⑥ **单源**：无第二份 `canonicalBytes` / `sha256` 业务口径 / 字段清单；⑦ `S13_KEY_SET` 12 键自持、与上游键集不相交；⑧ 全整数 / 无 `rand` / 不静默覆盖 / 离线可用；⑨ **S11 / S12 / S14 边界**：只给字段清单 / 只读上下文 / 只读锚点，不定义初现、编码、平衡数值语义；⑩ **关闭上游缺口**：S11 附录 C-6（schema 迁移）/ C-8（成就·榜单）、S12 附录 C-8、S10 §4.7「不写存档·不写成就」。

---

## 附录 A · 变更记录

| 版本 | 日期 | 内容 |
|---|---|---|
| **v0.1** | 2026-12-24 | **首版**：§1 职责边界（拥有 7 项 / 不拥有 11 项 / 入参 R1–R3 / 四句分工）· §2 目标与体验（P1–P6 / G1–G8 / MVP·1.0·愿景 / 口径与禁用词）· §3 数据契约（`SaveEnvelope` / `SavePayload`·`SaveRuntime` / 4 枚举 / 常量表 / `S13Evt` 10 类）· §4 规则（快照编排与加载顺序 / **本地原子写·双槽·回退** / **云存档冲突（不静默覆盖）** / 成就只读联动 / 迁移与版本兼容 / `anchorsVersionHash` 入档 / 与上游边界）· §5 算法（`commitAndVerify` / `checkS13Invariants` / 文件落点）· §6 边界 B-01..B-20 · §7 接口（输入 / 输出 / I1–I12 / 性能与确定性）· §8 验收（**15 断言 S13-A01..A15 + 16 用例 P01–P16 + 8 占位 + 覆盖自查**）· 附录 B（CN-002 对照 + 决策 D-1..D-9）· 附录 C 缺口 C-1..C-8 · 附录 D `S13_KEY_SET` 12 键。**落版注**：波 3 原派 design-strategist，该成员遇 429 频率限制（重置 2026-12-24 21:30:57）失败；**本文件由主理人按既定任务卡与上游落盘版本代笔完成**，未虚构成员评审结论；**关闭上游缺口** S11 附录 C-6 / C-8、S12 附录 C-8、S10 §4.7 存档与成就边界 |

---

## 附录 B · 上游对照与 GDD 内决策

### B.1 CN-002 v2.5 对照（10 行）

| CN-002 | S13 落点 |
|---|---|
| §3.3 局外循环（图鉴 / 铭刻 / 秘传永久留存） | §4.1 `codex` 必存快照 |
| §9.4 秘传解锁 | §4.4 成就只读联动 |
| §9.5 社区晒盘 / 每日种子 | §3.1 `seeds` 快照 / §4.6 复现上下文 |
| §13.1 MVP | §2.3 MVP 最小本地存档 |
| §16.1 S13 行（P1 / 依赖 S11, S12 / 下游 —） | 头部 / §1.2 / §7.2 |
| §16.1 依赖图 `S11 → S12 → S13` | §1.4 / §7.2 |
| §9.5「码是线不是答案」 | §3.1 / A04 / I5（存档同样不存答案） |
| §4.4 虚·熵 / §3.2 单局循环 | §3.1 `entropy` / `run` 局中快照 |

### B.2 GDD 内决策（D-1..D-9，**不动上游**）

| # | 决策 | 理由 |
|---|---|---|
| **D-1** | **字段清单全用上游给的，S13 不自定义字段** | S10 §7.2 / S11 §4.6 / S12 §4.6 / S9 §7.2 / S8 §7.2 均已给清单；自定义会破单源 |
| **D-2** | **原子写 tmp → fsync → rename + 双槽轮转** | 断电 / 写一半是存档最常见丢档原因；永不覆盖刚成功槽 |
| **D-3** | **任何云冲突都要玩家选，包括「云端更新」** | P4 强必有代价；自动覆盖 = 静默丢玩家进度（A07） |
| **D-4** | **成就只读联动 S11 `secrets[]` / `entries[].seen`** | S11 §4.5 是解锁条件唯一源；S13 不判条件 |
| **D-5** | **`checksum` 只作完整性，不作防篡改** | 防作弊是愿景；sha256 口径借 S14，不实现第二份（I3） |
| **D-6** | **`schemaHash` 只作字段集合指纹，不含玩法数值** | 玩法数值指纹是 `anchorsVersionHash`（S14）；两者分工不混 |
| **D-7** | **锚点换版「标注不改档」** | 与 S11 R2 / S12 R3 / S14 B-02 同口径；重算历史会破复现 |
| **D-8** | **`events` 一律不序列化** | 四份上游（S10 / S11 / S12 / S9）均如此；载荷保持最小 |
| **D-9** | **云 / Steam SDK 具体调用归工程 / Phase 3 ADR** | 本文只给契约与错误分类（AR-003 §5 遗留） |

---

## 附录 C · 口径缺口 / 发现登记（**只登记，不擅改上游**）

| # | 发现 | 位置 | 影响 | S13 v0.1 的处置 | 建议归属 |
|---|---|---|---|---|---|
| **C-1** | 云存档服务商 / Steam SDK 具体调用未定 | §4.3 / §4.4 / §8.3 第 7 项 | 工程实现无 API 落点 | S13 只给契约与 `SaveError` 分类；**不改上游** | **工程 / Phase 3 ADR**（AR-003 §5） |
| **C-2** | `canonicalBytes` 是否可直接用于存档 JSON | S14 §5.2（为**枚举集**定义）/ §5.1 | 存档 payload 结构与枚举字节流不同 | 借用「定长 / 全序 / 不依赖 locale」口径，实际序列化格式归工程；标 `[占位]` | 工程 |
| **C-3** | `ACHIEVEMENT_COUNT` 与映射表明细 | CN-002 §9.4 / S11 §3.5 / §4.4 | 1.0 才需要 | 静态只读表留槽，`ach_` 前缀；条目数 `[占位]` | S11 / 工程（1.0） |
| **C-4** | 迁移链 `v1 → v2 → …` 未写 | §4.5 / §8.3 第 6 项 | 后续版本升级无路径 | 规则已定（无链 → `SCHEMA_UNKNOWN` 保留原档），链内容随版本补 | 工程 / 后续版本 |
| **C-5** | `SAVE_BUDGET_MS` / `CLOUD_TIMEOUT_MS` | §7.4 / §8.3 第 1·2 项 | 未实测 | 提案 20 ms / `[占位]`，交工程 Spike 实测 | 工程 |
| **C-6** | 存档加密 / 防作弊 | §1.2 / §8.3 第 8 项 | P1 范围外 | 愿景项登记，`checksum` 不承担（D-5） | 后续版本 |
| **C-7** | 社区榜单 / 幽灵回放的复现输入 | CN-002 §9.5；S12 附录 C-8（**本版已关闭**） | 需 S12 码 + S13 锚点指纹 | S13 只提供存档里的 `anchorsVersionHash` 上下文；榜单归平台侧 | **S13 / 工程**（愿景） |
| **C-8** | 局中快照的写入时机由工程约束 | §4.2 / B-15 | 若每帧写会破帧预算 | 规则已定「只在 `RUN_END` / 局外变更调」，S13 不自己定时 | 工程 |

> **不阻塞项**：C-1 / C-5 / C-8 归工程与 Phase 3 Spike；C-2 / C-3 / C-4 随 1.0 或后续版本补；C-6 / C-7 为愿景。**S13 不据此改任何上游文件**。

---

## 附录 D · S13 自持文本键（`S13_KEY_SET`，12 键 × zh / en）

| `textKey` | args | zh | en | 用途 / 何时出现 |
|---|---|---|---|---|
| `template.save.saved` | — | `已收卷` | `Saved` | `SAVE_COMMITTED` |
| `template.save.loaded` | — | `已展卷` | `Loaded` | `SAVE_LOADED` |
| `template.save.rolledback` | — | `已回退旧卷` | `Rolled Back` | `SAVE_ROLLED_BACK` |
| `template.save.writefail` | — | `写入失败` | `Write Failed` | `IO_WRITE_FAILED` |
| `template.save.readfail` | — | `读取失败` | `Read Failed` | `IO_READ_FAILED` |
| `template.save.badsum` | — | `卷面损毁` | `Save Corrupted` | `CHECKSUM_FAILED`（双编码） |
| `template.save.badversion` | — | `版本不明` | `Unknown Version` | `SCHEMA_UNKNOWN` |
| `template.save.conflict` | 0 `name` | `两卷不合 · {0}` | `Conflict · {0}` | `SAVE_CLOUD_CONFLICT`（显示理由） |
| `template.save.picklocal` | — | `用本机` | `Use Local` | 冲突选择 |
| `template.save.pickcloud` | — | `用云端` | `Use Cloud` | 冲突选择 |
| `template.save.offline` | — | `离线续织` | `Playing Offline` | `CLOUD_UNREACHABLE` |
| `template.save.anchorchanged` | — | `锚点已换版` | `Anchors Changed` | `SAVE_ANCHORS_CHANGED` |

> 键名文法同 S5–S12（`template.<组>.<码>`）；**`组 = save` 专属 S13**，与 `S5_KEY_SET` 22 / `S6_KEY_SET` 14 / `S7_KEY_SET` 8 / `S8_KEY_SET` 4 / `S9_KEY_SET` 19 / `S10_KEY_SET` 12 / `S11_KEY_SET` 16 / `S12_KEY_SET` 12 / `S14_KEY_SET` ∅ **均不相交**（注意 S11 的 `codex`、S12 的 `code`、S10 的 `run` 各组不同）。
> **不重建**：图鉴（S11 `template.codex.*`）、篆码提示（S12 `template.code.*`）、层房进度（S10 `template.run.*`）、编辑器错误（S6 `template.err.*`）。
> 串内**无 0–9 字面量**（数字走 `{0}` / args）；zh ≤16 字 / en ≤40 字符、英文宽度预留 ×1.35；保存成功 / 失败 / 冲突用**文字 + 形码**双编码，不只靠红绿。
