#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M0-09 辅助证据：五属性弹色在四型视觉（正常 / 三型色盲）下的可辨识度量。

用法：
    python -X utf8 code/godot_game/tools/m0_color_metrics.py            # 打印 + 落盘
    python -X utf8 code/godot_game/tools/m0_color_metrics.py --check    # 复算与已落盘一致则 0

落点：production/m0/screens/a2_color_metrics.json
口径：
  - 颜色真源 = src/combat/arena_view.gd 的 FIVE 常量（与渲染一致）
  - 色盲矩阵 = tests/m0/capture.gd 的 M_DEUTER / M_PROT / M_TRIT（Viénot 1999 简化 RGB 矩阵，sRGB 值域近似）
  - 可辨度以 sRGB 欧氏距离 ×100 记作 dE，并以 Rec.709 luma 差作为「灰度通道」参考
  - 阈值：dE < 30 视为「颜色通道易混」，需第二通道（形状/明度）兜底
退出码：0 一致 / 1 不一致或缺文件
"""
import io
import itertools
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.normpath(os.path.join(ROOT, "..", "..", "production", "m0", "screens", "a2_color_metrics.json"))

COLORS = {
    "木": (0.55, 0.90, 0.45),
    "火": (0.95, 0.35, 0.25),
    "土": (0.95, 0.80, 0.25),
    "金": (0.90, 0.90, 0.95),
    "水": (0.30, 0.75, 0.95),
    "虚": (0.75, 0.45, 0.95),
}
MATRICES = {
    "normal": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
    "deuteranopia": [[0.625, 0.375, 0.0], [0.700, 0.300, 0.0], [0.0, 0.300, 0.700]],
    "protanopia": [[0.567, 0.433, 0.0], [0.558, 0.442, 0.0], [0.0, 0.242, 0.758]],
    "tritanopia": [[0.950, 0.050, 0.0], [0.0, 0.433, 0.567], [0.0, 0.475, 0.525]],
}
DE_EASY_CONFUSE = 30.0


def luma(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def apply_matrix(m, c):
    return tuple(sum(m[i][j] * c[j] for j in range(3)) for i in range(3))


def de(a, b):
    return round(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5 * 100.0, 1)


def build():
    out = {"colors": COLORS, "de_easy_confuse": DE_EASY_CONFUSE, "modes": {}}
    for mode, m in MATRICES.items():
        conv = {k: apply_matrix(m, v) for k, v in COLORS.items()}
        lum = {k: round(luma(v), 3) for k, v in conv.items()}
        pairs = []
        for a, b in itertools.combinations(COLORS, 2):
            pairs.append({
                "a": a, "b": b,
                "dE": de(conv[a], conv[b]),
                "dLuma": round(abs(lum[a] - lum[b]), 3),
            })
        pairs.sort(key=lambda p: (p["dE"], p["a"] + p["b"]))
        easy = [p for p in pairs if p["dE"] < DE_EASY_CONFUSE]
        out["modes"][mode] = {
            "luma": lum,
            "min_dE_pair": pairs[0],
            "easy_confuse_pairs": easy,
            "needs_second_channel": len(easy) > 0,
        }
    return out


def main():
    payload = build()
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    argv = sys.argv[1:]
    if "--check" in argv:
        if not os.path.isfile(OUT):
            print(f"缺失：{OUT}")
            return 1
        with io.open(OUT, encoding="utf-8") as f:
            disk = json.load(f)
        same = json.dumps(disk, ensure_ascii=False, sort_keys=True) == json.dumps(
            json.loads(text), ensure_ascii=False, sort_keys=True)
        print(f"[color_metrics] 复算一致={same}")
        return 0 if same else 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    for mode, d in payload["modes"].items():
        mp = d["min_dE_pair"]
        print(f"[{mode}] min dE {mp['dE']} ({mp['a']}{mp['b']}) / 易混对 {len(d['easy_confuse_pairs'])} / "
              f"需第二通道 {d['needs_second_channel']}")
    print(f"json -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
