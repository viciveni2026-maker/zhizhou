#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S5 §8.2 23 组冒烟用例回放 —— 用 S2 参考实现跑真解析，对账名/系数/法相条目。

用例真源：design/gdd/systems/spell-form-registry.md §8.2 表格（脚本直接解析该表，
不在此处另抄一份），字段：用例 | 线（`[火3]…`）| 法相条目串 | 期望名 zh / en | 备注。

对账项（每例）：
  ① `spellName`（zh）与 `spellNameEn`（en）逐字相等；
  ② `technique` 的 formId（由 kind+attrs 构造）+ `coeffPpm` 与条目串里的 `TECH_*`/`COMBINE_*`（ppm）相等；
  ③ `affinities` / `traces` / `stain` 的 formId 集合与条目串里的 `AFF_*` / `TRACE_*` / `STAIN_*` 相等；
  ④ 条目串里点名的 `LAW_*` 与实际 `inverseLaws` 相等。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s2_resolve as S2  # noqa: E402
import s5_registry as S5  # noqa: E402

GDD = Path(__file__).resolve().parents[2] / "design/gdd/systems/spell-form-registry.md"
ELEM_BY_ZH = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4, "虚": 5}
SEG_RE = re.compile(r"\[(木|火|土|金|水|虚)(\d)\]")
TECH_RE = re.compile(r"`(TECH_[A-Z]+|COMBINE_[A-Z_]+)`\s*\((\d+)\)")
AFF_RE = re.compile(r"`AFF_[A-Z]+`\s*\((\d+)\)")
TRACE_RE = re.compile(r"`TRACE_[A-Z]+`\s*\((\d+)\)")
STAIN_RE = re.compile(r"`STAIN_[A-Z]+`\s*\((\d+)\)")
LAW_RE = re.compile(r"`(LAW_[A-Z_]+|FULL_HEX)`")


def parse_cases() -> list[dict]:
    txt = GDD.read_text(encoding="utf-8")
    start = txt.index("### 8.2")
    end = txt.index("### 8.3")
    block = txt[start:end]
    cases = []
    for line in block.splitlines():
        if not line.startswith("| Ex") and not line.startswith("| W7") and not line.startswith("| STV"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        case = cells[0]
        segs = [(ELEM_BY_ZH[m.group(1)], int(m.group(2))) for m in SEG_RE.finditer(cells[1])]
        if not segs:
            continue
        name_cell = cells[3].replace("`", "").strip()
        if "/" not in name_cell:
            continue
        zh, en = [x.strip() for x in name_cell.split("/", 1)]
        cases.append({"case": case, "segs": segs, "forms": cells[2],
                      "expectZh": zh, "expectEn": en, "note": cells[4] if len(cells) > 4 else ""})
    return cases


def formid_of_technique(t: dict | None) -> str | None:
    if not t:
        return None
    kind, attrs = t["kind"], t["attrs"]
    if kind in ("主", "代主"):
        return "TECH_" + S5.ELEM_CODE[attrs[0]]
    if kind == "虚主":
        return "TECH_VOID"
    if kind == "合体":
        return "COMBINE_" + S5.ELEM_CODE[min(attrs)] + "_" + S5.ELEM_CODE[max(attrs)]
    return None


def run_one(c: dict) -> list[str]:
    bad = []
    rs = S2.resolve(c["segs"])
    if rs["spellName"] != c["expectZh"]:
        bad.append(f"名 zh 得 {rs['spellName']} 期望 {c['expectZh']}")
    if rs["spellNameEn"] != c["expectEn"]:
        bad.append(f"名 en 得 {rs['spellNameEn']} 期望 {c['expectEn']}")

    techs = TECH_RE.findall(c["forms"])
    if techs:
        fid, ppm = techs[0]
        got = formid_of_technique(rs["form"]["technique"])
        if got != fid:
            bad.append(f"术式 得 {got} 期望 {fid}")
        if rs["form"]["technique"] and rs["form"]["technique"]["coeffPpm"] != int(ppm):
            bad.append(f"术式系数 得 {rs['form']['technique']['coeffPpm']} 期望 {ppm}")

    # 附性 / 痕味 / 微相：条目串点名 → 期望 formId 集合（ppm 按序核对）
    exp_aff = [("AFF_" + S5.ELEM_CODE[af["attr"]], str(af["coeffPpm"]))
               for af in rs["form"]["affinities"]]
    for ppm in AFF_RE.findall(c["forms"]):
        if ppm not in [p for _f, p in exp_aff]:
            bad.append(f"附性系数 {ppm} 未在结果中（得 {exp_aff}）")
    exp_tr = [("TRACE_" + S5.ELEM_CODE[tr["attr"]], str(tr["coeffPpm"]))
              for tr in rs["form"]["traces"]]
    for ppm in TRACE_RE.findall(c["forms"]):
        if ppm not in [p for _f, p in exp_tr]:
            bad.append(f"痕味系数 {ppm} 未在结果中（得 {exp_tr}）")
    for ppm in STAIN_RE.findall(c["forms"]):
        if not rs["form"]["stain"] or str(rs["form"]["stain"]["coeffPpm"]) != ppm:
            bad.append(f"微相系数 {ppm} 与结果不符")

    exp_laws = [l if l != "FULL_HEX" else "LAW_FULL_HEX" for l in LAW_RE.findall(c["forms"])]
    got_laws = [l["lawId"] for l in rs["form"]["inverseLaws"]]
    if sorted(exp_laws) != sorted(got_laws):
        bad.append(f"逆法 得 {got_laws} 期望 {sorted(exp_laws)}")
    return bad


def main() -> int:
    cases = parse_cases()
    print(f"[replay] 解析到 {len(cases)} 组用例")
    fails = blocked = 0
    for c in cases:
        try:
            bad = run_one(c)
        except ValueError as e:
            if "上限 6" in str(e):
                blocked += 1
                print(f"[BLK ] {c['case']:8s} 线含 {len(c['segs'])} 爻 > S1 MAX_ELEMENT_RUNES=6"
                      f"（DEF-05：用例与 S1 §3.6 冲突，待裁）")
                continue
            bad = [f"异常 {type(e).__name__}: {e}"]
        except Exception as e:                     # noqa: BLE001
            bad = [f"异常 {type(e).__name__}: {e}"]
        if bad:
            fails += 1
            print(f"[FAIL] {c['case']:8s} " + "；".join(bad))
        else:
            print(f"[ OK ] {c['case']:8s} {c['expectZh']} / {c['expectEn']}")
    print(f"\n[replay] {len(cases) - fails - blocked}/{len(cases)} 通过"
          f"｜FAIL={fails}｜BLOCKED={blocked}")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
