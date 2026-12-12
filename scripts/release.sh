#!/usr/bin/env bash
set -euo pipefail

# Cut a release of the old-devs-skills plugin.
#
#   scripts/release.sh patch|minor|major [--push]
#   scripts/release.sh X.Y.Z [--push]
#
# The version lives in .claude-plugin/plugin.json: Claude Code offers an update
# when it changes. The script moves CHANGELOG.md's Unreleased section under the
# new version, validates the plugin, commits "chore: release vX.Y.Z" and creates
# the annotated tag vX.Y.Z. With --push it pushes main and the tag; the Release
# workflow then publishes a GitHub Release with the changelog notes.
#
# First release: when plugin.json already holds X.Y.Z and tag vX.Y.Z does not
# exist, `scripts/release.sh X.Y.Z` tags the current version without a bump.

usage() { echo "usage: $0 patch|minor|major|X.Y.Z [--push]" >&2; exit 2; }

[ $# -ge 1 ] || usage
bump="$1"
push=false
[ "${2:-}" = "--push" ] && push=true

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
MANIFEST=.claude-plugin/plugin.json
CHANGELOG=CHANGELOG.md

command -v jq >/dev/null || { echo "error: jq is required" >&2; exit 1; }

branch="$(git rev-parse --abbrev-ref HEAD)"
[ "$branch" = "main" ] || { echo "error: release from main (on $branch)" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "error: working tree is not clean" >&2; exit 1; }

current="$(jq -r .version "$MANIFEST")"
semver='^([0-9]+)\.([0-9]+)\.([0-9]+)$'
[[ "$current" =~ $semver ]] || { echo "error: $MANIFEST version '$current' is not X.Y.Z" >&2; exit 1; }
major="${BASH_REMATCH[1]}"; minor="${BASH_REMATCH[2]}"; patch="${BASH_REMATCH[3]}"

case "$bump" in
  major) next="$((major + 1)).0.0" ;;
  minor) next="$major.$((minor + 1)).0" ;;
  patch) next="$major.$minor.$((patch + 1))" ;;
  *)
    [[ "$bump" =~ $semver ]] || usage
    next="$bump"
    ;;
esac

tag="v$next"
if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
  echo "error: tag $tag already exists" >&2; exit 1
fi

today="$(date +%Y-%m-%d)"
unreleased="$(awk '/^## \[Unreleased\]/{f=1; next} /^## \[/{f=0} f' "$CHANGELOG" | sed '/^[[:space:]]*$/d')"
first_release=false
if [ "$next" = "$current" ]; then
  # Tagging the version already in plugin.json (first release): its section must exist.
  grep -q "^## \[$next\]" "$CHANGELOG" || { echo "error: $CHANGELOG has no [$next] section" >&2; exit 1; }
  first_release=true
else
  [ -n "$unreleased" ] || { echo "error: $CHANGELOG has nothing under [Unreleased]" >&2; exit 1; }
  # plugin.json version
  tmp="$(mktemp)"; jq --arg v "$next" '.version = $v' "$MANIFEST" > "$tmp" && mv "$tmp" "$MANIFEST"
  # CHANGELOG: open a new section under Unreleased and update the compare links.
  python3 - "$CHANGELOG" "$next" "$today" <<'PY'
import re, sys
path, ver, day = sys.argv[1:]
s = open(path).read()
s = s.replace("## [Unreleased]\n", f"## [Unreleased]\n\n## [{ver}] - {day}\n", 1)
m = re.search(r"^\[Unreleased\]: (\S+)/compare/v([0-9.]+)\.\.\.HEAD$", s, re.M)
if m:
    base, prev = m.group(1), m.group(2)
    s = s.replace(m.group(0),
                  f"[Unreleased]: {base}/compare/v{ver}...HEAD\n[{ver}]: {base}/compare/v{prev}...v{ver}")
open(path, "w").write(s)
PY
fi

if command -v claude >/dev/null; then
  claude plugin validate . --strict
else
  echo "warning: claude CLI not found, skipped plugin validation" >&2
fi

if [ "$first_release" = false ]; then
  git add "$MANIFEST" "$CHANGELOG"
  git commit -q -m "chore: release $tag"
fi
git tag -a "$tag" -m "old-devs-skills $tag"
echo "tagged $tag (plugin.json $(jq -r .version "$MANIFEST"))"

if [ "$push" = true ]; then
  git push origin main
  git push origin "$tag"
else
  echo "push with: git push origin main && git push origin $tag"
fi
