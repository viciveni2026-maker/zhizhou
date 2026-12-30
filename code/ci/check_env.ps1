# CI 环境自检 —— 在「现成那台机器」上确认跑批前置是否齐全
#
# 为什么单独一个脚本：CI 里一长串前置检查写在 YAML 里既难读又不可本地复用；
# 而「模板目录 / 引擎路径」在 Windows 与 Linux 上完全不同，写错的表现是
# 跑到一半才 FATAL（甚至只产出 NO_REPORT）。宁可开工前一次性说清楚缺什么。
#
# 用法：
#   pwsh -File code\ci\check_env.ps1                 # 人读表格
#   pwsh -File code\ci\check_env.ps1 -Json           # 机读（CI 里贴进 step summary）
#
# 退出码：0 = 全齐；2 = 有缺项（不判 FAIL，只说明"环境没准备好"）

param(
    [switch]$Json,
    [string]$Godot = ""
)

$ErrorActionPreference = "Stop"
$isWin = if ($PSVersionTable.PSVersion.Major -ge 6) { $IsWindows } else { $true }
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)   # code\ci → code → 项目根
$items = @()

function Add-Item([string]$name, [bool]$ok, [string]$detail, [string]$hint = "") {
    $script:items += [pscustomobject]@{ name = $name; ok = $ok; detail = $detail; hint = $hint }
}

# ---------- 1. Godot 引擎 ----------
if (-not $Godot) {
    $cands = if ($isWin) {
        @(
            "$env:LOCALAPPDATA\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe",
            "$env:LOCALAPPDATA\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64.exe")
    } else {
        @($env:GODOT_BIN, "$HOME/godot/Godot_v4.7.2-stable_linux.x86_64", "/usr/local/bin/godot")
    }
    foreach ($c in $cands) { if ($c -and (Test-Path $c)) { $Godot = $c; break } }
}
if ($Godot -and (Test-Path $Godot)) {
    $ver = ((& $Godot --version) 2>&1 | Select-Object -Last 1)
    Add-Item "Godot 引擎" $true $ver
} else {
    Add-Item "Godot 引擎" $false "未找到" "用 -Godot 指定，或 Windows 装到 %LOCALAPPDATA%\Godot\4.7.2-stable\、Linux 设 GODOT_BIN"
}

# ---------- 2. 导出模板（版本目录必须严格等于引擎版本） ----------
$tplDir = if ($env:GODOT_EXPORT_TEMPLATES) {
    $env:GODOT_EXPORT_TEMPLATES
} elseif ($isWin) {
    "$env:APPDATA\Godot\export_templates\4.7.2.stable"
} else {
    "$HOME/.local/share/godot/export_templates/4.7.2.stable"
}
$tplFile = if ($isWin) { "windows_release_x86_64.exe" } else { "linux_release.x86_64" }
$tplPath = Join-Path $tplDir $tplFile
if (Test-Path $tplPath) {
    # 注意：`-f` 的参数里不能写 `X / 1MB`（pwsh 7 会漏掉除法，把原始字节数当成 MB 打出来，
    # 症状是格式化成 109,268,480.0 MB 这种离谱值）→ 一律先算进变量再传。
    $tplMb = (Get-Item -LiteralPath $tplPath).Length / 1MB
    Add-Item "导出模板（release）" $true ("{0}（{1:N1} MB）" -f $tplFile, $tplMb)
} else {
    Add-Item "导出模板（release）" $false "缺 $tplPath" "Godot 编辑器 → 管理导出模板 → 下载；或手工放到该目录"
}

# ---------- 3. Python（gate / measure_d6 依赖） ----------
try {
    $pyv = (python --version 2>&1) -join ""
    Add-Item "Python" $true $pyv
} catch {
    Add-Item "Python" $false "未找到 python" "CI 门判定是 Python 写的；装 3.10+ 并加进 PATH"
}

