#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S7 的**参考实现**（GDD-S7 · cast-combat.md）。

覆盖范围（显式声明，不虚构）：
- 已实现：§4.1 时序、§4.2 「引」、§4.3 段强度合成式（含 §4.3.1 `techOf`）、§4.4 修饰链、
  §4.6 六分支的**通道骨架**（裸击 / 无相直击 / 术式直击 / 并主双行 / 代主单行 / 圆满五行轮）、
  §4.7 逆燃池、§4.8 相激标记落点与 `boundaryScalePpm`、§4.9 命中推进（步进/穿透/弹跳/空放）、
  §4.10 冷却与硬直、§5.1 `beginCast` 判序、§5.2 `buildExecPlan`、§5.8 `finishCast`。
- **未实现（口径缺口 C-14，见验证脚本输出）**：§4.6 各家族 DOT/域/状态（BURN/SLOW/WARD/BLIND…）的
  逐 tick 落地与 `applyHit` 的 debuff 施加，只统计其「存在」与通道归属；X1–X6 判据不需要这些数值。

铁律：
- S7 只读 `CastRequest` / `ResolvedSpell` / `Segment`（I1）；不改 `finalCooldownMs` / `overloadStunMs`（I8）
- 数值只有两类来源：S5 `params`（`coeffPpm` 读 S2）与 §3.9 常量（I12）
- 不使用任何 S2/S5/S6 的判定函数（I11）
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s5_registry as S5      # noqa: E402
import s8_verify as S8        # noqa: E402  (虚显种子因子 S8 拥有)

# ── §3.9 S7 常量（唯一定义处） ─────────────────────────────────────────────
SEG_GAP_MS = 120
CAST_STARTUP_MS = 0
CAST_SETTLE_MS = 0
TICK_GRID_MS = 100
SIM_STEP_MS = 20
SPLIT_FAN_MILLIRAD = 262
SHOT_SPEED_CELLS_PER_S = 12
SHOT_SPEED_UNITS_PER_S = SHOT_SPEED_CELLS_PER_S * 10        # 120 单位/秒（1 格 = 10 单位）
SHOT_MAX_MS = 1200
BOUNCE_RANGE_TENTHS = 30
SPLIT_STACK_MAX_SHOTS = 9
MAX_SHOTS_PER_CAST = 18
BACKFIRE_DELAY_MS = 1200
BACKFIRE_RADIUS_TENTHS = 10
PAN_WHEEL_CYCLE = 5
PAN_WHEEL_TICK_MILLISU = 500
BARE_HIT_MILLISU = 1000
UNMAKE_HIT_MILLISU = 1000
HIT_REPEAT_GUARD_MS = 200
SPLIT_PER_SHOT_SCALE_PPM = 400
VIRTUAL_SEED_NEUTRAL_PPM = 1000

ELEM_VOID = 5
BAREPAN_STATES = ("PERFECT", "PURE_PAN", "PAN")   # balPpm 1100 的三态（§4.3 第 8 行）

# 通道
CH_HIT, CH_TICK, CH_BURST, CH_LAW, CH_WHEEL, CH_CLASH, CH_GEN = (
    "HIT", "TICK", "BURST", "LAW", "WHEEL", "CLASH", "GEN")


# ── §4.3 段强度合成式（取整顺序不可换，每步 floor） ────────────────────────
def tech_of(seg, resolved):
    """§4.3.1"""
    tech = resolved["form"]["technique"]
    if seg["element"] == ELEM_VOID:
        return tech["coeffPpm"] if (tech is not None and tech["kind"] == "虚主") else 1000
    if tech is None:
        return 1000
    return tech["coeffPpm"]


def _has(seg, mid):
    return any(m["modifierId"] == mid for m in seg["modifiers"])


def split_stack_count(seg):
    """`裂` 的有效叠乘枚数：`min(k, 2)`。
    口径（gap C-19）：GDD §4.4 字面写 `3^k` / `400^k`，但验收 X3 判据把 `chainPpm` 限定在三档
    `{1000,400,160}`、`shotsTotal ∈ {1,3,9}` → 两者只在 k ≤ 2 相容，故 k>2 时按发数封顶（9 发）同步封顶链。"""
    k = sum(1 for m in seg["modifiers"] if m["modifierId"] == "MOD_SPLIT")
    return min(k, 2)


