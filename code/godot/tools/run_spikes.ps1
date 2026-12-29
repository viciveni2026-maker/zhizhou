# 《织咒》Spike 一键跑批器
#
# 用法（在任意目录执行）：
#   pwsh -File code\godot\tools\run_spikes.ps1
#   pwsh -File code\godot\tools\run_spikes.ps1 -Only spike2_query
#   pwsh -File code\godot\tools\run_spikes.ps1 -Godot "D:\Godot\Godot_v4.7.2-stable_win64_console.exe"
#
# 做的事：
#   1. 把 Python 参考内核产出的 golden_vectors.json 同步进 Godot 工程
#   2. 依次跑 golden / spike1 / spike2 / spike3（headless）
#   3. 汇总每份报告 JSON 的判定，写 production/spike_results/_summary.json 与 .md
#
# 退出码：0 = 全部 PASS；1 = 有任一项 FAIL；2 = 环境问题（找不到引擎/前置缺失）

[CmdletBinding()]
param(
    [string]$Godot = "",
    [string]$Only = "",
    [switch]$SkipPythonRefresh
)

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")          # 成果包根
$proj = Join-Path $root "code\godot"
$outDir = Join-Path $root "production\spike_results"
$kernelDir = Join-Path $root "code\rule_kernel"

if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Force -Path $outDir | Out-Null }

# ---------- 引擎定位 ----------
if (-not $Godot) {
    $candidates = @(
        "$env:LOCALAPPDATA\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe",
        "$env:LOCALAPPDATA\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64.exe"
    )
    foreach ($c in $candidates) { if (Test-Path $c) { $Godot = $c; break } }
}
if (-not $Godot -or -not (Test-Path $Godot)) {
    Write-Host "[FATAL] 找不到 Godot 可执行文件。请用 -Godot 指定路径。" -ForegroundColor Red
    exit 2
}
Write-Host "引擎: $Godot" -ForegroundColor Cyan
$ver = (& $Godot --version) 2>&1 | Select-Object -Last 1
Write-Host "版本: $ver" -ForegroundColor Cyan

# ---------- 同步黄金向量（Python → Godot） ----------
if (-not $SkipPythonRefresh) {
    $pyScript = Join-Path $kernelDir "run_golden.py"
    if (Test-Path $pyScript) {
        Write-Host "`n[1/5] 刷新 Python 侧黄金向量…" -ForegroundColor Yellow
        Push-Location $kernelDir
        try {
            $env:PYTHONIOENCODING = "utf-8"
            python run_golden.py | Select-Object -Last 3 | Out-Host
        } finally { Pop-Location }
    }
}
$vectors = Join-Path $kernelDir "golden_vectors.json"
$vectorsDst = Join-Path $proj "tests\golden\golden_vectors.json"
if (Test-Path $vectors) {
    Copy-Item -LiteralPath $vectors -Destination $vectorsDst -Force
    Write-Host "已同步 golden_vectors.json → tests\golden\" -ForegroundColor Green
} else {
    Write-Host "[FATAL] 缺 golden_vectors.json，先跑 code\rule_kernel\run_golden.py" -ForegroundColor Red
    exit 2
}

# ---------- 跑批 ----------
# v0.2：改用主场景调度（runner.gd），不再用 `--script`——Godot 4.7.2 的导出模板会忽略
# `--script` 且不报错，为让「编辑器构建」与「release 构建」共用一条入口，统一走 main.tscn。
# release 复测（多轮中位数）请用 run_spikes_release.ps1。
$suites = @(
    @{ key = "golden"; name = "golden_vectors_gd"; timeout = 120 },
    @{ key = "spike1"; name = "spike1_pool";       timeout = 300 },
    @{ key = "spike2"; name = "spike2_query";      timeout = 300 },
    @{ key = "spike3"; name = "spike3_balance";    timeout = 900 },
    @{ key = "spike4"; name = "spike4_parallel";   timeout = 900 }
    @{ key = "spike5"; name = "spike5_enumerator"; timeout = 900 },
    @{ key = "spike6"; name = "spike6_judge"; timeout = 300 }
)

$results = @()
$idx = 2
foreach ($s in $suites) {
    if ($Only -and $Only -ne $s.name -and $Only -ne $s.key) { continue }
    Write-Host "`n[$idx/5] $($s.name) …" -ForegroundColor Yellow
    $sw = [Diagnostics.Stopwatch]::StartNew()
    & $Godot --headless --path $proj -- --suite $s.key --out-dir $outDir 2>&1 | Out-Host
    $code = $LASTEXITCODE
    $sw.Stop()
    $reportPath = Join-Path $outDir "$($s.name).json"
    $verdict = "NO_REPORT"
    $totals = @{ cases = 0; passed = 0; failed = 0 }
    if (Test-Path $reportPath) {
        $j = Get-Content -LiteralPath $reportPath -Raw -Encoding utf8 | ConvertFrom-Json
        $verdict = $j.verdict
        $totals = @{ cases = $j.cases_total; passed = $j.cases_passed; failed = $j.cases_failed }
    }
    $results += [pscustomobject]@{
        suite     = $s.name
        verdict   = $verdict
        cases     = $totals.cases
        passed    = $totals.passed
        failed    = $totals.failed
        wall_sec  = [math]::Round($sw.Elapsed.TotalSeconds, 1)
        exit_code = $code
    }
    $idx++
}

# ---------- 汇总 ----------
$summary = [pscustomobject]@{
    ran_at      = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
    engine      = "$ver"
    cpu_cores   = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
    cpu         = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
    suites      = $results
    overall     = if (($results | Where-Object { $_.verdict -ne "PASS" }).Count -eq 0) { "PASS" } else { "FAIL" }
}

$jsonPath = Join-Path $outDir "_summary.json"
$summary | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $jsonPath -Encoding utf8

$md = @()
$md += "# Spike 跑批汇总"
$md += ""
$md += "- 时间：$($summary.ran_at)"
$md += "- 引擎：$($summary.engine)"
$md += "- 机器：$($summary.cpu)（$($summary.cpu_cores) 逻辑核）"
$md += "- 总判定：**$($summary.overall)**"
$md += ""
$md += "| 套件 | 判定 | 用例 | 通过 | 失败 | 墙钟(s) |"
$md += "|---|---|---:|---:|---:|---:|"
foreach ($r in $results) {
    $md += "| $($r.suite) | $($r.verdict) | $($r.cases) | $($r.passed) | $($r.failed) | $($r.wall_sec) |"
}
$md += ""
$md += "> 明细见同目录各套件 JSON；引擎为编辑器构建，性能绝对值偏保守，发布判定需 release 导出复测。"
$mdPath = Join-Path $outDir "_summary.md"
$md | Set-Content -LiteralPath $mdPath -Encoding utf8

Write-Host "`n================ 汇总 ================" -ForegroundColor Cyan
$results | Format-Table -AutoSize | Out-String | Write-Host
Write-Host "总判定: $($summary.overall)" -ForegroundColor $(if ($summary.overall -eq "PASS") { "Green" } else { "Red" })
Write-Host "报告: $mdPath"

if ($summary.overall -eq "PASS") { exit 0 } else { exit 1 }
