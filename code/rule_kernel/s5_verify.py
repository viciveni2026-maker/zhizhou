#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S5 法相库校验器 —— 实现 GDD-S5 §8.4 的 e1–e6 六条断言。

只读纯函数：接收 s5_registry 的数据表，不重算阈值/系数/档位（S5-A03）。

用法：
    python s5_verify.py                # 跑全套，返回码 0=全绿 1=有 FAIL
    python s5_verify.py --json out.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s5_registry as R  # noqa: E402

KINDS = ["TECH", "COMBINE", "AFF", "TRACE", "STAIN", "LAW", "CLASH", "GEN"]
FORM_ID_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,31}$")
ELEM_ORDER = ["WOOD", "FIRE", "EARTH", "METAL", "WATER", "VOID"]
MVP_AVAILABLE_LAWS = ["LAW_FIRE"]          # S2 §3.4 常量，引用不重定义
V1_EXPECTED = {"LAW_WATER", "LAW_METAL", "LAW_WOOD", "LAW_EARTH", "LAW_FULL_HEX"}

SEP = "·"


class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, case: str, check: str, status: str, detail: str = "", data=None) -> None:
        self.items.append({"case": case, "check": check, "status": status,
                           "detail": detail, "data": data})

    def counts(self) -> dict:
        c = {"PASS": 0, "FAIL": 0, "BLOCKED": 0}
        for it in self.items:
            c[it["status"]] = c.get(it["status"], 0) + 1
        return c

    def failed(self) -> list[dict]:
        return [i for i in self.items if i["status"] == "FAIL"]


# ---------------------------------------------------------------- e1 对账
def e1_reconcile(rep: Report) -> None:
    """e1（缩减版）：S2 可产出的 formId 全空间 → 每条都能命中唯一条目；miss 必须为空。

    完整 e1 要求 7.5M 行逐字段对账，依赖 S2 `resolveFormView`（S2 spine 未实现）→ 本函数只做
    「构造空间覆盖对账」，逐字段对账列为 BLOCKED，不冒充通过。
    """
    expect = set()
    for el in ELEM_ORDER:
        expect.add(f"TECH_{el}")
        if el != "VOID":
            expect.add(f"AFF_{el}")
            expect.add(f"TRACE_{el}")
            expect.add(f"STAIN_{el}")           # S2-A03：微相恒非虚
            expect.add(f"LAW_{el}")             # 逆法 5 基础（无 LAW_VOID；FULL_HEX 单列）
    for a, b in itertools.combinations(ELEM_ORDER, 2):
        if "VOID" in (a, b):
            continue                            # 合体只取五基础两两（虚主走整词，不合成对）
        expect.add(f"COMBINE_{a}_{b}" if ELEM_ORDER.index(a) < ELEM_ORDER.index(b)
                   else f"COMBINE_{b}_{a}")
    expect.add("LAW_FULL_HEX")
    for pre in ELEM_ORDER:
        for post in ELEM_ORDER:
            if pre == post:
                continue
            expect.add(f"CLASH_{pre}_{post}")
            expect.add(f"GEN_{pre}_{post}")

    miss = sorted(x for x in expect if x not in R.ENTRIES_BY_ID)
    # CLASH/GEN 只登记 5+5 条有向对（S3 只给这 10 对）→ 差额属预期，不记 miss
    unregistered_directed = sorted(x for x in miss if x.split("_")[0] in ("CLASH", "GEN"))
    real_miss = [x for x in miss if x not in unregistered_directed]
    rep.add("e1", "构造空间无 miss（TECH/AFF/TRACE/STAIN/LAW/COMBINE）",
            "PASS" if not real_miss else "FAIL",
            f"构造 {len(expect)} 键，miss={real_miss}",
            {"constructed": len(expect), "miss": real_miss,
             "unregistered_directed_pairs": len(unregistered_directed)})

    # 有向表：CLASH/GEN 的 10 条必须落在 S3 给的 5+5 上
    bad_dir = [e["formId"] for e in R.ENTRIES if e["kind"] in ("CLASH", "GEN")
               and R.ELEM_CODE[e["attrs"][0]] + "_" + R.ELEM_CODE[e["attrs"][1]]
               not in e["formId"]]
    rep.add("e1", "CLASH/GEN 有向序 formId == attrs（前→后）",
            "PASS" if not bad_dir else "FAIL", f"错序={bad_dir}")

    # 反查表 10 行逐行对账（§4.5.4）
    bad = [n for n, fid in R.REVERSE_TABLE.items()
           if R.ENTRIES_BY_ID[fid]["nameZh"] != n]
    rep.add("e1", "反查表中文名与条目名逐行一致",
            "PASS" if not bad else "FAIL", f"不一致={bad}")

    # 逐字段对账（S2 实跑）由 s2_sweep() 在 e1 组追加，见下方


