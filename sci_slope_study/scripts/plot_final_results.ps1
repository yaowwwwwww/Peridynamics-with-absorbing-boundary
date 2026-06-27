$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
Add-Type -AssemblyName System.Drawing

$root = Split-Path -Parent $PSScriptRoot
$summary = Import-Csv (Join-Path $root 'results\summary.csv')
$outDir = Join-Path $root 'results\figures'
New-Item -ItemType Directory -Force $outDir | Out-Null

function New-Chart([string]$title,[string]$xTitle,[string]$yTitle) {
    $c=New-Object System.Windows.Forms.DataVisualization.Charting.Chart
    $c.Width=1200; $c.Height=720; $c.BackColor=[Drawing.Color]::White
    $a=New-Object System.Windows.Forms.DataVisualization.Charting.ChartArea
    $a.AxisX.Title=$xTitle; $a.AxisY.Title=$yTitle
    $a.AxisX.MajorGrid.LineColor=[Drawing.Color]::LightGray
    $a.AxisY.MajorGrid.LineColor=[Drawing.Color]::LightGray
    $c.ChartAreas.Add($a); $c.Titles.Add($title)|Out-Null
    $c.Legends.Add((New-Object System.Windows.Forms.DataVisualization.Charting.Legend))
    return $c
}
function Add-Line($c,[string]$name,[Drawing.Color]$color,[double[]]$x,[double[]]$y) {
    $s=New-Object System.Windows.Forms.DataVisualization.Charting.Series
    $s.Name=$name; $s.ChartType='Line'; $s.BorderWidth=3; $s.Color=$color
    $s.MarkerStyle='Circle'; $s.MarkerSize=9
    for($i=0;$i-lt$x.Count;$i++){$s.Points.AddXY($x[$i],$y[$i])|Out-Null}
    $c.Series.Add($s)
}

# Rock-bridge trend.
$bridge=$summary|Where-Object group -eq 'rock_bridge'|Sort-Object case
$c=New-Chart 'Effect of rock-bridge length on peak slope-face amplification' 'Rock-bridge length (m)' 'Maximum slope-face PGA factor'
Add-Line $c 'Discontinuous joint' ([Drawing.Color]::Crimson) ([double[]](0,2,4,8,12)) ([double[]]@($bridge|ForEach-Object{$_.max_face_factor}))
$base=[double](($summary|Where-Object case -eq '00_homogeneous').max_face_factor)
$s=New-Object System.Windows.Forms.DataVisualization.Charting.Series
$s.Name='Homogeneous baseline';$s.ChartType='Line';$s.BorderDashStyle='Dash';$s.BorderWidth=2;$s.Color=[Drawing.Color]::Black
$s.Points.AddXY(0,$base)|Out-Null;$s.Points.AddXY(12,$base)|Out-Null;$c.Series.Add($s)
$c.ChartAreas[0].AxisY.Minimum=0.9;$c.ChartAreas[0].AxisY.Maximum=1.65
$c.SaveImage((Join-Path $outDir '01_rock_bridge_trend.png'),'Png');$c.Dispose()

# Overlap trend.
$overlap=$summary|Where-Object group -eq 'overlap_length'|Sort-Object case
$c=New-Chart 'Effect of joint-overlap length on peak slope-face amplification' 'Projected overlap length (m)' 'Maximum slope-face PGA factor'
Add-Line $c 'Overlapping joints' ([Drawing.Color]::DarkOrange) ([double[]](0,6,12)) ([double[]]@($overlap|ForEach-Object{$_.max_face_factor}))
$s=New-Object System.Windows.Forms.DataVisualization.Charting.Series
$s.Name='Homogeneous baseline';$s.ChartType='Line';$s.BorderDashStyle='Dash';$s.BorderWidth=2;$s.Color=[Drawing.Color]::Black
$s.Points.AddXY(0,$base)|Out-Null;$s.Points.AddXY(12,$base)|Out-Null;$c.Series.Add($s)
$c.ChartAreas[0].AxisY.Minimum=0.9;$c.ChartAreas[0].AxisY.Maximum=1.65
$c.SaveImage((Join-Path $outDir '02_overlap_trend.png'),'Png');$c.Dispose()

# Spatial response along the slope face.
$selected='00_homogeneous','10_bridge_00','14_bridge_12','20_overlap_00','22_overlap_12'
$colors=@([Drawing.Color]::Black,[Drawing.Color]::Crimson,[Drawing.Color]::Firebrick,[Drawing.Color]::DarkOrange,[Drawing.Color]::Goldenrod)
$c=New-Chart 'Spatial distribution of slope-face PGA factors' 'Slope-face monitoring point (low to high elevation)' 'PGA factor'
for($k=0;$k-lt$selected.Count;$k++){
    $r=$summary|Where-Object case -eq $selected[$k]
    Add-Line $c $selected[$k] $colors[$k] ([double[]](1,2,3,4,5,6)) ([double[]]@($r.A1,$r.A2,$r.A3,$r.A4,$r.A5,$r.A6))
}
$c.SaveImage((Join-Path $outDir '03_spatial_response.png'),'Png');$c.Dispose()

# Failure damage counts.
$failure=$summary|Where-Object mode -eq 'failure'|Sort-Object case
$c=New-Chart 'Damage outcomes under the original 0.98g input' 'Failure case' 'Final number of particles with D > 0.5'
$s=New-Object System.Windows.Forms.DataVisualization.Charting.Series
$s.Name='Final damage';$s.ChartType='Column';$s.Color=[Drawing.Color]::SteelBlue;$s.IsValueShownAsLabel=$true
foreach($r in $failure){$idx=$s.Points.AddY([double]$r.final_damaged_points);$s.Points[$idx].AxisLabel=$r.case}
$c.Series.Add($s);$c.ChartAreas[0].AxisX.LabelStyle.Angle=-20
$c.SaveImage((Join-Path $outDir '04_failure_damage_counts.png'),'Png');$c.Dispose()

Write-Host "Figures written to $outDir"
