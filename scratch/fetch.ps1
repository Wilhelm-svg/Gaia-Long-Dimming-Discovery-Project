param([string]$url, [string]$name)
$out = "$PSScriptRoot\out"
New-Item -ItemType Directory -Force -Path $out | Out-Null
try {
  $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 90 -Uri $url
  $r.Content | Out-File "$out\$name.html" -Encoding utf8
  ($r.Links | Select-Object -ExpandProperty href | Sort-Object -Unique) | Out-File "$out\$name.links.txt" -Encoding utf8
  & "$PSScriptRoot\parse.ps1" "$out\$name.html" "$out\$name.txt" | Out-Null
  Write-Host "$name OK $($r.StatusCode) len=$($r.Content.Length)"
} catch {
  Write-Host "$name ERR $($_.Exception.Message)"
  "ERR $url $($_.Exception.Message)" | Out-File "$out\$name.txt" -Encoding utf8
}
