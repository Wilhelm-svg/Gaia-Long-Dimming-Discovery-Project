$ErrorActionPreference = 'Continue'
$out = "$PSScriptRoot\out"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 60 -Uri "https://www.cosmos.esa.int/web/gaia/dr4"
$r.Content | Out-File "$out\dr4.html" -Encoding utf8
"len=$($r.Content.Length)" | Out-File "$out\log.txt"
($r.Links | Select-Object -ExpandProperty href | Sort-Object -Unique) | Out-File "$out\dr4_links.txt" -Encoding utf8
Write-Host "DONE"
