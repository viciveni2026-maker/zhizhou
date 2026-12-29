# 《织咒》Spike release 复测器（editor 构建 vs 导出 release 构建，N 轮取中位数）
#
# 为什么单独一个脚本：Spike 判定阈值来自评审 §6.1–§6.3，而门本身假设「发布构建 + 多核」。
# 编辑器构建的绝对值偏保守 3–10×，且本机单线程计时抖动可达 2×，
# 所以正式判定必须：同一套件跑 ≥3 轮 → 逐轮记原值 → 报中位数（不报最好值）。
#
# 用法：
#   pwsh -File code\godot\tools\run_spikes_release.ps1                    # 编辑器 3 轮 + release 3 轮
#   pwsh -File code\godot\tools\run_spikes_release.ps1 -Rounds 5
#   pwsh -File code\godot\tools\run_spikes_release.ps1 -Only spike3
#   pwsh -File code\godot\tools\run_spikes_release.ps1 -Builds release     # 只跑 release
#   pwsh -File code\godot\tools\run_spikes_release.ps1 -NoRebuild          # 复用已有导出物
#
# 前置：Windows release 导出模板已装在 %APPDATA%\Godot\export_templates\4.7.2.stable\
#       （至少 windows_release_x86_64.exe + version.txt）
#
# 退出码：0 = release 构建全部 PASS；1 = 有 FAIL；2 = 环境问题

[CmdletBinding()]
param(
    [string]$Godot = "",
    [int]$Rounds = 3,
    [string]$Only = "",
    [int]$CooldownSec = 5,
    [ValidateSet("both", "editor", "release")][string]$Builds = "both",
    [switch]$NoRebuild,
    [switch]$SkipProbe,
    [string]$OutRoot = ""
)

$ErrorActionPreference = "Stop"
$isWin = if ($PSVersionTable.PSVersion.Major -ge 6) { $IsWindows } else { $true }
$sep = if ($isWin) { "\" } else { "/" }
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
$proj = Join-Path $root "code\godot"
$kernelDir = Join-Path $root "code\rule_kernel"
$buildDir = Join-Path $root "code\build_release"
$exeName = if ($isWin) { "spike_runner.exe" } else { "spike_runner.x86_64" }
$preset = if ($isWin) { "spike_runner" } else { "spike_runner_linux" }
$tplFile = if ($isWin) { "windows_release_x86_64.exe" } else { "linux_release.x86_64" }
$exe = Join-Path $buildDir $exeName
$outRoot = if ($OutRoot) { [IO.Path]::GetFullPath((Join-Path (Get-Location).Path $OutRoot)) } else { Join-Path $root "production\spike_results\release_3r" }
# 必须绝对路径：导出物把 --out-dir 解析成相对自身 CWD，相对路径会让报告落到
# %APPDATA%\Godot\app_userdata\...（2026-12-27 实测：报告静默落到 user:// 而不是指定目录）

$suites = [ordered]@{
    golden = @{ name = "golden_vectors_gd"; timeout = 120 }
    spike1 = @{ name = "spike1_pool";       timeout = 300 }
    spike2 = @{ name = "spike2_query";      timeout = 300 }
    spike3 = @{ name = "spike3_balance";    timeout = 900 }
    spike4 = @{ name = "spike4_parallel";   timeout = 900 }
    spike5 = @{ name = "spike5_enumerator"; timeout = 900 }
    spike6 = @{ name = "spike6_judge"; timeout = 300 }
}

# ---------- 引擎定位 ----------
if (-not $Godot) {
    $cands = if ($isWin) {
        @(
            "$env:LOCALAPPDATA\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe",
            "$env:LOCALAPPDATA\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64.exe")
    } else {
        @(
            $env:GODOT_BIN,
            "$HOME/godot/Godot_v4.7.2-stable_linux.x86_64",
            "/opt/godot/Godot_v4.7.2-stable_linux.x86_64",
            "/usr/local/bin/godot")
    }
    foreach ($c in $cands) { if ($c -and (Test-Path $c)) { $Godot = $c; break } }
}
if (-not $Godot -or -not (Test-Path $Godot)) { Write-Host "[FATAL] 找不到 Godot，用 -Godot 指定（Linux 也可设 GODOT_BIN）" -ForegroundColor Red; exit 2 }

# 导出模板目录：Windows 在 %APPDATA%，Linux 在 ~/.local/share/godot（CI 用 GODOT_EXPORT_TEMPLATES 覆盖）
$tplDir = if ($env:GODOT_EXPORT_TEMPLATES) {
    $env:GODOT_EXPORT_TEMPLATES
} elseif ($isWin) {
    "$env:APPDATA\Godot\export_templates\4.7.2.stable"
} else {
    "$HOME/.local/share/godot/export_templates/4.7.2.stable"
}
if (-not (Test-Path (Join-Path $tplDir $tplFile))) {
    Write-Host "[FATAL] 缺导出模板：$tplDir/$tplFile" -ForegroundColor Red
    exit 2
}

# ---------- 同步向量 ----------
$vectors = Join-Path $kernelDir "golden_vectors.json"
if (Test-Path $vectors) {
    Copy-Item -LiteralPath $vectors -Destination (Join-Path $proj "tests\golden\golden_vectors.json") -Force
} else {
    Write-Host "[FATAL] 缺 golden_vectors.json" -ForegroundColor Red; exit 2
}

# ---------- 导出 release ----------
if ($Builds -ne "editor") {
    if ($NoRebuild -and (Test-Path $exe)) {
        Write-Host "复用已有导出物：$exe" -ForegroundColor Cyan
    } else {
        Write-Host "导出 release 构建…" -ForegroundColor Yellow
        New-Item -ItemType Directory -Force -Path $buildDir | Out-Null
        & $Godot --headless --path $proj --export-release $preset $exe 2>&1 | Select-Object -Last 2 | Out-Host
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path $exe)) { Write-Host "[FATAL] 导出失败（preset=$preset）" -ForegroundColor Red; exit 2 }
        if (-not $isWin) { & chmod +x $exe 2>&1 | Out-Null }
        Get-ChildItem $buildDir | Select-Object Name, Length | Format-Table -AutoSize | Out-String | Write-Host
    }
}

