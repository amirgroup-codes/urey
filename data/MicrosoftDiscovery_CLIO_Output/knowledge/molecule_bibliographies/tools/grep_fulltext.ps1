# Pulls open-access full text from Europe PMC and prints sentences matching claim-specific patterns.
param([string]$Pmcid, [string]$Pattern, [int]$Width = 450)
$ErrorActionPreference = 'Stop'
$u = "https://www.ebi.ac.uk/europepmc/webservices/rest/$Pmcid/fullTextXML"
$xml = $null
foreach ($try in 1..3) {
    try { $xml = (Invoke-WebRequest -Uri $u -TimeoutSec 120).Content; break } catch { "attempt $try failed: $($_.Exception.Message)"; Start-Sleep -Seconds 3 }
}
if (-not $xml) { 'NO FULL TEXT'; return }
$text = [System.Net.WebUtility]::HtmlDecode(($xml -replace '<[^>]+>', ' ')) -replace '\s+', ' '
"chars: $($text.Length)"
foreach ($m in [regex]::Matches($text, $Pattern, 'IgnoreCase')) {
    $s = [Math]::Max(0, $m.Index - [int]($Width / 2)); $len = [Math]::Min($Width, $text.Length - $s)
    "...$($text.Substring($s, $len))..."
    '---'
}
