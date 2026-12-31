#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S5 的**最小参考实现**：`resolveFormView`（S6 校验器需要的那部分）。

产出 S6 §3.4 依赖的 `FormView` 字段：
`nameZh/nameEn/nameSlots`、`entries[]`、`hud{cooling,entropy,panBalance}`、
`warnLines[]`、`traceLines[]`、`miss[]`。

**只读**：一切数值来自 `s2_resolve.resolve()` 的返回对象；本文件只做**模板填充**与**取词**，
不重算 `p` / `tier` / `coeffPpm` / `熵`。词表与模板一律读 `s5_registry`。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s2_resolve as S2          # noqa: E402
import s5_registry as R          # noqa: E402

ELEM_CODE = R.ELEM_CODE
ELEM_ZH = R.ELEM_ZH

# 中文词 → en（arg.* 反查；en 渲染用）
ZH2EN = {}
for _k, _v in R.ARG_TABLE.items():
    _parts = _k.split(".", 2)
    if len(_parts) == 3:
        ZH2EN.setdefault(_parts[2], _v)


def _fmt_tmpl(pair, args, locale: str) -> str:
    zh, en = pair[0], pair[1]
    tmpl = zh if locale == "zh" else en
    out = tmpl
    for i, a in enumerate(args):
        out = out.replace("{%d}" % i, str(a) if locale == "zh" else ZH2EN.get(str(a), str(a)))
    return out


def format_coeff(ppm: int) -> str:
    """S5 `formatCoeff`：1240 → 1.24，500 → 0.50。"""
    return f"{ppm // 1000}.{abs(ppm % 1000) // 10:02d}"


def _tech_entry(state: str, tech: dict | None, locale: str):
    if state in ("PURE_PAN", "PERFECT", "VOID_ONLY") or tech is None:
        return None
    kind = tech.get("kind")
    if kind == "合体":
        a, b = tech["attrs"][0], tech["attrs"][1]
        form_id = "COMBINE_" + ELEM_CODE[a] + "_" + ELEM_CODE[b]
        if form_id not in R.ENTRIES_BY_ID:                      # 反向顺序
            form_id = "COMBINE_" + ELEM_CODE[b] + "_" + ELEM_CODE[a]
        k = "COMBINE"
    elif kind == "虚主":
        form_id, k = "TECH_VOID", "TECH"
    else:
        form_id = "TECH_" + ELEM_CODE[tech["attrs"][0]]
        k = "TECH"
    e = R.ENTRIES_BY_ID.get(form_id)
    if e is None:
        return None
    name = e["nameZh"] if locale == "zh" else e["nameEn"]
    return {"formId": form_id, "kind": k, "text": name,
            "coeffText": format_coeff(tech["coeffPpm"]), "coeffPpm": tech["coeffPpm"],
            "boundaryIdx": None}


def build_entries(rs: dict, locale: str) -> list[dict]:
    """S5 §4.11 顺序：术式 → 附性 → 痕味 → 微相 → 逆法。"""
    out = []
    st = rs["mainState"]
    t = _tech_entry(st, rs["form"]["technique"], locale)
    if t:
        out.append(t)
    for af in rs["form"]["affinities"]:
        fid = "AFF_" + ELEM_CODE[af["attr"]]
        e = R.ENTRIES_BY_ID[fid]
        out.append({"formId": fid, "kind": "AFF",
                    "text": e["nameZh"] if locale == "zh" else e["nameEn"],
                    "coeffText": format_coeff(af["coeffPpm"]), "coeffPpm": af["coeffPpm"],
                    "boundaryIdx": None})
    for tr in rs["form"]["traces"]:
        fid = "TRACE_" + ELEM_CODE[tr["attr"]]
        e = R.ENTRIES_BY_ID[fid]
        out.append({"formId": fid, "kind": "TRACE",
                    "text": e["nameZh"] if locale == "zh" else e["nameEn"],
                    "coeffText": format_coeff(tr["coeffPpm"]), "coeffPpm": tr["coeffPpm"],
                    "boundaryIdx": None})
    stain = rs["form"]["stain"]
    if stain:
        fid = "STAIN_" + ELEM_CODE[stain["attr"]]
        e = R.ENTRIES_BY_ID[fid]
        out.append({"formId": fid, "kind": "STAIN",
                    "text": e["nameZh"] if locale == "zh" else e["nameEn"],
                    "coeffText": format_coeff(stain["coeffPpm"]), "coeffPpm": stain["coeffPpm"],
                    "boundaryIdx": None})
    for law in rs["form"]["inverseLaws"]:
        fid = law["lawId"]
        e = R.ENTRIES_BY_ID.get(fid)
        out.append({"formId": fid, "kind": "LAW",
                    "text": (e["nameZh"] if locale == "zh" else e["nameEn"]) if e else law["name"],
                    "coeffText": None, "coeffPpm": None, "boundaryIdx": None})
    return out


def resolve_form_view(rs: dict, locale: str = "zh", scope: str = "MVP") -> dict:
    entries = build_entries(rs, locale)
    warn_lines = []
    for w in rs["warnings"]:
        pair = R.WARN_TEMPLATES[w["code"]]
        warn_lines.append({"code": w["code"], "token": w["messageKey"],
                           "text": _fmt_tmpl((pair[1], pair[2]), w["args"], locale)})
    trace_lines = []
    for row in rs["verdictTrace"]:
        if row["key"] == "trace.mainState":
            pair = R.MAIN_STATE_TEMPLATES[row["args"][0]]
            trace_lines.append(_fmt_tmpl(pair, row["args"], locale))
            continue
        pair = R.TRACE_TEMPLATES["template." + row["key"]]
        trace_lines.append(_fmt_tmpl(pair, row["args"], locale))
    hud = {
        "cooling": _fmt_tmpl((R.MISC_TEMPLATES["template.hud.cooling"][0],
                              R.MISC_TEMPLATES["template.hud.cooling"][1]),
                             [str(rs["casting"]["finalCooldownMs"]), str(rs["casting"]["cooldownMs"])],
                             locale),
        "entropy": _fmt_tmpl((R.MISC_TEMPLATES["template.hud.entropy"][0],
                              R.MISC_TEMPLATES["template.hud.entropy"][1]),
                             [str(rs["ext"]["entropyDelta"])], locale),
        "panBalance": (_fmt_tmpl((R.MISC_TEMPLATES["template.pan.balance"][0],
                                  R.MISC_TEMPLATES["template.pan.balance"][1]), [], locale)
                       if rs["form"].get("panBalancePpm", 0) > 0 else None),
    }
    return {"lineId": None, "locale": locale, "scope": scope,
            "nameZh": rs["spellName"], "nameEn": rs["spellNameEn"],
            "nameSlots": rs["form"].get("nameSlots"),
            "entries": entries, "hud": hud, "warnLines": warn_lines,
            "traceLines": trace_lines, "miss": []}


if __name__ == "__main__":
    rs = S2.resolve([(1, 3), (1, 3), (2, 1), (0, 3)])
    fv = resolve_form_view(rs, "zh")
    assert fv["miss"] == [] and fv["nameZh"] == rs["spellName"]
    assert 1 <= len(fv["entries"]) <= 8 and fv["hud"]["cooling"].startswith("冷却")
    print("s5_formview self-check OK:", fv["nameZh"], [e["formId"] for e in fv["entries"]])
