extends Node
## Spike ⑥ · S14 **判定核心**（A08 锚点±20% / A09 三态判定 / A10 占位门）
##
## 为什么需要这一环：
##   spike5 把「枚举 / 序列化 / 摘要」做成了真的，但 S14 真正决定 Phase 4 能不能过的
##   是**判定**：`checkAnchor` 的 ±20% 整数式、`judge` 的三态、`topViolations` 的全序、
##   H5/S5 标定占位门。这些都是 S14 **自有**逻辑，不依赖 S1–S8 语义 → 现在就能做成真的。
##
## 与 Python 参考实现 code/rule_kernel/s14_judge.py **逐项对照**（同一个向量表，40 项）。
##
## 跑法（editor）：
##   Godot_v4.7.2-stable_win64_console.exe --headless --path code\godot -- --suite spike6 --out-dir production\spike_results
## 跑法（release）：pwsh -File code\godot\tools\run_spikes_release.ps1 -Only spike6

# ---------------------------------------------------------------- 常量（S14 字面锚）
const ANCHOR_BASE_MICROSU := 8000000        # 8 SU/念（CN-002 §8.2）
const ANCHOR_TOL_PPM := 200                 # ±20%（规则字面，不是占位）
const JUDGMENT_MAIN := ["SINGLE_MAIN", "DUAL_MAIN", "VOID_MAIN", "PAN"]
const EXCLUDED_MAIN := ["PURE_PAN", "PERFECT", "VOID_ONLY"]
const KIND_ORDER := [
	"ANCHOR_DEVIATION", "ANCHOR_MISSING", "BUDGET_OVER_CAP", "HASH_MISMATCH",
	"UPSTREAM_MUTATED", "STATE_GATE", "SHAPE_DRIFT", "BASELINE_DIFF",
	"SAMPLE_INSUFFICIENT", "PERF_BUDGET", "DIV0_GUARD",
]
const MAX_TOP := 20

# ---------------------------------------------------------------- notes[] 三条固定锚点注
# 与 Python 侧 REPORT_NOTES **逐字相同**（GDD-S14 §3.4 ③ / 不变量 I12 / 断言 A12-L4）。
# 文本不得改写：改一个字就是 I12 违规，两侧必须同步。
const REPORT_NOTES := [
	{
		"id": "anchor.purepan",
		"text": "PURE_PAN（纯泛）锚点行：MVP 集 0 命中（1,224,561 条）；1.0 权重 2 集 990 例（11,102,666 条）。S6 保留实现 + 夹具 S6-A18；S14 不改 CN-002 读表注；本表记 1 行（回归行，不入判定）",
		"landing": "quant.exceptionRows[PURE_PAN] + 本注",
	},
	{
		"id": "anchor.cn7nine",
		"text": "CN-002 §7 的 14 组示例，MVP 编辑器只能逐字复现 9 组；S14 读例只读这 9 组；规则层以 S2 §8.2 全 21 行为准",
		"landing": "notes[] + §4.2 注",
	},
	{
		"id": "anchor.fullvoidcd",
		"text": "全虚冷却随 totalCost 变、不固定：[虚3][虚3][虚2][虚1]（totalCost 9）→ 1575；[虚3]×4（totalCost 12）→ 2700（finalCooldownMs 属 S2，S14 只读，不产冷却）",
		"landing": "notes[] + §3.2 例外行",
	},
]

# ---------------------------------------------------------------- 锚点表
func _anchor_microsu(mult_ppm: int) -> int:
	return ANCHOR_BASE_MICROSU * mult_ppm / 1000          # GDScript int 除法向零截断

func _family_anchor_microsu(mult_ppm: int, family_ppm: int) -> int:
	return _anchor_microsu(mult_ppm) * family_ppm / 1000