def chain_of(seg):
    """§4.4：链只由 `裂` 影响；`延/穿/引/返/爆` 不改（`镇` 归 S8）"""
    p = 1000
    for _ in range(split_stack_count(seg)):
        p = p * SPLIT_PER_SHOT_SCALE_PPM // 1000
    return p


def shots_total(seg):
    """§4.4：1 → `裂` 时 ×3，叠乘上限 9"""
    n = 1
    for _ in range(split_stack_count(seg)):
        n *= 3
    return min(n, SPLIT_STACK_MAX_SHOTS)


def scale_of(seg, resolved, seglist, vrt_ppm=1000):
    """§4.3 逐行，返回 (scalePpm, 中间量 dict)；每步 floor，顺序不可换。"""
    mul = resolved["scale"]["multPpm"]                              # 1
    base = seg["e100"] * mul // 1000                                # 2
    chain = chain_of(seg)                                           # 3
    coda = seglist["codaMultiplierPpm"] if seg["isCoda"] else 1000   # 4
    x1 = base * chain // 1000                                       # 5
    intp = x1 * coda // 1000                                        # 6
    tech = tech_of(seg, resolved)                                   # 7
    bal = 1000 + resolved["form"]["panBalancePpm"]                   # 8
    vrt = vrt_ppm                                                    # 9
    y1 = intp * tech // 1000                                        # 10
    y2 = y1 * bal // 1000                                           # 11
    sp = y2 * vrt // 1000                                           # 12（终值）
    return sp, {"mulPpm": mul, "basePpm": base, "chainPpm": chain, "codaPpm": coda,
                "intPpm": intp, "techPpm": tech, "balPpm": bal, "vrtPpm": vrt}


def amount(b, scale_ppm):
    """§4.3 第 13 行"""
    return b * scale_ppm // 1000


# ── §4.7.4 虚显种子因子 ────────────────────────────────────────────────────
def virtual_factor_ppm(resolved, seg_index):
    seed = resolved["ext"].get("virtualSeed", 0)
    if seed == 0:
        return VIRTUAL_SEED_NEUTRAL_PPM
    if not resolved["ext"].get("virtualSeedVisible", False):
        return VIRTUAL_SEED_NEUTRAL_PPM
    return S8.virtual_factor_ppm(seed, seg_index)


# ── §4.6 通道骨架 ─────────────────────────────────────────────────────────
def _tech_params(form_id):
    e = S5.ENTRIES_BY_ID[form_id]
    return e["params"], e["nameZh"]


def plan_rows(seg, resolved):
    """返回该段的「执行行」：(familyFormId, hitBaseMilliSU, hasDot, dotPerTick)。
    只覆盖 X1–X6 需要的部分（C-14）。"""
    tech = resolved["form"]["technique"]
    if seg["element"] == ELEM_VOID:
        return [("TECH_VOID", UNMAKE_HIT_MILLISU, False, 0)]
    if tech is None:
        return [("__BARE__", BARE_HIT_MILLISU, False, 0)]
    kind = tech["kind"]
    if kind in ("主", "代主"):
        fid = "TECH_" + S5.ELEM_CODE[seg["element"]] if kind == "主" else None
        if kind == "代主" or fid is None:
            fid = "TECH_" + S5.ELEM_CODE[tech["attrs"][0]]
        p, _ = _tech_params(fid)
        return [(fid, p.get("hitBaseMilliSU", 0), p.get("tickCount", 0) > 0, p.get("tickMilliSU", 0))]
    if kind == "并主":
        rows = []
        for a in sorted(tech["attrs"])[:2]:
            fid = "TECH_" + S5.ELEM_CODE[a]
            p, _ = _tech_params(fid)
            rows.append((fid, p.get("hitBaseMilliSU", 0), p.get("tickCount", 0) > 0, p.get("tickMilliSU", 0)))
        return rows
    return [("__BARE__", BARE_HIT_MILLISU, False, 0)]


