Set-Location "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
$py = ".venv\Scripts\python.exe"
& $py -m pytest tests -q *> scratch\pytest_s6b.txt
if ($LASTEXITCODE -ne 0) { "TESTS FAILED" | Out-File scratch\census_post.txt; exit 1 }
& $py -u src\alert_census.py dr4 *> scratch\census_dr4_rerun.txt
& $py -u src\alert_census.py post *> scratch\census_post.txt
& $py -u src\shortlist.py post *> scratch\shortlist_post.txt
"ALL DONE" | Out-File -Append scratch\shortlist_post.txt
