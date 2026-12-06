$root = "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
$out = "$root\scratch\_commit.txt"
Set-Location $root
function Log($m) { $m | Out-File -Append -Encoding utf8 $out }
"start $(Get-Date -Format s)" | Out-File -Encoding utf8 $out
git config core.autocrlf false 2>&1 | ForEach-Object { Log $_ }

# Commit 1: code, tests, docs, steering and project briefs
git add .gitignore README.md run_day2.ps1 run_vet.ps1 "Gaia Discovery Project.txt" "Machine Learning resources.txt" "Astronomy Theory.txt" .kiro src tests docs 2>&1 | ForEach-Object { Log $_ }
git commit -q -m "Pipeline code, tests, docs and knowledge base (sessions 1-5)" -m "Tracks: fading-alert census (main), all-sky v5 dimming search, SkyMapper/ZTF/WISE verification. Knowledge base docs/kb/00-08, trial log #1-#28, strategy review 2026-12-06c." 2>&1 | ForEach-Object { Log $_ }
Log "commit1 exit $LASTEXITCODE"

# Commit 2: results, cached query data with ADQL provenance, scratch work
git add -A 2>&1 | Select-Object -Last 5 | ForEach-Object { Log $_ }
git commit -q -m "Results, cached archive queries (parquet + ADQL provenance) and scratch analyses" -m "Excluded by .gitignore: .venv, Python caches, arXiv PDFs, DPAC known-issue download." 2>&1 | ForEach-Object { Log $_ }
Log "commit2 exit $LASTEXITCODE"

Log "--- log"
git log --oneline --stat --format="%h %s" 2>&1 | Select-Object -Last 3 | ForEach-Object { Log $_ }
git log --oneline 2>&1 | ForEach-Object { Log $_ }
Log ("tracked files: " + (git ls-files | Measure-Object).Count)
Log "--- status (untracked/modified left over)"
git status --short 2>&1 | Select-Object -First 20 | ForEach-Object { Log $_ }
Log "--- .git size MB"
Log ("{0:N1}" -f ((Get-ChildItem .git -Recurse -File | Measure-Object Length -Sum).Sum / 1MB))
Log "DONE $(Get-Date -Format s)"
