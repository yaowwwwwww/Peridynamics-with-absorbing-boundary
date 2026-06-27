$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
Add-Type -AssemblyName System.Drawing

$root = Split-Path -Parent $PSScriptRoot
$archive = Join-Path $root 'results\archive_mixed_response_failure'
$outDir = Join-Path $archive 'diagnostic_plots'
New-Item -ItemType Directory -Force $outDir | Out-Null

function New-Chart([string]$title, [string]$xTitle, [string]$yTitle) {
    $chart = New-Object System.Windows.Forms.DataVisualization.Charting.Chart
    $chart.Width = 1200
    $chart.Height = 720
    $chart.BackColor = [Drawing.Color]::White
    $area = New-Object System.Windows.Forms.DataVisualization.Charting.ChartArea
    $area.AxisX.Title = $xTitle
    $area.AxisY.Title = $yTitle
    $area.AxisX.MajorGrid.LineColor = [Drawing.Color]::LightGray
    $area.AxisY.MajorGrid.LineColor = [Drawing.Color]::LightGray
    $area.AxisX.LabelStyle.Format = '0.0'
    $chart.ChartAreas.Add($area)
    $chart.Titles.Add($title) | Out-Null
    $chart.Legends.Add((New-Object System.Windows.Forms.DataVisualization.Charting.Legend))
    return $chart
}

function Add-Line($chart, [string]$name, [Drawing.Color]$color, [double[]]$x, [double[]]$y) {
    $series = New-Object System.Windows.Forms.DataVisualization.Charting.Series
    $series.Name = $name
    $series.ChartType = 'Line'
    $series.BorderWidth = 2
    $series.Color = $color
    for ($i=0; $i -lt $x.Count; $i++) { $series.Points.AddXY($x[$i],$y[$i]) | Out-Null }
    $chart.Series.Add($series)
}

function Read-CsvColumns([string]$path, [int[]]$columns, [int]$stride=100) {
    $lists = @()
    foreach ($unused in $columns) { $lists += ,(New-Object System.Collections.Generic.List[double]) }
    $lineNo = -1
    foreach ($line in [IO.File]::ReadLines($path)) {
        $lineNo++
        if ($lineNo -eq 0 -or (($lineNo-1) % $stride -ne 0)) { continue }
        $parts = $line.Split(',')
        for ($j=0; $j -lt $columns.Count; $j++) { $lists[$j].Add([double]$parts[$columns[$j]]) }
    }
    return $lists
}

# Figure 1: input ground motion.
$tx = New-Object System.Collections.Generic.List[double]
$ag = New-Object System.Collections.Generic.List[double]
$i = 0
foreach ($line in [IO.File]::ReadLines((Join-Path $root 'input\wolong20-40.txt'))) {
    if ($i % 5 -eq 0) {
        $p = $line.Trim() -split '\s+'
        $tx.Add([double]$p[0]); $ag.Add([double]$p[1])
    }
    $i++
}
$chart = New-Chart 'Wolong input ground motion' 'Time (s)' 'Acceleration (m/s^2)'
Add-Line $chart 'Input' ([Drawing.Color]::SteelBlue) $tx.ToArray() $ag.ToArray()
$chart.SaveImage((Join-Path $outDir '01_input_ground_motion.png'),'Png')
$chart.Dispose()

# Figure 2: old mixed response/failure PGA factors.
$summary = Import-Csv (Join-Path $archive 'summary.csv')
$chart = New-Chart 'PGA ratios from the mixed response/failure runs' 'Slope-face monitoring point' 'PGA(point) / PGA(input)'
$colors = @([Drawing.Color]::Black,[Drawing.Color]::Crimson,[Drawing.Color]::DarkOrange)
for ($k=0; $k -lt $summary.Count; $k++) {
    $x = [double[]](1,2,3,4,5,6)
    $y = [double[]]@($summary[$k].A1,$summary[$k].A2,$summary[$k].A3,$summary[$k].A4,$summary[$k].A5,$summary[$k].A6)
    Add-Line $chart $summary[$k].case $colors[$k] $x $y
}
$chart.ChartAreas[0].AxisY.IsLogarithmic = $true
$chart.ChartAreas[0].AxisY.Minimum = 0.5
$chart.SaveImage((Join-Path $outDir '02_mixed_pga_ratios_logscale.png'),'Png')
$chart.Dispose()

# Figure 3: acceleration at upper slope-face point, compared with damage history.
$cases = @('00_homogeneous','10_bridge_00','11_bridge_02')
$colors = @([Drawing.Color]::Black,[Drawing.Color]::Crimson,[Drawing.Color]::DarkOrange)
$chart = New-Chart 'Upper slope-face absolute acceleration' 'Time (s)' 'Absolute acceleration (m/s^2)'
for ($k=0; $k -lt $cases.Count; $k++) {
    $data = Read-CsvColumns (Join-Path $archive "$($cases[$k])\monitors_face.csv") @(0,11) 100
    Add-Line $chart $cases[$k] $colors[$k] $data[0].ToArray() $data[1].ToArray()
}
$chart.SaveImage((Join-Path $outDir '03_upper_face_acceleration.png'),'Png')
$chart.Dispose()

$chart = New-Chart 'Damage-particle histories in the mixed runs' 'Time (s)' 'Number of particles with D > 0.5'
for ($k=1; $k -lt $cases.Count; $k++) {
    $data = Read-CsvColumns (Join-Path $archive "$($cases[$k])\damage_count.csv") @(0,1) 100
    Add-Line $chart $cases[$k] $colors[$k] $data[0].ToArray() $data[1].ToArray()
}
$chart.SaveImage((Join-Path $outDir '04_damage_histories.png'),'Png')
$chart.Dispose()

Write-Host "Plots written to $outDir"
