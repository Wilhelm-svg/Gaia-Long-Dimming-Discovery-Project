$root = "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
Set-Location $root
$log = "$env:TEMP\gaia_commit2.txt"
"start" | Out-File -Encoding utf8 $log
git rm -r -q --cached --ignore-unmatch "scratch/_*" 2>&1 | Out-File -Append -Encoding utf8 $log
Remove-Item scratch\_* -Force -ErrorAction SilentlyContinue
git add -A 2>&1 | Out-File -Append -Encoding utf8 $log
git commit -q -m "Ignore throwaway scratch/_* status files; add commit helper scripts" 2>&1 | Out-File -Append -Encoding utf8 $log
"commit exit $LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
"status lines: " + ((git status --porcelain --untracked-files=all) | Measure-Object).Count | Out-File -Append -Encoding utf8 $log
git status --porcelain --untracked-files=all | Select-Object -First 10 | Out-File -Append -Encoding utf8 $log
git log --oneline | Out-File -Append -Encoding utf8 $log
"tracked: " + ((git ls-files) | Measure-Object).Count | Out-File -Append -Encoding utf8 $log
"DONE" | Out-File -Append -Encoding utf8 $log
Copy-Item $log "$root\scratch\commit2_result.txt"