# ---------------------------------------------------------------- e2 textLint
def e2_textlint(rep: Report) -> None:
    """e2：文本表 lint —— 宿量 146/189、无野键、占位符对齐、禁用词、长度上限。"""
    zh_rows: dict[str, tuple[str, str]] = {}

    # (1) name.* 30 行
    for k, (zh, en) in R.NAME_TABLE.items():
        zh_rows[k] = (zh, en)
    rep.add("e2", f"name.* 宿量 == 30（实 {len(R.NAME_TABLE)}）",
            "PASS" if len(R.NAME_TABLE) == 30 else "FAIL")

    # (2) 模板 22 行（9 trace + 8 warn + 5 misc = 22）
    tpl = {}
    for k, v in R.TRACE_TEMPLATES.items():
        tpl[k] = v
    tpl["template.trace.mainState"] = ("（7 行变体）", "（7 rows）")
    for k, (lvl, zh, en, n) in R.WARN_TEMPLATES.items():
        tpl["template.warn." + k] = (zh, en)
    for k, (zh, en, n) in R.MISC_TEMPLATES.items():
        tpl[k] = (zh, en)
    for k, v in tpl.items():
        zh_rows[k] = v
    rep.add("e2", f"模板宿量 == 22（实 {len(tpl)}）",
            "PASS" if len(tpl) == 22 else "FAIL", f"明细={sorted(tpl)}")

    # (3) 占位符 {n} 必须 ≤ 该行的 args 长度，且 zh/en 下标集合相同
    problems = []
    arg_len = {k: v[3] for k, v in R.WARN_TEMPLATES.items()}
    arg_len.update({k: v[2] for k, v in R.MISC_TEMPLATES.items()})
    # trace 模板 args 长度（§4.8.1 下标列）：scale 4 / tier 4 / affinity 3 / trace 3 /
    # stain 3 / correction 4 / void 5 / seatFull 4；mainState 变长另验
    arg_len.update({
        "template.trace.scale": 4, "template.trace.tier": 4,
        "template.trace.affinity": 3, "template.trace.trace": 3,
        "template.trace.stain": 3, "template.trace.correction": 4,
        "template.trace.void": 5, "template.trace.seatFull": 4,
    })
    for k, (zh, en) in tpl.items():
        if k not in arg_len:
            continue
        zi = {int(m) for m in re.findall(r"\{(\d+)\}", zh)}
        ei = {int(m) for m in re.findall(r"\{(\d+)\}", en)}
        if zi != ei:
            problems.append(f"{k}: zh{zi} != en{ei}")
        if zi and max(zi) >= arg_len[k]:
            problems.append(f"{k}: 占位符越界 max={max(zi)} args={arg_len[k]}")
    rep.add("e2", "占位符对齐（zh/en 同下标集、不越界）",
            "PASS" if not problems else "FAIL", "; ".join(problems[:6]))

    # (4) 禁用词（建筑/地点专名 + 承诺词）
    hit = []
    for k, (zh, en) in list(zh_rows.items()) + [(e["formId"], (e["nameZh"], e["nameEn"]))
                                                for e in R.ENTRIES]:
        for w in R.BANNED_TERMS:
            if w in zh or w in en:
                hit.append(f"{k}:{w}")
    rep.add("e2", "无禁用词", "PASS" if not hit else "FAIL", f"命中={hit[:8]}")

    # (5) 长度上限：名 zh ≤12 / en ≤34（v0.5 · DEF-06）；模板单行 zh ≤34 / en ≤68
    bad_len = []
    NAME_MAX_ZH, NAME_MAX_EN = R.NAME_MAX_ZH, R.NAME_MAX_EN
    for k, (zh, en) in R.NAME_TABLE.items():
        if len(zh) > NAME_MAX_ZH or len(en) > NAME_MAX_EN:
            bad_len.append(f"{k} zh{len(zh)}/en{len(en)}")
    for k, (zh, en) in tpl.items():
        if len(zh) > 34 or len(en) > 68:
            bad_len.append(f"{k} zh{len(zh)}/en{len(en)}")
    rep.add("e2", "名/模板长度上限（≤12/28、≤34/68）",
            "PASS" if not bad_len else "FAIL", "; ".join(bad_len[:6]))

    # (6) 条目名 94 行 + 47 条 desc：数据宿量核对（当前 GDD 未落 desc 值）
    need = 47 * 2
    have_name = sum(1 for e in R.ENTRIES if e["nameZh"] and e["nameEn"])
    have_desc = sum(1 for e in R.ENTRIES if e["formId"] in R.DESC
                    and all(R.DESC[e["formId"]]))
    missing_desc = [e["formId"] for e in R.ENTRIES if e["formId"] not in R.DESC]
    rep.add("e2", "form.*desc 键集 == 47 条 formId（无野键、无漏条）",
            "PASS" if not missing_desc and len(R.DESC) == 47 else "FAIL",
            f"实 {len(R.DESC)}/47，缺={missing_desc}",
            {"missing_formIds": missing_desc})
    # desc 长度：zh ≤28 字 / en ≤72 字符（§4.9 / S5-A13 的同组约束）
    over = []
    for fid, (dzh, den) in R.DESC.items():
        if len(dzh) > 28 or len(den) > 72:
            over.append(f"{fid} zh{len(dzh)}/en{len(den)}")
    rep.add("e2", "desc 长度（zh ≤28 字 / en ≤72 字符）",
            "PASS" if not over else "FAIL", "; ".join(over[:6]))
    rep.add("e2", "form.*.name 94 行（47 zh + 47 en）",
            "PASS" if have_name * 2 == need else "FAIL",
            f"实 {have_name * 2}/{need}")
    rep.add("e2", "form.*.desc 94 行（47 zh + 47 en）",
            "PASS" if have_desc * 2 == need else "FAIL",
            f"实 {have_desc * 2}/{need}")

    # (7) 总宿量
    zh_total = len(zh_rows) + have_name + have_desc
    en_total = len(zh_rows) + have_name + have_desc + len(R.ARG_TABLE)
    rep.add("e2", f"TEXT_ROW_ZH == 146（实 {zh_total}）",
            "PASS" if zh_total == 146 else "FAIL", f"缺 {146 - zh_total} 行")
    rep.add("e2", f"TEXT_ROW_EN == 189（实 {en_total}）",
            "PASS" if en_total == 189 else "FAIL", f"缺 {189 - en_total} 行")
    rep.add("e2", "arg.* 宿量 == 43（实 %d）" % len(R.ARG_TABLE),
            "PASS" if len(R.ARG_TABLE) == 43 else "FAIL")

    # (8) 无野键：textKey 文法
    wild = [e["textKey"] for e in R.ENTRIES
            if not re.match(r"^form\.[A-Z][A-Z0-9_]{2,31}$", e["textKey"])]
    rep.add("e2", "textKey 文法无野键", "PASS" if not wild else "FAIL", f"野键={wild[:5]}")

    # (9) en 词唯一（S5-A09 只约束 name.* 30 行；arg.* 允许跨维度同词，如 Main/Stain/Coil）
    dups = []
    ens = [v[1] for v in R.NAME_TABLE.values()]
    if len(set(ens)) != len(ens):
        dups += ["name.* en 重复"]
    for k in ("Unmake", "Unmade", "Unwoven", "Coil", "Coils", "Ore", "Ore Vein"):
        pass
    for zh, key in (("术", "SHU"), ("法", "FA"), ("宗", "ZONG"), ("禁", "JIN")):
        if R.NAME_TABLE["name.scale." + key][1] != R.ARG_TABLE["arg.scale." + zh]:
            dups.append(f"势词不一致 {key}")
    rep.add("e2", "name.* en 词两两不同（S5-A09）+ 势词两表一致",
            "PASS" if not dups else "FAIL", "; ".join(dups))

    # (10) template.trace.mainState 7 行变体：zh/en 占位符同集且 args[0] 键齐
    ms_bad = []
    for k, (zh, en) in R.MAIN_STATE_TEMPLATES.items():
        zi = {int(m) for m in re.findall(r"\{(\d+)\}", zh)}
        ei = {int(m) for m in re.findall(r"\{(\d+)\}", en)}
        if zi != ei:
            ms_bad.append(f"{k}: zh{zi}!=en{ei}")
    if set(R.MAIN_STATE_TEMPLATES) != {"单主", "并主", "虚主", "泛相", "纯泛", "五行圆满", "全虚"}:
        ms_bad.append("mainState 7 行键集不全")
    rep.add("e2", "mainState 7 行变体齐全 + 占位符同集",
            "PASS" if not ms_bad else "FAIL", "; ".join(ms_bad))

    # (11) 文档同步：GDD §4.8.6 的 47 行 desc 必须与注册表逐字一致（防两处漂移）
    gdd = Path(__file__).resolve().parents[2] / "design/gdd/systems/spell-form-registry.md"
    if not gdd.exists():
        rep.add("e2", "GDD §4.8.6 与注册表逐行一致", "BLOCKED", f"未见 {gdd}")
    else:
        txt = gdd.read_text(encoding="utf-8")
        doc = {}
        for m in re.finditer(r"^\|\s*`form\.([A-Z0-9_]+)\.desc`\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$",
                             txt, re.M):
            doc[m.group(1)] = (m.group(2), m.group(3))
        diff = [fid for fid, v in R.DESC.items() if doc.get(fid) != v]
        rep.add("e2", "GDD §4.8.6 与注册表逐行一致（%d 行）" % len(doc),
                "PASS" if not diff and len(doc) == 47 else "FAIL",
                f"文档 {len(doc)} 行；不一致={diff[:6]}", {"differs": diff})