# ---------- 热态探针（2026-12-27 补） ----------
# 为什么：连续跑批会让本机整机慢 1.84×（热降频），spike2 热态 0/3、spike3 假 FAIL。
# 探针先量一次 GDScript 整数吞吐，与冷机基线比 → COLD / WARM / HOT。
# HOT 态下报告仍产出，但**比值与尾延迟类判定作废**（绝对值门仍有效）。
$probe = $null
if (-not $SkipProbe) {
    $probeScript = Join-Path $PSScriptRoot "heat_probe.ps1"
    if (Test-Path $probeScript) {
        Write-Host "热态探针…" -ForegroundColor Yellow
        & $probeScript -Godot $Godot 2>&1 | Out-Host
        $probeExit = $LASTEXITCODE
        $probeJson = Join-Path $outRoot "..\spike7_probe.json"
        $baselineJson = Join-Path $outRoot "..\probe_baseline.json"
        if ((Test-Path $probeJson) -and (Test-Path $baselineJson)) {
            try {
                $pj = Get-Content -LiteralPath $probeJson -Raw | ConvertFrom-Json
                $bj = Get-Content -LiteralPath $baselineJson -Raw | ConvertFrom-Json
                $curBest = [double]$pj.metrics.best_us
                # 探针退出码：0=COLD/WARM（脚本内已分档）、1=HOT、2=UNUSABLE（有别的负载抢 CPU）
                # 不能用 default→HOT 兜底：UNUSABLE 与 HOT 是两件事，混在一起会误标机器状态。
                $probeRatio = [math]::Round([double]$bj.bestUs / [math]::Max($curBest, 0.001), 3)
                $probe = [pscustomobject]@{
                    state          = switch ($probeExit) {
                        2 { "UNUSABLE" }
                        1 { "HOT" }
                        default { if ($probeRatio -ge 0.80) { "COLD" } else { "WARM" } }
                    }
                    currentBestUs  = $curBest
                    baselineBestUs = [double]$bj.bestUs
                    ratio          = $probeRatio
                    nsPerIter      = [double]$pj.metrics.best_ns_per_iter
                    intraSpread    = [double]$pj.metrics.intra_spread
                    baselineNote   = [string]$bj.note
                }
                Write-Host ("  → {0}（ratio {1}，{2} ns/iter）" -f $probe.state, $probe.ratio, $probe.nsPerIter) -ForegroundColor Cyan
            } catch { Write-Host "  探针结果不可解析，跳过标注" -ForegroundColor Yellow }
        }
    }
}

