# Looks up the primary references cited in the 11 new Astro prompts (Europe PMC first, Crossref as fallback).
$ErrorActionPreference = 'Stop'
$refs = [ordered]@{
    'Kitadai2019'        = @{ E = 'AUTH:"Kitadai N" AND TITLE:"protometabolism"'; C = 'Kitadai 2019 Metals likely promoted protometabolism in early ocean alkaline hydrothermal systems' }
    'HuberW2003'         = @{ E = 'AUTH:"Huber C" AND TITLE:"reductive amination revisited"'; C = 'Huber Wachtershauser 2003 Primordial reductive amination revisited Tetrahedron Letters' }
    'Keefe1995'          = @{ E = 'AUTH:"Keefe AD" AND AUTH:"Miller SL" AND PUB_YEAR:1995'; C = 'Keefe Miller McDonald Bada 1995 prebiotic synthesis of amino acids and RNA bases from CO2 using FeS/H2S' }
    'Aubrey2009'         = @{ E = 'AUTH:"Aubrey AD" AND AUTH:"Bada JL" AND PUB_YEAR:2009'; C = 'Aubrey Cleaves Bada 2009 role of submarine hydrothermal systems in the synthesis of amino acids' }
    'Hennet1992'         = @{ E = 'AUTH:"Hennet RJ" AND PUB_YEAR:1992'; C = 'Hennet Holm Engel 1992 Abiotic synthesis of amino acids under hydrothermal conditions Naturwissenschaften' }
    'CriadoReyes2021'    = @{ E = 'AUTH:"Criado-Reyes J"'; C = 'Criado-Reyes 2021 role of borosilicate glass in Miller-Urey experiment' }
    'Jiang2014'          = @{ E = 'AUTH:"Cordova A" AND AUTH:"Jiang" AND PUB_YEAR:2014 AND (discharge OR "Miller")'; C = 'Jiang Dziedzic Cordova 2014 Scientific Reports Miller electrical discharge amino acids LC-MS/MS' }
    'Hashimoto2007'      = @{ E = 'AUTH:"Hashimoto GL" AND PUB_YEAR:2007'; C = 'Hashimoto Abe Sugita 2007 primordial atmosphere impact degassing reducing Journal of Geophysical Research Planets' }
    'Sanchez1966'        = @{ E = 'AUTH:"Sanchez RA" AND AUTH:"Orgel LE" AND PUB_YEAR:1966'; C = 'Sanchez Ferris Orgel 1966 Cyanoacetylene in prebiotic synthesis Science' }
    'Lemmon1970'         = @{ E = 'AUTH:"Lemmon RM" AND PUB_YEAR:1970'; C = 'Lemmon 1970 Chemical evolution Chemical Reviews' }
    'Glavin2024'         = @{ E = 'AUTH:"Glavin DP" AND PUB_YEAR:2024 AND (asparagine OR Murchison)'; C = 'Glavin 2024 asparagine Murchison meteorite Meteoritics Planetary Science' }
    'FernandezGarcia2017'= @{ E = 'AUTH:"Fernandez-Garcia C" AND PUB_YEAR:2017'; C = 'Fernandez-Garcia 2017 prebiotic acrolein glutamate' }
    'VanTrump1972'       = @{ E = 'AUTH:"Van Trump JE" AND AUTH:"Miller SL"'; C = 'Van Trump Miller 1972 Prebiotic synthesis of methionine Science' }
    'Parker2011'         = @{ E = 'AUTH:"Parker ET" AND PUB_YEAR:2011 AND (methionine OR sulfur)'; C = 'Parker Cleaves 2011 Prebiotic synthesis of methionine and other sulfur-containing organic compounds 1958 Stanley Miller experiment' }
    'BargerCoyne1928'    = @{ E = 'AUTH:"Barger G" AND PUB_YEAR:1928'; C = 'Barger Coyne 1928 The amino-acid methionine; constitution and synthesis Biochemical Journal' }
    'BargerWeich1931'    = @{ E = 'AUTH:"Barger G" AND AUTH:"Weichselbaum TE"'; C = 'Barger Weichselbaum 1931 synthesis of methionine Biochemical Journal' }
}
foreach ($k in $refs.Keys) {
    $u = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=4&query=' + [uri]::EscapeDataString($refs[$k].E)
    $r = Invoke-RestMethod -Uri $u -TimeoutSec 120
    "########## $k  (Europe PMC hits: $($r.hitCount))"
    foreach ($x in @($r.resultList.result)) {
        $abs = if ($x.abstractText) { ($x.abstractText -replace '<[^>]+>', '' -replace '\s+', ' ') } else { '(no abstract)' }
        "- EPMC: $($x.authorString) ($($x.pubYear)) $($x.title) | $($x.journalInfo.journal.isoabbreviation) $($x.journalInfo.volume):$($x.pageInfo) | doi:$($x.doi) | pmcid:$($x.pmcid) | OA:$($x.isOpenAccess)"
        "  ABS: $($abs.Substring(0, [Math]::Min(1500, $abs.Length)))"
    }
    if ($r.hitCount -eq 0 -or $refs[$k].ForceCrossref) {
        Start-Sleep -Seconds 2
        $cu = 'https://api.crossref.org/works?rows=3&mailto=astro-check@example.org&select=DOI,title,author,container-title,issued,volume,page&query.bibliographic=' + [uri]::EscapeDataString($refs[$k].C)
        try {
            $c = Invoke-RestMethod -Uri $cu -TimeoutSec 60
            foreach ($it in $c.message.items) {
                $au = ($it.author | Select-Object -First 4 | ForEach-Object { $_.family }) -join ', '
                "- XREF: $au ($($it.issued.'date-parts'[0][0])) $($it.title[0]) | $($it.'container-title'[0]) $($it.volume):$($it.page) | doi:$($it.DOI)"
            }
        } catch { "- XREF ERROR: $($_.Exception.Message)" }
    }
}
