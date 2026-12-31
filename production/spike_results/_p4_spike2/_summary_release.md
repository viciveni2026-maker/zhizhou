# Spike release 复测汇总（3 轮取中位数）

- 时间：2026-12-31 15:22:25
- 引擎：4.7.2.stable.official.ed1daf0bf
- 机器：Intel(R) Core(TM) i7-8750H CPU @ 2.20GHz（12 逻辑核）
- 导出物：`code/build_release/spike_runner.exe`（release 模板 4.7.2.stable，script_export_mode=2）
- 机器状态（热态探针）：**COLD** · ratio 1.062 · 67.33 ns/iter · 自稳 1.467 · 基线 714761 µs

| 构建 | 套件 | 严格判定 | 多数判定 | 通过轮次 | 报告内 build | 墙钟中位(s) | 各轮(s) |
|---|---|---|---|---|---|---:|---|
| release | spike2_query | PASS | PASS | 3/3 | release | 1 | 2.6/1.01/0.98 |

> **判定口径**：*严格* = 每一轮都 PASS；*多数* = 过半轮次 PASS。尾延迟（p99）门对机器瞬时状态极敏感（同机同构建，批量连跑会假 FAIL，单套静置则 PASS），**以多数判定为准，但每个失败轮次都要查清是抖动还是真失败**。轮间已插入 `-CooldownSec`（默认 5 s）冷却。

## 关键度量（中位数；括号内为轮间最大/最小倍数，>1.3 视为抖动大）

### release · spike2_query — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|
| batch_avg_us_CELLS | 26.91 | 1.4 |
| batch_avg_us_CIRCLE | 26.67 | 1.9 |
| batch_avg_us_GROUND_RING | 32.23 | 1.27 |
| batch_avg_us_RAY | 33.71 | 1.58 |
| batch_avg_us_RECT | 29.95 | 1.64 |
| dead_leaks | 0 | - |
| engine_fdiv_neg | -3.5 | 1 |
| engine_int_div_neg | -3 | 1 |
| engine_int_div_neg2 | -3 | 1 |
| engine_mod_neg | -1 | 1 |
| engine_mod_neg2 | 1 | 1 |
| frame_query_ms_p99 | 1.078 | 1.24 |
| frame_query_us_p50 | 411 | 1.23 |
| frame_query_us_p99 | 1078 | 1.24 |
| order_violations | 0 | - |
| p50_us_CELLS | 22 | 1.05 |
| p50_us_CIRCLE | 20 | 1.05 |
| p50_us_GROUND_RING | 28 | 1.19 |
| p50_us_RAY | 27 | 2.83 |
| p50_us_RECT | 19 | 2 |
| p99_us_all_shapes | 88 | 1.7 |
| p99_us_CELLS | 57 | 2.53 |
| p99_us_CIRCLE | 55 | 1.6 |
| p99_us_GROUND_RING | 111 | 1.39 |
| p99_us_RAY | 111 | 1.32 |
| p99_us_RECT | 71 | 2.69 |
| peak_rss_mb | 71.1 | 1.18 |
| query_calls_total | 18200 | 1 |

