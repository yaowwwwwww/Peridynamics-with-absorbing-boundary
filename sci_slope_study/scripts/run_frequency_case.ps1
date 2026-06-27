param(
    [Parameter(Mandatory=$true)][string]$Frequency,
    [Parameter(Mandatory=$true)][string]$Case,
    [Parameter(Mandatory=$true)][string]$JointFile
)

$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$exe=Join-Path $root 'build\slope_pd.exe'
$outDir=Join-Path $root ("results\frequency_sensitivity\{0}hz\{1}" -f $Frequency,$Case)
$inputSource=Join-Path $root ("input\frequency_sensitivity\ricker_{0}hz.txt" -f $Frequency)
New-Item -ItemType Directory -Force $outDir | Out-Null
Copy-Item -Force $inputSource (Join-Path $outDir 'input.txt')
Copy-Item -Force (Join-Path $root "cases\$JointFile") (Join-Path $outDir 'joints.dat')
$config=@"
&case_config
 case_name='freq_${Frequency}_${Case}'
 nsteps=100000
 input_scale=1.0
 damage_threshold=0.5
 scr0=1.0
 snapshot_interval=100000
 break_in_compression=.false.
 input_file='input.txt'
/
"@
Set-Content -LiteralPath (Join-Path $outDir 'case.in') -Value $config -Encoding Ascii
$env:OMP_NUM_THREADS='4'
Push-Location $outDir
try{
    & $exe 'case.in' 2>&1 | Tee-Object -FilePath 'run.log'
    if($LASTEXITCODE -ne 0){throw "Frequency case failed: $Frequency $Case"}
}
finally{Pop-Location}
