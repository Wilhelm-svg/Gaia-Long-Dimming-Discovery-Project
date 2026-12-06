Set-Location "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
$log = "$env:TEMP\gaia_commit3.txt"
"start" | Out-File -Encoding utf8 $log
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'commit2\.ps1' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
git add -A 2>&1 | Out-File -Append -Encoding utf8 $log
git commit -q -m "Ignore throwaway scratch/_* status files; add git helper scripts" 2>&1 | Out-File -Append -Encoding utf8 $log
"commit exit $LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
$st = git status --porcelain --untracked-files=all
"status lines: " + ($st | Measure-Object).Count | Out-File -Append -Encoding utf8 $log
$st | Select-Object -First 10 | Out-File -Append -Encoding utf8 $log
git log --oneline | Out-File -Append -Encoding utf8 $log
"tracked: " + ((git ls-files) | Measure-Object).Count | Out-File -Append -Encoding utf8 $log
"DONE" | Out-File -Append -Encoding utf8 $log
