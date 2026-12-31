#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S6 的**最小参考实现**：`EditorState` + `reduce` / `previewFor` / `projectPreview` /
`placeWarnings` / `renderError` / `doRelease` / `tokenSig` / `formatSec`（GDD-S6）。

纪律（GDD-S6 §4.1 R1 / I10 / I11）：
- 只调 5 个入口：`validateLine`(S1) / `adjacencyOf`(S3) / `compileSegments`(S4) / `resolveRatio`(S2) /
  `resolveFormView`(S5)；**不出现** `THRESHOLDS` / `tierOf` / `diffWarnings` / `buildName` / `assembleForm`
- 一切数值字段直接取上游对象；S6 只做**拼接 / 位值格式**，不做除法比较
- 被拒 op：`tokens` 逐字不变、只调 `validateLine`、不产新 `ResolvedSpell`

本文件是实现层；`s6_verify.py` 只读调用本文件的公开函数，不重写规则。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_validate as S1     # noqa: E402
import s2_resolve as S2      # noqa: E402
import s5_formview as S5F    # noqa: E402
import s8_verify as S8       # noqa: E402

# ---------------------------------------------------------------- §3.7 常量（S6 拥有）
EDITOR_VIEWPORT = (1280, 800)
WARN_BANNER_MAX = 1
RING_MARK_MAX = 2
ROW_TAG_MAX_PER_ATTR = 1
UNDO_DEPTH = 32
ERROR_HOLD_MS = 3000
PREVIEW_BUDGET_MS = 16
PREVIEW_BUDGET_P99_MS = 33
DETAIL_DEFAULT_OPEN = False
SEC_FLOOR = 100
TOKENSIG_SEP = "/"
MAX_TOKENS = S1.COST_CAP
S6_KEY_SET = 14
TEXT_MAX_ZH = 22
TEXT_MAX_EN = 52

VOID = S2.VOID

# ---------------------------------------------------------------- 附录 D：14 键（args 规格, zh, en）
S6_TEXT = {
    "template.err.EMPTY_LINE": (0, "还没有爻 · 点选爻符开始织线",
                                "No strands yet · pick a rune to start"),
    "template.err.NO_ELEMENT": (0, "无爻不成咒 · 至少放 1 枚属性爻",
                                "No rune, no spell · place at least 1 elemental rune"),
    "template.err.TRAILING_MODIFIER": (0, "修饰后面得有爻 · 不能放在线尾",
                                       "A modifier needs a rune after it"),
    "template.err.COST_OVER": (1, "念不够了（差 {0} 点）", "Not enough cost ({0} short)"),
    "template.err.ELEMENT_OVER": (1, "一条线最多 {0} 枚爻", "At most {0} runes per line"),
    "template.err.WEIGHT_OUT_OF_RANGE": (0, "权重越界（数据错误）", "Weight out of range (data)"),
    "template.err.UNKNOWN_RUNE": (0, "未知爻符（数据错误）", "Unknown rune (data)"),
    "template.err.UNKNOWN_MODIFIER": (0, "未知修饰（数据错误）", "Unknown modifier (data)"),
    "template.err.LOCKED_RUNE": (0, "尚未悟得此爻", "This rune is not yet unlocked"),
    "template.err.MODIFIER_NOT_IN_SCOPE": (0, "该修饰不在当前范围（构建错误）",
                                           "Modifier out of scope (build)"),
    "template.hud.cost": (4, "总念费 {0}/{3}（元素{1}+修饰{2}）",
                          "Total cost {0}/{3} (runes {1} + mods {2})"),
    "template.hud.distort": (1, "再 {0} 次失真", "Distorts in {0} casts"),
    "template.hint.cooling": (0, "冷却中 · 尚不可释放", "Cooling · cannot cast yet"),
    "template.hint.unsaved": (0, "再按一次退出 · 未保存改动将丢弃",
                              "Press again to exit · unsaved changes lost"),
}
BANNED_TERMS = ["必选", "必须", "最强", "无敌", "稳赚", "不亏", "基础占比"]

