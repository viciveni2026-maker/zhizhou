#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S5 法相库（47 条 FormEntry）+ 名字表 + 反查表 + 文本模板 —— 唯一机器可读源。

来源：design/gdd/systems/spell-form-registry.md（GDD-S5 v0.3）
  §3.3 条目清单（47 条：zh 名 + en）
  §3.1.1 params 字段字典 / §4.7.7 params 逐条落值
  §4.5.4 反查表（10 行）
  §4.6 名字 en 拼字表（name.* 30 行）
  §4.8.1 template.trace.*（9 key + mainState 7 行）
  §4.8.2 arg.* 英译词表（43 行）
  §4.8.4 template.warn.*（8 码）
  §4.8.5 杂项模板（5 条）

纪律（照 S5-A03）：本模块**只有数据与查表**，不做判定、不算系数、不含除法与阈值比较。
`params` 数值全部是 [占位·待 S14 标定]（§8.3），改数不改键。
"""

from __future__ import annotations

# 属性下标（S1 idx）：木 0 / 火 1 / 土 2 / 金 3 / 水 4 / 虚 5
WOOD, FIRE, EARTH, METAL, WATER, VOID = 0, 1, 2, 3, 4, 5
ELEM_CODE = {WOOD: "WOOD", FIRE: "FIRE", EARTH: "EARTH", METAL: "METAL", WATER: "WATER", VOID: "VOID"}
ELEM_ZH = {WOOD: "木", FIRE: "火", EARTH: "土", METAL: "金", WATER: "水", VOID: "虚"}

SCHEMA_VERSION = 1
FORM_ENTRY_COUNT = 47
MVP_COUNT = 42
V1_COUNT = 5
COEFF_STAIN_PPM = 500

# §3.1.1 params 字段字典：必需键（同组恒等）+ 可选白名单
PARAM_SCHEMA = {
    "TECH": {
        "required": ["hitBaseMilliSU", "tickMilliSU", "tickCount", "tickIntervalMs",
                     "durationMs", "radiusTenths", "appliesFamilyEffects"],
        "optional": ["bindMs", "wardPerCostMilliSU", "knockbackTenths", "pierceAdd",
                     "bounceCount", "bounceRangeTenths", "multiHitCount", "multiHitGapMs",
                     "slowPpm", "slowMs", "rangeTenths"],
    },
    "AFF": {
        "required": ["mode", "value", "durationMs"],
        "optional": ["tickCount", "tickIntervalMs", "radiusTenths", "extraMode", "extraValue"],
    },
    "CLASH": {
        "required": ["hitMilliSU", "durationMs", "radiusTenths"],
        "optional": ["tickMilliSU", "tickCount", "tickIntervalMs", "slowPpm", "debuffPpm",
                     "knockbackTenths", "pierceAdd", "bounceAdd", "jumpAdd", "blockShots"],
    },
    "LAW": {
        "required": ["delayMs", "radiusTenths"],
        "optional": ["durMs", "durabilityMilliSU", "poolScalePpm", "foldbackScalePpm",
                     "foldbackWindowMs", "releaseScalePpm", "sunderPpm", "sunderMs", "slowPpm"],
    },
}
PARAM_SCHEMA["TRACE"] = PARAM_SCHEMA["AFF"]
PARAM_SCHEMA["STAIN"] = PARAM_SCHEMA["AFF"]
PARAM_SCHEMA["GEN"] = PARAM_SCHEMA["CLASH"]

# params == {} 的豁免项（§4.7.7）：COMBINE 全 10 条 + LAW_FULL_HEX
PARAMS_EMPTY_ALLOWED = {
    "COMBINE_WOOD_FIRE", "COMBINE_WOOD_EARTH", "COMBINE_WOOD_WATER", "COMBINE_FIRE_EARTH",
    "COMBINE_FIRE_METAL", "COMBINE_FIRE_WATER", "COMBINE_EARTH_METAL", "COMBINE_EARTH_WATER",
    "COMBINE_METAL_WATER", "COMBINE_WOOD_METAL", "LAW_FULL_HEX",
}

FIELD_TECH = "form.technique.coeffPpm"
FIELD_AFF = "form.affinities[].coeffPpm"
FIELD_TRACE = "form.traces[].coeffPpm"
FIELD_LAW = "form.inverseLaws[].lawId"


def _e(form_id, kind, attrs, scope, coeff_mode, coeff_ppm, coeff_field, params, name_zh, name_en):
    return {
        "formId": form_id, "kind": kind, "attrs": list(attrs), "scope": scope,
        "coeffMode": coeff_mode, "coeffPpm": coeff_ppm, "coeffField": coeff_field,
        "params": params,
        "textKey": "form." + form_id, "iconKey": "icon.form." + form_id,
        "schemaVersion": SCHEMA_VERSION,
        "nameZh": name_zh, "nameEn": name_en,
    }


ENTRIES = [
    # ---------------- (a) 术式 6 ----------------
    _e("TECH_WOOD", "TECH", [WOOD], "MVP", "S2_FIELD", None, FIELD_TECH,
       {"hitBaseMilliSU": 0, "tickMilliSU": 350, "tickCount": 8, "tickIntervalMs": 500,
        "durationMs": 4000, "radiusTenths": 20, "appliesFamilyEffects": True, "bindMs": 600},
       "生", "Sprout"),
    _e("TECH_FIRE", "TECH", [FIRE], "MVP", "S2_FIELD", None, FIELD_TECH,
       {"hitBaseMilliSU": 1000, "tickMilliSU": 100, "tickCount": 6, "tickIntervalMs": 500,
        "durationMs": 3000, "radiusTenths": 15, "appliesFamilyEffects": True},
       "爆", "Blast"),
    _e("TECH_EARTH", "TECH", [EARTH], "MVP", "S2_FIELD", None, FIELD_TECH,
       {"hitBaseMilliSU": 800, "tickMilliSU": 0, "tickCount": 0, "tickIntervalMs": 0,
        "durationMs": 3000, "radiusTenths": 0, "appliesFamilyEffects": True,
        "wardPerCostMilliSU": 200, "knockbackTenths": 10, "rangeTenths": 10},
       "垒", "Rampart"),
    _e("TECH_METAL", "TECH", [METAL], "MVP", "S2_FIELD", None, FIELD_TECH,
       {"hitBaseMilliSU": 1000, "tickMilliSU": 0, "tickCount": 0, "tickIntervalMs": 0,
        "durationMs": 0, "radiusTenths": 0, "appliesFamilyEffects": True,
        "rangeTenths": 50, "multiHitCount": 2, "multiHitGapMs": 250, "pierceAdd": 1},
       "锋", "Lance"),
    _e("TECH_WATER", "TECH", [WATER], "MVP", "S2_FIELD", None, FIELD_TECH,
       {"hitBaseMilliSU": 600, "tickMilliSU": 0, "tickCount": 0, "tickIntervalMs": 0,
        "durationMs": 2000, "radiusTenths": 0, "appliesFamilyEffects": True,
        "bounceCount": 3, "bounceRangeTenths": 30, "slowPpm": 300, "slowMs": 2000},
       "流", "Stream"),
    _e("TECH_VOID", "TECH", [VOID], "MVP", "S2_FIELD", None, FIELD_TECH,
       {"hitBaseMilliSU": 1000, "tickMilliSU": 0, "tickCount": 0, "tickIntervalMs": 0,
        "durationMs": 0, "radiusTenths": 0, "appliesFamilyEffects": False},
       "妄", "Unmake"),

    # ---------------- (b) 合体 10（kwargs 空） ----------------
    _e("COMBINE_WOOD_FIRE", "COMBINE", [WOOD, FIRE], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "炽", "Blaze"),
    _e("COMBINE_WOOD_EARTH", "COMBINE", [WOOD, EARTH], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "芽", "Sproutling"),
    _e("COMBINE_WOOD_WATER", "COMBINE", [WOOD, WATER], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "滋", "Nourish"),
    _e("COMBINE_FIRE_EARTH", "COMBINE", [FIRE, EARTH], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "焦", "Scorch"),
    _e("COMBINE_FIRE_METAL", "COMBINE", [FIRE, METAL], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "熔", "Molten"),
    _e("COMBINE_FIRE_WATER", "COMBINE", [FIRE, WATER], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "沸", "Boil"),
    _e("COMBINE_EARTH_METAL", "COMBINE", [EARTH, METAL], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "矿", "Ore"),
    _e("COMBINE_EARTH_WATER", "COMBINE", [EARTH, WATER], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "泥", "Mire"),
    _e("COMBINE_METAL_WATER", "COMBINE", [METAL, WATER], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "淬", "Quench"),
    _e("COMBINE_WOOD_METAL", "COMBINE", [WOOD, METAL], "MVP", "S2_FIELD", None, FIELD_TECH, {}, "伐", "Fell"),

    # ---------------- (c) 附性 5 ----------------
    _e("AFF_WOOD", "AFF", [WOOD], "MVP", "S2_FIELD", None, FIELD_AFF,
       {"mode": "BIND_MS", "value": 400, "durationMs": 400}, "缠", "Coil"),
    _e("AFF_FIRE", "AFF", [FIRE], "MVP", "S2_FIELD", None, FIELD_AFF,
       {"mode": "ADD_MILLISU", "value": 60, "durationMs": 2000, "tickCount": 4,
        "tickIntervalMs": 500, "radiusTenths": 10,
        "extraMode": "RADIUS_ADD_TENTHS", "extraValue": 5}, "烈", "Kindle"),
    _e("AFF_EARTH", "AFF", [EARTH], "MVP", "S2_FIELD", None, FIELD_AFF,
       {"mode": "PER_COST_MILLISU", "value": 100, "durationMs": 2000,
        "extraMode": "KNOCKBACK_ADD_TENTHS", "extraValue": 5}, "厚", "Ward"),
    _e("AFF_METAL", "AFF", [METAL], "MVP", "S2_FIELD", None, FIELD_AFF,
       {"mode": "ADD_PPM", "value": 100, "durationMs": 2000,
        "extraMode": "PIERCE_ADD", "extraValue": 1}, "锐", "Rive"),
    _e("AFF_WATER", "AFF", [WATER], "MVP", "S2_FIELD", None, FIELD_AFF,
       {"mode": "SLOW_PPM", "value": 200, "durationMs": 2000,
        "extraMode": "VULN_PPM", "extraValue": 50}, "润", "Soak"),

    # ---------------- (d) 痕味 5 ----------------
    _e("TRACE_WOOD", "TRACE", [WOOD], "MVP", "S2_FIELD", None, FIELD_TRACE,
       {"mode": "ADD_PPM", "value": 80, "durationMs": 3000}, "缠", "Coils"),
    _e("TRACE_FIRE", "TRACE", [FIRE], "MVP", "S2_FIELD", None, FIELD_TRACE,
       {"mode": "ADD_PPM", "value": 80, "durationMs": 3000}, "烈", "Embers"),
    _e("TRACE_EARTH", "TRACE", [EARTH], "MVP", "S2_FIELD", None, FIELD_TRACE,
       {"mode": "ADD_PPM", "value": 60, "durationMs": 3000}, "厚", "Bulwark"),
    _e("TRACE_METAL", "TRACE", [METAL], "MVP", "S2_FIELD", None, FIELD_TRACE,
       {"mode": "ADD_PPM", "value": 60, "durationMs": 3000}, "锐", "Shard"),
    _e("TRACE_WATER", "TRACE", [WATER], "MVP", "S2_FIELD", None, FIELD_TRACE,
       {"mode": "ADD_PPM", "value": 80, "durationMs": 3000}, "润", "Mist"),

    # ---------------- (e) 微相 5（CONST 500） ----------------
    _e("STAIN_WOOD", "STAIN", [WOOD], "MVP", "CONST", COEFF_STAIN_PPM, None,
       {"mode": "ADD_PPM", "value": 40, "durationMs": 2000}, "染缠", "Coil-tinged"),
    _e("STAIN_FIRE", "STAIN", [FIRE], "MVP", "CONST", COEFF_STAIN_PPM, None,
       {"mode": "ADD_PPM", "value": 40, "durationMs": 2000}, "染烈", "Ember-tinged"),
    _e("STAIN_EARTH", "STAIN", [EARTH], "MVP", "CONST", COEFF_STAIN_PPM, None,
       {"mode": "ADD_PPM", "value": 30, "durationMs": 2000}, "染厚", "Bulwark-tinged"),
    _e("STAIN_METAL", "STAIN", [METAL], "MVP", "CONST", COEFF_STAIN_PPM, None,
       {"mode": "ADD_PPM", "value": 30, "durationMs": 2000}, "染锐", "Shard-tinged"),
    _e("STAIN_WATER", "STAIN", [WATER], "MVP", "CONST", COEFF_STAIN_PPM, None,
       {"mode": "ADD_PPM", "value": 40, "durationMs": 2000}, "染润", "Mist-tinged"),

    # ---------------- (f) 逆法 6 ----------------
    _e("LAW_FIRE", "LAW", [FIRE], "MVP", "S2_FIELD", None, FIELD_LAW,
       {"delayMs": 1200, "radiusTenths": 10, "poolScalePpm": 1000}, "逆燃", "Backfire"),
    _e("LAW_WATER", "LAW", [WATER], "V1", "S2_FIELD", None, FIELD_LAW,
       {"delayMs": 0, "radiusTenths": 0, "durMs": 1500, "durabilityMilliSU": 500,
        "slowPpm": 300}, "凝滞", "Stasis"),
    _e("LAW_METAL", "LAW", [METAL], "V1", "S2_FIELD", None, FIELD_LAW,
       {"delayMs": 0, "radiusTenths": 0, "foldbackScalePpm": 500,
        "foldbackWindowMs": 200}, "折锋", "Folded Edge"),
    _e("LAW_WOOD", "LAW", [WOOD], "V1", "S2_FIELD", None, FIELD_LAW,
       {"delayMs": 0, "radiusTenths": 0, "releaseScalePpm": 1000}, "瞬生", "Instant Bloom"),
    _e("LAW_EARTH", "LAW", [EARTH], "V1", "S2_FIELD", None, FIELD_LAW,
       {"delayMs": 0, "radiusTenths": 0, "sunderPpm": 1000, "sunderMs": 3000}, "崩解", "Sunder"),
    _e("LAW_FULL_HEX", "LAW", [WOOD, FIRE, EARTH, METAL, WATER], "V1", "S2_FIELD", None, FIELD_LAW,
       {}, "全逆·六合", "Full Reversal: Sixfold"),

    # ---------------- (g) 对撞 5（CONST null） ----------------
    _e("CLASH_WATER_FIRE", "CLASH", [WATER, FIRE], "MVP", "CONST", None, None,
       {"hitMilliSU": 600, "durationMs": 800, "radiusTenths": 15}, "蒸爆", "Steam Burst"),
    _e("CLASH_FIRE_METAL", "CLASH", [FIRE, METAL], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 2000, "radiusTenths": 0,
        "debuffPpm": 150, "knockbackTenths": 10}, "熔断", "Meltdown"),
    _e("CLASH_METAL_WOOD", "CLASH", [METAL, WOOD], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 0, "radiusTenths": 0, "debuffPpm": 300}, "伐", "Felling"),
    _e("CLASH_WOOD_EARTH", "CLASH", [WOOD, EARTH], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 2500, "radiusTenths": 10,
        "slowPpm": 200, "debuffPpm": 200}, "破土", "Earthbreak"),
    _e("CLASH_EARTH_WATER", "CLASH", [EARTH, WATER], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 2000, "radiusTenths": 10, "blockShots": True}, "截流", "Cutwater"),

    # ---------------- (h) 生 tag 5 ----------------
    _e("GEN_FIRE_EARTH", "GEN", [FIRE, EARTH], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 2000, "radiusTenths": 10,
        "tickMilliSU": 50, "tickCount": 4, "tickIntervalMs": 500}, "焦土", "Scorched Earth"),
    _e("GEN_WOOD_FIRE", "GEN", [WOOD, FIRE], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 1500, "radiusTenths": 10, "debuffPpm": 100}, "薪火", "Kindling"),
    _e("GEN_EARTH_METAL", "GEN", [EARTH, METAL], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 3000, "radiusTenths": 10, "pierceAdd": 1}, "矿脉", "Ore Vein"),
    _e("GEN_METAL_WATER", "GEN", [METAL, WATER], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 2000, "radiusTenths": 0, "bounceAdd": 1}, "凝露", "Dewfall"),
    _e("GEN_WATER_WOOD", "GEN", [WATER, WOOD], "MVP", "CONST", None, None,
       {"hitMilliSU": 0, "durationMs": 2000, "radiusTenths": 0, "jumpAdd": 1}, "抽枝", "Budding"),
]

ENTRIES_BY_ID = {e["formId"]: e for e in ENTRIES}

# §4.6 名字 en 拼字表（30 行）：键 → (zh, en)
NAME_TABLE = {
    "name.scale.SHU": ("术", "Art"),
    "name.scale.FA": ("法", "Craft"),
    "name.scale.ZONG": ("宗", "Canon"),
    "name.scale.JIN": ("禁", "Ban"),
    "name.char.main.WOOD": ("苍", "Verdant"),
    "name.char.main.FIRE": ("炎", "Flame"),
    "name.char.main.EARTH": ("垒", "Rampart"),
    "name.char.main.METAL": ("锋", "Lance"),
    "name.char.main.WATER": ("渊", "Abyss"),
    "name.char.main.VOID": ("妄", "Unmake"),
    "name.char.trace.WOOD": ("缠", "Coil"),
    "name.char.trace.FIRE": ("烈", "Ember"),
    "name.char.trace.EARTH": ("厚", "Bulwark"),
    "name.char.trace.METAL": ("锐", "Shard"),
    "name.char.trace.WATER": ("润", "Mist"),
    "name.char.combine.WOOD_FIRE": ("炽", "Blaze"),
    "name.char.combine.WOOD_EARTH": ("芽", "Sproutling"),
    "name.char.combine.WOOD_WATER": ("滋", "Nourish"),
    "name.char.combine.FIRE_EARTH": ("焦", "Scorch"),
    "name.char.combine.FIRE_METAL": ("熔", "Molten"),
    "name.char.combine.FIRE_WATER": ("沸", "Boil"),
    "name.char.combine.EARTH_METAL": ("矿", "Ore"),
    "name.char.combine.EARTH_WATER": ("泥", "Mire"),
    "name.char.combine.METAL_WATER": ("淬", "Quench"),
    "name.char.combine.WOOD_METAL": ("伐", "Fell"),
    "name.suffix.VOID": ("·妄", "·Unmade"),
    "name.core.VOID_MAIN": ("虚妄", "Unwoven"),
    "name.core.PAN": ("泛", "All"),
    "name.core.PERFECT": ("圆满", "Perfection"),
    "name.core.VOID_ONLY": ("无相", "Formless"),
}

# §4.5.4 反查表（名 → formId，只给 clashTag / generateTag 用）
REVERSE_TABLE = {
    "蒸爆": "CLASH_WATER_FIRE",
    "熔断": "CLASH_FIRE_METAL",
    "伐": "CLASH_METAL_WOOD",
    "破土": "CLASH_WOOD_EARTH",
    "截流": "CLASH_EARTH_WATER",
    "焦土": "GEN_FIRE_EARTH",
    "薪火": "GEN_WOOD_FIRE",
    "矿脉": "GEN_EARTH_METAL",
    "凝露": "GEN_METAL_WATER",
    "抽枝": "GEN_WATER_WOOD",
}

# §4.8.2 arg.* 英译词表（43 行；仅 en 必填）
ARG_TABLE = {
    "arg.tier.主": "Main", "arg.tier.次一": "Next I", "arg.tier.次二": "Next II",
    "arg.tier.次三": "Next III", "arg.tier.次四": "Next IV", "arg.tier.痕一": "Trace I",
    "arg.tier.痕二": "Trace II", "arg.tier.染": "Stain", "arg.tier.未成": "None",
    "arg.attr.木": "Wood", "arg.attr.火": "Fire", "arg.attr.土": "Earth",
    "arg.attr.金": "Metal", "arg.attr.水": "Water", "arg.attr.虚": "Void",
    "arg.rel.叠": "Stack", "arg.rel.生": "Generate", "arg.rel.承": "Receive",
    "arg.rel.激": "Clash", "arg.rel.役": "Oppress", "arg.rel.乱": "Chaos",
    "arg.root.缠": "Coil", "arg.root.烈": "Ember", "arg.root.厚": "Bulwark",
    "arg.root.锐": "Shard", "arg.root.润": "Mist",
    "arg.seat.主": "Main", "arg.seat.次": "Next", "arg.seat.痕": "Trace",
    "arg.seat.染": "Stain", "arg.seat.舍": "Dropped",
    "arg.state.单主": "Single", "arg.state.并主": "Dual", "arg.state.虚主": "Void-Main",
    "arg.state.泛相": "Pan", "arg.state.纯泛": "Pure Pan", "arg.state.五行圆满": "Fivefold",
    "arg.state.全虚": "Void-Only",
    "arg.void.虚显": "Void shown",
    "arg.scale.术": "Art", "arg.scale.法": "Craft", "arg.scale.宗": "Canon", "arg.scale.禁": "Ban",
}

# §4.8.1 template.trace.*（9 key）→ (zh, en)
TRACE_TEMPLATES = {
    "template.trace.scale": ("势「{0}」· W {1} · 总念费 {2} · 强度 {3}%",
                             'Scale "{0}" · W {1} · Cost {2} · Power {3}%'),
    "template.trace.tier": ("{1}：{2}% → {0}（阈值 {3}%）",
                            "{1}: {2}% → {0} (threshold {3}%)"),
    "template.trace.affinity": ("附性「{1}」（{0}）· 系数 {2}‰",
                                'Affinity "{1}" ({0}) · coeff {2}‰'),
    "template.trace.trace": ("痕味「{1}」（{0}）· 系数 {2}‰",
                             'Trace "{1}" ({0}) · coeff {2}‰'),
    "template.trace.stain": ("微相「染{1}」（{0}）· {2}‰ · 不入名",
                             "Stain: {1}-tinged ({0}) · {2}‰ · not in name"),
    "template.trace.correction": ("{0}·{1}：前 {2} / 后 {3}",
                                  "{0} {1}: prev {2} / next {3}"),
    "template.trace.void": ("{0} {1}% · N={2} · 逆法：{3} · 熵 +{4}",
                            "{0} {1}% · N={2} · Laws: {3} · Entropy +{4}"),
    "template.trace.seatFull": ("{0}席已满（{1} 席）：{2}（{3}%）被舍",
                                "{0} seats full ({1}): {2} ({3}%) dropped"),
}

# template.trace.mainState：args[0] 定长 7 行
MAIN_STATE_TEMPLATES = {
    "单主": ("单主：{1}", "Single: {1}"),
    "并主": ("并主：{1} + {2} → 合体字「{3}」", 'Dual: {1} + {2} → combine char "{3}"'),
    "虚主": ("虚主：虚（同显主 {1}）", "Void-Main: Void (co-main {1})"),
    "泛相": ("泛相：代主 {1}", "Pan: proxy {1}"),
    "纯泛": ("纯泛：无术式", "Pure Pan: no technique"),
    "五行圆满": ("五行圆满：无术式（全段 +10%）", "Fivefold: no technique (all segments +10%)"),
    "全虚": ("全虚：无术式", "Void-Only: no technique"),
}

# §4.8.4 template.warn.*（8 码）→ (level, zh, en, args_len)
WARN_TEMPLATES = {
    "WARN_CLIFF_DROP": ("red", "{0} 失去 ≥{1}% 档（{2}% → {3}%）",
                        "{0} lost the ≥{1}% tier ({2}% → {3}%)", 4),
    "WARN_VOID_LOST": ("red", "{0} 不再显：逆法全失、充能 −30% 失效",
                       "{0} no longer shown: all inverse laws lost, −30% charge bonus gone", 1),
    "WARN_NEAR_UP": ("yellow", "{0} 距 ≥{1}% 还差 {2} 个百分点（可挽回）",
                     "{0} is {2}pp short of ≥{1}% (recoverable)", 3),
    "WARN_NEAR_DOWN": ("yellow", "{0} 距本档下界仅差 {1} 个百分点（可挽回）",
                       "{0} is only {1}pp above its tier floor (recoverable)", 2),
    "WARN_SEAT_FULL": ("info", "{0}席已满（{1} 席）：{2}（{3}%）被舍",
                       "{0} seats full ({1}): {2} ({3}%) dropped", 4),
    "WARN_OVERLOAD": ("info", "总念费 {0}：施法后硬直 {1} ms（过载）",
                      "Total cost {0}: {1} ms stagger (overloaded)", 2),
    "WARN_PURE_PAN": ("info", "最高档未到次四：无术式（纯泛）",
                      "No tier reached Next IV: no technique (Pure Pan)", 0),
    "INFO_LAW_NOT_PRESENT": ("info", "逆法未现（需 虚 + 火 同显）",
                             "No inverse law (needs Void + Fire co-shown)", 0),
}

# §4.8.5 杂项模板（5 条）
MISC_TEMPLATES = {
    "template.stain": ("染{0}", "{0}-tinged", 1),
    "template.pan.balance": ("泛相均衡：全段 +10%", "Pan balance: all segments +10%", 0),
    "template.hud.cooling": ("冷却 {0} ms（基准 {1} ms）", "Cooldown {0} ms (base {1} ms)", 2),
    "template.hud.entropy": ("熵 +{0}", "Entropy +{0}", 1),
    "template.codex.unknown": ("未见之相", "Unseen Form", 0),
}

# 禁用词（§2.4 建筑/地名黑名单 + §4.8.4 承诺词）
BANNED_TERMS = [
    "墨夜经阁", "织机楼阁", "经阁", "楼阁", "织机",
    "必选", "最强", "无敌", "稳赚", "不亏", "必须",
]


def entries_by_kind(kind: str) -> list[dict]:
    return [e for e in ENTRIES if e["kind"] == kind]


def by_form_id(form_id: str) -> dict | None:
    return ENTRIES_BY_ID.get(form_id)


def reverse_lookup(tag_name: str) -> dict | None:
    """名 → 条目。**只给 clashTag / generateTag 用**；technique 走 kind+attrs 构造，不按名查。"""
    fid = REVERSE_TABLE.get(tag_name)
    return ENTRIES_BY_ID.get(fid) if fid else None


if __name__ == "__main__":
    from collections import Counter

    c = Counter(e["kind"] for e in ENTRIES)
    print("[s5] 条目数 =", len(ENTRIES))
    for k in ("TECH", "COMBINE", "AFF", "TRACE", "STAIN", "LAW", "CLASH", "GEN"):
        print(f"  {k:8s} {c.get(k, 0)}")
    print("[s5] scope:", Counter(e["scope"] for e in ENTRIES))
    print("[s5] name.* 行数 =", len(NAME_TABLE), "｜arg.* 行数 =", len(ARG_TABLE),
          "｜反查表 =", len(REVERSE_TABLE))
