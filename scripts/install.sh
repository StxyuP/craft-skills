#!/usr/bin/env bash
# Install craft-skills into a Hermes Agent skills directory (Linux/macOS/git-bash).
# Usage: ./scripts/install.sh [skills_dir]

set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
skills_dir="${1:-$HOME/AppData/Local/hermes/skills}"

if [ ! -d "$skills_dir" ]; then
  echo "skills directory not found: $skills_dir" >&2
  exit 1
fi

for name in code-craft deck-craft visual-craft writing-craft; do
  target="$repo/skills/$name"
  link="$skills_dir/$name"
  [ -d "$target" ] || { echo "missing skill in repo: $target" >&2; exit 1; }
  if [ -e "$link" ] && [ ! -L "$link" ]; then
    echo "backup $name -> ${link}.bak"
    mv "$link" "${link}.bak"
  fi
  ln -sfn "$target" "$link"
  echo "link $name -> $target"
done

echo "done"