# ---------- 3b. PowerShell 7（CI 的 defaults.run.shell=pwsh，以及跑批器内部 `pwsh -File`） ----------
# 踩过两次：Windows 机器只带系统 5.1；商店版 pwsh 的应用别名对非交互进程会 EACCES。
# 所以这里不只查「有没有 pwsh」，还要查它是不是真能跑起来。
try {
    $pwshExe = (Get-Command pwsh -ErrorAction Stop).Source
    $pwshVer = (& $pwshExe -NoLogo -NoProfile -Command '$PSVersionTable.PSVersion.ToString()' 2>&1) -join ""
    Add-Item "PowerShell 7（pwsh）" ($pwshVer -match '^7\.') ("{0} → {1}" -f $pwshExe, $pwshVer) "需要真正的 7.x 可执行文件在 PATH 上（商店别名不可靠）"
} catch {
    Add-Item "PowerShell 7（pwsh）" $false "未找到可用的 pwsh" "装 PowerShell 7 便携版并把目录加到 runner 的 PATH"
}

# ---------- 4. 已导出产物（可复用则免去每次导出） ----------
$exeName = if ($isWin) { "spike_runner.exe" } else { "spike_runner.x86_64" }
$exePath = Join-Path $root "code/build_release/$exeName"
if (Test-Path $exePath) {
    $exeMb = (Get-Item -LiteralPath $exePath).Length / 1MB
    Add-Item "release 产物" $true ("{0}（{1:N1} MB）" -f $exeName, $exeMb)
} else {
    Add-Item "release 产物" $false "未导出（首次跑批会自动导出）" ""
}

# ---------- 5. 探针基线（没有基线 → 首跑会自建，但可能建在热态上） ----------
$basePath = Join-Path $root "production/spike_results/probe_baseline.json"
if (Test-Path $basePath) {
    $b = Get-Content -LiteralPath $basePath -Raw | ConvertFrom-Json
    Add-Item "热态探针基线" $true ("{0} ns/iter（建于 {1}）" -f $b.nsPerIter, $b.createdUtc)
} else {
    Add-Item "热态探针基线" $false "未建立" "冷机静置 ≥10 min 后跑 heat_probe.ps1 -Rebaseline"
}

# ---------- 6. 机器与电源（只在 Windows 上报，Linux 上留给探针） ----------
if ($isWin) {
    try {
        $plan = ((powercfg /getactivescheme) -join "").Trim()
        # 「平衡」在持续满载时会更早掉频（本机实测 1.84×），所以只认高性能/卓越性能
        $okPlan = $plan -match "高性能|卓越性能|High performance|Ultimate"
        Add-Item "电源方案" $okPlan $plan $(if ($okPlan) { "" } else { "性能门建议切「高性能/卓越性能」：平衡方案在持续满载下会更早降频" })
    } catch { Add-Item "电源方案" $false "读取失败" "" }
    try {
        $cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
        $logical = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
        Add-Item "CPU" $true ("{0}（{1} 逻辑核）" -f $cpu, $logical) "物理核 = 本机 D6 自变量；型号影响 L3 可比性"
    } catch { }
} else {
    try {
        $cpu = (Select-String -LiteralPath "/proc/cpuinfo" -Pattern '^model name' | Select-Object -First 1).Line
        Add-Item "CPU" $true $cpu.Trim()
    } catch { }
}

# ---------- 输出 ----------
if ($Json) {
    [pscustomobject]@{
        os        = if ($isWin) { "windows" } else { "linux" }
        godot     = $Godot
        ok        = (@($items | Where-Object { -not $_.ok }).Count -eq 0)
        items     = $items
    } | ConvertTo-Json -Depth 4
} else {
    $items | Format-Table -AutoSize @{
        l = "检查项"; e = { $_.name }
    }, @{
        l = "结果"; e = { if ($_.ok) { "OK" } else { "缺" } }
    }, @{
        l = "实测"; e = { $_.detail }
    }, @{
        l = "备注"; e = { $_.hint }
    } | Out-String -Width 220 | Write-Host
}

exit $(if (@($items | Where-Object { -not $_.ok }).Count -gt 0) { 2 } else { 0 })
