# M0-09 / G10 固定可读性场景 12 张截图 —— 可重复性回归
#
# 任务卡 M0-09 验收：12 张齐全、命名可追溯（g10_{mode}_{scale}.png）、脚本可重复跑（同 seed byte-equal）。
#
# 用法（必须用便携 pwsh 7）：
#   C:\Users\13654\pwsh\7.7.1\pwsh.exe -File tools\m0_capture.ps1
#   ... -File tools\m0_capture.ps1 -OutDir D:\tmp\shots -Recap:$false
#
# 行为：
#   1) 首跑到 $OutDir（默认 <仓库>/production/m0/screens），生成 12 张 PNG + capture_manifest.json（含 sha256）。
#   2) 复跑到临时目录（$env:TEMP\zhizhou_m0_recap），逐文件比 sha256。
#   3) 比对结果落 $OutDir/capture_recap.json，末行打印 RESULT: PASS / RESULT: FAIL。
#
# 注意：本脚本需要真实 GL 渲染（gl_compatibility），不能加 --headless，也不能在无 GPU 的 CI 上跑。

param(
    [string]$Godot  = "C:\Users\13654\AppData\Local\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe",
    [string]$OutDir = "",
    [bool]  $Recap  = $true
)

$ErrorActionPreference = "Stop"

$proj = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path          # code\godot_game
if ($OutDir -eq "") {
    $OutDir = (Resolve-Path (Join-Path $proj "..\..\production\m0\screens")).Path
}
if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir -Force > $null
}
$OutDir = (Resolve-Path -LiteralPath $OutDir).Path

$manifestName = "capture_manifest.json"
$expect = @(
    "g10_normal_100.png",       "g10_normal_50.png",
    "g10_deuteranopia_100.png", "g10_deuteranopia_50.png",
    "g10_protanopia_100.png",   "g10_protanopia_50.png",
    "g10_tritanopia_100.png",   "g10_tritanopia_50.png",
    "g10_grayscale_100.png",    "g10_grayscale_50.png",
    "g10_preview_100.png",      "g10_preview_50.png"
)

function Invoke-Capture([string]$dir) {
    if (-not (Test-Path -LiteralPath $dir)) {
        New-Item -ItemType Directory -Path $dir -Force > $null
    }
    $log = Join-Path $dir "_capture.log"
    & $Godot --path $proj --quit-after 6000 --script res://tests/m0/capture.gd -- "--out=$dir" *> $log
    $lines = Get-Content -LiteralPath $log
    $scriptErr = $lines | Select-String -Pattern "SCRIPT ERROR|Parse Error"
    if ($scriptErr) {
        Write-Host "[m0_capture] SCRIPT ERROR 命中（先修错误再信 PASS）：" -ForegroundColor Red
        $scriptErr | Select-Object -First 5 | ForEach-Object { Write-Host ("  " + $_) }
        return $false
    }
    $res = $lines | Select-String -Pattern "^RESULT: "
    if (-not $res -or ($res -notmatch "PASS")) {
        Write-Host "[m0_capture] capture.gd 未报 RESULT: PASS（dir=$dir）" -ForegroundColor Red
        return $false
    }
    return $true
}

# ---------- 1) 首跑 ----------
Write-Host "[m0_capture] 首跑 -> $OutDir"
if (-not (Invoke-Capture $OutDir)) { Write-Host "RESULT: FAIL"; exit 1 }

$manifestPath = Join-Path $OutDir $manifestName
if (-not (Test-Path -LiteralPath $manifestPath)) {
    Write-Host "[m0_capture] 缺 $manifestName" -ForegroundColor Red
    Write-Host "RESULT: FAIL"; exit 1
}
$m1 = Get-Content -LiteralPath $manifestPath -Raw -Encoding utf8 | ConvertFrom-Json
$map1 = @{}
foreach ($f in $m1.files) { $map1[[string]$f.file] = [string]$f.sha256 }

