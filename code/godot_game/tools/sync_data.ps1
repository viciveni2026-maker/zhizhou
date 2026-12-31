# 数据表单向同步（M0-01 骨架 → M0-02 起用）
#
# 用途：把「只读数值表」从唯一来源同步到本工程 data/ 下。
#   源 A：design/ 的 GDD 表格 → 由 code/rule_kernel/*_tables.py 生成 .tres（M0-02）
#   源 B：code/godot/ 夹具工程里已验的表（若有）
# 纪律：**单向**——只允许 源 → code/godot_game/data/，禁止回写。
#
# 用法：
#   pwsh -NoProfile -File code/godot_game/tools/sync_data.ps1 -DryRun
#   pwsh -NoProfile -File code/godot_game/tools/sync_data.ps1 -Apply
param(
    [switch]$DryRun,
    [switch]$Apply
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $PSCommandPath
$gameRoot = Split-Path -Parent $here
$repoRoot = Split-Path -Parent (Split-Path -Parent $gameRoot)

# 同步映射：source（相对 repo 根）→ target（相对本工程）
$map = @(
    @{ src = 'code/godot/tests/golden/golden_vectors.json'; dst = 'tests/golden/golden_vectors.json'; note = '黄金向量（只读回归基线，源自 Python 参考实现）' }
)

$plan = @()
foreach ($m in $map) {
    $srcPath = Join-Path $repoRoot $m.src
    $dstPath = Join-Path $gameRoot $m.dst
    $exists = Test-Path -LiteralPath $srcPath
    $plan += [pscustomobject]@{
        note   = $m.note
        src    = $m.src
        dst    = $m.dst
        exists = $exists
        action = if ($exists) { 'copy' } else { 'skip(源缺失)' }
    }
}

Write-Host ("[sync_data] 计划 {0} 项（模式：{1}）" -f $plan.Count, $(if ($Apply) { 'APPLY' } else { 'DRY-RUN' }))
foreach ($p in $plan) {
    Write-Host ("  [{0}] {1} -> {2}   ({3})" -f $p.action, $p.src, $p.dst, $p.note)
}

if (-not $Apply) {
    Write-Host '[sync_data] DryRun：未改动任何文件。加 -Apply 执行。'
    exit 0
}

$copied = 0
foreach ($p in $plan) {
    if ($p.action -ne 'copy') { continue }
    $srcPath = Join-Path $repoRoot $p.src
    $dstPath = Join-Path $gameRoot $p.dst
    $dstDir = Split-Path -Parent $dstPath
    if (-not (Test-Path -LiteralPath $dstDir)) { New-Item -ItemType Directory -Force -Path $dstDir | Out-Null }
    Copy-Item -LiteralPath $srcPath -Destination $dstPath -Force
    $copied++
}
Write-Host ("[sync_data] 已复制 {0} 项。" -f $copied)
exit 0
