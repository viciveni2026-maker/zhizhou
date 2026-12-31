# Spike release 复测汇总（3 轮取中位数）

- 时间：2026-12-31 16:23:43
- 引擎：4.7.2.stable.official.ed1daf0bf
- 机器：Intel(R) Core(TM) i7-8750H CPU @ 2.20GHz（12 逻辑核）
- 导出物：`code/build_release/spike_runner.exe`（release 模板 4.7.2.stable，script_export_mode=2）
- 机器状态（热态探针）：**COLD** · ratio 1.154 · 61.92 ns/iter · 自稳 1.315 · 基线 714761 µs

| 构建 | 套件 | 严格判定 | 多数判定 | 通过轮次 | 报告内 build | 墙钟中位(s) | 各轮(s) |
|---|---|---|---|---|---|---:|---|
| release | spike1_pool | PASS | PASS | 3/3 | release | 0.6 | 1.88/0.49/0.55 |

> **判定口径**：*严格* = 每一轮都 PASS；*多数* = 过半轮次 PASS。尾延迟（p99）门对机器瞬时状态极敏感（同机同构建，批量连跑会假 FAIL，单套静置则 PASS），**以多数判定为准，但每个失败轮次都要查清是抖动还是真失败**。轮间已插入 `-CooldownSec`（默认 5 s）冷却。

## 关键度量（中位数；括号内为轮间最大/最小倍数，>1.3 视为抖动大）

### release · spike1_pool — PASS

| 度量 | 中位 | 轮间抖动 |
|---|---:|---:|
| active_shots_at_end | 18 | 1 |
| alloc_objects_steady | 0 | - |
| container_grow | 0 | - |
| event_buffer_cap | 128 | 1 |
| event_buffer_overflow | 0 | - |
| event_buffer_written | 76 | 1 |
| frames_measured | 600 | 1 |
| fx_events_per_cast | 76 | 1 |
| mem_delta_bytes_total | 0 | - |
| mem_delta_mb_per_10min_extrapolated | 0 | - |
| peak_rss_mb | 71.8 | 1 |
| pool_acquire_count | 180 | 1 |
| pool_release_count | 180 | 1 |
| s8_resident_bytes_declared | 1792 | 1 |
| s8_resident_bytes_per_run | 0 | - |
| s8_resident_cap_bytes | 4096 | 1 |
| s8_runs_measured | 200 | 1 |
| sfx_events_per_cast | 34 | 1 |
| sfx_events_strict_bound | 58 | 1 |
| shots_spawned | 180 | 1 |
| spawn_denied_count | 3 | 1 |
| string_concat | 0 | - |
| tick_avg_us | 134.8 | 1.85 |
| tick_p99_ms | 0.356 | 2.2 |
| tick_p99_us | 356 | 2.2 |
| tiny_pool_denied | 4 | 1 |
| tiny_pool_spawned | 4 | 1 |
| ui_child_adds_after_build | 0 | - |
| ui_child_frees | 0 | - |
| ui_edit_p95_ms | 0.001 | 2 |
| ui_edit_p95_us | 1 | 2 |
| ui_tree_builds | 1 | 1 |

