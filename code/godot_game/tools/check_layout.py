#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M0-01 验收：游戏工程分层目录与架构 §5 逐条对应。

用法：
    python -X utf8 code/godot_game/tools/check_layout.py
    python -X utf8 code/godot_game/tools/check_layout.py --json out.json

判据（M0-PLAN-001 M0-01）：
  L1 目录树齐全（src/{core,combat,run,meta,platform,ui,tools} + data/* + scenes/* + assets/*）
  L2 src/core/** 内无 `extends Node`（core 层必须纯 RefCounted）
  L3 主场景 = res://scenes/boot.tscn，且文件存在
  L4 渲染基线 = gl_compatibility（M0 决策 ①）
  L5 scripts-only 铁律：src/tools/** 不 extends Node（S14 横切必须是纯 RefCounted）
退出码：0 PASS / 1 FAIL
"""
import io
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

REQUIRED_DIRS = [
    "src/core/s1_weight", "src/core/s3_adjacency", "src/core/s2_ratio",
    "src/core/s5_form", "src/core/s6_preview",
    "src/combat", "src/run", "src/meta", "src/platform",
    "src/ui/loom", "src/ui/hud", "src/ui/codex", "src/tools/balance",
    "data/catalogs", "data/config", "data/forms", "data/enemies",
    "data/run", "data/codex", "data/balance", "data/locale", "data/platform",
    "scenes", "scenes/hud", "scenes/m0", "scenes/c_layer",
    "assets/ui/form", "assets/c_layer",
    "tools", "tests/unit", "tests/m0",
]

REQUIRED_FILES = [
    "project.godot",
    "scenes/boot.tscn",
    "src/boot.gd",
    "src/core/const.gd",
]

EXTENDS_NODE = re.compile(r"^\s*extends\s+(Node|Node2D|Node3D|Control|CanvasLayer)\b", re.M)


def scan_gd(rel_dir: str):
    """返回 [(相对路径, 是否 extends Node*)]"""
    out = []
    base = os.path.join(ROOT, rel_dir)
    if not os.path.isdir(base):
        return out
    for dirpath, _dirnames, filenames in os.walk(base):
        for fn in filenames:
            if not fn.endswith(".gd"):
                continue
            p = os.path.join(dirpath, fn)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            with io.open(p, encoding="utf-8") as f:
                src = f.read()
            out.append((rel, bool(EXTENDS_NODE.search(src))))
    return out


TIER_NAMES_ALL = ["未成", "痕二", "痕一", "次四", "次三", "次二", "次一", "主"]
REL_ZH_ALL = ["叠", "生", "承", "役", "激", "乱"]
WARN_CODES8 = ["WARN_CLIFF_DROP", "WARN_VOID_LOST", "WARN_NEAR_UP", "WARN_NEAR_DOWN",
               "WARN_SEAT_FULL", "WARN_OVERLOAD", "WARN_PURE_PAN", "INFO_LAW_NOT_PRESENT"]


def main() -> int:
    checks = []

    missing_dirs = [d for d in REQUIRED_DIRS if not os.path.isdir(os.path.join(ROOT, d))]
    missing_files = [f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(ROOT, f))]
    checks.append({
        "id": "L1",
        "name": "目录树齐全（架构 §5）",
        "pass": not missing_dirs and not missing_files,
        "missing_dirs": missing_dirs,
        "missing_files": missing_files,
    })

    core_violations = [rel for rel, is_node in scan_gd("src/core") if is_node]
    checks.append({
        "id": "L2",
        "name": "src/core/** 无 extends Node（纯 RefCounted）",
        "pass": not core_violations,
        "violations": core_violations,
        "scanned": len(scan_gd("src/core")),
    })

    proj = os.path.join(ROOT, "project.godot")
    main_scene = ""
    renderer = ""
    if os.path.isfile(proj):
        with io.open(proj, encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r'^run/main_scene="([^"]+)"', txt, re.M)
        main_scene = m.group(1) if m else ""
        m2 = re.search(r'^renderer/rendering_method="([^"]+)"', txt, re.M)
        renderer = m2.group(1) if m2 else ""
    scene_ok = main_scene == "res://scenes/boot.tscn" and os.path.isfile(
        os.path.join(ROOT, "scenes", "boot.tscn"))
    checks.append({
        "id": "L3",
        "name": "主场景 = res://scenes/boot.tscn",
        "pass": scene_ok,
        "main_scene": main_scene,
    })
    checks.append({
        "id": "L4",
        "name": "渲染基线 = gl_compatibility（M0 决策 ①）",
        "pass": renderer == "gl_compatibility",
        "renderer": renderer,
    })

    tools_violations = [rel for rel, is_node in scan_gd("src/tools") if is_node]
    checks.append({
        "id": "L5",
        "name": "src/tools/** 不 extends Node（S14 横切纯 RefCounted）",
        "pass": not tools_violations,
        "violations": tools_violations,
    })

    # M0-02 · L6：data/config 数值表就位，且 .tres 挂的脚本真实存在
    want_tables = ["thresholds", "tier_coeffs", "casting_consts", "contrib_table", "char_tables"]
    cfg = os.path.join(ROOT, "data", "config")
    bad_tables = []
    for t in want_tables:
        p = os.path.join(cfg, t + ".tres")
        if not os.path.isfile(p):
            bad_tables.append((t + ".tres", "缺文件"))
            continue
        with io.open(p, encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r'\[ext_resource type="Script" path="res://([^"]+)"', txt)
        if not m:
            bad_tables.append((t + ".tres", "无 ext_resource Script"))
            continue
        script_rel = m.group(1)
        if not os.path.isfile(os.path.join(ROOT, script_rel.replace("/", os.sep))):
            bad_tables.append((t + ".tres", "脚本不存在：" + script_rel))
        if "script = ExtResource(" not in txt:
            bad_tables.append((t + ".tres", "缺 script 赋值"))
    checks.append({
        "id": "L6",
        "name": "data/config 5 张数值表就位且脚本可解析（M0-02）",
        "pass": not bad_tables,
        "violations": [f"{a}: {b}" for a, b in bad_tables],
    })

    # M0-03 · L7：S1/S3/S2 内核 + 唯一入口 + 基线 + 重放测试就位，且内核仍是纯 RefCounted
    want_core = [
        "src/core/s1_weight/s1_weight.gd",
        "src/core/s3_adjacency/s3_adjacency.gd",
        "src/core/s2_ratio/s2_ratio.gd",
        "src/core/resolve_facade.gd",
    ]
    want_evid = ["tests/golden/s2_vectors.json", "tests/unit/test_s2_vectors.gd",
                 "tools/gen_s2_baseline.py"]
    bad_core = []
    for rel in want_core + want_evid:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            bad_core.append(rel + "：缺文件")
    for rel in want_core[:3]:
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if os.path.isfile(p):
            with io.open(p, encoding="utf-8") as f:
                txt = f.read()
            if "extends Node" in txt or "extends RefCounted" not in txt:
                bad_core.append(rel + "：不是纯 RefCounted（extends Node 或未继承 RefCounted）")
    checks.append({
        "id": "L7",
        "name": "S1/S3/S2 内核 + ResolveFacade + 基线/测试就位（M0-03）",
        "pass": not bad_core,
        "violations": bad_core,
    })

    # M0-04 · L8：比例环 HUD（Control + _draw，不建子节点）+ 三档尺寸冻结 + 几何单测就位
    bad_hud = []
    hud_files = [
        "src/ui/hud/ratio_ring.gd",
        "scenes/hud/ratio_ring.tscn",
        "tests/unit/test_ratio_ring.gd",
        "tests/tools/render_ratio_ring.gd",
    ]
    for rel in hud_files:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            bad_hud.append(rel + "：缺文件")
    ring_p = os.path.join(ROOT, "src", "ui", "hud", "ratio_ring.gd")
    if os.path.isfile(ring_p):
        with io.open(ring_p, encoding="utf-8") as f:
            txt = f.read()
        if "extends Control" not in txt:
            bad_hud.append("ratio_ring.gd：必须是 Control（环本身是 Control，不进 Node2D）")
        for child_api in ("add_child(", "instantiate()", "Label.new(", "Sprite2D.new("):
            if child_api in txt:
                bad_hud.append(f"ratio_ring.gd：出现子节点 API {child_api}（任务卡要求 Control + _draw 不建子节点）")
        if "SIZES = [96, 48, 24]" not in txt:
            bad_hud.append("ratio_ring.gd：三档尺寸（96/48/24）未按 A11Y §4 冻结")
        if "thresholds.tres" not in txt:
            bad_hud.append("ratio_ring.gd：阈值/档名必须来自 thresholds.tres（不得自持数值）")
    checks.append({
        "id": "L8",
        "name": "比例环 HUD（Control + _draw / 三档冻结 / 阈值外置 / 单测就位）（M0-04）",
        "pass": not bad_hud,
        "violations": bad_hud,
    })

    # M0-03b · L9：名字 / 警告 / 判定明细四件（extends RefCounted + 字表外置 + 八码齐备）
    bad_name = []
    name_files = [
        "data/config/name_tables.tres",
        "src/core/data/name_tables.gd",
        "src/core/s5_form/name_builder.gd",
        "src/core/s2_ratio/warn_rules.gd",
        "src/core/s2_ratio/trace_builder.gd",
        "tools/gen_name_tres.py",
        "tests/unit/test_s2_vectors.gd",
    ]
    for rel in name_files:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            bad_name.append(rel + "：缺文件")

    for rel in ("src/core/s5_form/name_builder.gd", "src/core/s2_ratio/warn_rules.gd",
                "src/core/s2_ratio/trace_builder.gd"):
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            continue
        with io.open(p, encoding="utf-8") as f:
            txt = f.read()
        if "extends RefCounted" not in txt:
            bad_name.append(rel + "：内核件必须 extends RefCounted（不得挂节点）")
        for lit in TIER_NAMES_ALL:
            if "\"" + lit + "\"" in txt:
                bad_name.append(rel + f"：出现档名字面量「{lit}」（须走 thresholds.tres）")
        for lit in REL_ZH_ALL:
            if "\"" + lit + "\"" in txt:
                bad_name.append(rel + f"：出现关系中文字面量「{lit}」（须走 contrib_table）")

    tres_p = os.path.join(ROOT, "data", "config", "name_tables.tres")
    if os.path.isfile(tres_p):
        with io.open(tres_p, encoding="utf-8") as f:
            tres = f.read()
        if "name.suffix.VOID" not in tres:
            bad_name.append("name_tables.tres：缺 name.suffix.VOID（虚后缀）")
        for code8 in WARN_CODES8:
            if code8 not in tres:
                bad_name.append("name_tables.tres：缺警告码 " + code8)
    checks.append({
        "id": "L9",
        "name": "名字 / 警告 / 判定明细（RefCounted / 字表外置 / 八码齐备 / 重放就位）（M0-03b）",
        "pass": not bad_name,
        "violations": bad_name,
    })

    # M0-05/06 · L10：警告三层（全局栏 / 环外缘 / 行尾 tag）+ 悬崖双态（⚠ / ✕）
    bad_warn = []
    warn_files = [
        "src/ui/hud/warning_bar.gd",
        "src/ui/hud/warn_priority.gd",
        "src/ui/hud/cliff_warn.gd",
        "tests/unit/test_warn_ui.gd",
        "tests/tools/render_warning_bar.gd",
    ]
    for rel in warn_files:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            bad_warn.append(rel + "：缺文件")

    bar_p = os.path.join(ROOT, "src", "ui", "hud", "warning_bar.gd")
    if os.path.isfile(bar_p):
        with io.open(bar_p, encoding="utf-8") as f:
            bar_txt = f.read()
        if "extends Control" not in bar_txt:
            bad_warn.append("warning_bar.gd：必须是 Control（三层承载是 Control + _draw）")
        for child_api in ("add_child(", "instantiate()", "Label.new(", "Sprite2D.new("):
            if child_api in bar_txt:
                bad_warn.append(f"warning_bar.gd：出现子节点 API {child_api}（要求零子节点）")
        if "PackedInt32Array([5" in bar_txt or "5, 10, 15, 20" in bar_txt:
            bad_warn.append("warning_bar.gd：出现阈值序列字面量（须走 thresholds.tres）")
        for lit in TIER_NAMES_ALL:
            if "\"" + lit + "\"" in bar_txt:
                bad_warn.append(f"warning_bar.gd：出现档名字面量「{lit}」")

    prio_p = os.path.join(ROOT, "src", "ui", "hud", "warn_priority.gd")
    if os.path.isfile(prio_p):
        with io.open(prio_p, encoding="utf-8") as f:
            prio_txt = f.read()
        if "extends RefCounted" not in prio_txt:
            bad_warn.append("warn_priority.gd：必须是纯 RefCounted")
        for frozen in ("MAX_BAR := 1", "MAX_RING := 2", "MAX_TAG_PER_ATTR := 1"):
            if frozen not in prio_txt:
                bad_warn.append(f"warn_priority.gd：配额常量未冻结（缺 {frozen}）")
        for lit in TIER_NAMES_ALL:
            if "\"" + lit + "\"" in prio_txt:
                bad_warn.append(f"warn_priority.gd：出现档名字面量「{lit}」")

    cliff_p = os.path.join(ROOT, "src", "ui", "hud", "cliff_warn.gd")
    if os.path.isfile(cliff_p):
        with io.open(cliff_p, encoding="utf-8") as f:
            cliff_txt = f.read()
        if "extends RefCounted" not in cliff_txt:
            bad_warn.append("cliff_warn.gd：必须是纯 RefCounted")
        if "WARN_TRIANGLE" not in cliff_txt or "CROSS_SQUARE" not in cliff_txt:
            bad_warn.append("cliff_warn.gd：⚠ / ✕ 双态图标未落（缺 WARN_TRIANGLE / CROSS_SQUARE）")
        if "HOLLOW_RING" not in cliff_txt:
            bad_warn.append("cliff_warn.gd：缺 info 空心小环（逆法未现不占红/黄配额）")
        if "PATH_SACRIFICED" not in cliff_txt or "PATH_REMOVED" not in cliff_txt:
            bad_warn.append("cliff_warn.gd：虚显失效两条路径未区分（移除虚爻 / 虚被舍）")
        for lit in TIER_NAMES_ALL:
            if "\"" + lit + "\"" in cliff_txt:
                bad_warn.append(f"cliff_warn.gd：出现档名字面量「{lit}」")

    checks.append({
        "id": "L10",
        "name": "警告三层 + 悬崖双态（栏≤1 / 环外≤2 / tag≤1 / ⚠✕ + 虚失效两路径）（M0-05/06）",
        "pass": not bad_warn,
        "violations": bad_warn,
    })

    # M0-07 · L11：C 层水墨低保真（灰墨贴片 / shd_c_layer_grade / Z0–Z1 封顶 / 全灰阶）
    bad_c = []
    c_tiles = [
        "assets/c_layer/bg_room_a_floor.png",
        "assets/c_layer/bg_room_a_wall.png",
        "assets/c_layer/bg_room_boss_floor.png",
        "assets/c_layer/bg_overlay_ink_01.png",
        "assets/c_layer/bg_curtain_01.png",
    ]
    for rel in c_tiles:
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            bad_c.append(rel + "：缺贴片")
        elif os.path.getsize(p) < 200:
            bad_c.append(rel + "：贴片文件过小（疑似空图）")
    if len(c_tiles) < 3 or len(c_tiles) > 5:
        bad_c.append(f"C 层贴片数量 {len(c_tiles)} 不在 3–5 张（任务卡 M0-07）")

    shd_p = os.path.join(ROOT, "assets", "shaders", "shd_c_layer_grade.gdshader")
    if not os.path.isfile(shd_p):
        bad_c.append("assets/shaders/shd_c_layer_grade.gdshader：缺文件")
    else:
        with io.open(shd_p, encoding="utf-8") as f:
            shd_txt = f.read()
        for uni in ("brightness_cap", "paper_luma", "sat_cap", "ink_levels", "density_darken"):
            if "uniform" not in shd_txt or uni not in shd_txt:
                bad_c.append(f"shd_c_layer_grade：缺 uniform {uni}")
        if "EMISSION" in shd_txt:
            bad_c.append("shd_c_layer_grade：出现 EMISSION（C 层不发光）")
        if "COLOR" not in shd_txt:
            bad_c.append("shd_c_layer_grade：未写 COLOR 输出")

    for rel in ("scenes/c_layer/room_a.tscn", "scenes/c_layer/room_boss.tscn"):
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            bad_c.append(rel + "：缺场景")
            continue
        with io.open(p, encoding="utf-8") as f:
            tscn_txt = f.read()
        import re as _re
        for m in _re.finditer(r"z_index\s*=\s*(-?\d+)", tscn_txt):
            z = int(m.group(1))
            if z < 0 or z > 1:
                bad_c.append(f"{rel}：z_index={z} 越过 Z1（C 层封 Z0–Z1，永不越 Z3）")
        if "shd_c_layer_grade" not in tscn_txt:
            bad_c.append(f"{rel}：未挂 shd_c_layer_grade 材质")

    for rel in ("tools/gen_c_layer_tiles.gd", "tools/gen_c_layer_scenes.gd",
                "tests/unit/test_c_layer.gd", "tests/tools/render_c_layer.gd"):
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            bad_c.append(rel + "：缺文件")

    t_p = os.path.join(ROOT, "tools", "gen_c_layer_tiles.gd")
    if os.path.isfile(t_p):
        with io.open(t_p, encoding="utf-8") as f:
            t_txt = f.read()
        if "L_PAPER_ECHO" not in t_txt:
            bad_c.append("gen_c_layer_tiles.gd：缺露白上限常量（防越 G11 亮度上限）")
        for lit in ("emission", "light("):
            if lit in t_txt:
                bad_c.append(f"gen_c_layer_tiles.gd：出现发光相关 {lit}")

    checks.append({
        "id": "L11",
        "name": "C 层水墨低保真（3–5 贴片 / shd_c_layer_grade / Z0–Z1 封顶 / 无自发光）（M0-07）",
        "pass": not bad_c,
        "violations": bad_c,
    })

    # M0-08 · L12：灰盒战斗（平行数组 / 常量集中 / 池预分配 / 事件环零 append / perf 落盘达标）
    bad_f = []
    combat_files = [
        "src/combat/combat_consts.gd",
        "src/combat/event_ring.gd",
        "src/combat/combat_world.gd",
        "src/combat/arena_view.gd",
        "tools/gen_m0_arena.gd",
        "tests/unit/test_combat_120.gd",
        "tests/tools/render_arena_120.gd",
    ]
    for rel in combat_files:
        if not os.path.isfile(os.path.join(ROOT, rel.replace("/", os.sep))):
            bad_f.append(rel + "：缺文件")

    consts_p = os.path.join(ROOT, "src", "combat", "combat_consts.gd")
    if os.path.isfile(consts_p):
        with io.open(consts_p, encoding="utf-8") as f:
            consts_txt = f.read()
        for frozen in ("EVENT_BUFFER_CAP := 128", "ENEMY_BULLET_CAP := 128",
                       "MAX_ENEMIES_ALIVE := 24", "ENEMY_POOL_CAP := 32",
                       "HIT_PROXY_POOL_CAP := 128", "QUERY_MAX_PER_FRAME := 18"):
            if frozen not in consts_txt:
                bad_f.append(f"combat_consts.gd：常量未按 GDD 冻结（缺 {frozen}）")

    world_p = os.path.join(ROOT, "src", "combat", "combat_world.gd")
    if os.path.isfile(world_p):
        with io.open(world_p, encoding="utf-8") as f:
            world_txt = f.read()
        if "PackedFloat32Array" not in world_txt:
            bad_f.append("combat_world.gd：未使用平行数组（PackedFloat32Array）")
        for cls_new in ("Shot.new(", "EnemyBullet.new(", "Enemy.new("):
            if cls_new in world_txt:
                bad_f.append(f"combat_world.gd：tick 路径出现 {cls_new}（要求池预分配、零分配）")
        for lit in ("128", "120"):
            if f"= {lit}" in world_txt or f"[{lit}]" in world_txt:
                bad_f.append(f"combat_world.gd：出现裸阈值字面量 {lit}（须走 combat_consts）")

    ring_p = os.path.join(ROOT, "src", "combat", "event_ring.gd")
    if os.path.isfile(ring_p):
        with io.open(ring_p, encoding="utf-8") as f:
            ring_txt = f.read()
        if ".append(" in ring_txt:
            bad_f.append("event_ring.gd：出现 append（要求预分配 + 下标写入，避免每帧扩容抖动）")
        if "EVENT_BUFFER_CAP" not in ring_txt:
            bad_f.append("event_ring.gd：容量未取 combat_consts")

    arena_p = os.path.join(ROOT, "scenes/m0/arena_120.tscn")
    if not os.path.isfile(arena_p):
        bad_f.append("scenes/m0/arena_120.tscn：缺场景")
    else:
        with io.open(arena_p, encoding="utf-8") as f:
            arena_txt = f.read()
        if "arena_view.gd" not in arena_txt:
            bad_f.append("arena_120.tscn：根未挂 arena_view.gd")

    perf_p = os.path.join(ROOT, "..", "..", "production", "m0", "report", "perf.json")
    perf_p = os.path.normpath(perf_p)
    if not os.path.isfile(perf_p):
        bad_f.append("production/m0/report/perf.json：缺落盘性能证据")
    else:
        with io.open(perf_p, encoding="utf-8") as f:
            perf = json.load(f)
        if perf.get("verdict") != "PASS":
            bad_f.append(f"perf.json：verdict={perf.get('verdict')}（要求 PASS）")
        tick_p99 = perf.get("tick_p99_ms", 99.0)
        if float(tick_p99) > float(perf.get("gate_tick_p99_ms", 1.0)):
            bad_f.append(f"perf.json：tick p99={tick_p99} 超门")
        if int(perf.get("overflow_frames", 99)) != 0:
            bad_f.append("perf.json：overflow_frames != 0")

    checks.append({
        "id": "L12",
        "name": "灰盒战斗 120 弹（平行数组 / 常量集中 / 池零分配 / 事件环无 append / perf 达标）（M0-08）",
        "pass": not bad_f,
        "violations": bad_f,
    })

    # ---------- L13 M0-09 G10 12 张截图 + 落盘可重复性回执 ----------
    scr = os.path.normpath(os.path.join(ROOT, "..", "..", "production", "m0", "screens"))
    bad_f = []
    expect_shots = [
        ("g10_normal_100.png", 1280, 800), ("g10_normal_50.png", 640, 400),
        ("g10_deuteranopia_100.png", 1280, 800), ("g10_deuteranopia_50.png", 640, 400),
        ("g10_protanopia_100.png", 1280, 800), ("g10_protanopia_50.png", 640, 400),
        ("g10_tritanopia_100.png", 1280, 800), ("g10_tritanopia_50.png", 640, 400),
        ("g10_grayscale_100.png", 1280, 800), ("g10_grayscale_50.png", 640, 400),
        ("g10_preview_100.png", 1280, 800), ("g10_preview_50.png", 640, 400),
    ]
    for name, w, h in expect_shots:
        fp = os.path.join(scr, name)
        if not os.path.isfile(fp):
            bad_f.append(f"{name}：缺图")
            continue
        if os.path.getsize(fp) < 4096:
            bad_f.append(f"{name}：文件过小（疑似空图）")
    man_p = os.path.join(scr, "capture_manifest.json")
    if not os.path.isfile(man_p):
        bad_f.append("capture_manifest.json：缺落盘清单")
    else:
        with io.open(man_p, encoding="utf-8") as f:
            man = json.load(f)
        rows = man.get("files", [])
        if len(rows) != 12:
            bad_f.append(f"capture_manifest.json：条目 {len(rows)} != 12")
        seen = set()
        for r in rows:
            fn = str(r.get("file", ""))
            seen.add(fn)
            if not str(r.get("sha256", "")).strip():
                bad_f.append(f"{fn}：sha256 空")
            sz = r.get("size", [])
            if len(sz) != 2:
                bad_f.append(f"{fn}：size 非法")
                continue
            for (en, ew, eh) in expect_shots:
                if en == fn and (int(sz[0]) != ew or int(sz[1]) != eh):
                    bad_f.append(f"{fn}：尺寸 {sz[0]}x{sz[1]} != {ew}x{eh}")
        for en, _w, _h in expect_shots:
            if en not in seen:
                bad_f.append(f"{en}：manifest 无条目")
    rec_p = os.path.join(scr, "capture_recap.json")
    if not os.path.isfile(rec_p):
        bad_f.append("capture_recap.json：缺两遍 byte-equal 回执")
    else:
        with io.open(rec_p, encoding="utf-8") as f:
            rec = json.load(f)
        if not rec.get("byte_equal", False):
            bad_f.append("capture_recap.json：byte_equal != true（可重复性未达标）")
        if int(rec.get("files_found", 0)) != 12:
            bad_f.append("capture_recap.json：files_found != 12")
    # M0-09 辅助证据：五色在四型视觉下的可辨识量（色盲非阻断项，仅要求证据落盘）
    cm_p = os.path.join(scr, "a2_color_metrics.json")
    if not os.path.isfile(cm_p):
        bad_f.append("a2_color_metrics.json：缺色盲/灰度辨识度量")
    else:
        with io.open(cm_p, encoding="utf-8") as f:
            cm = json.load(f)
        for mode in ("normal", "deuteranopia", "protanopia", "tritanopia"):
            if mode not in cm.get("modes", {}):
                bad_f.append(f"a2_color_metrics.json：缺 {mode}")

    checks.append({
        "id": "L13",
        "name": "G10 固定可读性场景 12 张截图（齐全 / 命名 / 尺寸 / 两遍 byte-equal 回执 / 色盲度量）（M0-09）",
        "pass": not bad_f,
        "violations": bad_f,
    })

    failed = [c for c in checks if not c["pass"]]
    for c in checks:
        print(f"[{c['id']}] {'PASS' if c['pass'] else 'FAIL'}  {c['name']}")
        for key in ("missing_dirs", "missing_files", "violations"):
            if c.get(key):
                print(f"      {key}: {c[key]}")
        if c["id"] in ("L3", "L4"):
            print(f"      {c.get('main_scene', c.get('renderer', ''))}")
    print("-" * 72)
    print(f"PASS {len(checks) - len(failed)} / FAIL {len(failed)}")

    argv = sys.argv[1:]
    if "--json" in argv:
        out = argv[argv.index("--json") + 1] if len(argv) > argv.index("--json") + 1 else None
        payload = {
            "checker": "m0_layout",
            "root": ROOT,
            "total": len(checks),
            "failed": len(failed),
            "verdict": "PASS" if not failed else "FAIL",
            "checks": checks,
        }
        if out:
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            with io.open(out, "w", encoding="utf-8", newline="\n") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
                f.write("\n")
            print(f"json -> {out}")
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2))

    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
