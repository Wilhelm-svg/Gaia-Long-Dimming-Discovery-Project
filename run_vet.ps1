# Vetting chain for pools that already exist: novelty review -> independent verification (ASAS-SN V3 + WISE).
# Usage: powershell -ExecutionPolicy Bypass -File run_vet.ps1
$py = ".venv\Scripts\python.exe"
$jobs = @(
  @("strat", "results\bright_n40_s1_scored2.parquet", "60", "strat_score"),
  @("rvlow", "results\mm_train_rv_low.parquet", "40", "l_gstd"),
  @("joint", "results\mm_train_joint.parquet", "40", "joint_nov")
)
foreach ($j in $jobs) {
  $name, $src, $n, $col = $j
  & $py -u src\review.py $src $n $col *> "scratch\vet_review_$name.txt"
  $stem = [IO.Path]::GetFileNameWithoutExtension($src) -replace "_scored$", ""
  & $py -u src\verify.py "results\${stem}_candidates.csv" 15 *> "scratch\vet_verify_$name.txt"
  Copy-Item results\verify\summary.csv "results\verify\summary_$name.csv" -ErrorAction SilentlyContinue
  "done $name $(Get-Date)" | Out-File -Append scratch\vet_log.txt
}
"ALL DONE" | Out-File -Append scratch\vet_log.txt
Write-Host "DONE"
