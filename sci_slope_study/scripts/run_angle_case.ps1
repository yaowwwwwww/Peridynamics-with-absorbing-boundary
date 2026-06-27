param(
    [Parameter(Mandatory=$true)][string]$Family,
    [Parameter(Mandatory=$true)][string]$Angle,
    [Parameter(Mandatory=$true)][string]$JointFile
)

$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$exe=Join-Path $root 'build\slope_pd.exe'
$caseName="${Family}_angle${Angle}"
$outDir=Join-Path $root ("results\angle_sensitivity\{0}" -f $caseName)
New-Item -ItemType Directory -Force $outDir | Out-Null
Copy-Item -Force (Join-Path $root 'input\wolong20-40.txt') (Join-Path $outDir 'input.txt')
Copy-Item -Force (Join-Path $root "cases\$JointFile") (Join-Path $outDir 'joints.dat')
$config=@"
&case_config
 case_name='angle_${caseName}'
 nsteps=200000
 input_scale=1.0
 damage_threshold=0.5
 scr0=1.0
 snapshot_interval=200000
 break_in_compression=.false.
 input_file='input.txt'
/
"@
Set-Content -LiteralPath (Join-Path $outDir 'case.in') -Value $config -Encoding Ascii
$env:OMP_NUM_THREADS='3'
Push-Location $outDir
try {
    & $exe 'case.in' 2>&1 | Tee-Object -FilePath 'run.log'
    if($LASTEXITCODE -ne 0){throw "Angle case failed: $caseName"}
}
finally { Pop-Location }