ERR_SLOT = {"E-01": "LINE_TAIL", "E-02": "PLACE_BAR", "E-03": "LINE_TAIL",
            "E-04": "COST_METER", "E-05": "LINE_TAIL", "E-08": "LIBRARY_ITEM"}

UI_ONLY = {"FOCUS", "HOVER", "TOGGLE_DETAIL", "SET_LOCALE", "SET_TEXT_SCALE",
           "SET_REDUCE_MOTION", "SET_HINTS"}


def s6_text(key: str, args, locale: str = "zh") -> str:
    _n, zh, en = S6_TEXT[key]
    tmpl = zh if locale == "zh" else en
    out = tmpl
    for i, a in enumerate(args):
        out = out.replace("{%d}" % i, str(a))
    return out


# ---------------------------------------------------------------- §5.1 tokenSig / 缓存键
def tokenSig(tokens) -> str:
    parts = []
    for t in tokens:
        parts.append(t["runeId"] if t["kind"] == "ELEMENT" else t["modifierId"])
    return TOKENSIG_SEP.join(parts)


def key3(line_id: str, sig: str, scope: str, before_sig: str = "-") -> str:
    """§5.1 扩展：before 经 R3 参与 S2 差分，故 before 的签名必须进键（附录 C-12）。"""
    return line_id + "#" + sig + "#" + scope + "#b" + (before_sig or "-")


def key5(k3: str, locale: str) -> str:
    return k3 + "#" + locale


# ---------------------------------------------------------------- §4.3 formatSec
def formatSec(ms: int) -> str:
    return f"{ms // 1000}.{(ms % 1000) // 100} s"


def format_tenths(tenths: int) -> str:
    return f"{tenths // 10}.{tenths % 10}"


def format_p(p_permille: int) -> str:
    return f"{p_permille // 10}.{p_permille % 10}%"


# ---------------------------------------------------------------- 计数桩（S6-A02 / X3）
class Counters(dict):
    def __init__(self):
        super().__init__(validateLine=0, adjacencyOf=0, compileSegments=0,
                         resolveRatio=0, resolveFormView=0)


# ---------------------------------------------------------------- §4.1 只读管道
def pipeline(tokens, scope: str, ct: Counters, before=None, run_seed=0, line_id="LINE_A",
             verdict=None):
    """被接受的一次编辑 → 恰好一次 S1→S5 链；返回 (verdict, resolved, formView)。

    `verdict` 已由 `reduce` 算过时直接复用，保证一次 op 只调 `validateLine` 一次（S6-A02 / X3）。
    """
    if verdict is None:
        verdict = S1.validate_line(tokens, scope=scope)
        ct["validateLine"] += 1
    if not verdict["ok"]:
        return verdict, None, None                           # R2：被拒 → 其余 4 者 0 次
    segs = [(e["element"], e["w"]) for e in verdict["elementRunes"]]
    ct["adjacencyOf"] += 1                                   # S3
    adj = S2.adjacency(segs)
    ct["compileSegments"] += 1                               # S4
    segments = S1.segments_of(verdict, tokens)
    ct["resolveRatio"] += 1                                  # S2
    laws = S2.MVP_AVAILABLE_LAWS if scope == "MVP" else S8.V1_AVAILABLE_LAWS
    vs = S8.virtual_seed_for(run_seed, "A" if line_id == "LINE_A" else "B") if run_seed else 0
    rs = S2.resolve(segs, modifier_cost=verdict["modifierCost"],
                    available_laws=laws, before=before)
    rs["segments"] = segments
    rs["ext"]["virtualSeed"] = vs
    rs["adjacency"]["boundaries"] = adj["boundaries"]
    ct["resolveFormView"] += 1                               # S5
    fv = S5F.resolve_form_view(rs, locale="zh", scope=scope)
    return verdict, rs, fv