def damage_of(seg, resolved, seglist):
    """该段单发直击的 mSU（已乘 scalePpm）。"""
    sp, _ = scale_of(seg, resolved, seglist)
    rows = plan_rows(seg, resolved)
    base = max(r[1] for r in rows) if rows else 0
    return amount(base, sp), sp


# ── 运行时 ────────────────────────────────────────────────────────────────
class CastRequest:
    __slots__ = ("line_id", "token_sig", "tokens", "segments", "resolved")

    def __init__(self, line_id, token_sig, tokens, segments, resolved):
        self.line_id = line_id
        self.token_sig = token_sig
        self.tokens = tokens
        self.segments = segments
        self.resolved = resolved


class CastRuntime:
    def __init__(self, cast_id, request):
        self.cast_id = cast_id
        self.cast_start_ms = 0
        self.request = request
        self.phase = "STARTUP"
        self.t_ms = 0
        self.order = build_exec_plan(request.segments)
        self.seg_states = [
            {"index": s["index"], "state": "PENDING", "plannedAtMs": 0, "dueAtMs": 0,
             "firedAtMs": None, "shotsTotal": shots_total(s), "shotsSpawned": 0,
             "shotsLanded": 0, "pulled": False}
            for s in request.segments
        ]
        self.shots = []
        self.areas = []
        self.backfire = None
        self.events = []
        self.counts = {"clash": 0, "gen": 0, "wheel": 0, "law": 0, "pierce": 0, "bounce": 0}
        self.hit_count = 0
        self.hit_log = []           # (segIndex, sub, milliSU) —— 直击（HIT 通道）明细，X5 守恒用
        self.damage_millisu = 0
        self.dot_millisu = 0
        self.first_hit_at_ms = None
        self.seg_scales = []
        self.result = None
        _plan_times(self)


def build_exec_plan(segments):
    """§5.2：恒等排列"""
    return list(range(len(segments)))


def modifier_delay_ms():
    """`延` 的 delayMs —— 读 S4 §3.3 修饰数据表（S4 拥有，S7 只读）"""
    import s4_segments as _S4
    return _S4.MODIFIER_PARAMS["MOD_DELAY"]["delayMs"]


def _plan_times(rt):
    """§4.1：plannedAt 递推 + `延` 加 delayMs；dueAt = plannedAt"""
    prev = 0
    for i, seg in enumerate(rt.request.segments):
        planned = 0 if i == 0 else prev + SEG_GAP_MS
        if _has(seg, "MOD_DELAY"):
            planned += modifier_delay_ms()
        prev = planned
        st = rt.seg_states[i]
        st["plannedAtMs"] = planned
        st["dueAtMs"] = planned


def begin_cast(request, world, now, ctl):
    """§5.1：判序 R1–R3 → 建 runtime；任何 return 前无副作用（S7-A10）"""
    if ctl["activeCast"] is not None:
        return None, "BUSY"
    if now < ctl["chargeReadyAt"].get(request.line_id, 0):
        return None, "COOLING"
    if now < ctl["stunUntilMs"]:
        return None, "STUNNED"
    if not world["caster_alive"]:
        return None, "DEAD"
    if request.resolved is None:
        return None, "REQ_INCONSISTENT"
    if request.segments is not request.resolved["segments"]:
        return None, "REQ_INCONSISTENT"
    if request.token_sig != token_sig(request.tokens):
        return None, "REQ_INCONSISTENT"

    ctl["castSeq"] += 1
    rt = CastRuntime(ctl["castSeq"], request)
    rt.cast_start_ms = now
    rt.events.append(("fx.cast.start", 0))
    rt.events.append(("sfx.cast.start", 0))
    tech = request.resolved["form"]["technique"]
    if tech is not None and tech["kind"] in ("并主", "代主"):
        rt.events.append(("fx.command.dualMain", 0))
    if "LAW_FIRE" in [l["lawId"] if isinstance(l, dict) else l
                      for l in request.resolved["form"].get("inverseLaws") or []]:
        rt.backfire = {"pool": 0, "firstHitAtMs": None, "lastHitAt": None}
    ctl["activeCast"] = rt
    ctl["events"].append(("ACK_ACCEPTED", rt.cast_id))
    return rt, None