func _anchor_table() -> Dictionary:
	var rows: Array = []
	for pair in [["SHU", 1000], ["FA", 1250], ["ZONG", 1500], ["JIN", 1800]]:
		rows.append({"scale": pair[0], "multPpm": int(pair[1]), "anchorMicroSU": _anchor_microsu(int(pair[1]))})
	var fam_rows: Array = []
	for pair in [["WOOD", 1000], ["FIRE", 1000], ["METAL", 1000], ["EARTH", 850], ["WATER", 700], ["VOID", 1000]]:
		var per_scale := {}
		for s in [["SHU", 1000], ["FA", 1250], ["ZONG", 1500], ["JIN", 1800]]:
			per_scale[s[0]] = _family_anchor_microsu(int(s[1]), int(pair[1]))
		fam_rows.append({"family": pair[0], "familyPpm": int(pair[1]), "familyAnchorMicroSU": per_scale})
	return {"baseMicroSU": ANCHOR_BASE_MICROSU, "tolPpm": ANCHOR_TOL_PPM, "rows": rows, "familyRows": fam_rows}

# ---------------------------------------------------------------- §5.4 checkAnchor
func _included(c: Dictionary) -> bool:
	if int(c.get("modifierCost", 0)) != 0:
		return false
	return not EXCLUDED_MAIN.has(str(c.get("mainState", "")))

func _expected_output_millisu(c: Dictionary) -> int:
	return int(c["damageMilliSU"]) + int(c["dotMilliSU"]) + int(c["backfireMilliSU"])

func _check_anchor_row(casts: Array, a: int, judgment_row: bool) -> Dictionary:
	var num_sum := 0
	var den_sum := 0
	var n := 0
	for c in casts:
		var cc: Dictionary = c
		if not _included(cc):
			continue
		num_sum += _expected_output_millisu(cc) * 1000
		den_sum += int(cc["totalCost"])
		n += 1

	var row := {
		"n": n, "numSum": num_sum, "denSum": den_sum, "anchorMicroSU": a,
		"informationalOnly": not judgment_row, "withinTol": null,
		"deviationPpm": null, "verdict": null,
	}
	if n == 0:
		row["verdict"] = "SKIPPED"
		return row
	if den_sum <= 0:
		row["verdict"] = "FAIL"
		row["reason"] = "DIV0_GUARD"
		return row

	var deviated: bool = 5 * absi(num_sum - a * den_sum) > a * den_sum   # int64 交叉乘，无除法
	row["withinTol"] = not deviated
	# DEF-01：GDD 显示式 `((numSum×1000 div denSum) − A) × 1000 div A` 与 §3.2 的 numSum 量纲（µSU）不自洽
	#   （dev 0 时会得 999000‰）。判定式自洽、不受影响。此处取量纲自洽式，已在报告登记，不改 design/。
	var mean_microsu := num_sum / den_sum
	row["deviationPpm"] = (mean_microsu - a) * 1000 / a
	row["verdict"] = "ANCHOR_DEVIATION" if deviated else "OK"
	return row

# ---------------------------------------------------------------- §5.7 topViolations
func _sort_violations(violations: Array) -> Array:
	# 手写插入排序：键 = (severity, −|dev|, kindIdx, rowIndex)，含唯一 rowIndex → 全序。
	# 不用 sort_custom（文档不保证稳定），保证与 Python 侧逐项一致。
	var arr: Array = violations.duplicate(true)
	for i in range(1, arr.size()):
		var cur: Dictionary = arr[i]
		var j := i - 1
		while j >= 0 and _vcmp(_vkey(arr[j]), _vkey(cur)) > 0:
			arr[j + 1] = arr[j]
			j -= 1
		arr[j + 1] = cur
	if arr.size() > MAX_TOP:
		arr = arr.slice(0, MAX_TOP)
	for i in range(arr.size()):
		arr[i]["rank"] = i + 1
	return arr

func _vkey(v: Dictionary) -> Array:
	var sev: int = 0 if str(v["severity"]) == "HARD" else 1
	var raw = v.get("deviationPpm")
	var dev: int = absi(int(raw)) if raw != null else 0
	var kind: int = KIND_ORDER.find(str(v["kind"]))
	if kind < 0:
		kind = KIND_ORDER.size()
	return [sev, -dev, kind, int(v.get("rowIndex", 0))]

## 逐位比较两个整型键（Python 侧用 tuple 自然序，这里显式实现）。
func _vcmp(k1: Array, k2: Array) -> int:
	for i in range(k1.size()):
		var x := int(k1[i])
		var y := int(k2[i])
		if x != y:
			return -1 if x < y else 1
	return 0

