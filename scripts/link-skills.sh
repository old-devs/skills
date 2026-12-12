#!/usr/bin/env bash
set -euo pipefail

# Dev-only helper for maintainers of this repo, not a supported installer.
#
# Links every skill outside deprecated/ into the local skill directories used by
# agent harnesses:
#   - ~/.claude/skills                Claude Code (default config dir)
#   - $CLAUDE_CONFIG_DIR/skills       Claude Code with a custom config dir, if set
#   - ~/.agents/skills                Codex and other Agent Skills-compatible harnesses
# Each entry is a symlink into this repo, so `git pull` keeps installed skills current.
# Do not combine with the old-devs-skills plugin, or every skill appears twice.

REPO="$(cd "$(dirname "$0")/.." && pwd)"
DESTS=("$HOME/.claude/skills" "$HOME/.agents/skills")
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
  DESTS+=("$CLAUDE_CONFIG_DIR/skills")
fi

names=()
srcs=()
while IFS= read -r -d '' skill_md; do
  src="$(dirname "$skill_md")"
  names+=("$(basename "$src")")
  srcs+=("$src")
done < <(find "$REPO/skills" -name SKILL.md -not -path '*/deprecated/*' -not -path '*/evals/*' -print0)

for DEST in "${DESTS[@]}"; do
  # A destination that is itself a symlink into this repo would make us write
  # links back into the working copy. Refuse instead.
  if [ -L "$DEST" ]; then
    resolved="$(readlink -f "$DEST")"
    case "$resolved" in
      "$REPO"|"$REPO"/*)
        echo "error: $DEST is a symlink into this repo ($resolved). Remove it and re-run." >&2
        exit 1
        ;;
    esac
  fi

  mkdir -p "$DEST"

  for i in "${!names[@]}"; do
    name="${names[$i]}"
    src="${srcs[$i]}"
    target="$DEST/$name"
    if [ -e "$target" ] && [ ! -L "$target" ]; then
      echo "skip $target: a real directory exists there; remove it yourself if it is a stale copy" >&2
      continue
    fi
    ln -sfn "$src" "$target"
    echo "linked $name -> $src ($DEST)"
  done
done
