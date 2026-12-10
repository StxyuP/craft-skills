# Install craft-skills into a Hermes Agent skills directory (Windows PowerShell).
# Usage: .\scripts\install.ps1 [-SkillsDir "$HOME\AppData\Local\hermes\skills"]

param(
    [string]$SkillsDir = "$HOME\AppData\Local\hermes\skills"
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$names = @("code-craft", "deck-craft", "visual-craft", "writing-craft")

if (-not (Test-Path $SkillsDir)) {
    throw "Skills directory not found: $SkillsDir"
}

foreach ($name in $names) {
    $target = Join-Path $repo "skills\$name"
    $link = Join-Path $SkillsDir $name
    if (-not (Test-Path $target)) {
        throw "Missing skill in repo: $target"
    }
    if (Test-Path $link) {
        $item = Get-Item $link -Force
        if ($item.LinkType) {
            Write-Host "skip  $name (already a link)"
            continue
        }
        $backup = Join-Path $SkillsDir "_backup_$name"
        Write-Host "backup $name -> $backup"
        Move-Item $link $backup
    }
    New-Item -ItemType Junction -Path $link -Target $target | Out-Null
    Write-Host "link  $name -> $target"
}

Write-Host "Done. Restart the agent session or wait for the skill catalog to refresh."
