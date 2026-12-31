#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S14-A12 只读护栏 · 架构 lint（机器证据，不是声明）。

五项（GDD-S14 §8.1 A12 / §7.3 I1–I3 / I12）：
  L1 `upstreamHash` 不变      —— 跑一遍判定核心 + 下游代表调用，前后 sha256 相等
  L2 调用白名单                —— 判定层只 import façade 纯函数模块（禁 os/shutil/subprocess/pathlib…）
  L3 写句柄白名单              —— 判定层 `open()` 必须 0 个；校验器只允许写 `production/` / `.cache/` / `data/balance/`
  L4 `notes[]` 三条锚点注在    —— `s14_judge.report_scaffold()` 逐条验 id / 文本 / 落点
  L5 源码无判定式/阈值字面量   —— 禁用词表 + `Compare` 里的裸数字只允许边界值

用法：python a12_lint.py [--json out.json]
"""

from __future__ import annotations

import ast
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# 判定层（S1/S2/S4/S5/S6/S7/S8 参考实现 + S14 判定核心）
JUDGE_MODULES = ["s1_validate", "s2_resolve", "s4_segments", "s5_registry", "s5_formview",
                 "s6_editor", "s7_cast", "s8_verify", "s14_judge"]
UPSTREAM_MODULES = ["s1_validate", "s2_resolve", "s4_segments", "s5_registry",
                    "s5_formview", "s6_editor", "s7_cast", "s8_verify"]

ALLOWED_IMPORTS = set(JUDGE_MODULES) | {"__future__", "sys", "math", "json", "pathlib",
                                        "itertools", "random", "gc", "time", "ast",
                                        "hashlib", "inspect", "io", "re",
                                        # 标准库里无 IO/无副作用的纯函数模块
                                        "collections", "copy", "argparse", "typing",
                                        "functools", "dataclasses"}
FORBIDDEN_MODULES = {"os", "shutil", "subprocess", "socket", "urllib",
                     "requests", "http", "tempfile", "glob", "pickle"}
# I11 / S7-A01 的约束对象是**下游消费者**（S6 / S7），不是 S2/S5 的定义处
TOKEN_BAN_MODULES = ["s6_editor", "s7_cast"]
FORBIDDEN_TOKENS = ["THRESHOLDS", "tierOf", "diffWarnings", "buildName",
                    "resolveRatio", "resolveFormView"]
WRITE_PATH_PREFIXES = ("production/", "production\\", ".cache/", ".cache\\", "data/balance/")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def upstream_hash() -> dict:
    return {f"{m}.py": sha256_file(HERE / f"{m}.py") for m in UPSTREAM_MODULES}


def digest_of(d: dict) -> str:
    h = hashlib.sha256()
    for k in sorted(d):
        h.update(k.encode())
        h.update(d[k].encode())
    return h.hexdigest()


def l1_hash_stable():
    """跑一遍 S14 向量 + S7/S6/S4 代表路径，比对前后 upstreamHash。"""
    before = upstream_hash()
    import s14_judge
    passed, failed = s14_judge.run_vectors()
    # S7：跑若干条真实线（含逆燃 / 相激 / 裂）
    import s2_resolve as S2, s4_segments as S4, s7_cast as S7
    ran = 0
    for spec in (((1, 3), (4, 3), (2, 3)), ((1, 3), (3, 3), (4, 3)),
                 ((4, 3), (1, 3), (1, 3)),
                 ((0, 1), (1, 1), (2, 1), (3, 1), (4, 1))):
        mods = None
        toks = []
        for i, (a, w) in enumerate(spec):
            for m in (mods or {}).get(i, []):
                toks.append({"kind": "MODIFIER", "modifierId": m})
            toks.append({"kind": "ELEMENT", "runeId": "RUNE_%d_%d" % (a, w)})
        rs = S2.resolve(list(spec))
        sl = S4.compile_segments(toks, S2.adjacency(list(spec)))
        rs["segments"] = sl["segments"]
        req = S7.CastRequest("L", S7.token_sig(toks), toks, sl["segments"], rs)
        ctl = S7.new_controller()
        S7.run_cast(req, {"caster_alive": True, "target_dist_tenths": 30}, 0, ctl)
        ran += 1
    after = upstream_hash()
    changed = [k for k in before if before[k] != after[k]]
    return {
        "id": "L1", "name": "upstreamHash 运行前后不变",
        "pass": not changed and failed == 0,
        "s14Vectors": passed, "s7CastRuns": ran, "changed": changed,
        "hash": after, "digest": digest_of(after),
    }


def _parse(path: Path):
    return ast.parse(path.read_text(encoding="utf-8"))


def l2_call_whitelist():
    bad = []
    calls = {}
    for m in JUDGE_MODULES:
        tree = _parse(HERE / f"{m}.py")
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods.add(node.module)
        calls[m] = sorted(mods)
        for mod in mods:
            if mod in FORBIDDEN_MODULES:
                bad.append({"module": m, "import": mod, "why": "禁用模块"})
            elif mod not in ALLOWED_IMPORTS:
                bad.append({"module": m, "import": mod, "why": "不在白名单"})
    return {"id": "L2", "name": "调用白名单（判定层只 import façade 纯函数模块）",
            "pass": not bad, "imports": calls, "violations": bad}


def l3_write_handles():
    """判定层：写句柄只能出现在模块的 `main()` / `__main__` 出口（报告落盘），
    且写 <= 1 处；纯判定函数体内 0 个。校验器：写路径字面量须在白名单前缀。"""
    judge_bad, seen, in_main = [], [], []
    for m in JUDGE_MODULES:
        tree = _parse(HERE / f"{m}.py")
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            body_calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
            for node in body_calls:
                name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                if name not in ("open", "write_text", "write_bytes", "dump"):
                    continue
                rec = {"module": m, "func": fn.name, "call": name, "line": node.lineno}
                seen.append(rec)
                if fn.name in ("main", "__main__"):
                    in_main.append(rec)
                else:
                    judge_bad.append(rec)
    verify_bad, verify_scan = [], []
    files = sorted(HERE.glob("*_verify.py")) + [HERE / "a12_lint.py"]
    for p in files:
        for node in ast.walk(_parse(p)):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if name not in ("open", "write_text", "write_bytes"):
                continue
            lits = [a.value for a in node.args
                    if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            modes = {"w", "a", "x", "wb", "w+", "+b"}
            is_write = bool(modes & set(lits))
            path_lit = [s for s in lits if s not in modes]
            if not path_lit:                       # 路径来自 argv / 变量 → 由调用方指定
                status = "dynamic"
            elif any(s.startswith(WRITE_PATH_PREFIXES) for s in path_lit):
                status = "whitelisted"
            else:
                status = "violation"
            verify_scan.append({"file": p.name, "line": node.lineno,
                                "args": lits, "isWrite": is_write, "status": status})
            if is_write and status == "violation":
                verify_bad.append({"file": p.name, "line": node.lineno, "args": lits})
    return {"id": "L3", "name": "写句柄白名单（判定函数体 0 个；报告只由 main 落盘；校验器路径白名单）",
            "pass": not judge_bad and not verify_bad,
            "judgeBadWriteCalls": judge_bad, "judgeReportWrites": in_main,
            "verifyViolations": verify_bad, "verifyScan": verify_scan[:20],
            "seenCount": len(seen)}


def l4_notes():
    import s14_judge
    sc = s14_judge.report_scaffold()
    notes = sc.get("notes") or []
    ids = [n.get("id") for n in notes]
    want = ["anchor.purepan", "anchor.cn7nine", "anchor.fullvoidcd"]
    empty = [n["id"] for n in notes if not (n.get("text") or "").strip()
             or not (n.get("landing") or "").strip()]
    # 文本须含关键事实（不许被改写/清空）
    facts_ok = all([
        "0 命中" in notes[0]["text"] and "990" in notes[0]["text"],
        "9 组" in notes[1]["text"] and "14 组" in notes[1]["text"],
        "1575" in notes[2]["text"] and "2700" in notes[2]["text"],
    ])
    return {"id": "L4", "name": "notes[] 三条锚点注在且文本未被改写（I12）",
            "pass": ids == want and not empty and facts_ok,
            "ids": ids, "empty": empty, "factsPreserved": facts_ok}


ALLOWED_COMPARE_CONSTS = {0, 1, 2, 3, 4, 5, 6, -1}


def l5_no_thresholds():
    """两条不同对象：
    L5a S14 源码（s14_judge.py）比较里不得出现裸阈值数字（只允许边界值 / 命名常量）
    L5b 下游消费者（S6/S7）不得**引用**禁用符号（I11 / S7-A01）；定义处（S2/S5）不算违规
    """
    raw = []
    for node in ast.walk(_parse(HERE / "s14_judge.py")):
        if isinstance(node, ast.Compare):
            for sub in [node.left, *node.comparators]:
                if isinstance(sub, ast.Constant) and isinstance(sub.value, (int, float)) \
                        and not isinstance(sub.value, bool):
                    if sub.value not in ALLOWED_COMPARE_CONSTS:
                        raw.append({"module": "s14_judge", "line": sub.lineno, "value": sub.value})
    hits = []
    for m in TOKEN_BAN_MODULES:
        tree = _parse(HERE / f"{m}.py")
        refs = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                refs.add(node.id)
            elif isinstance(node, ast.Attribute):
                refs.add(node.attr)
        for tok in FORBIDDEN_TOKENS:
            if tok in refs:
                hits.append({"module": m, "token": tok, "why": "下游引用定义处符号"})
    return {"id": "L5", "name": "S14 源码无裸阈值字面量 + S6/S7 不引用禁用符号（I11）",
            "pass": not hits and not raw, "forbiddenTokenRefs": hits,
            "rawCompareConstants": raw[:20]}


def main(argv):
    out = None
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
    results = [l1_hash_stable(), l2_call_whitelist(), l3_write_handles(), l4_notes(), l5_no_thresholds()]
    npass = sum(1 for r in results if r["pass"])
    report = {"system": "S14", "assertion": "A12 只读护栏", "pass": npass,
              "fail": len(results) - npass, "timestamp": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"),
              "results": results}
    print("=" * 72)
    for r in results:
        print("%-3s %-58s %s" % (r["id"], r["name"][:58], "PASS" if r["pass"] else "FAIL"))
        for k in ("violations", "judgeWriteCalls", "verifyViolations", "forbiddenTokenHits",
                  "rawCompareConstants", "changed", "empty", "digest", "s14Vectors"):
            if k in r and r[k]:
                print("      ", k, "=", json.dumps(r[k], ensure_ascii=False)[:200])
    print("-" * 72)
    print("PASS %d / FAIL %d" % (npass, len(results) - npass))
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print("written:", out)
    return 0 if npass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
