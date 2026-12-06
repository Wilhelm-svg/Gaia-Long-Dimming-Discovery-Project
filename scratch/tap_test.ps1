$o = "scratch\tap_test.txt"; Remove-Item $o -ErrorAction SilentlyContinue
function Q($name, $q) {
  $sw = [Diagnostics.Stopwatch]::StartNew()
  try {
    $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 300 -Uri "https://gea.esac.esa.int/tap-server/tap/sync" -Method Post -Body @{REQUEST="doQuery";LANG="ADQL";FORMAT="csv";QUERY=$q}
    $lines = ($r.Content -split "`n")
    "=== $name : $($lines.Count) lines, $([int]$sw.Elapsed.TotalSeconds)s" | Out-File -Append $o
    $lines | Select-Object -First 4 | Out-File -Append $o
  } catch { "=== $name ERR $($_.Exception.Message) after $([int]$sw.Elapsed.TotalSeconds)s" | Out-File -Append $o }
}
Q "unsup_top5" "SELECT TOP 5 * FROM gaiadr4.vari_unsupervised"
Q "unsup_2000" "SELECT TOP 2000 u.source_id, u.model_name, u.latent_coordinates FROM gaiadr4.vari_unsupervised AS u"
Q "count_unsup_bright" "SELECT model_name, COUNT(*) FROM gaiadr4.vari_unsupervised GROUP BY model_name"
"DONE" | Out-File -Append $o
