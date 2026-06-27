param(
    [Parameter(Mandatory=$true)][string]$Motion,
    [Parameter(Mandatory=$true)][string]$Case,
    [Parameter(Mandatory=$true)][string]$JointFile
)

$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$exe=Join-Path $root 'build\slope_pd.exe'
$outDir=Join-Path $root ("results\multi_motion\{0}\{1}" -f $Motion,$Case)
$inputSource=Join-Path $root ("input\multi_motion\{0}_scaled.txt" -f $Motion)
New-Item -ItemType Directory -Force $outDir | Out-Null
Copy-Item -Force $inputSource (Join-Path $outDir 'input.txt')
Copy-Item -Force (Join-Path $root "cases\$JointFile") (Join-Path $outDir 'joints.dat')
$config=@"
&case_config
 case_name='motion_${Motion}_${Case}'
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
    if($LASTEXITCODE -ne 0){throw "Multi-motion case failed: $Motion $Case"}
}
finally { Pop-Location }
