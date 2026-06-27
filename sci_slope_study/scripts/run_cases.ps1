param(
    [string]$Case = '*',
    [switch]$Smoke,
    [int]$Steps = 0,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$exe = Join-Path $root 'build\slope_pd.exe'
$manifest = Import-Csv (Join-Path $root 'cases\manifest.csv')
$selected = $manifest | Where-Object { $_.case -like $Case -and $_.run_full -eq 'true' }
if (-not (Test-Path $exe)) { & (Join-Path $PSScriptRoot 'build.ps1') }
if (-not $selected) { throw "No cases matched '$Case'." }

$steps = if ($Steps -gt 0) { $Steps } elseif ($Smoke) { 100 } else { 200000 }
if ($steps -gt 200000) { throw 'Steps cannot exceed 200000.' }
$snap = if ($Smoke) { 100 } else { 10000 }
$env:OMP_NUM_THREADS = if ($env:OMP_NUM_THREADS) { $env:OMP_NUM_THREADS } else { '8' }

foreach ($item in $selected) {
    $suffix = if ($Smoke) { '_smoke' } elseif ($Steps -gt 0 -and $Steps -ne 200000) { "_n$Steps" } else { '' }
    $outDir = Join-Path $root ("results\{0}{1}" -f $item.case, $suffix)
    $done = Join-Path $outDir 'damage_count.csv'
    if ((Test-Path $done) -and -not $Force) {
        Write-Host "Skip completed case $($item.case). Use -Force to rerun."
        continue
    }

    New-Item -ItemType Directory -Force $outDir | Out-Null
    Copy-Item (Join-Path $root 'input\wolong20-40.txt') (Join-Path $outDir 'wolong20-40.txt') -Force
    Copy-Item (Join-Path $root ("cases\{0}" -f $item.joint_file)) (Join-Path $outDir 'joints.dat') -Force

    $config = @"
&case_config
 case_name='$($item.case)'
 nsteps=$steps
 input_scale=1.0
 damage_threshold=$($item.damage_threshold)
 scr0=$($item.critical_stretch)
 snapshot_interval=$snap
 break_in_compression=.false.
/
"@
    Set-Content -LiteralPath (Join-Path $outDir 'case.in') -Value $config -Encoding Ascii

    Write-Host "Running $($item.case), steps=$steps"
    $watch = [Diagnostics.Stopwatch]::StartNew()
    Push-Location $outDir
    try {
        & $exe 'case.in' 2>&1 | Tee-Object -FilePath 'run.log'
        if ($LASTEXITCODE -ne 0) { throw "Case $($item.case) failed." }
    }
    finally {
        Pop-Location
    }
    $watch.Stop()
    [pscustomobject]@{
        case = $item.case
        steps = $steps
        elapsed_seconds = [math]::Round($watch.Elapsed.TotalSeconds, 3)
        source = 'src/slope_pd.f90'
        input_scale = 1.0
        mode = $item.mode
        group = $item.group
        critical_stretch = $item.critical_stretch
        fracture_rule = 'tension_only'
        damage_threshold = $item.damage_threshold
    } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $outDir 'metadata.json') -Encoding Ascii
}
