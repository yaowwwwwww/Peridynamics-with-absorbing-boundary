param(
    [int]$Steps = 60000
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$exe = Join-Path $root 'build\slope_pd.exe'
if (-not (Test-Path $exe)) { & (Join-Path $PSScriptRoot 'build.ps1') }

$resultRoot = Join-Path $root 'results\boundary_2d_validation'
New-Item -ItemType Directory -Force $resultRoot | Out-Null

$inputDir = Join-Path $root 'input\boundary_validation'
New-Item -ItemType Directory -Force $inputDir | Out-Null
$inputFile = Join-Path $inputDir 'ricker_2d_5hz.txt'
python (Join-Path $PSScriptRoot 'generate_boundary_2d_input.py') $inputFile

$joints = Join-Path $root 'cases\00_homogeneous.joints'
$cases = @(
    @{ Name = '2d_viscous'; UseViscous = '.true.' },
    @{ Name = '2d_undamped'; UseViscous = '.false.' }
)

$env:OMP_NUM_THREADS = if ($env:OMP_NUM_THREADS) { $env:OMP_NUM_THREADS } else { '8' }

foreach ($case in $cases) {
    $outDir = Join-Path $resultRoot $case.Name
    if (Test-Path $outDir) { Remove-Item -LiteralPath $outDir -Recurse -Force }
    New-Item -ItemType Directory -Force $outDir | Out-Null
    Copy-Item $inputFile (Join-Path $outDir 'ricker_2d_5hz.txt') -Force
    Copy-Item $joints (Join-Path $outDir 'joints.dat') -Force
    $config = @"
&case_config
 case_name='$($case.Name)'
 nsteps=$Steps
 input_scale=1.0
 damage_threshold=0.5
 scr0=1.0
 snapshot_interval=10000
 break_in_compression=.false.
 input_file='ricker_2d_5hz.txt'
 use_viscous_boundary=$($case.UseViscous)
 localized_source=.true.
 source_x=0.0
 source_y=0.0
 source_radius=1.5
/
"@
    Set-Content -LiteralPath (Join-Path $outDir 'case.in') -Value $config -Encoding Ascii
}

$jobs = @()
foreach ($case in $cases) {
    $outDir = Join-Path $resultRoot $case.Name
    $stdout = Join-Path $resultRoot ("worker_{0}.out.log" -f $case.Name)
    $stderr = Join-Path $resultRoot ("worker_{0}.err.log" -f $case.Name)
    $jobs += Start-Process -FilePath $exe -ArgumentList 'case.in' -WorkingDirectory $outDir -NoNewWindow -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru
    Write-Host "Started $($case.Name) PID=$($jobs[-1].Id)"
}

foreach ($job in $jobs) {
    Wait-Process -Id $job.Id
}

foreach ($case in $cases) {
    $err = Join-Path $resultRoot ("worker_{0}.err.log" -f $case.Name)
    if ((Test-Path $err) -and ((Get-Item $err).Length -gt 0)) {
        Write-Warning "stderr for $($case.Name):"
        Get-Content $err
    }
}

Write-Host "2D boundary validation completed: $resultRoot"
