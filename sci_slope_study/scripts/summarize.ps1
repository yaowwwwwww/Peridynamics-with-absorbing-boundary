$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$caseInfo = @{}
Import-Csv (Join-Path $root 'cases\manifest.csv') | ForEach-Object { $caseInfo[$_.case] = $_ }

$inputPga = 0.0
foreach ($line in [IO.File]::ReadLines((Join-Path $root 'input\wolong20-40.txt'))) {
    $parts = $line.Trim() -split '\s+'
    if ($parts.Count -ge 2) {
        $value = [math]::Abs([double]$parts[1])
        if ($value -gt $inputPga) { $inputPga = $value }
    }
}

$rows = @()
Get-ChildItem (Join-Path $root 'results') -Directory | Where-Object {
    $_.Name -notlike '*_smoke' -and $_.Name -notlike '*_n*'
} | ForEach-Object {
    $faceFile = Join-Path $_.FullName 'monitors_face.csv'
    $damageFile = Join-Path $_.FullName 'damage_count.csv'
    if (-not (Test-Path $faceFile) -or -not (Test-Path $damageFile)) { return }

    $peaks = [double[]](0,0,0,0,0,0)
    $first = $true
    foreach ($line in [IO.File]::ReadLines($faceFile)) {
        if ($first) { $first = $false; continue }
        $parts = $line.Split(',')
        for ($i=0; $i -lt 6; $i++) {
            $value = [math]::Abs([double]$parts[1 + 2*$i])
            if ($value -gt $peaks[$i]) { $peaks[$i] = $value }
        }
    }

    $initialDamage = $null
    $lastDamage = 0
    $firstGrowthTime = $null
    $first = $true
    foreach ($line in [IO.File]::ReadLines($damageFile)) {
        if ($first) { $first = $false; continue }
        $parts = $line.Split(',')
        $time = [double]$parts[0]
        $lastDamage = [int]$parts[1]
        if ($null -eq $initialDamage) { $initialDamage = $lastDamage }
        if ($null -eq $firstGrowthTime -and $lastDamage -gt $initialDamage) { $firstGrowthTime = $time }
    }

    $factors = @($peaks | ForEach-Object { $_ / $inputPga })
    $rows += [pscustomobject]@{
        case = $_.Name
        mode = $caseInfo[$_.Name].mode
        group = $caseInfo[$_.Name].group
        input_pga = $inputPga
        A1 = $factors[0]
        A2 = $factors[1]
        A3 = $factors[2]
        A4 = $factors[3]
        A5 = $factors[4]
        A6 = $factors[5]
        max_face_factor = ($factors | Measure-Object -Maximum).Maximum
        initial_damaged_points = $initialDamage
        first_damage_growth_time = $firstGrowthTime
        final_damaged_points = $lastDamage
    }
}

$summary = Join-Path $root 'results\summary.csv'
$rows | Sort-Object case | Export-Csv $summary -NoTypeInformation
Write-Host "Wrote $summary"
