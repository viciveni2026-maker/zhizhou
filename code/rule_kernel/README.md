# 规则内核参考实现 · 使用说明

> 一句话：把 14 份 GDD 里**有逐字伪码、有夹具**的那部分规则，用纯整数 Python 实现一遍，作为 Godot 正式实现的**对照标准**，并用来把文档里的口径矛盾钉死。

## 1. 为什么要有它

成果包现状是「设计 100%、代码 0%」。在没有 Godot 的机器上，唯一能真正推进、又能立刻产生价值的事，就是把**确定性数值层**先跑起来，因为它有三个直接好处：

1. **验证设计**：GDD 写了 86 条夹具值，如果实现跑出来逐值相同，说明设计文档的数值层没有隐藏错误。
2. **提前抓矛盾**：B-1「S12 码长 17 vs 18」不靠读文档争论，跑一遍就知道 17 无论怎么算都不成立。
3. **给 Godot 当基线**：`golden_vectors.json` 里的每个值都是回归测试的期望值，`.gd` 实现写完直接比对，不用重新翻 GDD 推一遍。

## 2. 覆盖范围（v0.1 · 只做这五块）

| 系统 | 来源章节 | 实现内容 |
|---|---|---|
| S8 虚 / 熵 | `void-chaos.md` §4.6 | `mix32`、`virtualSeedFor`、`virtualFactorPpm` |
| S9 敌人 | `enemies-modifiers.md` §5.6 | `waveBudget`、`checkTemplate` |
| S1 权重 | `attribute-weight-model.md` §4.1/§4.2/§5.3 | `e100`、`clamp_c`、`castingOf`、`finalCooldownMs` |
| S2 判定 | `ratio-resolver.md` §4.2 | 8 阈值九档判定 `tier_of`（只判档） |
| S12 篆码 | `share-code-seed.md` §5.1 | `packBits`、`base32`、`checksum32`、码长 |

**明确没做**（不是遗漏，是边界）：

- **S3 相邻修正**：`C` 值由调用方注入，不是内核自己算——S3 有 463 行规则，含相生相克与 clamp 的完整口径，需要单独一轮实现。
- **S2 席位 / 主态 / 命名文法**：只做了「占比 → 档位」，没做 tie-break、法相命名、警告码。
- **S14 `canonicalBytes` / `ordinalOf`**：篆码要依赖它，但它是枚举器的一部分，体量大且需要完整枚举集。
- **S7 战斗结算 / S10 调用序**：属于时序与状态机，不是纯数值函数。

## 3. 怎么跑

```powershell
cd "C:\Users\13654\Desktop\织咒_项目成果_2026-12-25\code\rule_kernel"
python run_golden.py
```

输出：

- 控制台：逐项 PASS/FAIL + 汇总 + B-1 算术证明
- `golden_vectors.json`：机器可读的黄金向量，结构如下

```json
{
  "meta":     { "verdict": "PASS", "cases": 86, "passed": 86 },
  "s8":       { "A": 2287170060, "B": 4038475290 },
  "s9_wave_budget": { "(0,0,False)": 600000, "...": "..." },
  "s1":       { "castingOf": { "12": {"cooldownMs": 3000, "overloaded": true} } },
  "s12":      { "code_len": 18, "sample_code": "6G060WRGMVJ1G938MH" },
  "results":  [ { "group": "S8", "name": "...", "actual": 0, "expected": 0, "pass": true } ]
}
```

退出码：`0` = 全绿，`1` = 有失败项（可直接接 CI）。

## 4. 给 Godot 实现怎么用

1. 写 `.gd` 时，把 `golden_vectors.json` 当作**唯一期望值来源**，不要在测试里重新抄一遍数字。
2. 每个函数写完就跑对应 group，红了就是实现错，**不许改向量去迁就实现**。
3. 向量若需要变，唯一合法路径是：GDD 数值变更 → 走过 S14 diff → 重新生成向量 → 在进度日志记一笔。

## 5. 纪律对齐

本内核遵守架构评审 §4 控制清单：

| 规则 | 落实方式 |
|---|---|
| C-1 单源 | 常量逐条标注 GDD 行号（如 `VOID_MIX_SEED_MUL = 0x9E3779B1  # L288`），不另立第二份定义 |
| C-2 整数 | 全 `int`、无浮点；除法一律 `//`；掩码 `& 0xFFFFFFFF` 模拟 u32 |
| C-3 全序 | 无字典遍历依赖，夹具按显式列表顺序 |
| C-13 口径登记 | 发现矛盾（B-1）只登记与证明，不改上游 |

## 6. 下一步（增量路线）

| 增量 | 内容 | 前置 |
|---|---|---|
| v0.2 | S3 相邻修正（相生相克 → `C`），让 `E100` 全链自算 | 读 `adjacency-effective-weight.md` 全文 |
| v0.3 | S2 席位 / 主态 / 命名文法 | 读 `ratio-resolver.md` §4.3–§4.6 |
| v0.4 | S14 枚举器 + `canonicalBytes` / `ordinalOf`，打通真实篆码往返 | 读 `balance-validator.md` §4–§5 |
| v0.5 | S9 `rollDrop`（按 §5.7 权威版）+ S10 调用序状态机 | 需 Godot 之外无阻塞 |