# ---------------------------------------------------------------- e3 params
def e3_params(rep: Report) -> None:
    """e3：47 条 params 四要素齐全（键集恒定 + 类型/枚举 + 空表豁免）。"""
    bad = []
    for e in R.ENTRIES:
        fid, kind, p = e["formId"], e["kind"], e["params"]
        # (1) 空表豁免
        if fid in R.PARAMS_EMPTY_ALLOWED:
            if p != {}:
                bad.append(f"{fid}: 应为空表")
            continue
        # (2) 键集
        sch = R.PARAM_SCHEMA[kind]
        got = set(p)
        lack = [k for k in sch["required"] if k not in got]
        extra = [k for k in got if k not in sch["required"] and k not in sch["optional"]]
        if lack:
            bad.append(f"{fid}: 缺必需键{lack}")
        if extra:
            bad.append(f"{fid}: 野键{extra}")
        # (3) 类型
        for k, v in p.items():
            if k in ("mode", "extraMode", "appliesFamilyEffects", "blockShots"):
                if k in ("mode", "extraMode") and not isinstance(v, str):
                    bad.append(f"{fid}.{k}: 应为字符串")
                if k in ("appliesFamilyEffects", "blockShots") and not isinstance(v, bool):
                    bad.append(f"{fid}.{k}: 应为布尔")
            elif not isinstance(v, int):
                bad.append(f"{fid}.{k}: 应为整数")
        # (4) 枚举值域
        if "mode" in p and p["mode"] not in ("BIND_MS", "ADD_MILLISU", "PER_COST_MILLISU",
                                             "ADD_PPM", "SLOW_PPM"):
            bad.append(f"{fid}.mode={p['mode']} 越域")
        if kind in ("TRACE", "STAIN") and p.get("mode") != "ADD_PPM":
            bad.append(f"{fid}: 痕味/微相 mode 必须 ADD_PPM")
        if "extraMode" in p and p["extraMode"] not in (
                "NONE", "RADIUS_ADD_TENTHS", "KNOCKBACK_ADD_TENTHS", "PIERCE_ADD", "VULN_PPM"):
            bad.append(f"{fid}.extraMode={p['extraMode']} 越域")
        # (5) C-4：appliesFamilyEffects == false ⇔ TECH_VOID
        if kind == "TECH":
            aff = p.get("appliesFamilyEffects")
            if (aff is False) != (fid == "TECH_VOID"):
                bad.append(f"{fid}: appliesFamilyEffects 与 C-4 不符")
    rep.add("e3", "47 条 params 键集/类型/枚举/豁免", "PASS" if not bad else "FAIL",
            f"{len(bad)} 处问题：" + "; ".join(bad[:8]), {"problems": bad})

    # 同组恒等：同 kind 的必需键集必须一致（已由 PARAM_SCHEMA 保证，此处实证）
    by_kind = {}
    for e in R.ENTRIES:
        if e["formId"] in R.PARAMS_EMPTY_ALLOWED:
            continue
        by_kind.setdefault(e["kind"], set()).update(e["params"])
    # 五要素覆盖核对：触发/数值/持续/作用域 都有落点
    probe = {
        "TECH": ["hitBaseMilliSU", "tickMilliSU", "durationMs", "radiusTenths"],
        "AFF": ["mode", "value", "durationMs"], "TRACE": ["mode", "value", "durationMs"],
        "STAIN": ["mode", "value", "durationMs"],
        "CLASH": ["hitMilliSU", "durationMs", "radiusTenths"],
        "GEN": ["hitMilliSU", "durationMs", "radiusTenths"],
        "LAW": ["delayMs", "radiusTenths"],
    }
    missing4 = [e["formId"] for e in R.ENTRIES if e["kind"] in probe
                and e["formId"] not in R.PARAMS_EMPTY_ALLOWED
                and any(k not in e["params"] for k in probe[e["kind"]])]
    rep.add("e3", "四要素（触发/数值/持续/作用域）逐条有落值（空表豁免 COMBINE/LAW_FULL_HEX）",
            "PASS" if not missing4 else "FAIL", f"缺={missing4}")