# ---------------------------------------------------------------- §5.5 placeWarnings
def place_warnings(warnings) -> dict:
    cand = [w for w in warnings if w["level"] in ("red", "yellow")]
    ordered = ([w for w in cand if w["level"] == "red"]
               + [w for w in cand if w["level"] == "yellow"])       # §4.4 步 2（同级保 S2 序）
    banner = ordered[0] if ordered else None
    ring = ordered[:RING_MARK_MAX]
    rows = []
    seen = set()
    for w in ordered:
        a = w.get("attr", VOID)
        if a in seen:
            continue
        seen.add(a)
        rows.append(w)
    used = set()
    if banner is not None:
        used.add(id(ordered[0]))
    for w in ring:
        used.add(id(w))
    for w in rows:
        used.add(id(w))
    overflow = [w for w in ordered if id(w) not in used]
    info = [w for w in warnings if w["level"] == "info"]
    return {"banner": banner, "ringMarks": ring, "rowTags": rows,
            "overflow": overflow, "info": info}


INFO_SLOT = {"WARN_OVERLOAD": "THIRD_ROW", "INFO_LAW_NOT_PRESENT": "NAME_SUB",
             "WARN_SEAT_FULL": "ENTRY_LINE", "WARN_PURE_PAN": "ENTRY_LINE"}


# ---------------------------------------------------------------- §5.6 renderError
def render_error(code: str, attempt_cost, locale: str = "zh"):
    enum_name = S1.ERR_ENUM[code]
    key = "template.err." + enum_name
    if code == "E-04":
        args = [str(max(0, (attempt_cost or 0) - S1.COST_CAP))]
    elif code == "E-05":
        args = [str(S1.MAX_ELEMENT_RUNES)]
    else:
        args = []
    return {"code": code, "enumName": enum_name, "key": key,
            "text": s6_text(key, args, locale), "args": args,
            "slot": ERR_SLOT[code], "tone": "neutral" if code == "E-01" else "red",
            "holdMs": 0 if code == "E-01" else ERROR_HOLD_MS}


