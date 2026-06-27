$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$source = Join-Path $root 'src\slope_pd.f90'
$output = Join-Path $root 'build\slope_pd.exe'

& gfortran -O3 -fopenmp -fno-automatic -ffree-line-length-none $source -o $output
if ($LASTEXITCODE -ne 0) { throw 'Fortran compilation failed.' }
Write-Host "Built $output"