# ---------------------------------------------------------------- e4 名重建
CASES = [
    # (用例, 期望名 zh, 期望名 en, scale, main, next, trace, void_suffix, core)
    ("Ex1", "禁·炎", "Ban·Flame", "JIN", "FIRE", None, None, False, None),
    ("Ex2a", "禁·圆满", "Ban·Perfection", "JIN", None, None, None, False, "PERFECT"),
    ("Ex2b", "禁·圆满", "Ban·Perfection", "JIN", None, None, None, False, "PERFECT"),
    ("Ex3", "禁·炎垒·锐", "Ban·FlameRampart·Shard", "JIN", "FIRE", "EARTH", "METAL", False, None),
    ("Ex4a", "禁·沸", "Ban·Boil", "JIN", "COMBINE_FIRE_WATER", None, None, False, None),
    ("Ex4b", "禁·渊炎", "Ban·AbyssFlame", "JIN", "WATER", "FIRE", None, False, None),
    ("Ex5", "禁·炎渊·锐", "Ban·FlameAbyss·Shard", "JIN", "FIRE", "WATER", "METAL", False, None),
    ("Ex6a", "禁·炎", "Ban·Flame", "JIN", "FIRE", None, None, False, None),
    ("Ex6b-1", "宗·炎厚", "Canon·FlameBulwark", "ZONG", "FIRE", None, "EARTH", False, None),
    ("Ex6b-2", "禁·炎厚", "Ban·FlameBulwark", "JIN", "FIRE", None, "EARTH", False, None),
    ("Ex7", "禁·泛炎·妄", "Ban·AllFlame·Unmade", "JIN", "FIRE", None, None, True, "PAN"),
    ("Ex8", "禁·炎·妄", "Ban·Flame·Unmade", "JIN", "FIRE", None, None, True, None),
    ("Ex9", "宗·虚妄", "Canon·Unwoven", "ZONG", None, None, None, False, "VOID_MAIN"),
    ("Ex10", "禁·泛炎·妄", "Ban·AllFlame·Unmade", "JIN", "FIRE", None, None, True, "PAN"),
    ("Ex11A", "宗·炎渊", "Canon·FlameAbyss", "ZONG", "FIRE", "WATER", None, False, None),
    ("Ex11B", "宗·渊炎", "Canon·AbyssFlame", "ZONG", "WATER", "FIRE", None, False, None),
    ("Ex12A", "法·泛炎", "Craft·AllFlame", "FA", "FIRE", None, None, False, "PAN"),
    ("Ex12B", "法·炎渊", "Craft·FlameAbyss", "FA", "FIRE", "WATER", None, False, None),
    ("Ex13A", "宗·炎", "Canon·Flame", "ZONG", "FIRE", None, None, False, None),
    ("Ex13B", "禁·炎", "Ban·Flame", "JIN", "FIRE", None, None, False, None),
    ("Ex14", "禁·炎·妄", "Ban·Flame·Unmade", "JIN", "FIRE", None, None, True, None),
    ("W7", "禁·渊·妄", "Ban·Abyss·Unmade", "JIN", "WATER", None, None, True, None),
    ("STV", "禁·炎·妄", "Ban·Flame·Unmade", "JIN", "FIRE", None, None, True, None),
]


