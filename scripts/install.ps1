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

function Clear-Stale([string]$Path) {
    # Clear a staging name left by an interrupted run. Directory::Delete never
    # recurses, so a reparse point goes without touching its target and a real
    # directory survives unless it is empty.
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $item) { return }
    if ($item.PSIsContainer) {
        [System.IO.Directory]::Delete($Path, $false)   # throws when non-empty: caller handles
    } else {
        [System.IO.File]::Delete($Path)
    }
}

function New-LinkAtomically([string]$Target, [string]$Link) {
    # Park the old name beside the destination instead of deleting it, so a failed
    # swap can rename it back: there is never a moment when the name is empty and
    # nothing to return to.
    $tmp = "$Link.craft-new"
    $parked = "$Link.craft-old"

    # A real directory is the caller's to back up: parking it here would leave the
    # name empty on failure and make the rollback ambiguous.
    if ((Test-Path -LiteralPath $Link) -and -not (Test-IsLink $Link)) { return $false }

    try { Clear-Stale $tmp } catch { return $false }
    try {
        New-Item -ItemType Junction -Path $tmp -Target $Target -ErrorAction Stop | Out-Null
    } catch {
        return $false
    }
    if ((Get-LinkTarget $tmp) -ne $Target) { Remove-Link $tmp; return $false }

    $parkedOk = $false
    if (Test-IsLink $Link) {
        try { Clear-Stale $parked } catch { }
        try { [System.IO.Directory]::Move($Link, $parked) } catch { Remove-Link $tmp; return $false }
        $parkedOk = $true
    }

    try {
        [System.IO.Directory]::Move($tmp, $Link)
    } catch {
        Remove-Link $tmp
        if ($parkedOk) { try { [System.IO.Directory]::Move($parked, $Link) } catch { } }
        return $false
    }
    if ($parkedOk) { Remove-Link $parked }
    return $true
}

$manifest = Join-Path $SkillsDir "_craft-skills-install.tsv"

