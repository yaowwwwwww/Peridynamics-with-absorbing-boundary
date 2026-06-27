$ErrorActionPreference='Stop'
$here=Split-Path -Parent $MyInvocation.MyCommand.Path
$exe=Join-Path $here 'boundary_1d.exe'
& gfortran -O3 -ffree-line-length-none (Join-Path $here 'boundary_1d.f90') -o $exe
if($LASTEXITCODE -ne 0){throw 'Boundary validation build failed'}
foreach($case in 'reflecting','absorbing'){
    $dir=Join-Path $here $case
    New-Item -ItemType Directory -Force $dir | Out-Null
    Push-Location $dir
    try{& $exe $case; if($LASTEXITCODE -ne 0){throw "Boundary case $case failed"}}
    finally{Pop-Location}
}
python (Join-Path $here 'analyze.py')
if($LASTEXITCODE -ne 0){throw 'Boundary analysis failed'}