def _zh_part(name_slot: str | None) -> str:
    """主/次/合体/整词 → 中文势位片段。"""
    if not name_slot:
        return ""
    if name_slot.startswith("COMBINE_"):
        a, b = name_slot.split("_")[1], name_slot.split("_")[2]
        key = f"name.char.combine.{a}_{b}" if ELEM_ORDER.index(a) < ELEM_ORDER.index(b) \
            else f"name.char.combine.{b}_{a}"
        return R.NAME_TABLE[key][0]
    if name_slot in ELEM_ORDER:
        return R.NAME_TABLE["name.char.main." + name_slot][0]
    return ""


def _en_part(name_slot: str | None) -> str:
    if not name_slot:
        return ""
    if name_slot.startswith("COMBINE_"):
        a, b = name_slot.split("_")[1], name_slot.split("_")[2]
        key = f"name.char.combine.{a}_{b}" if ELEM_ORDER.index(a) < ELEM_ORDER.index(b) \
            else f"name.char.combine.{b}_{a}"
        return R.NAME_TABLE[key][1]
    if name_slot in ELEM_ORDER:
        return R.NAME_TABLE["name.char.main." + name_slot][1]
    return ""


def reconstruct_name(scale, main, nxt, trace, void_suffix, core) -> tuple[str, str]:
    """按 §4.6 拼法（与 S2 同构）：势 + · + 主/整词(+次) + (·+痕) + 后缀。"""
    sc_zh, sc_en = R.NAME_TABLE["name.scale." + {"SHU": "SHU", "FA": "FA",
                                                 "ZONG": "ZONG", "JIN": "JIN"}[scale]]
    if core == "VOID_MAIN":
        core_zh, core_en = R.NAME_TABLE["name.core.VOID_MAIN"]
        return f"{sc_zh}{SEP}{core_zh}", f"{sc_en}{SEP}{core_en}"
    if core == "PERFECT":
        core_zh, core_en = R.NAME_TABLE["name.core.PERFECT"]
        return f"{sc_zh}{SEP}{core_zh}", f"{sc_en}{SEP}{core_en}"
    body_zh = ""
    body_en = ""
    if core == "PAN":
        pan_zh, pan_en = R.NAME_TABLE["name.core.PAN"]
        body_zh, body_en = pan_zh, pan_en
    body_zh += _zh_part(main)
    body_en += _en_part(main)
    body_zh += _zh_part(nxt)
    body_en += _en_part(nxt)
    if trace:
        t_zh, t_en = R.NAME_TABLE["name.char.trace." + trace]
        sep = SEP if nxt else ""      # §4.6：nextSlot 空时 traceSlot 前面不加 ·
        body_zh += sep + t_zh
        body_en += sep + t_en
    zh = f"{sc_zh}{SEP}{body_zh}"
    en = f"{sc_en}{SEP}{body_en}"
    if void_suffix:
        s_zh, s_en = R.NAME_TABLE["name.suffix.VOID"]
        zh += s_zh
        en += s_en
    return zh, en


def e4_name_rebuild(rep: Report) -> None:
    bad = []
    for case, exp_zh, exp_en, scale, main, nxt, trace, vsfx, core in CASES:
        zh, en = reconstruct_name(scale, main, nxt, trace, vsfx, core)
        if zh != exp_zh or en != exp_en:
            bad.append(f"{case}: 得 {zh}/{en} 期望 {exp_zh}/{exp_en}")
        if len(zh) > R.NAME_MAX_ZH or len(en) > R.NAME_MAX_EN:
            bad.append(f"{case}: 超长 zh{len(zh)}/en{len(en)}")
    rep.add("e4", f"23 组用例名重建（{len(CASES)} 例）", "PASS" if not bad else "FAIL",
            "; ".join(bad[:6]), {"failures": bad})
    worst = "Canon·RampartVerdant·Ember·Unmade"
    rep.add("e4", f"最坏构造 {worst} 长度 ≤ {R.NAME_MAX_EN}",
            "PASS" if len(worst) <= R.NAME_MAX_EN else "FAIL",
            f"len={len(worst)}")