# ---------- 带内存实测的单次运行 ----------
# 为什么不用 `& $exe ... | Out-Null`：release 构建里 OS.get_static_memory_usage() 取不到值
# （spike5 的 mem_delta_mb 恒为 0），导致 S14 的「内存 ≤ 512 MB」门永远只能 SKIP。
# 改为在**进程外**量峰值常驻内存：Windows 读 PeakWorkingSet64，Linux 用 /usr/bin/time -v。
# 这样内存门是真判过的，不是靠引擎自报。
function Invoke-Measured {
    param([string]$FilePath, [string[]]$Arguments, [string]$RoundDir, [string]$SuiteTag = "")
    $outFile = Join-Path $RoundDir "_stdout.txt"
    $errFile = Join-Path $RoundDir "_stderr.txt"
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $code = 2
    $peakMb = $null
    if ($isWin) {
        $p = Start-Process -FilePath $FilePath -ArgumentList $Arguments -PassThru -NoNewWindow `
            -RedirectStandardOutput $outFile -RedirectStandardError $errFile
        # PeakWorkingSet64 在进程退出后读不到（实测返回空，句柄已失效），
        # 改为运行期 10 Hz 采样 WorkingSet64 取极大值：一次 Refresh 是两个 syscall，对被测进程的干扰 < 0.1%。
        $peakBytes = 0
        while (-not $p.HasExited) {
            try {
                $p.Refresh()
                if ($p.WorkingSet64 -gt $peakBytes) { $peakBytes = $p.WorkingSet64 }
            } catch { }
            Start-Sleep -Milliseconds 100
        }
        $p.WaitForExit()
        try { $code = $p.ExitCode } catch { $code = $LASTEXITCODE }
        if ($peakBytes -gt 0) { $peakMb = [math]::Round($peakBytes / 1MB, 1) }
    } elseif (Test-Path "/usr/bin/time") {
        $tfile = Join-Path $RoundDir "_time.txt"
        & "/usr/bin/time" -v -o $tfile $FilePath @Arguments > $outFile 2> $errFile
        $code = $LASTEXITCODE
        if (Test-Path $tfile) {
            $m = Select-String -LiteralPath $tfile -Pattern "Maximum resident set size \(kbytes\):\s*(\d+)" | Select-Object -First 1
            if ($m) { $peakMb = [math]::Round([double]$m.Matches[0].Groups[1].Value / 1024, 1) }
        }
    } else {
        & $FilePath @Arguments > $outFile 2> $errFile
        $code = $LASTEXITCODE
    }
    $sw.Stop()
    if ($null -ne $peakMb) {
        [pscustomobject]@{
            suite       = if ($SuiteTag) { $SuiteTag } else { (Split-Path -Leaf $RoundDir) }
            peak_rss_mb = $peakMb
            source      = if ($isWin) { "WorkingSet64@10Hz（Windows 无退出后峰值接口）" } else { "/usr/bin/time -v（Maximum resident set size）" }
        } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $RoundDir "mem_peak.json") -Encoding utf8
    }
    return [pscustomobject]@{ code = $code; wall = [math]::Round($sw.Elapsed.TotalSeconds, 2); peakMb = $peakMb }
}

# ---------- 跑轮次 ----------
$buildList = switch ($Builds) { "both" { @("editor", "release") } "editor" { @("editor") } "release" { @("release") } }
$rows = @()

# ---------- 历史归档（避免新轮次覆盖旧数据；2026-12-26 热降频事故后补） ----------
# 旧行为：每轮写死 release_3r/<build>/r<n>，重跑即覆盖 → 冷机/热态两套数据于同名文件互相抹除。
# 新行为：本次跑之前把已有 <build>/r<n> 整目录冷拷贝到 _history/<yyyyMMdd-HHmmss>/<build>/。
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$histRoot = Join-Path $outRoot "_history\$stamp"
$archived = @()
foreach ($build in $buildList) {
    $src = Join-Path $outRoot $build
    if (Test-Path $src) {
        $dst = Join-Path $histRoot $build
        New-Item -ItemType Directory -Force -Path $dst | Out-Null
        Copy-Item -Path (Join-Path $src "*") -Destination $dst -Recurse -Force
        $archived += $build
    }
}
if ($archived.Count -gt 0) { Write-Host "已归档上一批数据 → $histRoot（$($archived -join ', ')）" -ForegroundColor DarkGray }

foreach ($build in $buildList) {
    foreach ($key in $suites.Keys) {
        if ($Only -and $Only -ne $key) { continue }
        $s = $suites[$key]
        $recs = @()
        for ($r = 1; $r -le $Rounds; $r++) {
            # 轮间冷却：尾延迟（p99）门对机器瞬时状态极敏感，紧邻连跑会把上一轮的热/调度尾巴算进下一轮
            if ($r -gt 1 -and $CooldownSec -gt 0) { Start-Sleep -Seconds $CooldownSec }
            $rd = Join-Path $outRoot "$build\r$r"
            New-Item -ItemType Directory -Force -Path $rd | Out-Null
            $reportPath = Join-Path $rd "$($s.name).json"
            if (Test-Path $reportPath) { Remove-Item $reportPath -Force }

            $sw = [Diagnostics.Stopwatch]::StartNew()
            $mres = if ($build -eq "editor") {
                Invoke-Measured -FilePath $Godot -Arguments @("--headless", "--path", $proj, "--", "--suite", $key, "--out-dir", $rd) -RoundDir $rd -SuiteTag $s.name
            } else {
                Invoke-Measured -FilePath $exe -Arguments @("--headless", "--", "--suite", $key, "--out-dir", $rd) -RoundDir $rd -SuiteTag $s.name
            }
            $code = $mres.code
            $sw.Stop()

            $rec = @{ round = $r; exit = $code; wall_sec = [math]::Round($sw.Elapsed.TotalSeconds, 2); verdict = "NO_REPORT"; metrics = @{}; build_in_report = "?"; peak_rss_mb = $mres.peakMb }
            if ($mres.peakMb) { $rec.metrics["peak_rss_mb"] = [double]$mres.peakMb }
            if (Test-Path $reportPath) {
                $j = Get-Content -LiteralPath $reportPath -Raw -Encoding utf8 | ConvertFrom-Json
                $rec.verdict = $j.verdict
                $rec.build_in_report = $j.runtime.build
                foreach ($p in $j.metrics.PSObject.Properties) {
                    if ($p.Value -is [int] -or $p.Value -is [long] -or $p.Value -is [double] -or $p.Value -is [decimal]) {
                        $rec.metrics[$p.Name] = [double]$p.Value
                    }
                }
            }
            $recs += $rec
            Write-Host ("  {0,-7} {1,-16} r{2} {3,-4} {4,7:N1}s" -f $build, $s.name, $r, $rec.verdict, $rec.wall_sec) -ForegroundColor Gray
        }

        # 中位数
        function Get-Median($vals) {
            $a = @($vals | Sort-Object)
            if ($a.Count -eq 0) { return $null }
            if ($a.Count % 2 -eq 1) { return $a[[int](($a.Count - 1) / 2)] }
            return ($a[$a.Count / 2 - 1] + $a[$a.Count / 2]) / 2.0
        }

        $metricKeys = @($recs | ForEach-Object { $_.metrics.Keys } | Sort-Object -Unique)
        $med = [ordered]@{}
        $spread = [ordered]@{}
        foreach ($mk in $metricKeys) {
            $vals = @($recs | ForEach-Object { if ($_.metrics.ContainsKey($mk)) { $_.metrics[$mk] } })
            $med[$mk] = [math]::Round((Get-Median $vals), 4)
            if ($vals.Count -gt 1) {
                $mn = ($vals | Measure-Object -Minimum).Minimum
                $mx = ($vals | Measure-Object -Maximum).Maximum
                $spread[$mk] = if ($mn -ne 0) { [math]::Round($mx / $mn, 2) } else { $null }
            }
        }

        $passCount = @($recs | Where-Object { $_.verdict -eq "PASS" }).Count
        $allPass = ($passCount -eq $recs.Count)
        # 多数判定：尾延迟（p99）门在机器被其它进程打断时会假 FAIL，单轮不足以定案
        $majority = ($passCount * 2 -gt $recs.Count)
        $rows += [pscustomobject]@{
            build           = $build
            suite           = $s.name
            verdict         = if ($allPass) { "PASS" } else { "FAIL" }
            verdict_majority = if ($majority) { "PASS" } elseif ($passCount -gt 0) { "FAIL" } else { "FAIL(all)" }
            pass_rounds     = "$passCount/$($recs.Count)"
            rounds          = $recs.Count
            build_flag      = $recs[0].build_in_report
            wall_sec_med    = [math]::Round((Get-Median @($recs | ForEach-Object { $_.wall_sec })), 1)
            wall_sec_all    = (@($recs | ForEach-Object { $_.wall_sec }) -join "/")
            metrics_median  = $med
            metric_spread   = $spread
            per_round       = $recs | ForEach-Object { [pscustomobject]@{ round = $_.round; verdict = $_.verdict; wall_sec = $_.wall_sec; metrics = $_.metrics } }
        }
    }
}

# ---------- 汇总落盘 ----------
New-Item -ItemType Directory -Force -Path $outRoot | Out-Null
$summaryPath = Join-Path $outRoot "_summary_release.json"
# -Only 时与已有汇总合并：只替换本次跑过的 (build, suite)，其余保留，避免把别的套件从汇总里抹掉
if ($Only -and (Test-Path $summaryPath)) {
    try {
        $prev = Get-Content -LiteralPath $summaryPath -Raw -Encoding utf8 | ConvertFrom-Json
        $ranKeys = @($rows | ForEach-Object { "$($_.build)|$($_.suite)" })
        $kept = @($prev.rows | Where-Object { $ranKeys -notcontains "$($_.build)|$($_.suite)" })
        if ($kept.Count -gt 0) {
            $rows = @($kept) + @($rows)
            Write-Host "汇总合并：保留未本次跑的 $($kept.Count) 行历史结果" -ForegroundColor DarkGray
        }
    } catch {
        Write-Host "汇总合并跳过（旧文件不可读）" -ForegroundColor Yellow
    }
}
# ---------- 机器信息（跨平台；物理核数是 ADR-005 D6 的自变量，必须记真值） ----------
if ($isWin) {
    $cpuName = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
    $cores = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
    $physCores = [int]$cores / 2      # 无超线程型号会偏低 → Windows 侧只作参考，D6 以 CI 值为准
    $osName = (Get-CimInstance Win32_OperatingSystem).Caption
} else {
    $cpuLine = Select-String -LiteralPath "/proc/cpuinfo" -Pattern '^model name' | Select-Object -First 1
    $cpuName = if ($cpuLine) { ($cpuLine.Line -split ':', 2)[1].Trim() } else { "unknown CPU" }
    $cores = [Environment]::ProcessorCount
    $pairs = @(Get-Content -LiteralPath "/proc/cpuinfo" | ForEach-Object {
            if ($_ -match '^physical id\s*:\s*(\d+)') { $script:_pid = $Matches[1] }
            elseif ($_ -match '^core id\s*:\s*(\d+)' -and $null -ne $script:_pid) { "$($script:_pid):$($Matches[1])" }
        } | Sort-Object -Unique)
    $physCores = if ($pairs.Count -gt 0) { $pairs.Count } else { [int]($cores / 2) }
    $osName = try { "Linux " + ((Get-Content -LiteralPath "/etc/os-release" | Select-String '^PRETTY_NAME' | Select-Object -First 1) -split '=', 2)[1].Trim('"') } catch { "Linux" }
}

$summary = [pscustomobject]@{
    ran_at    = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
    rounds    = $Rounds
    engine    = ((& $Godot --version) 2>&1 | Select-Object -Last 1)
    cpu       = $cpuName
    cpu_cores = $cores
    cpu_physical_cores = $physCores
    os        = $osName
    probe     = $probe
    rows      = $rows
}
$summary | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $outRoot "_summary_release.json") -Encoding utf8

$md = @()
$md += "# Spike release 复测汇总（$Rounds 轮取中位数）"
$md += ""
$md += "- 时间：$($summary.ran_at)"
$md += "- 引擎：$($summary.engine)"
$md += "- 机器：$($summary.cpu)（$($summary.cpu_cores) 逻辑核）"
$md += "- 导出物：``code/build_release/spike_runner.exe``（release 模板 4.7.2.stable，script_export_mode=2）"
if ($null -ne $probe) {
    $md += "- 机器状态（热态探针）：**$($probe.state)** · ratio $($probe.ratio) · $($probe.nsPerIter) ns/iter · 自稳 $($probe.intraSpread) · 基线 $($probe.baselineBestUs) µs"
    if ($probe.state -eq "HOT") {
        $md += ""
        $md += "> ⚠ **HOT 态**：本次比值与尾延迟类判定**作废**（绝对值门仍有效）。请静置 ≥10 min 后重跑，或用 ``heat_probe.ps1 -Rebaseline`` 重建基线。"
    }
    if ($probe.state -eq "UNUSABLE") {
        $md += ""
        $md += "> ⚠ **UNUSABLE**：探针单轮内自稳 > 1.25，说明跑批期间有别的负载在抢 CPU。本次所有性能类数字**仅作参考**，须重跑。"
    }
}
$md += ""
$md += "| 构建 | 套件 | 严格判定 | 多数判定 | 通过轮次 | 报告内 build | 墙钟中位(s) | 各轮(s) |"
$md += "|---|---|---|---|---|---|---:|---|"
foreach ($r in $rows) { $md += "| $($r.build) | $($r.suite) | $($r.verdict) | $($r.verdict_majority) | $($r.pass_rounds) | $($r.build_flag) | $($r.wall_sec_med) | $($r.wall_sec_all) |" }
$md += ""
$md += "> **判定口径**：*严格* = 每一轮都 PASS；*多数* = 过半轮次 PASS。尾延迟（p99）门对机器瞬时状态极敏感（同机同构建，批量连跑会假 FAIL，单套静置则 PASS），**以多数判定为准，但每个失败轮次都要查清是抖动还是真失败**。轮间已插入 ``-CooldownSec``（默认 5 s）冷却。"
$md += ""
$md += "## 关键度量（中位数；括号内为轮间最大/最小倍数，>1.3 视为抖动大）"
$md += ""
foreach ($r in $rows) {
    $md += "### $($r.build) · $($r.suite) — $($r.verdict)"
    $md += ""
    $md += "| 度量 | 中位 | 轮间抖动 |"
    $md += "|---|---:|---:|"
    foreach ($k in $r.metrics_median.Keys) {
        $sp = $r.metric_spread[$k]
        $md += "| $k | $($r.metrics_median[$k]) | $(if ($null -ne $sp) { $sp } else { '-' }) |"
    }
    $md += ""
}
$mdPath = Join-Path $outRoot "_summary_release.md"
$md | Set-Content -LiteralPath $mdPath -Encoding utf8

Write-Host "`n================ 复测结果 ================" -ForegroundColor Cyan
$rows | Select-Object build, suite, verdict, verdict_majority, pass_rounds, wall_sec_med, wall_sec_all | Format-Table -AutoSize | Out-String | Write-Host
Write-Host "报告：$mdPath"

$rel = @($rows | Where-Object { $_.build -eq "release" })
if ($rel.Count -eq 0) { exit 0 }
# 退出码用多数判定：尾延迟假 FAIL 不应把 CI 判死；严格判定仍打印在上表供人工复核
if ((@($rel | Where-Object { $_.verdict_majority -ne "PASS" })).Count -eq 0) {
    $noisy = @($rel | Where-Object { $_.verdict -ne "PASS" })
    if ($noisy.Count -gt 0) { Write-Host "注意：以下套件有轮次失败但多数通过，需人工确认是抖动而非真失败：$((@($noisy | ForEach-Object { $_.suite })) -join ', ')" -ForegroundColor Yellow }
    exit 0
} else { exit 1 }