def token_sig(tokens):
    """S6 §5.1 的同一实现：`/` 连接"""
    out = []
    for t in tokens:
        out.append(t.get("runeId") or t.get("modifierId"))
    return "/".join(out)


def can_release(line_id, now, world, ctl):
    """§4.10"""
    if not world["caster_alive"]:
        return False, "DEAD"
    if ctl["activeCast"] is not None:
        return False, "BUSY"
    if now < ctl["chargeReadyAt"].get(line_id, 0):
        return False, "COOLING"
    if now < ctl["stunUntilMs"]:
        return False, "STUNNED"
    return True, None


# ── tick ──────────────────────────────────────────────────────────────────
def tick(dt_ms, world, ctl):
    """dtMs 整数累加；tMs 相对的 cast 时间。返回本次 dt 内的事件数。"""
    rt = ctl["activeCast"]
    if rt is None:
        return 0
    n0 = len(rt.events)
    remaining = dt_ms
    while remaining > 0:
        step = min(SIM_STEP_MS, remaining)
        remaining -= step
        rt.t_ms += step
        _step(rt, step, world, ctl)
        if rt.phase == "DONE":
            finish_cast(rt, ctl)
            break
    return len(rt.events) - n0


def _step(rt, step, world, ctl):
    if rt.phase == "STARTUP":
        if rt.t_ms >= CAST_STARTUP_MS:
            rt.phase = "EMIT"
    if rt.phase == "EMIT":
        _emit(rt, world)
        if all(s["state"] == "FIRED" for s in rt.seg_states):
            rt.phase = "RESOLVE"
    if rt.phase == "RESOLVE":
        _advance_shots(rt, step, world)
        _advance_backfire(rt, world)
        idle = all(s["state"] == "DONE" for s in rt.shots)
        bf = rt.backfire
        bf_done = (bf is None) or (bf["pool"] == 0 and bf["firstHitAtMs"] is None) or bf.get("burst")
        if idle and bf_done:
            rt.phase = "DONE"


def _emit(rt, world):
    for i, st in enumerate(rt.seg_states):
        if st["state"] != "PENDING":
            continue
        if rt.t_ms < st["dueAtMs"]:
            continue
        seg = rt.request.segments[i]
        st["state"] = "FIRED"
        st["firedAtMs"] = rt.t_ms
        seglist = {"codaMultiplierPpm": rt.request.resolved.get("codaMultiplierPpm", 1200)}
        dmg, sp = damage_of(seg, rt.request.resolved, seglist)
        rt.seg_scales.append(sp)
        for sub in range(st["shotsTotal"]):
            params = _row_params(seg, rt.request.resolved)
            rt.shots.append({
                "shotId": len(rt.shots), "segIndex": i, "sub": sub,
                "state": "FLY", "traveled": 0, "rem": 0,
                "damageMilliSU": dmg,
                "pierceLeft": params["pierce"], "bounceLeft": params["bounce"],
                "pierceAdd": params["pierce"], "ageMs": 0, "landed": 0,
                "rowIds": [r[0] for r in plan_rows(seg, rt.request.resolved)],
            })
            st["shotsSpawned"] += 1
        if len(rt.shots) > MAX_SHOTS_PER_CAST:
            rt.shots = rt.shots[:MAX_SHOTS_PER_CAST]


def _row_params(seg, resolved):
    p = {"pierce": 0, "bounce": 0}
    for fid, *_ in plan_rows(seg, resolved):
        if fid in S5.ENTRIES_BY_ID:
            q = S5.ENTRIES_BY_ID[fid]["params"]
            p["pierce"] = max(p["pierce"], q.get("pierceAdd", 0))
            p["bounce"] = max(p["bounce"], q.get("bounceAdd", 0))
    return p


