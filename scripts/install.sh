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
    if [ "$dry_run" = 1 ]; then
      echo "would remove link $name"
      continue
    fi
    rm "$link"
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

  if [ -L "$link" ]; then
    current="$(link_target "$link")"
    if [ "$current" = "$target" ]; then
      echo "ok      $name (already linked)"
      continue
    fi
    if [ "$dry_run" = 1 ]; then
      echo "would repoint $name (${current:-unknown} -> $target)"
      continue
    fi
    rm "$link"
    echo "repoint $name (was ${current:-unknown})"
  elif [ -e "$link" ]; then
    backup="$skills_dir/_backup_${name}-${stamp}"
    if [ "$dry_run" = 1 ]; then
      echo "would back up $name -> $backup, then link"
      continue
    fi
    mv "$link" "$backup"
    echo "backup  $name -> $backup"
  fi

  if [ "$dry_run" = 1 ]; then
    echo "would link $name -> $target"
    continue
  fi

  if ! ln -s "$target" "$link"; then
    echo "error   $name (cannot create symlink at $link)" >&2
    failed=1
    continue
  fi
  check="$(link_target "$link")"
  if [ "$check" != "$target" ]; then
    echo "error   $name (link resolves to ${check:-unknown}, expected $target)" >&2
    failed=1
    continue
  fi
  echo "link    $name -> $target"
done

if [ "$failed" = 1 ]; then
  echo "some skills failed" >&2
  exit 1
fi
echo "Done."
exit 0
