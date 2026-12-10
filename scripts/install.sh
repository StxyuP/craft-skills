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

# Create a symlink without ever leaving the destination missing: build it at a
# temporary name first, then rename over the old one. `ln` then `mv` fails safely —
# if `ln` cannot run (Windows without developer mode, a read-only mount), the
# existing link is still there and the caller can report a clean error.
link_atomically() {  # target link
  local target="$1" link="$2" tmp="$2.craft-new.$$"
  rm -f "$tmp"
  if ! ln -s "$target" "$tmp" 2>/dev/null; then
    rm -f "$tmp"
    return 1
  fi
  # `mv tmp link` where link is a symlink to a directory moves tmp *inside* that
  # directory. -T (GNU, BSD) makes mv replace the link itself; where -T is absent,
  # fall back to unlink-then-rename, which is a much smaller window than the old
  # delete-first flow but still not atomic.
  if mv -T "$tmp" "$link" 2>/dev/null; then
    return 0
  fi
  if [ -e "$link" ] || [ -L "$link" ]; then rm -f "$link"; fi
  if mv "$tmp" "$link" 2>/dev/null; then
    return 0
  fi
  rm -f "$tmp"
  return 1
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
      if [ -n "${previous:-}" ] && [ -e "$previous" ]; then
        echo "would remove link $name, then restore ${previous} (target before install)"
      else
        echo "would remove link $name (${current:-unknown})"
      fi
      continue
    fi
    previous="$(manifest_get "$name" 4)"
    if [ -n "${previous:-}" ] && [ -e "$previous" ]; then
      if link_atomically "$previous" "$link"; then
        manifest_drop "$name"
        echo "restore $name <- $previous (target before install)"
        continue
      fi
      # The old link is still in place: report, keep the manifest, change nothing.
      echo "error   $name (cannot restore $previous; left as ${current:-unknown})" >&2
      failed=1
      continue
    fi
    rm "$link"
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
    mv "$link" "$backup"
    echo "backup  $name -> $backup"
  fi

  if [ "$dry_run" = 1 ]; then
    echo "would link $name -> $target"
    continue
  fi

  if ! link_atomically "$target" "$link"; then
    echo "error   $name (cannot create symlink at $link; previous state kept)" >&2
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
