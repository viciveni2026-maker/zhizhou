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

## 常用命令

```powershell
# 布局与分层验收（M0-01）
& 'C:\Users\13654\python\312\python.exe' -X utf8 code\godot_game\tools\check_layout.py

# 启动自检（headless，不弹窗）
& 'C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe' `
  --headless --path code\godot_game -- --boot-check

# 数据表同步（单向）
& 'C:\Users\13654\pwsh\7.7.1\pwsh.exe' -NoProfile -File code\godot_game\tools\sync_data.ps1 -DryRun
```

## 纪律

- 只读 `design/` 与 ART-001；口径问题只登记（各 GDD 附录 C / `docs/architecture/2026-12-26-阻塞项台账.md`）
- **不铺图标产能**：M0 只做 3 个 formId 的 downscale 对照实验（`M0-10`），47/188 张数待 M0 证据
- 全整数、无浮点 / `rand` / 墙钟；同 seed byte-equal