def _advance_shots(rt, step, world):
    for sh in rt.shots:
        if sh["state"] != "FLY":
            continue
        sh["ageMs"] += step
        sh["rem"] += SHOT_SPEED_UNITS_PER_S * step
        sh["traveled"] += sh["rem"] // 1000
        sh["rem"] %= 1000
        reached = sh["traveled"] >= world["target_dist_tenths"]
        if reached:
            _on_hit(rt, sh, world)
            if sh["state"] == "FLY" and sh["pierceLeft"] > 0:
                sh["pierceLeft"] -= 1
                rt.counts["pierce"] += 1
                sh["traveled"] = 0
            elif sh["state"] == "FLY" and sh["bounceLeft"] > 0:
                sh["bounceLeft"] -= 1
                rt.counts["bounce"] += 1
                sh["traveled"] = 0
            elif sh["state"] == "FLY":
                sh["state"] = "DONE"
                sh["landed"] = 1
        elif sh["ageMs"] >= SHOT_MAX_MS:
            sh["state"] = "DONE"                      # 空放 EXPIRE：段仍算完成（§4.9）
        if sh["state"] == "DONE":
            _mark_seg(rt, sh["segIndex"])
            seg = rt.request.segments[sh["segIndex"]]
            if sh["landed"] == 0 and sh["sub"] == rt.seg_states[sh["segIndex"]]["shotsTotal"] - 1:
                _fire_clash(rt, seg, at=rt.t_ms)      # 无命中 → 该段落点触发对撞


def _on_hit(rt, sh, world):
    seg = rt.request.segments[sh["segIndex"]]
    if rt.first_hit_at_ms is None:
        rt.first_hit_at_ms = rt.t_ms
    rt.hit_count += 1
    rt.hit_log.append((sh["segIndex"], sh["sub"], sh["damageMilliSU"]))
    rt.damage_millisu += sh["damageMilliSU"]
    rt.seg_states[sh["segIndex"]]["shotsLanded"] += 1
    # ── 逆燃：只 HIT 进 pool（I7）
    if rt.backfire is not None:
        rt.backfire["pool"] += sh["damageMilliSU"]
        if rt.backfire["firstHitAtMs"] is None:
            rt.backfire["firstHitAtMs"] = rt.t_ms
        rt.backfire["lastHitAt"] = rt.t_ms
    # ── 相激：ON_TARGET（生）在命中时触发；CLASH 在首次命中触发
    _fire_marks(rt, seg, at=rt.t_ms, sink_filter="ON_TARGET")
    _fire_marks(rt, seg, at=rt.t_ms, sink_filter="EVENT", first_only=True)
    # ── 「引」：seg.pulls 首次命中时提前后段
    if seg.get("pulls") is not None:
        tgt = seg["pulls"]
        if tgt < len(rt.seg_states) and rt.seg_states[tgt]["state"] == "PENDING":
            st = rt.seg_states[tgt]
            st["dueAtMs"] = min(st["dueAtMs"], rt.t_ms)
            st["pulled"] = True
            rt.events.append(("fx.shot.pull", rt.t_ms))


def _fire_marks(rt, seg, at, sink_filter, first_only=False):
    for mark in seg["reactionMarks"]:
        key = mark["formId"] + "@" + str(mark["boundaryIdx"])
        fired = rt.__dict__.setdefault("_marks_fired", set())
        if key in fired:
            continue
        if mark["sink"] != sink_filter:
            continue
        if first_only and rt.hit_count != 1 and sink_filter == "EVENT":
            # 首次命中之外不再重复；落点兜底在 _fire_clash / _advance_shots 末段处理
            continue
        fired.add(key)
        if mark["kind"] == "CLASH":
            rt.counts["clash"] += 1
            rt.events.append(("fx.clash." + mark["formId"], at))
        else:
            rt.counts["gen"] += 1
            rt.events.append(("fx.gen." + mark["formId"], at))


def _fire_clash(rt, seg, at):
    for mark in seg["reactionMarks"]:
        if mark["kind"] != "CLASH":
            continue
        key = mark["formId"] + "@" + str(mark["boundaryIdx"])
        fired = rt.__dict__.setdefault("_marks_fired", set())
        if key in fired:
            continue
        fired.add(key)
        rt.counts["clash"] += 1
        rt.events.append(("fx.clash." + mark["formId"], at))


def _mark_seg(rt, i):
    st = rt.seg_states[i]
    if st["state"] == "FIRED" and all(
            s["state"] == "DONE" for s in rt.shots if s["segIndex"] == i):
        st["state"] = "DONE"