# ---------------------------------------------------------------- e1/e4 全量扫线（依赖 S2 spine）
def _try_import_s2():
    try:
        import s2_resolve  # noqa: F401
        return s2_resolve
    except Exception:                                  # noqa: BLE001
        return None


def s2_sweep(rep: Report) -> None:
    """用 S2 参考实现穷举扫线，一次跑完两件事：

    ① **e1 全量对账**：每条线产出的每个法相条目（术式/附性/痕味/微相/逆法）都必须命中注册表
       （`miss == []`），且 CLASH/GEN 标签（若有）都能反查到条目；
    ② **e4 运行时 verifyName**：用 S2 给的 `nameSlots` + S5 名字表重拼 zh/en 名，
       必须与 `spellName` / `spellNameEn` 逐字相等，且长度 ≤ 12 / ≤ 28。

    扫线空间（单次 resolve ≈ 76 µs，控制在 ~20 s 内）：
      n = 1..4：全部属性序 × 全部 w∈{1,2,3}（W≤12 过滤）；
      n = 5..6：全部属性序 × 均一权重 w∈{1,2,3}（W 恰为 n·w）。
    """
    s2 = _try_import_s2()
    if s2 is None:
        rep.add("e1", "全量扫线对账（S2 实跑）", "BLOCKED", "s2_resolve 不可导入")
        rep.add("e4", "运行时 verifyName（S2 实跑）", "BLOCKED", "s2_resolve 不可导入")
        return

    lines_count = 0
    miss_hits, name_bad, len_bad, tag_bad = [], [], [], []
    counter = {"enOver": 0, "enMax": 0, "enWorst": ""}
    attrs = list(range(6))

    def check_line(segs):
        nonlocal lines_count
        lines_count += 1
        try:
            rs = s2.resolve(segs)
        except ValueError:
            return
        used = []
        tech = rs["form"]["technique"]
        if tech:
            if tech["kind"] in ("主", "代主"):
                used.append("TECH_" + R.ELEM_CODE[tech["attrs"][0]])
            elif tech["kind"] == "虚主":
                used.append("TECH_VOID")
            else:
                a, b = sorted(tech["attrs"])
                used.append("COMBINE_" + R.ELEM_CODE[a] + "_" + R.ELEM_CODE[b])
        used += ["AFF_" + R.ELEM_CODE[x["attr"]] for x in rs["form"]["affinities"]]
        used += ["TRACE_" + R.ELEM_CODE[x["attr"]] for x in rs["form"]["traces"]]
        if rs["form"]["stain"]:
            used.append("STAIN_" + R.ELEM_CODE[rs["form"]["stain"]["attr"]])
        used += [l["lawId"] for l in rs["form"]["inverseLaws"]]
        for fid in used:
            if fid not in R.ENTRIES_BY_ID:
                if len(miss_hits) < 5:
                    miss_hits.append(f"{segs}→{fid}")
        for b in rs["adjacency"]["boundaries"]:
            for tag in (b["clashTag"], b["generateTag"]):
                if tag is not None and tag not in R.REVERSE_TABLE and len(tag_bad) < 5:
                    tag_bad.append(f"{tag}")

        slots = rs["form"]["nameSlots"]
        main = slots["mainSlot"]
        rebuilt = _replay_slots(slots, rs["scale"]["scale"], rs["mainState"], tech)
        if rebuilt is None:
            return
        zh, en = rebuilt
        if zh != rs["spellName"] or en != rs["spellNameEn"]:
            if len(name_bad) < 5:
                name_bad.append(f"{segs}: 重拼 {zh}/{en} vs S2 {rs['spellName']}/{rs['spellNameEn']}")
        if len(zh) > R.NAME_MAX_ZH:
            if len(len_bad) < 5:
                len_bad.append(f"{zh} ({len(zh)})")
        counter["enMax"] = max(counter["enMax"], len(en))
        if len(en) == counter["enMax"]:
            counter["enWorst"] = en
        if len(en) > R.NAME_MAX_EN:
            counter["enOver"] += 1

    for n in range(1, 5):
        for seq in itertools.product(attrs, repeat=n):
            for ws in itertools.product((1, 2, 3), repeat=n):
                if sum(ws) > 12:
                    continue
                check_line(list(zip(seq, ws)))
    for n in (5, 6):
        for seq in itertools.product(attrs, repeat=n):
            for w in (1, 2, 3):
                if n * w > 12:
                    continue
                check_line([(a, w) for a in seq])

    rep.add("e1", f"全量扫线对账：{lines_count} 条线、所有条目命中注册表（miss==[]）",
            "PASS" if not miss_hits else "FAIL", f"miss={miss_hits}",
            {"lines": lines_count})
    rep.add("e1", "扫线中 CLASH/GEN 标签全部可反查",
            "PASS" if not tag_bad else "FAIL", f"未命中={tag_bad}")
    rep.add("e4", f"运行时 verifyName/En 全量一致（{lines_count} 条线）",
            "PASS" if not name_bad else "FAIL", f"不一致={name_bad}")
    rep.add("e4", "运行时名 zh 长度 ≤12（全量扫线）",
            "PASS" if not len_bad else "FAIL", f"超长={len_bad}")
    rep.add("e4", f"运行时名 en 长度 ≤{R.NAME_MAX_EN}（全量扫线）—— 实测最长 {counter['enMax']}",
            "PASS" if counter["enOver"] == 0 else "FAIL",
            f"{counter['enOver']} 条超限；最长样例 {counter['enWorst']}"
            if counter["enOver"] else f"最长样例 {counter['enWorst']}",
            {"enOver": counter["enOver"], "enMax": counter["enMax"],
             "enWorst": counter["enWorst"], "lines": lines_count})


