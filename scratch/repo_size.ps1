$root = "c:\Users\wmull\src\Gaia-Long-Dimming-Discovery-Project"
$out = "$root\scratch\_repo_size.txt"
$files = Get-ChildItem $root -Recurse -File -Force | Where-Object { $_.FullName -notmatch '\\(\.git|\.venv|__pycache__|\.pytest_cache)\\' }
"total files: $($files.Count)" | Out-File -Encoding utf8 $out
"total MB: {0:N1}" -f (($files | Measure-Object Length -Sum).Sum / 1MB) | Out-File -Append -Encoding utf8 $out
foreach ($d in @("data", "results", "scratch", "docs", "src", "tests")) {
  $s = ($files | Where-Object { $_.FullName -like "$root\$d\*" } | Measure-Object Length -Sum).Sum / 1MB
  "{0,-8} {1,8:N1} MB" -f $d, $s | Out-File -Append -Encoding utf8 $out
}
"--- files > 20 MB" | Out-File -Append -Encoding utf8 $out
$files | Where-Object { $_.Length -gt 20MB } | ForEach-Object { "{0,8:N1} MB  {1}" -f ($_.Length / 1MB), $_.FullName.Replace($root, "") } | Out-File -Append -Encoding utf8 $out
"--- git user" | Out-File -Append -Encoding utf8 $out
git -C $root config user.name 2>&1 | Out-File -Append -Encoding utf8 $out
git -C $root config user.email 2>&1 | Out-File -Append -Encoding utf8 $out
"DONE" | Out-File -Append -Encoding utf8 $out
