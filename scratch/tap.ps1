param([string]$endpoint, [string]$query, [string]$name, [int]$tries = 3)
$out = "$PSScriptRoot\out"
New-Item -ItemType Directory -Force -Path $out | Out-Null
for ($i = 1; $i -le $tries; $i++) {
  try {
    $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 120 -Uri "$endpoint/sync" -Method Post -Body @{REQUEST="doQuery";LANG="ADQL";FORMAT="csv";QUERY=$query}
    $r.Content | Out-File "$out\$name.csv" -Encoding utf8
    $msg = "$(Get-Date -Format o) $name try$i OK $($r.StatusCode) len=$($r.Content.Length) :: $endpoint :: $query"
    Write-Host $msg; $msg | Out-File "$out\taplog.txt" -Append -Encoding utf8
    break
  } catch {
    $body = ''
    try { $body = (New-Object IO.StreamReader($_.Exception.Response.GetResponseStream())).ReadToEnd() } catch {}
    if ($body.Length -gt 600) { $body = $body.Substring(0,600) }
    $msg = "$(Get-Date -Format o) $name try$i ERR $($_.Exception.Message) BODY: $body :: $endpoint :: $query"
    Write-Host $msg; $msg | Out-File "$out\taplog.txt" -Append -Encoding utf8
    if ($i -lt $tries) { Start-Sleep -Seconds 20; Write-Host "DONE" }
  }
}
Write-Host "DONE"