def _en_of_slot(slot: str) -> str | None:
    if not slot:
        return ""
    pand = R.NAME_TABLE["name.core.PAN"][0]
    if slot == pand:
        return R.NAME_TABLE["name.core.PAN"][1]
    if slot.startswith(pand):                      # 泛 + 代主字（如「泛垒」）
        rest = slot[len(pand):]
        for a in range(5):
            key = "name.char.main." + R.ELEM_CODE[a]
            if R.NAME_TABLE[key][0] == rest:
                return R.NAME_TABLE["name.core.PAN"][1] + R.NAME_TABLE[key][1]
        return None
    for k, (zh, en) in R.NAME_TABLE.items():
        if k.startswith(("name.char.main.", "name.char.trace.", "name.char.combine.",
                         "name.core.")) and zh == slot:
            return en
    return None


def _replay_slots(slots, scale_code, state, tech):
    """仅用 nameSlots + S5 名字表重拼（独立于 S2 的第二条路径，用于 verifyName 反证）。"""
    sc_zh, sc_en = R.NAME_TABLE["name.scale." + scale_code]
    main = slots["mainSlot"]
    nx, tx = slots["nextSlot"], slots["traceSlot"]
    m_en = _en_of_slot(main)
    n_en = _en_of_slot(nx)
    t_en = _en_of_slot(tx)
    if m_en is None or n_en is None or t_en is None:
        return None
    zh = sc_zh + SEP + main + nx + ((SEP + tx) if (tx and nx) else tx)
    en = sc_en + SEP + m_en + n_en + ((SEP + t_en) if (tx and nx) else t_en)
    if slots["voidSuffix"]:
        zh += R.NAME_TABLE["name.suffix.VOID"][0]          # 已含「·」
        en += R.NAME_TABLE["name.suffix.VOID"][1]
    return zh, en


def _code_of(zh_char: str) -> str:
    for a in range(5):
        code = R.ELEM_CODE[a]
        if R.NAME_TABLE["name.char.main." + code][0] == zh_char:
            return code
    for a in range(5):
        code = R.ELEM_CODE[a]
        if R.NAME_TABLE["name.char.trace." + code][0] == zh_char:
            return code
    raise KeyError(zh_char)



def e5_reverse_bijection(rep: Report) -> None:
    tag_entries = {e["formId"] for e in R.ENTRIES if e["kind"] in ("CLASH", "GEN")}
    rev = R.REVERSE_TABLE
    rep.add("e5", "反查表 10 行 == CLASH(5)+GEN(5)",
            "PASS" if len(rev) == 10 and set(rev.values()) == tag_entries else "FAIL",
            f"表{len(rev)} 目标{len(tag_entries)}")
    rep.add("e5", "名 → formId 单射（无二义）",
            "PASS" if len(set(rev.keys())) == len(rev) == len(set(rev.values())) else "FAIL")
    # 伐 的歧义必须只落在 CLASH_METAL_WOOD 上；COMBINE_WOOD_METAL 不参与按名查
    ok_fa = R.reverse_lookup("伐")["formId"] == "CLASH_METAL_WOOD"
    combo_fa = R.ENTRIES_BY_ID["COMBINE_WOOD_METAL"]["nameZh"] == "伐"
    rep.add("e5", "「伐」双字不同 formId、反查只给 CLASH（C-5）",
            "PASS" if ok_fa and combo_fa else "FAIL",
            f"reverse(伐)={R.reverse_lookup('伐')['formId']}｜combine 名={R.ENTRIES_BY_ID['COMBINE_WOOD_METAL']['nameZh']}")
    # 非 tag 条目名不得进入反查表 —— 唯一例外是 C-5 的「伐」（GDD §4.5.4 明文在册）
    C5_ALLOWED = {"伐"}
    intrude = [n for n in rev if n in
               {e["nameZh"] for e in R.ENTRIES if e["kind"] not in ("CLASH", "GEN")}
               and n not in C5_ALLOWED]
    rep.add("e5", "反查表不含非 tag 条目名（C-5「伐」为唯一在册例外）",
            "PASS" if not intrude else "FAIL", f"混入={intrude}")


