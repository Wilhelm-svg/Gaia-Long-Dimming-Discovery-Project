$f = "$PSScriptRoot\fetch.ps1"
$pages = @{
 'release'='https://www.cosmos.esa.int/web/gaia/release';
 'papers'='https://www.cosmos.esa.int/web/gaia/dr4-papers';
 'known'='https://www.cosmos.esa.int/web/gaia/dr4-known-issues';
 'tools'='https://www.cosmos.esa.int/web/gaia/dr4-software-tools';
 'prerelease'='https://www.cosmos.esa.int/web/gaia/dr4-prerelease';
 'dr4main'='https://www.cosmos.esa.int/web/gaia/data-release-4';
 'timeseries'='https://www.cosmos.esa.int/web/gaia/dr4-time-series';
 'varstars'='https://www.cosmos.esa.int/web/gaia/dr4-variable-stars';
 'gsupdate'='https://www.cosmos.esa.int/web/gaia/gaia-source-update';
 'datalabs'='https://www.cosmos.esa.int/web/gaia/dr4-datalabs';
 'aux'='https://www.cosmos.esa.int/web/gaia/dr4-auxiliary-data';
 'events'='https://www.cosmos.esa.int/web/gaia/dr4-events';
 'blackholes'='https://www.cosmos.esa.int/web/gaia/dr4-black-holes';
 'exoplanets'='https://www.cosmos.esa.int/web/gaia/dr4-exoplanets';
 'eventlog'='https://www.cosmos.esa.int/web/gaia/dr4-event-log';
 'dataaccess'='https://www.cosmos.esa.int/web/gaia/data-access';
 'archdoc'='https://gea.esac.esa.int/archive/documentation/';
 'datamodel'='https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/';
 'archive'='https://gea.esac.esa.int/archive/';
 'gaiausers'='https://www.cosmos.esa.int/web/gaia-users/archive';
 'previews'='https://www.cosmos.esa.int/web/gaia/dr4-previews';
 'nsstools'='https://www.cosmos.esa.int/web/gaia/dr4-nss-tools';
}
foreach ($k in $pages.Keys) { & $f $pages[$k] $k }
Write-Host "DONE"
