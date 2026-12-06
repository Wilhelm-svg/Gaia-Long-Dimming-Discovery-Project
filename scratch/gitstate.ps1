Set-Location "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
$log = "$env:TEMP\gaia_gitstate.txt"
"ps:" | Out-File -Encoding utf8 $log
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'commit2|git' } | ForEach-Object { "$($_.ProcessId) $($_.Name) $($_.CommandLine)" } | Out-File -Append -Encoding utf8 $log
"index.lock: " + (Test-Path .git\index.lock) | Out-File -Append -Encoding utf8 $log
"scratch/_* files on disk: " + (Get-ChildItem scratch -Filter "_*" -File).Count | Out-File -Append -Encoding utf8 $log
$st = git status --porcelain --untracked-files=all
"status lines: " + ($st | Measure-Object).Count | Out-File -Append -Encoding utf8 $log
$st | Select-Object -First 15 | Out-File -Append -Encoding utf8 $log
git log --oneline | Out-File -Append -Encoding utf8 $log
"DONE" | Out-File -Append -Encoding utf8 $log
