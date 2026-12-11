# Builds per-molecule bibliographies from live literature-database searches (Europe PMC + OpenAlex).
# Every entry is written from database metadata (authors, title, venue, year, DOI); nothing is typed by hand.
# Records are kept only if their title/abstract mention the molecule AND an origin-of-life context term,
# and do not look like nutrition/"dietary prebiotic" or plant abiotic-stress papers.
param(
    [string]$OutDir = (Split-Path $PSScriptRoot -Parent),
    [int]$Target = 100,
    [int]$OpenAlexMax = 600,
    [string[]]$Only
)

$ErrorActionPreference = 'Stop'

$ctxPhrases = @('prebiotic chemistry', 'prebiotic synthesis', 'prebiotic conditions', 'prebiotic formation', 'prebiotic earth',
    'prebiotically', 'plausible prebiotic', 'prebiotic peptide', 'prebiotic amino acid', 'origin of life', 'origins of life',
    'early earth', 'primitive earth', 'hadean', 'meteorite', 'meteorites', 'carbonaceous chondrite', 'murchison',
    'spark discharge', 'electric discharge', 'miller-urey', 'abiotic synthesis', 'abiotic formation', 'abiotically',
    'interstellar', 'protometabolism', 'astrobiology', 'cometary')
$ctxRegex = '(?i)(' + (($ctxPhrases | ForEach-Object { [regex]::Escape($_) }) -join '|') + ')'
# Biomedical / nutrition / plant-physiology vocabulary that produced false positives in spot checks
# (e.g. "comet assay", "serine/threonine kinase", "dietary prebiotic", "abiotic stress").
$excludeRegex = '(?i)\b(gut|microbiota|microbiome|probiotics?|synbiotics?|dietary|fecal|faecal|inulin|oligosaccharides?|polysaccharides?|abiotic stress|drought|salinity stress|caries|yogh?urt|broilers?|piglets?|weaned|livestock|dairy cows?|colitis|obesity|comet assay|DNA damage|genotoxic\w*|cancer|tumou?r\w*|carcinoma|leukemia|apoptosis|kinases?|patients?|clinical|mice|murine|rats?|toxicity|inhibitors?|drug)\b'
$synthRegex = '(?i)synthes|formation|\bform(ed|s)?\b|pathway|route|yield|abiotic|prebiotic|plausib'

$molecules = [ordered]@{
    arginine  = @{ Label = 'Arginine';  Terms = @('arginine') }
    glutamate = @{ Label = 'Glutamate'; Terms = @('glutamate', 'glutamic acid') }
    glycine   = @{ Label = 'Glycine';   Terms = @('glycine') }
    histidine = @{ Label = 'Histidine'; Terms = @('histidine') }
    alanine   = @{ Label = 'L-Alanine'; Terms = @('alanine') }
    proline   = @{ Label = 'L-Proline'; Terms = @('proline') }
    serine    = @{ Label = 'Serine';    Terms = @('serine') }
    threonine = @{ Label = 'Threonine'; Terms = @('threonine') }
    valine    = @{ Label = 'Valine';    Terms = @('valine') }
    asparagine    = @{ Label = 'Asparagine';    Terms = @('asparagine') }
    aspartate     = @{ Label = 'Aspartate';     Terms = @('aspartate', 'aspartic acid') }
    cysteine      = @{ Label = 'Cysteine';      Terms = @('cysteine') }
    glutamine     = @{ Label = 'Glutamine';     Terms = @('glutamine') }
    isoleucine    = @{ Label = 'Isoleucine';    Terms = @('isoleucine') }
    leucine       = @{ Label = 'Leucine';       Terms = @('leucine') }
    lysine        = @{ Label = 'Lysine';        Terms = @('lysine') }
    methionine    = @{ Label = 'Methionine';    Terms = @('methionine') }
    phenylalanine = @{ Label = 'Phenylalanine'; Terms = @('phenylalanine') }
    tryptophan    = @{ Label = 'Tryptophan';    Terms = @('tryptophan') }
    tyrosine      = @{ Label = 'Tyrosine';      Terms = @('tyrosine') }
}

function Clean([string]$s) {
    if (-not $s) { return '' }
    $s = [System.Net.WebUtility]::HtmlDecode([System.Net.WebUtility]::HtmlDecode($s))
    return (($s -replace '<[^>]+>', '') -replace '\s+', ' ').Trim()
}

function Get-OpenAlexAbstract($inv) {
    if (-not $inv) { return '' }
    $words = @{}
    foreach ($k in $inv.Keys) { foreach ($pos in $inv[$k]) { $words[[int]$pos] = $k } }
    return (($words.Keys | Sort-Object | ForEach-Object { $words[$_] }) -join ' ')
}