# Ownership is two independent signals: the link resolves inside this repo, or the
# manifest records this link pointing at this target. Uninstall removes a link only
# when one of them holds, so a code-craft owned by another system survives.
function Test-OwnedByRepo([string]$Target) {
    if (-not $Target) { return $false }
    $t = $Target.TrimEnd('\')
    return ($t -eq $repo -or $t.StartsWith($repo + '\'))
}

function Get-ManifestField([string]$Name, [int]$Field) {
    if (-not (Test-Path -LiteralPath $manifest)) { return "" }
    $row = Get-Content -LiteralPath $manifest -Encoding UTF8 |
        Where-Object { $_ -notmatch '^#' -and $_.Split("`t")[0] -eq $Name } |
        Select-Object -Last 1
    if (-not $row) { return "" }
    $cells = $row.Split("`t")
    if ($cells.Count -lt $Field) { return "" }
    return $cells[$Field - 1]
}

function Write-ManifestLines([string[]]$Lines) {
    # PowerShell 5.1 `Set-Content -Encoding UTF8` writes a BOM, which bash's awk then
    # reads as part of the first field. Write UTF-8 without a BOM from .NET instead.
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllLines($manifest, $Lines, $utf8)
}

function Set-ManifestRow([string]$Name, [string]$Link, [string]$Target, [string]$Previous) {
    $rows = @()
    if (Test-Path -LiteralPath $manifest) {
        $rows = @(Get-Content -LiteralPath $manifest -Encoding UTF8 |
            Where-Object { $_ -notmatch '^#' -and $_.Split("`t")[0] -ne $Name })
    }
    $rows += "$Name`t$Link`t$Target`t$Previous`t$stamp"
    Write-ManifestLines (@("# craft-skills install manifest v1") + @($rows | Sort-Object))
}

function Remove-ManifestRow([string]$Name) {
    if (-not (Test-Path -LiteralPath $manifest)) { return }
    $rows = @(Get-Content -LiteralPath $manifest -Encoding UTF8 |
        Where-Object { $_ -notmatch '^#' -and $_.Split("`t")[0] -ne $Name })
    Write-ManifestLines (@("# craft-skills install manifest v1") + @($rows | Sort-Object))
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
        $current = Get-LinkTarget $link
        $recorded = Get-ManifestField $name 3
        if (-not (Test-OwnedByRepo $current) -and $recorded -ne $current) {
            Write-Host "keep    $name (link points elsewhere: $current)"
            continue
        }
        if ($DryRun) { Write-Host "would remove link $name ($current)"; continue }
        $previous = Get-ManifestField $name 4
        if ($previous) {
            if (Test-Path -LiteralPath $previous) {
                if (-not (New-LinkAtomically $previous $link)) {
                    Write-Host "error   $name (cannot restore $previous; left as $current)"
                    $failed++
                    continue
                }
                Remove-ManifestRow $name
                Write-Host "restore $name <- $previous (target before install)"
                continue
            }
            # A junction cannot point at a missing target, so the previous state
            # cannot be reproduced here. Say so instead of silently dropping it.
            if ($DryRun) { Write-Host "would remove link $name (previous target $previous is gone; cannot restore a junction)"; continue }
            Remove-Link $link
            Remove-ManifestRow $name
            Write-Host "remove  $name (previous target $previous is gone; a junction cannot dangle)"
            continue
        }
        Remove-Link $link
        Remove-ManifestRow $name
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

    $previous = ""
    $backedUp = ""
    # A run interrupted between parking and swapping leaves the name empty and the
    # old link beside it: put it back before deciding anything.
    if ((Test-IsLink "$link.craft-old") -and -not (Test-Path -LiteralPath $link) -and -not (Test-IsLink $link)) {
        try { [System.IO.Directory]::Move("$link.craft-old", $link) } catch { }
    }

    if ($isLink) {
        $current = Get-LinkTarget $link
        if ($current -eq $target) {
            Write-Host "ok      $name (already linked)"
            Set-ManifestRow $name $link $target (Get-ManifestField $name 4)
            continue
        }
        if ($DryRun) { Write-Host "would repoint $name ($current -> $target)"; continue }
        $previous = $current
    } elseif ($exists) {
        $backup = Join-Path $SkillsDir "_backup_$name-$stamp"
        if ($DryRun) {
            Write-Host "would back up $name -> $backup, then link"
            continue
        }
        try {
            Move-Item -LiteralPath $link -Destination $backup -ErrorAction Stop
        } catch {
            Write-Host "error   $name (cannot move $link aside; nothing changed)"
            $failed++
            continue
        }
        $backedUp = $backup
        Write-Host "backup  $name -> $backup"
    }

    if ($DryRun) { Write-Host "would link $name -> $target"; continue }

    if (-not (New-LinkAtomically $target $link)) {
        # Put the original directory back: leaving it under _backup_* while saying
        # "previous state kept" is a lie the user only discovers later.
        if ($backedUp) {
            try {
                Move-Item -LiteralPath $backedUp -Destination $link -ErrorAction Stop
                Write-Host "error   $name (cannot create junction at $link; original directory restored)"
            } catch {
                Write-Host "error   $name (cannot create junction at $link; original directory left at $backedUp)"
            }
        } elseif (Test-IsLink $link) {
            Write-Host "error   $name (cannot create junction at $link; previous link kept)"
        } else {
            Write-Host "error   $name (cannot create junction at $link; previous link parked at $link.craft-old)"
        }
        $failed++
        continue
    }
    if ($previous) { Write-Host "repoint $name (was $previous)" }
    Write-Host "link    $name -> $target"
    Set-ManifestRow $name $link $target $previous
}

if ($failed -gt 0) {
    Write-Host "$failed skill(s) failed"
    exit 1
}
Write-Host "Done."
exit 0