# ---------------------------------------------------------------- EditorState
class EditorState:
    def __init__(self, scope="MVP", locale="zh", run_seed=0):
        self.session_id = "S"
        self.active_line = "LINE_A"
        self.lines = {"LINE_A": {"lineId": "LINE_A", "tokens": [], "savedSig": "", "revision": 0},
                      "LINE_B": {"lineId": "LINE_B", "tokens": [], "savedSig": "", "revision": 0}}
        self.scope = scope
        self.locale = locale
        self.run_seed = run_seed
        self.focus = None
        self.hover = None
        self.undo = []
        self.redo = []
        self.error = None
        self.hint = None
        self.outstanding = None
        self.pending_insert = None
        self.details_open = DETAIL_DEFAULT_OPEN
        self.cache_resolved = {}
        self.cache_formview = {}
        self.prev_resolved = {}
        self.prev_sig = {}
        self.ct = Counters()
        self.run_state = S8.RunState(run_seed, "V1")   # S8 唯一熵源（只读调用）
        self.preview = self.empty_preview()

    # --- 便利
    @property
    def line(self):
        return self.lines[self.active_line]

    def mode(self) -> str:
        if self.outstanding is not None:
            return "RELEASING"
        return "EDITING" if tokenSig(self.line["tokens"]) != self.line["savedSig"] else "IDLE"

    # --- §3.4 EMPTY 初值（常量，不是判定）
    def empty_preview(self) -> dict:
        return {"kind": "EMPTY", "lineId": self.active_line, "tokenSig": "", "locale": self.locale,
                "revision": self.line["revision"], "resolved": None, "formView": None,
                "fromCache": False,
                "ratio": [{"attr": a, "pTenths": 0, "pText": "0.0%", "tier": "T_NONE",
                           "tierKey": "arg.tier.未成", "tierText": "未成"} for a in range(6)],
                "boundaries": [], "gaps": [],
                "cost": {"totalCost": 0, "elementCost": 0, "modifierCost": 0,
                         "cap": S1.COST_CAP, "remain": S1.COST_CAP,
                         "text": s6_text("template.hud.cost", [0, 0, 0, S1.COST_CAP], self.locale)},
                "cooldown": {"finalMs": 0, "baseMs": 0, "secText": formatSec(0), "text": "—"},
                "overload": {"overloaded": False, "stunMs": 0, "text": None},
                "entropy": {"delta": 0, "text": "—", "runs": None, "runsText": "—"},
                "name": {"text": "", "slots": None},
                "technique": None, "entries": [], "microStain": None,
                "inverse": {"stamps": [], "infoLine": None},
                "fanBalance": None,
                "warnings": {"banner": None, "ringMarks": [], "rowTags": [], "overflow": [], "info": []},
                "rows": {"cost": s6_text("template.hud.cost", [0, 0, 0, S1.COST_CAP], self.locale),
                         "cooldown": "—", "state": "— · — · —"},
                "details": {"open": self.details_open, "lines": []},
                "error": None, "ms": 0}

    # --- §5.4 projectPreview
    def project(self, verdict, rs, fv) -> dict:
        v = self.empty_preview()
        v["kind"] = "READY"
        v["lineId"] = self.active_line
        v["tokenSig"] = tokenSig(self.line["tokens"])
        v["revision"] = self.line["revision"]
        v["resolved"] = rs
        v["formView"] = fv
        v["ratio"] = [{"attr": a, "pTenths": rs["effective"]["pPermille"][a],
                       "pText": format_p(rs["effective"]["pPermille"][a]),
                       "tier": rs["effective"]["tier"][a],
                       "tierKey": "arg.tier." + S2.TIER_ZH[rs["effective"]["tier"][a]],
                       "tierText": S2.TIER_ZH[rs["effective"]["tier"][a]]} for a in range(6)]
        v["boundaries"] = [{"boundaryIdx": b["boundaryIdx"], "relationKey": b["relation"],
                            "tagKind": "CLASH" if b.get("clashTag") else ("GEN" if b.get("generateTag") else None),
                            "tagText": b.get("clashTag") or b.get("generateTag"),
                            "cPrevText": str(b["cPrev"]), "cNextText": str(b["cNext"])}
                           for b in rs["adjacency"]["boundaries"]]
        gaps = []
        for a in range(6):
            g = rs["nextTierGap"][a]
            if g.get("upThresholdPct") is None:
                continue
            gaps.append({"attr": a, "upThresholdPct": g["upThresholdPct"],
                         "gapTenths": g["gapTenths"],
                         "gapText": format_tenths(g["gapTenths"])})
        v["gaps"] = gaps
        base = rs["base"]
        v["cost"] = {"totalCost": base["totalCost"], "elementCost": base["wSum"],
                     "modifierCost": base["modifierCost"], "cap": S1.COST_CAP,
                     "remain": S1.COST_CAP - base["totalCost"],
                     "text": s6_text("template.hud.cost",
                                     [base["totalCost"], base["wSum"], base["modifierCost"], S1.COST_CAP],
                                     self.locale)}
        cast = rs["casting"]
        v["cooldown"] = {"finalMs": cast["finalCooldownMs"], "baseMs": cast["cooldownMs"],
                         "secText": formatSec(cast["finalCooldownMs"]), "text": fv["hud"]["cooling"]}
        ov_text = next((wl["text"] for wl in fv["warnLines"]
                        if wl["code"] == "WARN_OVERLOAD"), None)
        v["overload"] = {"overloaded": cast["overloaded"], "stunMs": cast["overloadStunMs"],
                         "text": ov_text}
        delta = rs["ext"]["entropyDelta"]
        runs = self.run_state.distort_in_runs(delta) if delta > 0 else None
        v["entropy"] = {"delta": delta, "text": fv["hud"]["entropy"], "runs": runs,
                        "runsText": ("—" if runs is None
                                     else s6_text("template.hud.distort", [runs], self.locale))}
        v["name"] = {"text": fv["nameZh"] if self.locale == "zh" else fv["nameEn"],
                     "slots": fv["nameSlots"]}
        tec = next((e for e in fv["entries"] if e["kind"] in ("TECH", "COMBINE")), None)
        v["technique"] = ({"formId": tec["formId"], "text": tec["text"]} if tec else None)
        v["entries"] = [{"formId": e["formId"], "kind": e["kind"], "text": e["text"]}
                        for e in fv["entries"]]
        stain = next((e for e in fv["entries"] if e["kind"] == "STAIN"), None)
        v["microStain"] = ({"formId": stain["formId"], "text": stain["text"]} if stain else None)
        v["inverse"] = {"stamps": [{"formId": e["formId"], "text": e["text"]}
                                   for e in fv["entries"] if e["kind"] == "LAW"],
                        "infoLine": next((wl["text"] for wl in fv["warnLines"]
                                          if wl["code"] == "INFO_LAW_NOT_PRESENT"), None)}
        v["fanBalance"] = fv["hud"]["panBalance"]
        slots = place_warnings(rs["warnings"])
        text_of = {id(w): wl["text"] for w, wl in zip(rs["warnings"], fv["warnLines"])}
        token_of = {id(w): wl["token"] for w, wl in zip(rs["warnings"], fv["warnLines"])}
        v["warnings"] = {
            "banner": ({"code": slots["banner"]["code"], "token": token_of[id(slots["banner"])],
                        "text": text_of[id(slots["banner"])], "attr": slots["banner"].get("attr")}
                       if slots["banner"] else None),
            "ringMarks": [{"code": w["code"], "token": token_of[id(w)], "text": text_of[id(w)],
                           "attr": w.get("attr", VOID)} for w in slots["ringMarks"]],
            "rowTags": [{"attr": w.get("attr", VOID), "code": w["code"], "token": token_of[id(w)],
                         "text": text_of[id(w)]} for w in slots["rowTags"]],
            "overflow": [{"code": w["code"], "token": token_of[id(w)], "text": text_of[id(w)]}
                         for w in slots["overflow"]],
            "info": [{"code": w["code"], "token": token_of[id(w)], "text": text_of[id(w)],
                      "slot": INFO_SLOT[w["code"]]} for w in slots["info"]],
        }
        v["rows"] = {"cost": v["cost"]["text"],
                     "cooldown": fv["hud"]["cooling"] + " · " + formatSec(cast["finalCooldownMs"]),
                     "state": (v["overload"]["text"] or "—") + " · " + fv["hud"]["entropy"]
                              + " · " + v["entropy"]["runsText"]}
        v["details"] = {"open": self.details_open, "lines": list(fv["traceLines"])}
        v["error"] = None
        return v

    # --- §5.3 previewFor（缓存）
    def preview_for(self, verdict=None, attempt_cost=None) -> dict:
        line = self.line
        sig = tokenSig(line["tokens"])
        if sig == "":
            p = self.empty_preview()
            p["tokenSig"] = ""
            return p
        if verdict is not None and not verdict["ok"]:
            return self.blocked_preview(verdict, attempt_cost)
        lid = line["lineId"]
        before = self.prev_resolved.get(lid)
        k3 = key3(lid, sig, self.scope, self.prev_sig.get(lid, ""))
        hit2 = k3 in self.cache_resolved
        if hit2:
            rs = self.cache_resolved[k3]
        else:
            verdict2, rs, fv = pipeline(line["tokens"], self.scope, self.ct,
                                        before=before, run_seed=self.run_seed,
                                        line_id=lid, verdict=verdict)
            if not verdict2["ok"]:
                return self.blocked_preview(verdict2, attempt_cost)
            self.cache_resolved[k3] = rs                    # LRU ≤ 2/线
            kept = [k for k in self.cache_resolved if k.split("#")[0] == lid]
            for k in kept[:-2]:
                del self.cache_resolved[k]
            if sig != self.prev_sig.get(lid):      # prev = 上一个**不同** sig 的成功结果（R3）
                self.prev_resolved[lid] = rs
                self.prev_sig[lid] = sig
            fv = S5F.resolve_form_view(rs, locale=self.locale, scope=self.scope)
            self.cache_formview[key5(k3, self.locale)] = fv
            p = self.project(verdict2, rs, fv)
            p["fromCache"] = False
            return p
        k5 = key5(k3, self.locale)
        hit5 = k5 in self.cache_formview
        fv = self.cache_formview[k5] if hit5 else S5F.resolve_form_view(rs, locale=self.locale,
                                                                      scope=self.scope)
        if not hit5:
            self.cache_formview[k5] = fv
        p = self.project(None, rs, fv)
        p["fromCache"] = bool(hit2 and hit5)
        return p

    def blocked_preview(self, verdict, attempt_cost) -> dict:
        p = dict(self.preview)
        p["kind"] = "BLOCKED"
        p["fromCache"] = False
        if verdict is not None and verdict["code"] in ERR_SLOT:
            p["error"] = render_error(verdict["code"], attempt_cost, self.locale)
        return p

    # --- §4.2 applyTokenOp（纯变换，不判规）
    def _apply_token_op(self, tokens, op):
        import copy
        ts = copy.deepcopy(list(tokens))
        kind = op["kind"]
        if kind == "PLACE_RUNE":
            at = op.get("at", {"type": "END"})
            tok = {"kind": "ELEMENT", "runeId": op["runeId"]}
            idx = len(ts) if at["type"] == "END" else at.get("idx", len(ts))
            if not (0 <= idx <= len(ts)):
                return None
            ts.insert(idx, tok)
        elif kind == "PLACE_MODIFIER":
            at = op.get("at", {"type": "END"})
            tok = {"kind": "MODIFIER", "modifierId": op["modifierId"]}
            idx = len(ts) if at["type"] == "END" else at.get("idx", len(ts))
            if not (0 <= idx <= len(ts)):
                return None
            ts.insert(idx, tok)
        elif kind == "REMOVE_TOKEN":
            i = op["tokenIdx"]
            if not (0 <= i < len(ts)):
                return None
            ts.pop(i)
        elif kind == "MOVE_TOKEN":
            i, d = op["tokenIdx"], op["dir"]
            j = i + d
            if not (0 <= i < len(ts)) or not (0 <= j < len(ts)):
                return None
            ts[i], ts[j] = ts[j], ts[i]
        elif kind == "SET_WEIGHT":
            i = op["tokenIdx"]
            if not (0 <= i < len(ts)) or ts[i]["kind"] != "ELEMENT":
                return None
            rune = S1.RUNE_CATALOG.get(ts[i]["runeId"])
            if rune is None or rune["element"] == VOID:
                return None
            new_id = f"RUNE_{S1.ELEM_CODE[rune['element']]}_{op['w']}"
            if new_id not in S1.RUNE_CATALOG:
                return None
            ts[i] = {"kind": "ELEMENT", "runeId": new_id}
        else:
            return None
        return ts

    # --- §5.2 reduce
    def reduce(self, op: dict, can_cast=True) -> dict:
        kind = op["kind"]
        if kind in UI_ONLY:
            if kind == "SET_LOCALE":
                self.locale = op["locale"]
            if kind == "TOGGLE_DETAIL":
                self.details_open = not self.details_open
            if kind == "FOCUS":
                self.focus = {"slot": op.get("slot"), "idx": op.get("idx")}
            if kind == "HOVER":
                self.hover = None if op.get("slot") is None else {"slot": op["slot"]}
            self.preview = self.preview_for()
            return self.preview

        line = self.line
        if kind == "UNDO":
            if not self.undo:
                return self.preview
            a = self.undo.pop()
            self.redo.append(a)
            line["tokens"] = a["tokensBefore"]
            line["revision"] += 1
            self.error = None
            self.preview = self.preview_for()
            return self.preview
        if kind == "REDO":
            if not self.redo:
                return self.preview
            a = self.redo.pop()
            self.undo.append(a)
            line["tokens"] = a["tokensAfter"]
            line["revision"] += 1
            self.error = None
            self.preview = self.preview_for()
            return self.preview
        if kind == "SWITCH_LINE":
            self.active_line = op["lineId"]
            self.preview = self.preview_for()
            return self.preview
        if kind == "SAVE":
            if self.preview["kind"] in ("READY", "EMPTY"):
                line["savedSig"] = tokenSig(line["tokens"])
            return self.preview
        if kind == "RELEASE":
            return self.do_release(can_cast)
        if kind == "CLEAR_LINE":
            tentative = []
        else:
            tentative = self._apply_token_op(line["tokens"], op)
            if tentative is None:
                return self.preview                         # 丢弃（无 error，非玩家可造）

        # 原子性：先算 tentative，只有 S1 ok 才写回
        verdict = S1.validate_line(tentative, scope=self.scope)
        self.ct["validateLine"] += 1
        if not verdict["ok"]:
            if verdict["codeClass"] == "UI_BLOCK":
                self.error = render_error(verdict["code"], self._attempt_cost(tentative, op),
                                          self.locale)
                self.preview = self.blocked_preview(verdict, self._attempt_cost(tentative, op))
            return self.preview
        before_tokens = list(line["tokens"])
        sig_before = tokenSig(before_tokens)
        line["tokens"] = tentative
        line["revision"] += 1
        sig_after = tokenSig(tentative)
        self.undo.append({"tokenSigBefore": sig_before, "tokenSigAfter": sig_after,
                          "tokensBefore": [dict(t) for t in before_tokens],
                          "tokensAfter": [dict(t) for t in tentative]})
        if len(self.undo) > UNDO_DEPTH:
            del self.undo[0]
        self.redo.clear()
        self.error = None
        self.preview = self.preview_for(verdict=verdict)
        return self.preview

    def _attempt_cost(self, tentative, op):
        """§4.1 R6 / 附录 C-2：唯一允许的加法（只用于 E-04 文案）。"""
        w = sum(S1.RUNE_CATALOG[t["runeId"]]["baseWeight"] for t in tentative
                if t["kind"] == "ELEMENT" and t["runeId"] in S1.RUNE_CATALOG)
        m = sum(S1.MODIFIER_CATALOG[t["modifierId"]]["cost"] for t in tentative
                if t["kind"] == "MODIFIER" and t["modifierId"] in S1.MODIFIER_CATALOG)
        return w + m

    # --- §5.7 doRelease
    def do_release(self, can_cast=True):
        if self.preview["kind"] != "READY":
            return self.preview
        if not can_cast:
            self.hint = s6_text("template.hint.cooling", [], self.locale)
            return self.preview
        req = {"lineId": self.line["lineId"], "tokenSig": tokenSig(self.line["tokens"]),
               "tokens": self.line["tokens"], "resolved": self.preview["resolved"],
               "segments": self.preview["resolved"]["segments"], "locale": self.locale}
        self.outstanding = req
        return self.preview


if __name__ == "__main__":
    st = EditorState()
    p = st.preview
    assert p["kind"] == "EMPTY" and p["cost"]["cap"] == 12
    st.reduce({"kind": "PLACE_RUNE", "runeId": "RUNE_FIRE_3", "at": {"type": "END"}})
    assert st.preview["kind"] == "READY", st.preview["kind"]
    sig = tokenSig(st.line["tokens"])
    st.reduce({"kind": "PLACE_RUNE", "runeId": "RUNE_FIRE_3", "at": {"type": "END"}})
    st.reduce({"kind": "UNDO"})
    assert tokenSig(st.line["tokens"]) == sig
    assert formatSec(3600) == "3.6 s" and formatSec(750) == "0.7 s"
    print("s6_editor self-check OK:", st.preview["rows"]["cooldown"], "|",
          st.preview["name"]["text"])
