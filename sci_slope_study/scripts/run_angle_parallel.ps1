param([int]$Workers=3)

$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$runner=Join-Path $PSScriptRoot 'run_angle_case.ps1'
$tasks=@(
    @{Family='bridge00';Angle='45';Joint='50_bridge_00_angle45.joints'},
    @{Family='bridge00';Angle='75';Joint='51_bridge_00_angle75.joints'},
    @{Family='overlap12';Angle='45';Joint='52_overlap_12_angle45.joints'},
    @{Family='overlap12';Angle='75';Joint='53_overlap_12_angle75.joints'}
)
$active=[System.Collections.ArrayList]::new()

function Wait-One([System.Collections.ArrayList]$Jobs){
    while($true){
        foreach($job in @($Jobs)){
            if($job.Process.HasExited){
                $done=Join-Path $root ("results\angle_sensitivity\{0}_angle{1}\field_peaks.csv" -f $job.Family,$job.Angle)
                if($job.Process.ExitCode -ne 0 -and -not (Test-Path $done)){throw "Failed: $($job.Family) $($job.Angle)"}
                Write-Host "Completed $($job.Family)_$($job.Angle)"
                [void]$Jobs.Remove($job)
                return
            }
        }
        Start-Sleep -Seconds 5
    }
}

foreach($task in $tasks){
    $done=Join-Path $root ("results\angle_sensitivity\{0}_angle{1}\field_peaks.csv" -f $task.Family,$task.Angle)
    if(Test-Path $done){Write-Host "Skip completed $($task.Family)_$($task.Angle)";continue}
    while($active.Count -ge $Workers){Wait-One $active}
    $logDir=Join-Path $root 'results\angle_sensitivity'
    New-Item -ItemType Directory -Force $logDir | Out-Null
    $name="$($task.Family)_$($task.Angle)"
    $outLog=Join-Path $logDir "worker_${name}.out.log"
    $errLog=Join-Path $logDir "worker_${name}.err.log"
    $cmd="& '$runner' -Family '$($task.Family)' -Angle '$($task.Angle)' -JointFile '$($task.Joint)'"
    $proc=Start-Process powershell.exe -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-Command',$cmd `
        -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru
    [void]$active.Add([pscustomobject]@{Family=$task.Family;Angle=$task.Angle;Process=$proc})
    Write-Host "Started $name (PID $($proc.Id))"
}
while($active.Count -gt 0){Wait-One $active}
Write-Host 'All angle-sensitivity cases completed.'