function Search-OpenAlex([string[]]$terms) {
    # Notes from debugging:
    # - The filter form (title_and_abstract.search) returns 0 for boolean queries; the `search` parameter works.
    # - Abstract inverted indexes contain keys differing only by case, so responses must be parsed with -AsHashtable
    #   (otherwise Invoke-RestMethod silently returns a raw string and the result count reads as 0).
    # - Queries with more than 5 boolean operators are throttled, so the context list is kept short and requests are spaced.
    # - Without an API key, cursor paging is refused, so one first page (<=200 records) is taken per narrower query.
    # Relevance is enforced afterwards by the local title/abstract screen.
    $molQ = ($terms | ForEach-Object { "`"$_`"" }) -join ' OR '
    $ctxQueries = @('"origin of life"', 'prebiotic', 'meteorite')
    $out = @(); $total = 0; $queries = @()
    foreach ($cq in $ctxQueries) {
        $search = "($molQ) AND $cq"
        $queries += $search
        $u = 'https://api.openalex.org/works?search=' + [uri]::EscapeDataString($search) +
            '&per-page=200&select=id,doi,display_name,publication_year,cited_by_count,primary_location,authorships,abstract_inverted_index,type'
        $resp = Invoke-WebRequest -Uri $u -TimeoutSec 120
        $r = $resp.Content | ConvertFrom-Json -AsHashtable
        $total += [int]$r['meta']['count']
        foreach ($w in $r['results']) {
            $authors = @($w['authorships'] | ForEach-Object { $_['author']['display_name'] }) | Where-Object { $_ }
            $loc = $w['primary_location']
            $venue = if ($loc -and $loc['source']) { $loc['source']['display_name'] } else { '' }
            $out += [pscustomobject]@{
                Source = 'OpenAlex'; Title = (Clean $w['display_name']); Abstract = (Get-OpenAlexAbstract $w['abstract_inverted_index'])
                Year = $w['publication_year']; Doi = $(if ($w['doi']) { $w['doi'] -replace '^https?://doi.org/', '' } else { '' })
                Venue = (Clean $venue); Authors = $authors; Cites = [int]$w['cited_by_count']
                Link = $w['id']; Type = $w['type']
            }
        }
        Start-Sleep -Milliseconds 300
    }
    return @{ Total = $total; Records = $out; Query = "OpenAlex search (first 200 each): $($queries -join ' | ')" }
}

function Search-EuropePmc([string[]]$terms) {
    $molQ = ($terms | ForEach-Object { "TITLE:`"$_`" OR ABSTRACT:`"$_`"" }) -join ' OR '
    $ctxQ = ($ctxPhrases | ForEach-Object { "TITLE:`"$_`" OR ABSTRACT:`"$_`"" }) -join ' OR '
    $query = "($molQ) AND ($ctxQ) AND NOT SRC:PAT"
    $out = @(); $cursor = '*'; $total = 0
    while ($true) {
        $u = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=1000&cursorMark=' +
            [uri]::EscapeDataString($cursor) + '&query=' + [uri]::EscapeDataString($query)
        $r = Invoke-RestMethod -Uri $u -TimeoutSec 180
        $total = [int]$r.hitCount
        foreach ($x in @($r.resultList.result)) {
            $authors = @($x.authorList.author | ForEach-Object { if ($_.fullName) { $_.fullName } else { $_.collectiveName } }) | Where-Object { $_ }
            $venue = if ($x.journalInfo.journal.title) { $x.journalInfo.journal.title } elseif ($x.bookOrReportDetails.publisher) { $x.bookOrReportDetails.publisher } else { '' }
            $out += [pscustomobject]@{
                Source = 'Europe PMC'; Title = (Clean $x.title); Abstract = (Clean $x.abstractText); Year = $x.pubYear
                Doi = $(if ($x.doi) { $x.doi } else { '' }); Venue = (Clean $venue); Authors = $authors; Cites = [int]$x.citedByCount
                Link = $(if ($x.pmid) { "https://europepmc.org/article/MED/$($x.pmid)" } else { "https://europepmc.org/article/$($x.source)/$($x.id)" }); Type = $x.pubType
            }
        }
        if (-not $r.nextCursorMark -or $r.nextCursorMark -eq $cursor -or @($r.resultList.result).Count -eq 0) { break }
        $cursor = $r.nextCursorMark
    }
    return @{ Total = $total; Records = $out; Query = "Europe PMC: $query" }
}

function Format-Authors($a) {
    $a = @($a)
    if ($a.Count -eq 0) { return 'Anonymous' }
    if ($a.Count -gt 3) { return (($a[0..2]) -join ', ') + ', et al.' }
    return ($a -join ', ')
}

$summary = @()
foreach ($key in $molecules.Keys) {
    if ($Only -and $Only -notcontains $key) { continue }
    $m = $molecules[$key]
    $molRegex = '(?i)\b(' + (($m.Terms | ForEach-Object { [regex]::Escape($_) }) -join '|') + ')\b'
    $cacheDir = Join-Path $PSScriptRoot 'cache'
    New-Item -ItemType Directory -Force -Path $cacheDir | Out-Null
    $cacheFile = Join-Path $cacheDir "$key.json"
    if (Test-Path $cacheFile) {
        $cached = Get-Content $cacheFile -Raw | ConvertFrom-Json
        $oa = @{ Total = $cached.OaTotal; Records = @($cached.Oa) }
        $ep = @{ Total = $cached.EpTotal; Records = @($cached.Ep) }
    } else {
        $oa = Search-OpenAlex $m.Terms
        $ep = Search-EuropePmc $m.Terms
        [pscustomobject]@{ Retrieved = (Get-Date -Format 'yyyy-MM-dd'); OaQuery = $oa.Query; EpQuery = $ep.Query; OaTotal = $oa.Total; EpTotal = $ep.Total; Oa = $oa.Records; Ep = $ep.Records } |
            ConvertTo-Json -Depth 6 | Set-Content -Path $cacheFile -Encoding utf8
    }

    $merged = @{}; $order = New-Object System.Collections.Generic.List[string]
    foreach ($rec in @($oa.Records) + @($ep.Records)) {
        if (-not $rec.Title) { continue }
        $tkey = ($rec.Title.ToLower() -replace '[^a-z0-9]', '')
        $k = if ($rec.Doi) { $rec.Doi.ToLower() } else { $tkey }
        $existing = $null
        if ($merged.ContainsKey($k)) { $existing = $merged[$k] } elseif ($merged.ContainsKey("t:$tkey")) { $existing = $merged["t:$tkey"] }
        if ($existing) {
            if (-not $existing.Abstract -and $rec.Abstract) { $existing.Abstract = $rec.Abstract }
            if ($existing.Sources -notcontains $rec.Source) { $existing.Sources += $rec.Source }
            if ($rec.Cites -gt $existing.Cites) { $existing.Cites = $rec.Cites }
            continue
        }
        $entry = [pscustomobject]@{ Title = $rec.Title; Abstract = $rec.Abstract; Year = $rec.Year; Doi = $rec.Doi; Venue = $rec.Venue
            Authors = $rec.Authors; Cites = $rec.Cites; Link = $rec.Link; Sources = @($rec.Source); Type = $rec.Type }
        $merged[$k] = $entry; $merged["t:$tkey"] = $entry; $order.Add($k)
    }
    $unique = @($order | ForEach-Object { $merged[$_] })

    $kept = @(); $dropMol = 0; $dropCtx = 0; $dropExcl = 0; $dropType = 0
    foreach ($e in $unique) {
        $text = "$($e.Title) $($e.Abstract)"
        if ($e.Type -match '(?i)paratext|erratum|retraction|peer-review') { $dropType++; continue }
        if ($text -notmatch $molRegex) { $dropMol++; continue }
        if ($text -notmatch $ctxRegex) { $dropCtx++; continue }
        if ($text -match $excludeRegex) { $dropExcl++; continue }
        $score = 0
        if ($e.Title -match $molRegex) { $score += 4 }
        if ($e.Title -match $ctxRegex) { $score += 2 }
        if ($e.Title -match $synthRegex) { $score += 1 }
        $kept += [pscustomobject]@{ E = $e; Score = $score }
    }
    $chosen = @($kept | Sort-Object @{ Expression = 'Score'; Descending = $true }, @{ Expression = { $_.E.Cites }; Descending = $true } | Select-Object -First $Target)

    $lines = @()
    $lines += "# $($m.Label): literature retrieved by live database search"
    $lines += ''
    $lines += "- Retrieved: $(Get-Date -Format 'yyyy-MM-dd') by [tools/build_bibliographies.ps1](tools/build_bibliographies.ps1); raw search results are cached in [tools/cache/$key.json](tools/cache/$key.json)."
    $lines += "- Databases: OpenAlex ($($oa.Total) matches, $(@($oa.Records).Count) retrieved) and Europe PMC ($($ep.Total) matches, $(@($ep.Records).Count) retrieved)."
    $lines += "- Unique records after merging by DOI/title: $($unique.Count)."
    $lines += "- Removed by title/abstract screening: $dropMol without the molecule name, $dropCtx without an origin-of-life term, $dropExcl nutrition/plant-stress papers, $dropType non-article records."
    $lines += "- Records passing screening: $($kept.Count). Listed: $($chosen.Count)$(if ($kept.Count -lt $Target) { " (fewer than $Target relevant records exist under this screen)" })."
    $lines += '- Order: title mentions the molecule, then title mentions an origin-of-life term, then citation count.'
    $lines += '- Inclusion means the title/abstract matched the screen. It does not mean the paper supports a specific step in the protocol; claims used in the protocol are checked in its "Source review" section.'
    $lines += ''
    $n = 0
    foreach ($c in $chosen) {
        $n++; $e = $c.E
        $id = if ($e.Doi) { "https://doi.org/$($e.Doi)" } else { $e.Link }
        $venue = if ($e.Venue) { " *$($e.Venue)*." } else { '' }
        $lines += "$n. $(Format-Authors $e.Authors) ($($e.Year)). $($e.Title).$venue $id"
    }
    $file = Join-Path $OutDir "$($key)_sources.md"
    Set-Content -Path $file -Value $lines -Encoding utf8
    $summary += [pscustomobject]@{ Molecule = $m.Label; OpenAlex = $oa.Total; EuropePMC = $ep.Total; Unique = $unique.Count; Passed = $kept.Count; Listed = $chosen.Count
        TitleHasMolecule = @($kept | Where-Object { $_.Score -ge 4 }).Count }
}
$summary | Format-Table -AutoSize | Out-String -Width 200
