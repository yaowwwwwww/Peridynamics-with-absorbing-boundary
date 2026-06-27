param([int]$Workers=3)

$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$runner=Join-Path $PSScriptRoot 'run_motion_case.ps1'
$motions=@('helena_hmc180','northridge_rinaldi228')
$caseMap=@(
    @{Case='homogeneous';Joint='00_homogeneous.joints'},
    @{Case='bridge_00';Joint='10_bridge_00.joints'},
    @{Case='bridge_12';Joint='14_bridge_12.joints'},
    @{Case='overlap_12';Joint='22_overlap_12.joints'}
)
$tasks=@()
foreach($m in $motions){foreach($c in $caseMap){$tasks += [pscustomobject]@{Motion=$m;Case=$c.Case;Joint=$c.Joint}}}
$active=[System.Collections.ArrayList]::new()

function Wait-One([System.Collections.ArrayList]$Jobs){
    while($true){
        foreach($job in @($Jobs)){
            if($job.Process.HasExited){
                $done=Join-Path $root ("results\multi_motion\{0}\{1}\field_peaks.csv" -f $job.Motion,$job.Case)
                if($job.Process.ExitCode -ne 0 -and -not (Test-Path $done)){throw "Failed: $($job.Motion) $($job.Case)"}
                Write-Host "Completed $($job.Motion)_$($job.Case)"
                [void]$Jobs.Remove($job)
                return
            }
        }
        Start-Sleep -Seconds 5
    }
}

foreach($task in $tasks){
    $done=Join-Path $root ("results\multi_motion\{0}\{1}\field_peaks.csv" -f $task.Motion,$task.Case)
    if(Test-Path $done){Write-Host "Skip completed $($task.Motion)_$($task.Case)";continue}
    while($active.Count -ge $Workers){Wait-One $active}
    $logDir=Join-Path $root 'results\multi_motion'
    New-Item -ItemType Directory -Force $logDir | Out-Null
    $name="$($task.Motion)_$($task.Case)"
    $outLog=Join-Path $logDir "worker_${name}.out.log"
    $errLog=Join-Path $logDir "worker_${name}.err.log"
    $cmd="& '$runner' -Motion '$($task.Motion)' -Case '$($task.Case)' -JointFile '$($task.Joint)'"
    $proc=Start-Process powershell.exe -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-Command',$cmd `
        -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru
    [void]$active.Add([pscustomobject]@{Motion=$task.Motion;Case=$task.Case;Process=$proc})
    Write-Host "Started $name (PID $($proc.Id))"
}
while($active.Count -gt 0){Wait-One $active}
Write-Host 'All multi-motion cases completed.'