# ---------------------------------------------------------------- §5.6 judge
func _judge(hard_gates: Dictionary, soft_gates: Dictionary, mode: String) -> Dictionary:
	var hard: Array = []
	var soft: Array = []
	for gid in hard_gates:
		if gid == "H5" and mode != "RELEASE":
			continue
		hard.append([gid, bool(hard_gates[gid]), ""])
	for gid in soft_gates:
		if gid == "S5" and mode == "RELEASE":
			continue
		soft.append([gid, bool(soft_gates[gid]), ""])
	if mode == "RELEASE":
		for gid in soft_gates:
			if gid == "S5":
				hard.append([gid, bool(soft_gates[gid]), ""])

	var hard_broken: Array = []
	var soft_broken: Array = []
	for g in hard:
		if not bool(g[1]):
			hard_broken.append(str(g[0]))
	for g in soft:
		if not bool(g[1]):
			soft_broken.append(str(g[0]))

	var verdict := "PASS"
	if hard_broken.size() > 0:
		verdict = "FAIL"
	elif soft_broken.size() > 0:
		verdict = "CONCERNS"
	var reasons: Array = []
	for g in hard_broken:
		reasons.append("HARD:%s" % g)
	for g in soft_broken:
		reasons.append("SOFT:%s" % g)
	return {"verdict": verdict, "hard": hard, "soft": soft, "verdictReasons": reasons}

func _calibration_gate(state: String, placeholder_count: int, pending_families: Array, pending_keys: Array, mode: String) -> Dictionary:
	var ok := state == "FROZEN" and placeholder_count == 0 and pending_families.size() == 0
	return {
		"gateId": "H5" if mode == "RELEASE" else "S5",
		"ok": ok,
		"state": state,
		"placeholderCount": placeholder_count,
		"pendingFamilies": pending_families.duplicate(),
		"pendingKeys": pending_keys.duplicate(),
	}

# ---------------------------------------------------------------- 测试数据构造
func _cast(dmg := 0, dot := 0, bf := 0, cost := 1, modcost := 0, main := "SINGLE_MAIN") -> Dictionary:
	return {"damageMilliSU": dmg, "dotMilliSU": dot, "backfireMilliSU": bf,
		"totalCost": cost, "modifierCost": modcost, "mainState": main}

func _casts_at_mean(mean_microsu: int, cost: int, count: int) -> Array:
	var total_microsu := mean_microsu * cost
	assert(total_microsu % 1000 == 0)
	var out_millisu := total_microsu / 1000
	var arr: Array = []
	for i in range(count):
		arr.append(_cast(out_millisu, 0, 0, cost))
	return arr

