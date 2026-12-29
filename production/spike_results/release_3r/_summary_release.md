# Spike release 复测汇总（1 轮取中位数）

- 时间：2026-12-27 00:50:49
- 引擎：4.7.2.stable.official.ed1daf0bf
- 机器：Intel(R) Core(TM) i7-8750H CPU @ 2.20GHz（12 逻辑核）
- 导出物：`code/build_release/spike_runner.exe`（release 模板 4.7.2.stable，script_export_mode=2）
- 机器状态（热态探针）：**COLD** · ratio 1.013 · 70.55 ns/iter · 自稳 1.153 · 基线 714761 µs

| 构建 | 套件 | 严格判定 | 多数判定 | 通过轮次 | 报告内 build | 墙钟中位(s) | 各轮(s) |
|---|---|---|---|---|---|---:|---|
| editor | golden_vectors_gd | PASS | PASS | 3/3 | debug/editor | 1.5 | 2.96/1.46/1.36 |
| editor | spike1_pool | FAIL | FAIL | 1/3 | debug/editor | 1.8 | 1.43/1.96/1.84 |
| editor | spike2_query | FAIL | FAIL(all) | 0/3 | debug/editor | 2.3 | 3.6/2.3/2.34 |
| editor | spike3_balance | FAIL | FAIL(all) | 0/3 | debug/editor | 35.7 | 35.68/35.7/35.29 |
| editor | spike4_parallel | PASS | PASS | 3/3 | debug/editor | 44.2 | 44.19/45.62/41.73 |
| release | golden_vectors_gd | PASS | PASS | 3/3 | release | 0.9 | 1.21/0.74/0.89 |
| release | spike1_pool | PASS | PASS | 3/3 | release | 0.9 | 0.86/0.73/0.9 |
| release | spike2_query | FAIL | FAIL(all) | 0/3 | release | 1.9 | 1.95/1.69/1.91 |
| release | spike3_balance | FAIL | FAIL(all) | 0/3 | release | 25.2 | 25.02/25.17/25.85 |
| release | spike4_parallel | PASS | PASS | 3/3 | release | 27 | 27.05/27.6/26.65 |
| editor | spike5_enumerator | PASS | PASS | 3/3 | debug/editor | 15 | 20.22/14.99/14.86 |
| release | spike5_enumerator | PASS | PASS | 3/3 | release | 12.1 | 14.15/12.12/12.02 |
| editor | spike6_judge | PASS | PASS | 1/1 | debug/editor | 0.7 | 0.69 |
| release | spike6_judge | PASS | PASS | 1/1 | release | 0.7 | 0.66 |

> **判定口径**：*严格* = 每一轮都 PASS；*多数* = 过半轮次 PASS。尾延迟（p99）门对机器瞬时状态极敏感（同机同构建，批量连跑会假 FAIL，单套静置则 PASS），**以多数判定为准，但每个失败轮次都要查清是抖动还是真失败**。轮间已插入 `-CooldownSec`（默认 5 s）冷却。

## 关键度量（中位数；括号内为轮间最大/最小倍数，>1.3 视为抖动大）

### editor · golden_vectors_gd — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### editor · spike1_pool — FAIL

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### editor · spike2_query — FAIL

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### editor · spike3_balance — FAIL

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### editor · spike4_parallel — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### release · golden_vectors_gd — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### release · spike1_pool — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### release · spike2_query — FAIL

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### release · spike3_balance — FAIL

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### release · spike4_parallel — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### editor · spike5_enumerator — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### release · spike5_enumerator — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|

### editor · spike6_judge — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|
| vectors | 37 | - |

### release · spike6_judge — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|
| vectors | 37 | - |

