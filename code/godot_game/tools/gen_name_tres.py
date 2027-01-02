#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M0-03b · 名字/文案表生成器：S5 §4.6 名字表 + 术式名 + 附性名 + 逆法名 + 警告码表
→ `code/godot_game/data/config/name_tables.tres`。

真源与口径：
  - 名字（30 条 `name.*`）：`code/rule_kernel/s5_registry.py` 的 `NAME_TABLE`
    是 S5 §4.6 的唯一落值处（s5_verify 的 §4.8.6 对账已在 CI 每轮核对 GDD 与实现），
    本生成器**不另立第二份表**，只做「导出 + 交叉核对」。
  - 术式名 / 附性名 / 逆法名：`s2_resolve.py` 的 `TECH_NAME(_EN)` / `AFFINITY_NAME` / `LAW_NAME_(ZH|EN)`。
  - 警告码与参数个数：`s2_resolve.py` 的 `WARN_ARGLEN`（S2 §4.10 八码）。
交叉核对（任一不成立即抛错，不下默认值）：
  ① `s2_resolve.MAIN_CHAR/TRACE_CHAR_ZH` 与 `NAME_TABLE` 逐项一致；
  ② `WARN_ARGLEN` 恰 8 码且与 GDD-S2 §4.10 列出的码集合一致；
  ③ `elem_zh` 索引序必须是 木0 火1 土2 金3 水4 虚5（用户 2026-12-24 裁定）。
