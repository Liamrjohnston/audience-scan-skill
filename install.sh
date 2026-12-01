#!/usr/bin/env bash
# Audience Scan: copies the skill into your Claude Code skills folder.
# Usage, from inside this folder:  bash install.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
DEST_ROOT="${HOME}/.claude/skills"
mkdir -p "$DEST_ROOT"
src="$ROOT/audience-scan"
[ -f "$src/SKILL.md" ] || { echo "Can't find the skill. Run this from inside the Audience Scan folder." >&2; exit 1; }
dest="$DEST_ROOT/audience-scan"
if [ -e "$dest" ]; then
  read -r -p "There's already an audience-scan skill at $dest. Replace it? [y/N] " ok
  case "$ok" in
    y|Y)
      # Nothing is deleted: the old copy is moved aside.
      # (Kept outside the skills folder so Claude Code does not load two copies.)
      mkdir -p "${HOME}/.claude/skills-backup"
      old="${HOME}/.claude/skills-backup/audience-scan-$(date +%Y%m%d-%H%M%S)"
      mv "$dest" "$old"
      echo "Moved your old copy to $old"
      ;;
    *) echo "Left it as it is."; exit 0 ;;
  esac
fi
mkdir -p "$dest"
# Copy the skill, leaving out Python cache files.
(cd "$src" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - .) | (cd "$dest" && tar -xf -)
echo "Installed audience-scan to $dest"
echo "Start a new Claude Code session, then type /audience-scan. Nothing spends money until you say yes."
