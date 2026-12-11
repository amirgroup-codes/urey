# Prints the task-specific parts of a prompt (sections 2, 4, 5, 6), skipping the boilerplate and the InChI table.
param([string[]]$Molecules, [string]$Dir = (Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'task_prompts'))
foreach ($m in $Molecules) {
    $t = Get-Content (Join-Path $Dir "$m.md") -Raw
    "################ $m"
    foreach ($sec in '## 2\.', '## 4\.', '## 5\.', '## 6\.') {
        $mt = [regex]::Match($t, "(?s)($sec.*?)(?=\n## \d\.|\n---\s*\n<sub>|\z)")
        if ($mt.Success) { ($mt.Groups[1].Value -replace '- \*\*RDKit balance check:\*\*[^\n]*\n', '' -replace '(?m)^- \*\*(Inputs|Outputs):\*\*[^\n]*\n', '') }
    }
}