def _advance_backfire(rt, world):
    bf = rt.backfire
    if bf is None or bf["pool"] <= 0 or bf.get("burst"):
        return
    if bf["firstHitAtMs"] is None:
        return
    if rt.t_ms >= bf["firstHitAtMs"] + BACKFIRE_DELAY_MS:
        bf["burst"] = True
        bf["burstAt"] = bf["lastHitAt"]
        rt.counts["law"] += 1
        rt.dot_millisu += 0
        rt.damage_millisu += bf["pool"]
        rt.events.append(("fx.law.LAW_FIRE", bf["burstAt"]))
        rt.events.append(("fx.law.LAW_FIRE.burst", bf["burstAt"]))


def finish_cast(rt, ctl):
    """§5.8：写 CastResult / 扣冷却 / 起硬直 / 发 ENTROPY_ADD / 释放引用"""
    r = rt.request.resolved
    c = r["casting"]
    ctl["chargeReadyAt"][rt.request.line_id] = rt.cast_start_ms + c["finalCooldownMs"]
    if c["overloaded"]:
        ctl["stunUntilMs"] = rt.cast_start_ms + CAST_SETTLE_MS + c["overloadStunMs"]
        rt.events.append(("fx.stun.overload", rt.t_ms))
    tech = r["form"]["technique"]
    rt.result = {
        "castId": rt.cast_id, "lineId": rt.request.line_id, "tokenSig": rt.request.token_sig,
        "rejected": None, "mainState": r["mainState"], "spellName": r["spellName"],
        "techniqueLabel": tech["label"] if tech else None,
        "segCount": len(r["segments"]), "shotCount": sum(s["shotsSpawned"] for s in rt.seg_states),
        "hitCount": rt.hit_count, "segScales": list(rt.seg_scales),
        "damageMilliSU": rt.damage_millisu, "dotMilliSU": rt.dot_millisu,
        "backfireMilliSU": rt.backfire["pool"] if rt.backfire else 0,
        "entropyDelta": r["ext"]["entropyDelta"], "overloaded": c["overloaded"],
        "stunMs": c["overloadStunMs"], "cooldownMs": c["finalCooldownMs"],
        "durationMs": rt.t_ms, "counts": dict(rt.counts),
        "fxEvents": [e for e in rt.events], "sfxEvents": [], "flags": {},
    }
    if r["ext"]["entropyDelta"] > 0:
        rt.events.append(("ENTROPY_ADD", rt.cast_id))
    rt.events.append(("ACK_DONE", rt.cast_id))
    ctl["events"].append(("ACK_DONE", rt.cast_id))
    ctl["activeCast"] = None
    rt.request = None


def new_controller():
    return {"castSeq": 0, "activeCast": None, "chargeReadyAt": {}, "stunUntilMs": 0, "events": []}


def run_cast(request, world, now, ctl, dt_ms=20, max_steps=2000):
    """跑完一次施法（测试用驱动）。"""
    rt, reject = begin_cast(request, world, now, ctl)
    if reject:
        return None, reject
    steps = 0
    while ctl["activeCast"] is not None and steps < max_steps:
        tick(dt_ms, world, ctl)
        steps += 1
    return rt, None


if __name__ == "__main__":
    import s2_resolve as S2
    toks = [{"kind": "ELEMENT", "runeId": "RUNE_FIRE_3"}]
    segs = [{"element": 1, "w": 3, "e100": 300, "c": 0, "modifiers": [], "isCoda": True,
             "index": 0, "pulls": None, "reactionMarks": []}]
    rs = S2.resolve([(1, 3)])
    rs["segments"] = segs
    rs["segments_coda_ppm"] = 1200
    print("self-check scale:", scale_of(segs[0], rs, {"codaMultiplierPpm": 1200}))
    req = CastRequest("L1", token_sig(toks), toks, segs, rs)
    ctl = new_controller()
    world = {"caster_alive": True, "target_dist_tenths": 30}
    rt, rej = run_cast(req, world, 0, ctl)
    print("phase/result:", rej, rt.phase if rt else None, rt.result["damageMilliSU"] if rt else None)
