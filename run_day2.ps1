# Day-2 pipeline: waits for the data pulls, then score -> select -> novelty review -> independent verification.
# Every step logs to scratch\day2_*.txt. Run: powershell -ExecutionPolicy Bypass -File run_day2.ps1
$py = ".venv\Scripts\python.exe"
function WaitFor($f) { while (-not (Select-String -Path $f -Pattern 'EXIT' -Quiet -ErrorAction SilentlyContinue)) { Start-Sleep -Seconds 30 }; Write-Host "DONE waiting for $f" }
function Step($name, $argsList) { "=== $name $(Get-Date)" | Out-File -Append scratch\day2_log.txt; & $py -u @argsList *> "scratch\day2_$name.txt"; "=== end $name $(Get-Date)" | Out-File -Append scratch\day2_log.txt }

# Track B: dimming v3
WaitFor "scratch\dimming3.txt"
$dim = Get-ChildItem data\dimming3_n80_s1_*.parquet | Select-Object -First 1
Step "dim_select" @("src\dim_select.py", $dim.FullName, "60")
Step "dim_review" @("src\review.py", "data\dimming_review_pool.parquet", "60", "g_range")

# Track A+: multimodal (train seed 1, holdout seed 2)
WaitFor "scratch\mm_s2.txt"
Step "score_mm" @("src\score_mm.py", "data\mm_bright_n40_s1.parquet", "data\mm_bright_n20_s2.parquet")
foreach ($p in "rv_high", "rv_low", "astro_high", "joint") {
  Step "mm_review_$p" @("src\review.py", "results\mm_pool_$p.parquet", "40", $(if ($p -eq "rv_low") { "l_gstd" } elseif ($p -eq "astro_high") { "astro_resid" } elseif ($p -eq "joint") { "joint_nov" } else { "rv_resid" }))
}

# Independent verification (ASAS-SN, NEOWISE, AllWISE, Gaia DataLink if up) of uncatalogued candidates
Step "verify_dim" @("src\verify.py", "results\dimming_review_pool_candidates.csv", "15")
foreach ($p in "rv_high", "astro_high", "joint") { Step "verify_mm_$p" @("src\verify.py", "results\mm_pool_${p}_candidates.csv", "8") }
"ALL DONE $(Get-Date)" | Out-File -Append scratch\day2_log.txt
Write-Host "DONE"