# ---------- 2) 齐全性与命名 ----------
$missing = @()
foreach ($n in $expect) {
    if (-not (Test-Path -LiteralPath (Join-Path $OutDir $n))) { $missing += $n }
}
if ($missing.Count -gt 0) {
    Write-Host ("[m0_capture] 缺图：" + ($missing -join ", ")) -ForegroundColor Red
    Write-Host "RESULT: FAIL"; exit 1
}
$extra = @($map1.Keys | Where-Object { $expect -notcontains $_ })
if ($extra.Count -gt 0) {
    Write-Host ("[m0_capture] manifest 出现非预期文件：" + ($extra -join ", ")) -ForegroundColor Red
    Write-Host "RESULT: FAIL"; exit 1
}

# ---------- 3) 复跑比 sha256（byte-equal） ----------
$recapRows = @()
$allEqual = $true
if ($Recap) {
    $tmpDir = Join-Path $env:TEMP "zhizhou_m0_recap"
    if (Test-Path -LiteralPath $tmpDir) { Remove-Item -LiteralPath $tmpDir -Recurse -Force }
    Write-Host "[m0_capture] 复跑 -> $tmpDir"
    if (-not (Invoke-Capture $tmpDir)) { Write-Host "RESULT: FAIL"; exit 1 }

    $m2Path = Join-Path $tmpDir $manifestName
    $m2 = Get-Content -LiteralPath $m2Path -Raw -Encoding utf8 | ConvertFrom-Json
    $map2 = @{}
    foreach ($f in $m2.files) { $map2[[string]$f.file] = [string]$f.sha256 }

    foreach ($n in $expect) {
        $s1 = if ($map1.ContainsKey($n)) { $map1[$n] } else { "" }
        $s2 = if ($map2.ContainsKey($n)) { $map2[$n] } else { "" }
        $eq = ($s1 -ne "" -and $s1 -eq $s2)
        if (-not $eq) { $allEqual = $false }
        $recapRows += [ordered]@{
            file   = $n
            run1   = $s1
            run2   = $s2
            equal  = $eq
        }
    }
    Remove-Item -LiteralPath $tmpDir -Recurse -Force
}

$recapPath = Join-Path $OutDir "capture_recap.json"
$recapObj = [ordered]@{
    seed          = $m1.seed
    modes         = $m1.modes
    scales        = $m1.scales
    files_expected = $expect.Count
    files_found   = $expect.Count
    byte_equal    = $allEqual
    files         = $recapRows
}
$json = $recapObj | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText($recapPath, $json + "`n", (New-Object System.Text.UTF8Encoding($false)))

# 命名与尺寸回执
$badSize = @()
foreach ($n in $expect) {
    $w = if ($n -like "*_100.png") { 1280 } else { 640 }
    $h = if ($n -like "*_100.png") { 800 } else { 400 }
    $row = $m1.files | Where-Object { $_.file -eq $n } | Select-Object -First 1
    if ($null -eq $row) { $badSize += "$n(manifest 缺项)"; continue }
    if ([int]$row.size[0] -ne $w -or [int]$row.size[1] -ne $h) {
        $badSize += ("$n($($row.size[0])x$($row.size[1]) != ${w}x${h})")
    }
    if ([string]::IsNullOrWhiteSpace([string]$row.sha256)) { $badSize += "$n(sha256 空)" }
}
if ($badSize.Count -gt 0) {
    Write-Host ("[m0_capture] 尺寸/sha 异常：" + ($badSize -join ", ")) -ForegroundColor Red
    Write-Host "RESULT: FAIL"; exit 1
}

Write-Host ("[m0_capture] 12/12 张齐全，manifest 12 条，byte_equal=" + $allEqual)
Write-Host ("[m0_capture] 回执 -> " + $recapPath)
if ($allEqual) { Write-Host "RESULT: PASS"; exit 0 }
Write-Host "RESULT: FAIL"; exit 1
