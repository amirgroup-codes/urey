# Looks up each primary reference cited in the Astro protocols in Europe PMC and prints metadata + abstract.
$ErrorActionPreference = 'Stop'
$refs = [ordered]@{
    'Patel2015'      = 'TITLE:"cyanosulfidic protometabolism"'
    'Jarois2024'     = 'AUTH:"Jarois" AND (glycine OR glyoxylate)'
    'Kaur2024'       = 'AUTH:"Kaur H" AND AUTH:"Moran J" AND (nickel OR "amino acids")'
    'MayerMoran2022' = 'AUTH:"Mayer RJ" AND AUTH:"Moran J"'
    'Shen1990'       = 'TITLE:"prebiotic synthesis of histidine"'
    'Shen1987'       = 'TITLE:"imidazole-4-acetaldehyde"'
    'Ito2006'        = 'AUTH:"Ito" AND histidine AND (thermal OR hydrothermal OR decomposition)'
    'Miller1953'     = 'AUTH:"Miller SL" AND TITLE:"production of amino acids under possible primitive earth"'
    'Miller1955'     = 'AUTH:"Miller SL" AND PUB_YEAR:1955'
    'Miller1957'     = 'AUTH:"Miller SL" AND PUB_YEAR:1957'
    'Johnson2008'    = 'TITLE:"Miller volcanic spark discharge experiment"'
    'Trail2011'      = 'TITLE:"oxidation state of Hadean magmas"'
    'SerineThioP'    = '(thiophosphate) AND (serine OR glycolonitrile OR aminonitrile) AND (prebiotic)'
    'Lowe1963'       = 'AUTH:"Lowe CU" AND PUB_YEAR:1963'
    'Thanassi1975'   = 'AUTH:"Thanassi" AND (aminomalononitrile OR aminomalonic)'
    'Kuroda2020'     = 'AUTH:"Kuroda" AND (aminomalononitrile OR threonine) AND prebiotic'
    'TonerCatling'   = 'AUTH:"Toner JD" AND AUTH:"Catling DC"'
    'Ranjan2018'     = 'AUTH:"Ranjan S" AND (sulfidic OR sulfite OR bisulfide) AND PUB_YEAR:[2017 TO 2019]'
    'RanjanSasselov' = 'AUTH:"Ranjan S" AND AUTH:"Sasselov DD"'
}
foreach ($k in $refs.Keys) {
    $u = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=6&query=' + [uri]::EscapeDataString($refs[$k])
    $r = Invoke-RestMethod -Uri $u -TimeoutSec 120
    "########## $k  (hits: $($r.hitCount))"
    foreach ($x in @($r.resultList.result)) {
        $abs = if ($x.abstractText) { ($x.abstractText -replace '<[^>]+>', '' -replace '\s+', ' ') } else { '(no abstract)' }
        "- $($x.authorString) ($($x.pubYear)) $($x.title) | $($x.journalInfo.journal.isoabbreviation) $($x.journalInfo.volume):$($x.pageInfo) | doi:$($x.doi) | pmcid:$($x.pmcid) | OA:$($x.isOpenAccess)"
        "  ABS: $($abs.Substring(0, [Math]::Min(1200, $abs.Length)))"
    }
}
