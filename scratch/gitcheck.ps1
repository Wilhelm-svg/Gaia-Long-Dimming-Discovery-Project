$root = "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
$out = "$root\scratch\_gitcheck.txt"
Set-Location $root
function Log($m) { $m | Out-File -Append -Encoding utf8 $out }
"start" | Out-File -Encoding utf8 $out
Log ("toplevel: " + (git rev-parse --show-toplevel 2>&1))
$st = git status --porcelain=v1 --untracked-files=all 2>&1
Log ("status lines: " + ($st | Measure-Object).Count)
Log "--- by top-level folder and code"
$st | ForEach-Object { $code = $_.Substring(0,2); $p = $_.Substring(3).Trim('"'); $top = ($p -split '/')[0]; "$code $top" } | Group-Object | Sort-Object Count -Descending | Select-Object -First 20 | ForEach-Object { Log ("{0,7} {1}" -f $_.Count, $_.Name) }
Log "--- first 15"
$st | Select-Object -First 15 | ForEach-Object { Log $_ }
Log "--- parent repo?"
Log (git -C "c:\Users\wmull\src" rev-parse --show-toplevel 2>&1)
Log (git -C "c:\Users\wmull" rev-parse --show-toplevel 2>&1)
Log "--- check-ignore .venv"
Log (git check-ignore -v .venv/Scripts/python.exe 2>&1)
Log "DONE"