用法：`python -X utf8 code/godot_game/tools/gen_name_tres.py [--check]`
"""

from __future__ import annotations

import io
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
KERNEL = os.path.join(ROOT, "code", "rule_kernel")
OUT = os.path.join(ROOT, "code", "godot_game", "data", "config", "name_tables.tres")
GDD_S2 = os.path.join(ROOT, "design", "gdd", "systems", "ratio-resolver.md")

sys.path.insert(0, KERNEL)
import s5_registry as S5          # noqa: E402
import s2_resolve as S2           # noqa: E402

ELEM_CODE = ["WOOD", "FIRE", "EARTH", "METAL", "WATER", "VOID"]
ELEM_ZH = ["木", "火", "土", "金", "水", "虚"]
SEAT_KIND_CODES = ["MAIN", "NEXT", "TRACE", "STAIN"]
SEAT_KIND_ZH = ["主", "次", "痕", "染"]
LAW_CODES = ["LAW_WOOD", "LAW_FIRE", "LAW_EARTH", "LAW_METAL", "LAW_WATER", "LAW_FULL_HEX"]


def _fail(msg: str) -> None:
    raise SystemExit("[gen_name_tres] 硬失败：" + msg)


def collect() -> dict:
    nt = S5.NAME_TABLE

    # ① 名字 30 条：按「scale → char.main → char.trace → char.combine → suffix → core」稳定序
    order = []
    order += ["name.scale." + s for s in ("SHU", "FA", "ZONG", "JIN")]
    order += ["name.char.main." + c for c in ELEM_CODE]
    order += ["name.char.trace." + c for c in ELEM_CODE[:5]]
    order += ["name.char.combine." + k.split("name.char.combine.")[1]
              for k in sorted(nt) if k.startswith("name.char.combine.")]
    order += ["name.suffix.VOID", "name.core.VOID_MAIN", "name.core.PAN",
              "name.core.PERFECT", "name.core.VOID_ONLY"]
    missing = [k for k in order if k not in nt]
    if missing:
        _fail("NAME_TABLE 缺 key：%s" % missing)
    if len(order) != len(nt):
        _fail("NAME_TABLE 条数 %d 与预期 %d 不符（多出 %s）"
              % (len(nt), len(order), sorted(set(nt) - set(order))))

    # ② 交叉核对：S2 §3.4 字表 ≡ NAME_TABLE
    for a in range(5):
        if S2.MAIN_CHAR[a] != nt["name.char.main." + ELEM_CODE[a]][0]:
            _fail("主字不一致 attr=%d" % a)
        if S2.TRACE_CHAR_ZH[a] != nt["name.char.trace." + ELEM_CODE[a]][0]:
            _fail("痕字不一致 attr=%d" % a)
    if S2.MAIN_CHAR[5] != nt["name.char.main.VOID"][0]:
        _fail("虚代主字不一致")
    for sc in ("SHU", "FA", "ZONG", "JIN"):
        if S2.SCALE_ZH[sc] != nt["name.scale." + sc][0]:
            _fail("规模名不一致 %s" % sc)

    # ③ 警告码：恰 8 码，且 GDD-S2 §4.10 提到过
    codes = list(S2.WARN_ARGLEN.keys())
    if len(codes) != 8:
        _fail("警告码 %d 个（应 8）" % len(codes))
    gdd = io.open(GDD_S2, encoding="utf-8").read()
    for c in codes:
        if c not in gdd:
            _fail("GDD-S2 未出现警告码 %s（口径不一致）" % c)
    arglen = [int(S2.WARN_ARGLEN[c]) for c in codes]

    # ④ 属性索引序
    if ELEM_ZH != ["木", "火", "土", "金", "水", "虚"]:
        _fail("属性索引序必须 木0 火1 土2 金3 水4 虚5")

    return {
        "name_keys": order,
        "name_zh": [nt[k][0] for k in order],
        "name_en": [nt[k][1] for k in order],
        "elem_zh": ELEM_ZH,
        "elem_code": ELEM_CODE,
        "technique_zh": [S2.TECH_NAME[a] for a in range(6)],
        "technique_en": [S2.TECH_NAME_EN[a] for a in range(6)],
        "affinity_zh": [S2.AFFINITY_NAME[a] for a in range(5)],
        "law_codes": LAW_CODES,
        "law_zh": [S2.LAW_NAME_ZH[c] for c in LAW_CODES],
        "law_en": [S2.LAW_NAME_EN[c] for c in LAW_CODES],
        "warn_codes": codes,
        "warn_arglen": arglen,
        "seat_kind_codes": SEAT_KIND_CODES,
        "seat_kind_zh": SEAT_KIND_ZH,
        "sep": S2.SEP,
    }


def _q(s: str) -> str:
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(d: dict) -> str:
    lines = [
        '[gd_resource type="Resource" load_steps=2 format=3]',
        "",
        '[ext_resource type="Script" path="res://src/core/data/name_tables.gd" id="1_tbl"]',
        "",
        "[resource]",
        'script = ExtResource("1_tbl")',
    ]
    for k in ("name_keys", "name_zh", "name_en", "elem_zh", "elem_code",
              "technique_zh", "technique_en", "affinity_zh",
              "law_codes", "law_zh", "law_en",
              "warn_codes", "seat_kind_codes", "seat_kind_zh"):
        lines.append("%s = PackedStringArray(%s)" % (k, ", ".join(_q(x) for x in d[k])))
    lines.append("warn_arglen = PackedInt32Array(%s)" % ", ".join(str(x) for x in d["warn_arglen"]))
    lines.append("sep = %s" % _q(d["sep"]))
    return "\n".join(lines) + "\n"


def main() -> int:
    d = collect()
    txt = render(d)
    check_only = "--check" in sys.argv
    old = io.open(OUT, encoding="utf-8").read() if os.path.isfile(OUT) else ""
    if check_only:
        if old != txt:
            print("[gen_name_tres] 不一致（需要重新生成）")
            return 1
        print("[gen_name_tres] 一致 ✓")
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("[gen_name_tres] 写出 %s｜名字 %d 条｜警告码 %d｜术式名 %d｜逆法名 %d"
          % (os.path.relpath(OUT, ROOT), len(d["name_keys"]), len(d["warn_codes"]),
             len(d["technique_zh"]), len(d["law_codes"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
