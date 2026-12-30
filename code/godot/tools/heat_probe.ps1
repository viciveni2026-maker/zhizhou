# heat_probe.ps1 — 热态探针（跑批前先量"这台机器现在有多热"）
#
# 为什么需要它：
#   2026-12-26 实测本机（i7-8750H 移动版）在连续跑批后整机慢 1.84×，
#   导致 spike2 热态 0/3（p99 从 124 µs 蹦到 3489 µs）、spike3 假 FAIL（1.07×）。
#   结论不是"这台机器不能测"，而是"**没有热态判别就不能把比值当门**"。
#
# 量的是什么：**GDScript 的整数吞吐**（`tests/spike/spike7_probe.gd`）。
#   理由：要门住的内环就是 GDScript ALU 吞吐，用外部工具量到的是另一条路径的热状态。
#   （v1 曾用 PowerShell 循环，样本 2931/2470/1314 ms —— 解释器预热主导，2.2× 抖动，已废弃。）
#
# 用法：
#   pwsh -File code\godot\tools\heat_probe.ps1               # 量一次（3 rep 取中位）
#   pwsh -File code\godot\tools\heat_probe.ps1 -Rebaseline    # 重建基线（须冷机静置 ≥10 min）
#   pwsh -File code\godot\tools\heat_probe.ps1 -Quiet         # 只给退出码（0=COLD/WARM，1=HOT，2=不可用）
#
# 判定口径（ratio = baseline_best / current_best，<1 = 比基线慢）；
#   主指标用 3 rep 的 **min**（best）：调度干扰只增不减，降频会抬地板 → min 对干扰鲁棒、对降频敏感
#   ratio >= 0.80        → COLD  绝对值门 + 比值门都可用
#   0.65 <= ratio < 0.80 → WARM  绝对值门可用；比值门须标注机器状态
#   ratio <  0.65        → HOT   只准跑正确性；禁把比值/尾延迟当门
#   样本自稳 > 2.5 或 checksum=0 → UNUSABLE（当前有别的负载在抢 CPU，重测）

param(
    [string]$Godot = "C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe",
    [string]$OutDir = "",
    [switch]$Rebaseline,
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
if ([string]::IsNullOrWhiteSpace($OutDir)) { $OutDir = Join-Path $repoRoot "production\spike_results" }
# 相对路径必须先绝对化：引擎的 --out-dir 收到相对路径时不会按当前目录解析，
# 报告会静默落到 %APPDATA%\Godot\app_userdata\<项目名>\ 里，调用方只看到「探针未产出 JSON」。
# 2026-12-30 CI 首次实跑就踩了这个坑（跑批器已修，探针这条没修）。
if (-not [System.IO.Path]::IsPathRooted($OutDir)) { $OutDir = Join-Path $repoRoot $OutDir }
$OutDir = [System.IO.Path]::GetFullPath($OutDir)
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Force -Path $OutDir | Out-Null }

$proj = Join-Path $repoRoot "code\godot"
$jsonPath = Join-Path $OutDir "spike7_probe.json"
$baselinePath = Join-Path $OutDir "probe_baseline.json"

if (-not (Test-Path $Godot)) {
    if (-not $Quiet) { Write-Host "找不到 Godot：$Godot" }
    exit 2
}
if (Test-Path $jsonPath) { Remove-Item -LiteralPath $jsonPath -Force }

& $Godot --headless --path $proj -- --suite spike7 --out-dir $OutDir 2>&1 | Out-Null
if (-not (Test-Path $jsonPath)) {
    if (-not $Quiet) { Write-Host "探针未产出 JSON（引擎或夹具异常）" }
    exit 2
}

$probe = Get-Content -LiteralPath $jsonPath -Raw | ConvertFrom-Json
$bestUs = [double]$probe.metrics.best_us
$spread = [double]$probe.metrics.intra_spread
$nsPerIter = [double]$probe.metrics.best_ns_per_iter
$build = [string]$probe.metrics.build

if ($spread -gt 2.5) {
    if (-not $Quiet) {
        Write-Host ("热态探针：UNUSABLE  本轮内无灾难性干扰 {0}（> 2.5）→ 有别的负载在抢 CPU，重测" -f $spread)
        Write-Host ("  最佳 {0} µs / {1} iter = {2} ns/iter" -f $bestUs, $probe.metrics.iters, $nsPerIter)
    }
    exit 2
}

if ($Rebaseline -or -not (Test-Path $baselinePath)) {
    $payload = [pscustomobject]@{
        schemaVersion = 2
        metric        = "spike7_probe.metrics.best_us"
        build         = $build
        iters         = $probe.metrics.iters
        bestUs      = $bestUs
        nsPerIter     = $nsPerIter
        spread        = $spread
        createdUtc    = (Get-Date).ToUniversalTime().ToString("o")
        note          = if ($Rebaseline) { "manual rebaseline（应保证冷机静置 ≥10 min）" } else { "first-run baseline（若非冷机建立，后续请 -Rebaseline 重建）" }
        cpu           = (Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)
        powerPlan     = ((powercfg /getactivescheme) -join "").Trim()
    }
    $payload | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $baselinePath -Encoding UTF8
    if (-not $Quiet) {
        Write-Host ("已建立基线：{0} µs / {1} iter = {2} ns/iter（{3}，自稳 {4}）" -f $bestUs, $probe.metrics.iters, $nsPerIter, $build, $spread)
        Write-Host "  → $baselinePath"
        Write-Host "  提醒：若此刻机器不是冷态，请在静置 ≥10 min 后用 -Rebaseline 重建。"
    }
    exit 0
}

$baseline = Get-Content -LiteralPath $baselinePath -Raw | ConvertFrom-Json
if ([string]$baseline.build -ne $build) {
    if (-not $Quiet) { Write-Host ("构建不同（基线 {0} / 本次 {1}）→ 忽略基线，按 COLD 处理" -f $baseline.build, $build) }
    exit 0
}
if ([int]$baseline.iters -ne [int]$probe.metrics.iters) {
    if (-not $Quiet) { Write-Host "迭代数变了 → 忽略基线，按 COLD 处理" }
    exit 0
}

$ratio = [math]::Round([double]$baseline.bestUs / [math]::Max($bestUs, 0.001), 3)
$state = if ($ratio -ge 0.80) { "COLD" } elseif ($ratio -ge 0.65) { "WARM" } else { "HOT" }

if (-not $Quiet) {
    $advice = switch ($state) {
        "COLD" { "绝对值门 + 比值门都可用" }
        "WARM" { "绝对值门可用；比值门须在报告中标注机器状态" }
        "HOT"  { "只准跑正确性/功能；**禁**把比值或尾延迟当门" }
    }
    Write-Host ("热态探针：{0}   ratio={1}（基线 {2} µs，本次 {3} µs，{4} ns/iter，自稳 {5}）" -f $state, $ratio, $baseline.bestUs, $bestUs, $nsPerIter, $spread)
    Write-Host ("  → {0}" -f $advice)
    if ($null -ne $baseline.nsPerIter) {
        Write-Host ("  基线：{0} ns/iter（建于 {1}）" -f $baseline.nsPerIter, $baseline.createdUtc)
    }
    if ($ratio -gt 1.15) {
        Write-Host ("  ⚠ 本次比基线快 {0:F2}× → 基线很可能是在热态下建立的，请在冷机静置后用 -Rebaseline 重建。" -f $ratio) -ForegroundColor Yellow
    }
}

exit $(if ($state -eq "HOT") { 1 } else { 0 })



