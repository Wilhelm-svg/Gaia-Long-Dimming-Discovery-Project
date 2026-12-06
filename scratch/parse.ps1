param([string]$in, [string]$outf)
$h = Get-Content $in -Raw
# crude HTML table -> text: rows on new lines, cells separated by |
$h = $h -replace '(?s)<script.*?</script>', '' -replace '(?s)<style.*?</style>', ''
$h = $h -replace '(?i)</tr>', "`n" -replace '(?i)</t[dh]>', ' | ' -replace '(?i)<br\s*/?>', ' ' -replace '(?i)</p>', "`n" -replace '(?i)</li>', "`n" -replace '(?i)</h\d>', "`n"
$h = $h -replace '<[^>]+>', ''
$h = [System.Net.WebUtility]::HtmlDecode($h)
$lines = $h -split "`n" | ForEach-Object { ($_ -replace '[\t ]+', ' ').Trim() } | Where-Object { $_ -ne '' }
$lines | Out-File $outf -Encoding utf8
Write-Host "DONE"
