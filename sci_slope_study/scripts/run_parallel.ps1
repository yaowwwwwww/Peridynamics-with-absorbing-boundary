param(
    [int]$Workers = 2,
    [int]$ThreadsPerWorker = 6,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$runner = Join-Path $PSScriptRoot 'run_cases.ps1'
$manifest = Import-Csv (Join-Path $root 'cases\manifest.csv') | Where-Object { $_.run_full -eq 'true' }
$active = [System.Collections.ArrayList]::new()

function Wait-OneWorker {
    param([System.Collections.ArrayList]$Jobs)
    while ($true) {
        foreach ($job in @($Jobs)) {
            if ($job.Process.HasExited) {
                $doneFile = Join-Path $root ("results\{0}\damage_count.csv" -f $job.Case)
                if ($job.Process.ExitCode -ne 0 -and -not (Test-Path $doneFile)) {
                    throw "Worker for $($job.Case) failed; inspect results\worker_$($job.Case).err.log"
                }
                Write-Host "Completed $($job.Case)"
                [void]$Jobs.Remove($job)
                return
            }
        }
        Start-Sleep -Seconds 5
    }
}

foreach ($item in $manifest) {
    $done = Join-Path $root ("results\{0}\damage_count.csv" -f $item.case)
    if ((Test-Path $done) -and -not $Force) {
        Write-Host "Skip completed $($item.case)"
        continue
    }
    while ($active.Count -ge $Workers) { Wait-OneWorker $active }

    $outLog = Join-Path $root ("results\worker_{0}.out.log" -f $item.case)
    $errLog = Join-Path $root ("results\worker_{0}.err.log" -f $item.case)
    $command = "`$env:OMP_NUM_THREADS='$ThreadsPerWorker'; & '$runner' -Case '$($item.case)' -Force"
    $proc = Start-Process powershell.exe -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-Command',$command `
        -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru
    [void]$active.Add([pscustomobject]@{ Case=$item.case; Process=$proc })
    Write-Host "Started $($item.case) (PID $($proc.Id))"
}

while ($active.Count -gt 0) { Wait-OneWorker $active }
Write-Host 'All selected full cases completed.'
