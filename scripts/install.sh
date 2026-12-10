#!/usr/bin/env bash
# Install craft-skills into a Hermes Agent skills directory (Linux/macOS/git-bash).
#
# Usage:
#   ./scripts/install.sh                    # link, repoint, or back up and link
#   ./scripts/install.sh --dry-run          # print the plan, change nothing
#   ./scripts/install.sh --uninstall        # remove our links, restore backups
#   ./scripts/install.sh [skills_dir]       # non-default skills directory
#
# A link that already points somewhere else is repointed, never silently kept.

set -euo pipefail

dry_run=0
uninstall=0
skills_dir=""
for arg in "$@"; do
  case "$arg" in
    --dry-run) dry_run=1 ;;
    --uninstall) uninstall=1 ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) skills_dir="$arg" ;;
  esac
done

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
skills_dir="${skills_dir:-$HOME/AppData/Local/hermes/skills}"
stamp="$(date +%Y%m%d-%H%M%S)"
names="code-craft deck-craft visual-craft writing-craft"
manifest="$skills_dir/_craft-skills-install.tsv"

# Ownership is two independent signals: the link resolves inside this repo, or the
# manifest records this link pointing at this target. Uninstall removes a link only
# when one of them holds, so a code-craft owned by another system survives.
owned_by_repo() {
  case "${1:-}" in
    "$repo"|"$repo"/*) return 0 ;;
  esac
  return 1
}

manifest_get() {  # name field(2=link 3=target 4=previous)
  [ -f "$manifest" ] || return 0
  awk -F'\t' -v n="$1" -v f="$2" '!/^#/ && $1==n {v=$f} END {if (v!="") print v}' "$manifest"
}

manifest_put() {  # name link target previous
  local tmp="$manifest.tmp.$$"
  { [ -f "$manifest" ] && awk -F'\t' -v n="$1" '!/^#/ && $1 != n' "$manifest"; } > "$tmp"
  printf '%s\t%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4" "$stamp" >> "$tmp"
  { echo "# craft-skills install manifest v1"; sort "$tmp"; } > "$manifest"
  rm -f "$tmp"
}

manifest_drop() {  # name
  [ -f "$manifest" ] || return 0
  local tmp="$manifest.tmp.$$"
  awk -F'\t' -v n="$1" '!/^#/ && $1 != n' "$manifest" > "$tmp"
  { echo "# craft-skills install manifest v1"; sort "$tmp"; } > "$manifest"
  rm -f "$tmp"
}

# git-bash `ln -s` copies the directory unless winsymlinks is native; a copy is
# not a link, so the install would drift. Point Windows users at install.ps1.
case "$(uname -s 2>/dev/null || echo unknown)" in
  MINGW*|MSYS*|CYGWIN*)
    if [ "${MSYS:-}" != "winsymlinks:nativestrict" ]; then
      echo "this is a Windows shell: run scripts/install.ps1 instead (junctions, not copies)." >&2
      echo "to force symlinks here, export MSYS=winsymlinks:nativestrict first." >&2
      exit 1
    fi
    ;;
esac

if [ ! -d "$skills_dir" ]; then
  echo "skills directory not found: $skills_dir" >&2
  exit 1
fi

# Absolute target of a symlink, or nothing when the path is not a link.
link_target() {
  local p="$1" t
  [ -L "$p" ] || return 0
  t="$(readlink "$p")"
  case "$t" in
    /*) printf '%s\n' "$t" ;;
    *) printf '%s/%s\n' "$(cd "$(dirname "$p")" && pwd)" "$t" ;;
  esac
}

# Replace whatever is at $link with a symlink to $target, or leave the previous
# state exactly as it was. Returns 0 on success, 1 on failure.
#
# The old name is *parked* beside the destination, never deleted first: a failed
# swap renames it back, so there is never a moment when the skill name is empty
# and nothing to return to. Parking also removes the need for `mv -T`, which is
# GNU-only — with the destination name absent, `mv` is a plain rename everywhere,
# including macOS.
link_atomically() {  # target link
  local target="$1" link="$2"
  local tmp="$link.craft-new" parked="$link.craft-old"

  # A real directory or file is the caller's to back up: parking it here would
  # leave the name empty on failure and make the rollback ambiguous.
  if [ -e "$link" ] && [ ! -L "$link" ]; then return 1; fi

  # A stale staging name must be a link. `ln -s` into a leftover real directory
  # creates the link *inside* it, and the following `mv` would then move that
  # directory onto the skill name — silently installing the wrong thing.
  if [ -L "$tmp" ]; then
    rm -f "$tmp" 2>/dev/null || true
  elif [ -e "$tmp" ]; then
    return 1
  fi
  if ! ln -s "$target" "$tmp" 2>/dev/null; then
    rm -f "$tmp" 2>/dev/null || true
    return 1
  fi

  local parked_ok=0
  if [ -L "$link" ]; then
    # A stale parked name from an interrupted run must be a link or empty. A real
    # directory there would swallow the link: `mv link parked` moves it *inside*.
    if [ -L "$parked" ]; then
      rm -f "$parked" 2>/dev/null || rm -rf "$parked" 2>/dev/null || true
    elif [ -e "$parked" ]; then
      rm -f "$tmp" 2>/dev/null || true
      return 1
    fi
    if ! mv "$link" "$parked" 2>/dev/null; then
      rm -f "$tmp" 2>/dev/null || true
      return 1
    fi
    parked_ok=1
  fi

  if ! mv "$tmp" "$link" 2>/dev/null; then
    rm -f "$tmp" 2>/dev/null || true
    if [ "$parked_ok" = 1 ]; then mv "$parked" "$link" 2>/dev/null || true; fi
    return 1
  fi

  if [ "$parked_ok" = 1 ]; then
    rm -f "$parked" 2>/dev/null || rm -rf "$parked" 2>/dev/null || true
  fi
  return 0
}

failed=0
for name in $names; do
  target="$repo/skills/$name"
  link="$skills_dir/$name"

  if [ "$uninstall" = 1 ]; then
    if [ ! -e "$link" ] && [ ! -L "$link" ]; then
      echo "skip    $name (not installed)"
      continue
    fi
    if [ ! -L "$link" ]; then
      echo "keep    $name (real directory, not ours)"
      continue
    fi
    current="$(link_target "$link")"
    recorded="$(manifest_get "$name" 3)"
    if ! owned_by_repo "$current" && [ "${recorded:-}" != "${current:-}" ]; then
      echo "keep    $name (link points elsewhere: ${current:-unknown})"
      continue
    fi
    if [ "$dry_run" = 1 ]; then
      previous="$(manifest_get "$name" 4)"
      if [ -n "${previous:-}" ]; then
        if [ -e "$previous" ]; then
          echo "would remove link $name, then restore ${previous} (target before install)"
        else
          echo "would remove link $name, then restore ${previous} (target before install, now missing)"
        fi
      else
        echo "would remove link $name (${current:-unknown})"
      fi
      continue
    fi
    previous="$(manifest_get "$name" 4)"
    if [ -n "${previous:-}" ]; then
      # Restore the link the way it was even when its target is gone: a dangling
      # link is the state the user had, and deleting it would lose that fact.
      if link_atomically "$previous" "$link"; then
        manifest_drop "$name"
        if [ -e "$previous" ]; then
          echo "restore $name <- $previous (target before install)"
        else
          echo "restore $name <- $previous (target before install, now missing)"
        fi
        continue
      fi
      # The old link is still in place: report, keep the manifest, change nothing.
      echo "error   $name (cannot restore $previous; left as ${current:-unknown})" >&2
      failed=1
      continue
    fi
    rm -f "$link"
    manifest_drop "$name"
    backup="$(ls -1d "$skills_dir/_backup_${name}-"* 2>/dev/null | sort | tail -1 || true)"
    if [ -n "${backup:-}" ]; then
      mv "$backup" "$link"
      echo "restore $name <- $(basename "$backup")"
    else
      echo "remove  $name"
    fi
    continue
  fi

  if [ ! -d "$target" ]; then
    echo "error   $name (missing in repo: $target)" >&2
    failed=1
    continue
  fi

  previous=""
  backed_up=""
  # A run interrupted between parking and swapping leaves the name empty and the
  # old link beside it: put it back before deciding anything.
  if [ -L "$link.craft-old" ] && [ ! -e "$link" ] && [ ! -L "$link" ]; then
    mv "$link.craft-old" "$link" 2>/dev/null || true
  fi

  if [ -L "$link" ]; then
    current="$(link_target "$link")"
    if [ "$current" = "$target" ]; then
      echo "ok      $name (already linked)"
      manifest_put "$name" "$link" "$target" "$(manifest_get "$name" 4)"
      continue
    fi
    if [ "$dry_run" = 1 ]; then
      echo "would repoint $name (${current:-unknown} -> $target)"
      continue
    fi
    previous="$current"
  elif [ -e "$link" ]; then
    backup="$skills_dir/_backup_${name}-${stamp}"
    if [ "$dry_run" = 1 ]; then
      echo "would back up $name -> $backup, then link"
      continue
    fi
    if ! mv "$link" "$backup"; then
      echo "error   $name (cannot move $link aside; nothing changed)" >&2
      failed=1
      continue
    fi
    backed_up="$backup"
    echo "backup  $name -> $backup"
  fi

  if [ "$dry_run" = 1 ]; then
    echo "would link $name -> $target"
    continue
  fi

  if ! link_atomically "$target" "$link"; then
    # Put the original directory back: leaving it parked under _backup_* while
    # reporting "previous state kept" would be a lie the user only finds later.
    if [ -n "$backed_up" ]; then
      if mv "$backed_up" "$link" 2>/dev/null; then
        echo "error   $name (cannot create symlink at $link; original directory restored)" >&2
      else
        echo "error   $name (cannot create symlink at $link; original directory left at $backed_up)" >&2
      fi
    elif [ -L "$link" ]; then
      echo "error   $name (cannot create symlink at $link; previous link kept)" >&2
    else
      echo "error   $name (cannot create symlink at $link; previous link parked at $link.craft-old)" >&2
    fi
    failed=1
    continue
  fi
  if [ -n "$previous" ]; then
    echo "repoint $name (was ${previous:-unknown})"
  fi
  check="$(link_target "$link")"
  if [ "$check" != "$target" ]; then
    echo "error   $name (link resolves to ${check:-unknown}, expected $target)" >&2
    failed=1
    continue
  fi
  manifest_put "$name" "$link" "$target" "$previous"
  echo "link    $name -> $target"
done

if [ "$failed" = 1 ]; then
  echo "some skills failed" >&2
  exit 1
fi
echo "Done."
exit 0
