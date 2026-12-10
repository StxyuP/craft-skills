# Install craft-skills into a Hermes Agent skills directory (Windows PowerShell).
#
# Usage:
#   .\scripts\install.ps1                    # link, repoint, or back up and link
#   .\scripts\install.ps1 -DryRun            # print the plan, change nothing
#   .\scripts\install.ps1 -Uninstall         # remove our junctions, restore backups
#   .\scripts\install.ps1 -SkillsDir <path>  # non-default skills directory
#
# Junctions are created with New-Item -ItemType Junction. Removing a directory
# junction with Remove-Item -Recurse deletes the *target* directory's contents,
# so this script only ever calls [System.IO.Directory]::Delete on a link.

param(
    [string]$SkillsDir = "$HOME\AppData\Local\hermes\skills",
    [switch]$DryRun,
    [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$names = @("code-craft", "deck-craft", "visual-craft", "writing-craft")
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"

function Get-LinkTarget([string]$Path) {
    # Absolute target of a junction or symlink, or $null when not a link.
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $item) { return $null }
    if (-not ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) { return $null }
    $hasTarget = $item.PSObject.Properties.Name -contains "Target"
    if ($hasTarget -and $item.Target) {
        $t = @($item.Target)[0]
        if (-not [System.IO.Path]::IsPathRooted($t)) { $t = Join-Path (Split-Path -Parent $Path) $t }
        return [System.IO.Path]::GetFullPath($t).TrimEnd('\')
    }
    # Windows PowerShell 5.1 has no .Target property; read the reparse point instead.
    $raw = & fsutil reparsepoint query "$Path" 2>$null | Out-String
    if ($raw -match '\\\?\?\\([A-Za-z]:\\[^\r\n]+)') { return $Matches[1].Trim().TrimEnd('\') }
    return $null
}

function Test-IsLink([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $item) { return $false }
    return [bool]($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
}

function Remove-Link([string]$Path) {
    [System.IO.Directory]::Delete($Path, $false)
}

if (-not (Test-Path -LiteralPath $SkillsDir)) { throw "Skills directory not found: $SkillsDir" }

$failed = 0
foreach ($name in $names) {
    $target = [System.IO.Path]::GetFullPath((Join-Path $repo "skills\$name")).TrimEnd('\')
    $link = Join-Path $SkillsDir $name
    $exists = Test-Path -LiteralPath $link
    $isLink = Test-IsLink $link

    if ($Uninstall) {
        if (-not $exists) { Write-Host "skip    $name (not installed)"; continue }
        if (-not $isLink) { Write-Host "keep    $name (real directory, not ours)"; continue }
        if ($DryRun) { Write-Host "would remove link $name"; continue }
        Remove-Link $link
        $backups = @(Get-ChildItem -LiteralPath $SkillsDir -Filter "_backup_$name-*" -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending)
        if ($backups.Count -gt 0) {
            Move-Item -LiteralPath $backups[0].FullName -Destination $link
            Write-Host "restore $name <- $($backups[0].Name)"
        } else {
            Write-Host "remove  $name"
        }
        continue
    }

    if (-not (Test-Path -LiteralPath $target)) {
        Write-Host "error   $name (missing in repo: $target)"
        $failed++
        continue
    }

    if ($isLink) {
        $current = Get-LinkTarget $link
        if ($current -eq $target) { Write-Host "ok      $name (already linked)"; continue }
        if ($DryRun) { Write-Host "would repoint $name ($current -> $target)"; continue }
        Remove-Link $link
        Write-Host "repoint $name (was $current)"
    } elseif ($exists) {
        $backup = Join-Path $SkillsDir "_backup_$name-$stamp"
        if ($DryRun) {
            Write-Host "would back up $name -> $backup, then link"
            continue
        }
        Move-Item -LiteralPath $link -Destination $backup
        Write-Host "backup  $name -> $backup"
    }

    if ($DryRun) { Write-Host "would link $name -> $target"; continue }

    New-Item -ItemType Junction -Path $link -Target $target | Out-Null
    $check = Get-LinkTarget $link
    if ($check -ne $target) {
        Write-Host "error   $name (link resolves to $check, expected $target)"
        $failed++
        continue
    }
    Write-Host "link    $name -> $target"
}

if ($failed -gt 0) {
    Write-Host "$failed skill(s) failed"
    exit 1
}
Write-Host "Done."
exit 0