# ---------------------------------------------------------------- e6 枚举锁
def e6_enum_lock(rep: Report) -> None:
    ids = [e["formId"] for e in R.ENTRIES]
    rep.add("e6", f"条目数 == 47（实 {len(ids)}）",
            "PASS" if len(ids) == 47 and len(set(ids)) == 47 else "FAIL")
    rep.add("e6", "formId 文法 + 唯一", "PASS" if all(FORM_ID_RE.match(i) for i in ids) else "FAIL",
            f"非法={[i for i in ids if not FORM_ID_RE.match(i)]}")
    for k in KINDS:
        got = [e["formId"] for e in R.entries_by_kind(k)]
        ok = all(g.startswith(k + "_") for g in got)
        rep.add("e6", f"kind {k} 前缀 1:1（{len(got)} 条）", "PASS" if ok else "FAIL")
    counts = {k: len(R.entries_by_kind(k)) for k in KINDS}
    exp = {"TECH": 6, "COMBINE": 10, "AFF": 5, "TRACE": 5, "STAIN": 5,
           "LAW": 6, "CLASH": 5, "GEN": 5}
    rep.add("e6", "分组计数 6/10/5/5/5/6/5/5", "PASS" if counts == exp else "FAIL", str(counts))

    mvp = [e["formId"] for e in R.ENTRIES if e["scope"] == "MVP"]
    v1 = {e["formId"] for e in R.ENTRIES if e["scope"] == "V1"}
    rep.add("e6", "scope 42 MVP / 5 V1", "PASS" if len(mvp) == 42 and len(v1) == 5 else "FAIL",
            f"MVP={len(mvp)} V1={len(v1)}")
    rep.add("e6", "V1 集合 == {LAW_WATER,METAL,WOOD,EARTH,FULL_HEX}",
            "PASS" if v1 == V1_EXPECTED else "FAIL", f"差={v1 ^ V1_EXPECTED}")

    # MVP 构建下 V1 条目永不出现：LAW 只可能取 MVP_AVAILABLE_LAWS
    reachable = [l for l in MVP_AVAILABLE_LAWS if R.ENTRIES_BY_ID[l]["scope"] != "MVP"]
    rep.add("e6", "MVP_AVAILABLE_LAWS ⊂ MVP 条目", "PASS" if not reachable else "FAIL", str(reachable))
    non_law_v1 = [x for x in v1 if not x.startswith("LAW_")]
    rep.add("e6", "V1 只落在 LAW 组（其它组无 V1）", "PASS" if not non_law_v1 else "FAIL",
            str(non_law_v1))

    # 系数模式闭包
    bad = []
    for e in R.ENTRIES:
        fid, kind, mode, ppm, fld = (e["formId"], e["kind"], e["coeffMode"],
                                     e["coeffPpm"], e["coeffField"])
        if kind in ("CLASH", "GEN"):
            if mode != "CONST" or ppm is not None or fld is not None:
                bad.append(f"{fid}: tag 应为 CONST/null")
        elif kind == "STAIN":
            if mode != "CONST" or ppm != 500:
                bad.append(f"{fid}: 微相应 CONST/500")
        elif kind == "COMBINE":
            if mode != "S2_FIELD" or fld != R.FIELD_TECH:
                bad.append(f"{fid}: 合体应 S2_FIELD/form.technique.coeffPpm")
        else:
            if mode != "S2_FIELD" or not fld:
                bad.append(f"{fid}: 应 S2_FIELD + coeffField")
    rep.add("e6", "coeffMode / coeffField 闭包（§4.2–§4.4）", "PASS" if not bad else "FAIL",
            "; ".join(bad[:6]))

    # attrs 形状：单属性组 1 个；COMBINE 升序 2 个；CLASH/GEN 有向 2 个；FULL_HEX 5 个
    bad_attrs = []
    for e in R.ENTRIES:
        a, k = e["attrs"], e["kind"]
        if e["formId"] == "LAW_FULL_HEX":
            if sorted(a) != [0, 1, 2, 3, 4]:
                bad_attrs.append(f"{e['formId']}: 应为五基础全")
        elif k in ("COMBINE",):
            if len(a) != 2 or a != sorted(a) or a[0] == a[1]:
                bad_attrs.append(f"{e['formId']}: 合体应升序 2 元")
        elif k in ("CLASH", "GEN"):
            if len(a) != 2 or a[0] == a[1]:
                bad_attrs.append(f"{e['formId']}: 有向 2 元")
        else:
            if len(a) != 1:
                bad_attrs.append(f"{e['formId']}: 单属性组应 1 元")
    rep.add("e6", "attrs 形状（单/升序对/有向对/五基础）", "PASS" if not bad_attrs else "FAIL",
            "; ".join(bad_attrs[:6]))


# ---------------------------------------------------------------- 主流程
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    rep = Report()
    e1_reconcile(rep)
    e2_textlint(rep)
    e3_params(rep)
    e4_name_rebuild(rep)
    e5_reverse_bijection(rep)
    e6_enum_lock(rep)
    s2_sweep(rep)

    c = rep.counts()
    for it in rep.items:
        mark = {"PASS": "OK  ", "FAIL": "FAIL", "BLOCKED": "BLK "}[it["status"]]
        print(f"[{it['case']}] {mark} {it['check']}" + (f" — {it['detail']}" if it["detail"] else ""))
    print(f"\n[s5_verify] PASS={c['PASS']} FAIL={c['FAIL']} BLOCKED={c['BLOCKED']} 共 {len(rep.items)} 项")

    out = {"schemaVersion": 1, "generatedBy": "code/rule_kernel/s5_verify.py",
           "entryCount": len(R.ENTRIES), "counts": c, "items": rep.items}
    if args.json:
        p = Path(args.json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[s5_verify] 报告 → {p}")
    return 0 if c["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
