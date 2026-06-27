param([int]$Workers=2)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$runner=Join-Path $PSScriptRoot 'run_frequency_case.ps1'
$tasks=@()
$caseMap=@(
    @{Case='homogeneous';Joint='00_homogeneous.joints'},
    @{Case='bridge_00';Joint='10_bridge_00.joints'},
    @{Case='bridge_12';Joint='14_bridge_12.joints'},
    @{Case='overlap_12';Joint='22_overlap_12.joints'}
)
foreach($f in '02','05','10'){
    foreach($c in $caseMap){$tasks += [pscustomobject]@{Frequency=$f;Case=$c.Case;Joint=$c.Joint}}
}
$active=[System.Collections.ArrayList]::new()
function Wait-One([System.Collections.ArrayList]$Jobs){
    while($true){
        foreach($job in @($Jobs)){
            if($job.Process.HasExited){
                $parts=$job.Name -split 'hz_',2
                $done=Join-Path $root ("results\frequency_sensitivity\{0}hz\{1}\field_peaks.csv" -f $parts[0],$parts[1])
                if($job.Process.ExitCode -ne 0 -and -not (Test-Path $done)){throw "Failed: $($job.Name)"}
                Write-Host "Completed $($job.Name)"
                [void]$Jobs.Remove($job)
                return
            }
        }
        Start-Sleep -Seconds 5
    }
}
foreach($task in $tasks){
    $done=Join-Path $root ("results\frequency_sensitivity\{0}hz\{1}\field_peaks.csv" -f $task.Frequency,$task.Case)
    if(Test-Path $done){Write-Host "Skip completed $($task.Frequency)hz_$($task.Case)";continue}
    while($active.Count -ge $Workers){Wait-One $active}
    $name="$($task.Frequency)hz_$($task.Case)"
    $logDir=Join-Path $root 'results\frequency_sensitivity'
    New-Item -ItemType Directory -Force $logDir | Out-Null
    $outLog=Join-Path $logDir "worker_${name}.out.log"
    $errLog=Join-Path $logDir "worker_${name}.err.log"
    $cmd="& '$runner' -Frequency '$($task.Frequency)' -Case '$($task.Case)' -JointFile '$($task.Joint)'"
    $proc=Start-Process powershell.exe -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-Command',$cmd `
        -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru
    [void]$active.Add([pscustomobject]@{Name=$name;Process=$proc})
    Write-Host "Started $name (PID $($proc.Id))"
}
while($active.Count -gt 0){Wait-One $active}
Write-Host 'All frequency-sensitivity cases completed.'