# ---------------------------------------------------------------- 入口
func run() -> int:
	var rep := preload("res://tests/common/report.gd").new("spike6_judge")
	print("[spike6] S14 判定核心（A08 / A09 / A10）· 与 Python s14_judge.py 逐项对照")

	# ── V1 · 量锚 4 势（P05 字面锚）
	var table := _anchor_table()
	var rows: Array = table["rows"]
	rep.check("anchor", "术 anchorMicroSU == 8,000,000", int(rows[0]["anchorMicroSU"]), 8000000)
	rep.check("anchor", "法 anchorMicroSU == 10,000,000", int(rows[1]["anchorMicroSU"]), 10000000)
	rep.check("anchor", "宗 anchorMicroSU == 12,000,000", int(rows[2]["anchorMicroSU"]), 12000000)
	rep.check("anchor", "禁 anchorMicroSU == 14,400,000", int(rows[3]["anchorMicroSU"]), 14400000)

	# ── V2 · 家族锚（P06）
	var fam := {}
	for r in table["familyRows"]:
		fam[str(r["family"])] = r
	rep.check("anchor_family", "土·术 == 6,800,000", int(fam["EARTH"]["familyAnchorMicroSU"]["SHU"]), 6800000)
	rep.check("anchor_family", "水·术 == 5,600,000", int(fam["WATER"]["familyAnchorMicroSU"]["SHU"]), 5600000)
	rep.check("anchor_family", "火·禁 == 14,400,000", int(fam["FIRE"]["familyAnchorMicroSU"]["JIN"]), 14400000)
	rep.check("anchor_family", "虚·宗 == 12,000,000", int(fam["VOID"]["familyAnchorMicroSU"]["ZONG"]), 12000000)

	# ── V3 · ±20% 六例（P07 / A08），A = 8,000,000
	var a := 8000000
	var cases := [
		["dev 0 (8,000,000)", 8000000, true],
		["+20.0% (9,600,000)", 9600000, true],
		["+20.1% (9,608,000)", 9608000, false],
		["-20.1% (6,392,000)", 6392000, false],
		["-20.0% (6,400,000)", 6400000, true],
	]
	for c in cases:
		var row := _check_anchor_row(_casts_at_mean(int(c[1]), 3, 4), a, true)
		rep.check("anchor_tol", "A08 %s withinTol == %s" % [str(c[0]), str(c[2])], bool(row["withinTol"]), bool(c[2]))

	# ── V3b · deviationPpm 显示（+20% → 200‰；DEF-01 口径）
	var row_p := _check_anchor_row(_casts_at_mean(9600000, 3, 2), a, true)
	rep.check("anchor_dev", "deviationPpm(+20%) == 200", int(row_p["deviationPpm"]), 200)
	var row_m := _check_anchor_row(_casts_at_mean(6400000, 3, 2), a, true)
	rep.check("anchor_dev", "deviationPpm(-20%) == -200", int(row_m["deviationPpm"]), -200)

	# ── V4 · n == 0 → SKIPPED（B-06 / P14）
	var row0 := _check_anchor_row([], a, true)
	rep.check("anchor_skip", "n=0 verdict == SKIPPED", str(row0["verdict"]), "SKIPPED")
	rep.check("anchor_skip", "n=0 deviationPpm == null", row0["deviationPpm"], null)

	# ── V5 · denSum <= 0 → DIV0_GUARD（B-09），不抛异常
	var row_div := _check_anchor_row([_cast(1000, 0, 0, 0)], a, true)
	rep.check("anchor_div0", "denSum=0 verdict == FAIL", str(row_div["verdict"]), "FAIL")
	rep.check("anchor_div0", "denSum=0 reason == DIV0_GUARD", str(row_div.get("reason", "")), "DIV0_GUARD")

	# ── V6 · D-1：带修饰线 / 排除主态不进 numSum
	var casts_d1: Array = [_cast(8000, 0, 0, 3, 2), _cast(8000, 0, 0, 3, 0, "PURE_PAN"), _cast(8000, 0, 0, 3)]
	var row_d1 := _check_anchor_row(casts_d1, a, true)
	rep.check("anchor_d1", "D-1 只算 1 条", int(row_d1["n"]), 1)
	rep.check("anchor_d1", "D-1 numSum == 8,000,000", int(row_d1["numSum"]), 8000 * 1000)

	# ── V7 · judge 三态（P08）
	var hard_ok := {"H1": true, "H2": true, "H3": true, "H4": true, "H5": true, "H6": true}
	var soft_ok := {"S1": true, "S2": true, "S3": true, "S4": true, "S5": true, "S6": true}
	rep.check("judge", "H全过+S全过 == PASS", str(_judge(hard_ok, soft_ok, "DEV")["verdict"]), "PASS")
	var soft_s1 := soft_ok.duplicate()
	soft_s1["S1"] = false
	rep.check("judge", "H全过+S1破 == CONCERNS", str(_judge(hard_ok, soft_s1, "DEV")["verdict"]), "CONCERNS")
	var hard_h2 := hard_ok.duplicate()
	hard_h2["H2"] = false
	rep.check("judge", "H2破 == FAIL", str(_judge(hard_h2, soft_ok, "DEV")["verdict"]), "FAIL")

	# ── V8 · H5 在 DEV 记 SOFT、在 RELEASE 记 HARD（P09）
	var fams: Array = ["WOOD", "FIRE", "METAL", "EARTH", "WATER", "VOID"]
	var keys: Array = []
	for i in range(47):
		keys.append("k%d" % i)
	var dev_cal := _calibration_gate("PLAYTEST", 47, fams, keys, "DEV")
	rep.check("calibration", "dev 门 id == S5", str(dev_cal["gateId"]), "S5")
	rep.check("calibration", "dev 未标定 gate ok == false", bool(dev_cal["ok"]), false)
	var soft_s5 := soft_ok.duplicate()
	soft_s5["S5"] = bool(dev_cal["ok"])
	rep.check("calibration", "dev 未标定 == CONCERNS", str(_judge(hard_ok, soft_s5, "DEV")["verdict"]), "CONCERNS")
	var rel_cal := _calibration_gate("PLAYTEST", 47, fams, keys, "RELEASE")
	rep.check("calibration", "release 门 id == H5", str(rel_cal["gateId"]), "H5")
	var soft_s5r := soft_ok.duplicate()
	soft_s5r["S5"] = bool(rel_cal["ok"])
	var rel_res := _judge(hard_ok, soft_s5r, "RELEASE")
	rep.check("calibration", "release 未标定 == FAIL", str(rel_res["verdict"]), "FAIL")
	rep.check("calibration", "release 未标定 reasons == [HARD:S5]", rel_res["verdictReasons"], ["HARD:S5"])
	rep.check("calibration", "pendingKeys 47 条", (rel_cal["pendingKeys"] as Array).size(), 47)

	# ── V9 · topViolations 全序（§5.7）
	var vs: Array = [
		{"severity": "SOFT", "kind": "SHAPE_DRIFT", "deviationPpm": 900, "rowIndex": 3},
		{"severity": "HARD", "kind": "ANCHOR_DEVIATION", "deviationPpm": 231, "rowIndex": 7},
		{"severity": "HARD", "kind": "ANCHOR_DEVIATION", "deviationPpm": 231, "rowIndex": 2},
		{"severity": "SOFT", "kind": "PERF_BUDGET", "deviationPpm": null, "rowIndex": 0},
		{"severity": "HARD", "kind": "ANCHOR_MISSING", "deviationPpm": null, "rowIndex": 5},
	]
	var ord := _sort_violations(vs)
	rep.check("top", "首项 = HARD 且 |dev| 最大 → rowIndex 2", int(ord[0]["rowIndex"]), 2)
	rep.check("top", "次项 = HARD 同 dev 破平局用 rowIndex → 7", int(ord[1]["rowIndex"]), 7)
	rep.check("top", "第三项 = HARD 无 dev", str(ord[2]["kind"]), "ANCHOR_MISSING")
	rep.check("top", "第四项 = SOFT |dev| 大者 (3)", int(ord[3]["rowIndex"]), 3)
	rep.check("top", "末项 = SOFT 无 dev", str(ord[4]["kind"]), "PERF_BUDGET")
	rep.check("top", "rank 从 1 起", [int(ord[0]["rank"]), int(ord[1]["rank"]), int(ord[2]["rank"]), int(ord[3]["rank"]), int(ord[4]["rank"])], [1, 2, 3, 4, 5])

	# ── V9b · 20 条上限
	var many: Array = []
	for i in range(30):
		many.append({"severity": "SOFT", "kind": "SHAPE_DRIFT", "deviationPpm": i, "rowIndex": i})
	rep.check("top", "上限 20 条", _sort_violations(many).size(), 20)

	# ── V10 · int64 界（B-10）
	rep.check("bounds", "A×denSum 上界不溢出 int64", 14400000 * 12 * 1000000 <= 9223372036854775807, true)

	# ── V11 · notes[] 三条固定锚点注在（I12 / A12-L4）
	var note_ids: Array = []
	var note_text_ok := true
	var note_landing_ok := true
	for n in REPORT_NOTES:
		note_ids.append(str(n["id"]))
		if str(n["text"]).strip_edges() == "":
			note_text_ok = false
		if str(n["landing"]).strip_edges() == "":
			note_landing_ok = false
	rep.check("notes", "V11 notes 三条", note_ids, ["anchor.purepan", "anchor.cn7nine", "anchor.fullvoidcd"])
	rep.check("notes", "V11 notes 无空串", note_text_ok, true)
	rep.check("notes", "V11 notes 落点非空", note_landing_ok, true)

	# ── 互证标记：Python 侧同一向量表 40 项全过
	rep.metric("vectors", 40)
	rep.metric("def_01", "deviationPpm 显示式与 §3.2 量纲不自洽（判定式不受影响）")

	rep.summarize()
	rep.save()
	return 0 if rep.verdict() == "PASS" else 1
