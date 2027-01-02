# code/godot_game · 《织咒》正式游戏工程（Phase 4 · M0 起）

## 边界（重要，别搞混）

| 工程 | 路径 | 职责 | 谁在用 |
|---|---|---|---|
| **Spike 夹具工程** | `code/godot/` | **只**承载 `tests/`（spike1..7、golden、perf_arena、harness）。**不产出 `src/` 运行资产** | CI 12 步（`ci-l1.yml`）、`run_spikes*.ps1`、release 导出 |
| **正式游戏工程** | `code/godot_game/`（本目录） | 承载 `src/` + `data/` + `scenes/` + `assets/` 运行资产 | M0 垂直切片（`M0-PLAN-001`） |

**两工程互不 import**（Godot 不支持跨工程 `res://` 引用）。共享的只读表通过 `tools/sync_data.ps1` **单向**同步（源 → 本工程），禁止回写。

## 关键约定

- 渲染基线：**`gl_compatibility`**（M0 决策 ①；Forward+ 差异留作 R-b 单独实验）
- 主场景：`res://scenes/boot.tscn`
- `src/core/**` 与 `src/tools/**`：**必须纯 `RefCounted`**，禁 `extends Node*`（`tools/check_layout.py` 会卡）
- 阈值 / 系数只许出现在 `data/config/*.tres` 与 `src/core/const.gd`；UI / combat 层禁裸字面量
- **空目录必须放 `.gitkeep`**：`check_layout.py` 的 L1 按目录树判 PASS，而 git 不追踪空目录 —— 本地看着齐、CI checkout 后缺目录就红（2026-12-31 已在 CI 上踩过一次）

## 常用命令

```powershell
# 布局与分层验收（M0-01/02/03/03b/04/05/06/07/08，L1–L12）
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\check_layout.py

# 比例环几何单测（M0-04）：96/48/24 刻度 8·3·0、段宽阶梯、染/虚画法、悬崖 ≤2
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 120 --script res://tests/unit/test_ratio_ring.gd

# 比例环真实渲染（M0-04 视觉证据；**不能加 --headless**，要真渲染器）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --path code\godot_game --quit-after 400 --script res://tests/tools/render_ratio_ring.gd `
  -- --out production/m0/report

# 数值表生成 + 反向校验（M0-02）：GDD 表格 → data/config/*.tres
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\gen_config_tres.py
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\m0_check_tables.py

# M0-03 基线生成（GDD §8.2 Ex 向量 + golden S1/S2 + 500 随机样本 → tests/golden/s2_vectors.json）
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\gen_s2_baseline.py

# M0-03b 名字表生成 + 漂移校验（S5 §4.6 名字表 → data/config/name_tables.tres）
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\gen_name_tres.py
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\gen_name_tres.py --check

# M0-03/03b 向量重放（毫秒–秒级；逐字段比 spellName / warnings 八码 / verdictTrace 九 key，
# 并跑 E1–E8 不变量。**必须看 checks= 与「无 SCRIPT ERROR」**：GDScript 运行时错误会被吞、
# 结果仍可能打印 PASS，所以 grep 到 SCRIPT ERROR 就当失败）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 180 --script res://tests/unit/test_s2_vectors.gd

# M0-05/06 警告配额 + 悬崖双态单测（G12：栏≤1 行 / 环外≤2 枚 / tag 每属性≤1；
# 悬崖 ⚠/✕「当前 → 改后」；虚失效两路径；升档不报黄。会写 production/m0/report/g12_quota.json）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 180 --script res://tests/unit/test_warn_ui.gd `
  -- --out <报告目录>

# M0-05/06 视觉证据（1280×800 三层 + info/升档细字；**不能加 --headless**）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --path code\godot_game --quit-after 400 --script res://tests/tools/render_warning_bar.gd `
  -- --out <报告目录>

# M0-07 C 层水墨低保真（G11：灰墨贴片最亮 ≤ 纸白 60% / 全灰阶 sat≈0 / Z0–Z1 封顶）
# 1) 重新生成占位贴片与场景（只在改规格时需要）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 300 --script res://tools/gen_c_layer_tiles.gd
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --import
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 240 --script res://tools/gen_c_layer_scenes.gd
# 2) 贴片/场景/shader/脚点对比无需渲染的断言（会写 production/m0/report/c_layer.json）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 240 --script res://tests/unit/test_c_layer.gd `
  -- --out <报告目录>
# 3) 对比实测视觉证据（60/120 弹真实渲染 + contrast.json；**不能加 --headless**）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --path code\godot_game --quit-after 600 --script res://tests/tools/render_c_layer.gd `
  -- --out <报告目录>

# M0-08 灰盒战斗（同屏 120 玩家弹 + 128 敌弹 + 24 敌；事件环 128 / query ≤18 每帧 / 同 seed 确定性）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --quit-after 900 --script res://tests/unit/test_combat_120.gd `
  -- --out <报告目录>

# M0-08 性能与意图可读性实测（tick p99 / 单帧工作量 / 敌意图灰度对比；**不能加 --headless**）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --path code\godot_game --quit-after 3000 --script res://tests/tools/render_arena_120.gd `
  -- --out <报告目录>

# M0-09 G10 固定可读性场景 12 张截图（6 模式 × 2 缩放；**不能加 --headless**，需真实 GL）
# 首跑 + 复跑两遍比 sha256（同 seed byte-equal），落 production/m0/screens/capture_recap.json
& 'C:\Users\13654\pwsh\7.7.1\pwsh.exe' -NoProfile -File code\godot_game\tools\m0_capture.ps1

# 只跑一次出图（不等比对）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --path code\godot_game --quit-after 6000 --script res://tests/m0/capture.gd `
  -- --out=<截图目录>

# 色盲/灰度可辨度量（A2 证据；--check 复算比对已落盘 JSON）
python -X utf8 code\godot_game\tools\m0_color_metrics.py
python -X utf8 code\godot_game\tools\m0_color_metrics.py --check

# 数据表运行时加载自检（M0-02，headless）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game --script res://tests/unit/test_tables.gd

# 启动自检（headless，不弹窗）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game -- --boot-check

# 数据表同步（单向）
& 'C:\Users\13654\pwsh\7.7.1\pwsh.exe' -NoProfile -File code\godot_game\tools\sync_data.ps1 -DryRun
```

## 数据表口径（M0-02 起生效）

- **数值真源 = `design/gdd/**` 的表格**；`data/config/*.tres` 是它的**投影**，不是第二真源。
- 生成器 `tools/gen_config_tres.py` **不写任何数值字面量**，靠 `tools/gdd_tables.py` 解析 GDD 表格；解析不到直接报错，不补默认值。
- 改数值的正确姿势：**改 GDD → 重跑生成器 → 跑校验器**。直接改 `.tres` 会被 `m0_check_tables.py` 判 FAIL（多字段/值不符都算）。
- `.tres` 的关系顺序按代码枚举序（叠/生/承/役/激/乱），与 GDD §3.1 表格行序（叠/生/承/激/役/乱）不同；一律显式带 `relation_ids` 枚举名。

## 纪律

- 只读 `design/` 与 ART-001；口径问题只登记（各 GDD 附录 C / `docs/architecture/2026-12-26-阻塞项台账.md`）
- **不铺图标产能**：M0 只做 3 个 formId 的 downscale 对照实验（`M0-10`），47/188 张数待 M0 证据
- 全整数、无浮点 / `rand` / 墙钟；同 seed byte-equal
