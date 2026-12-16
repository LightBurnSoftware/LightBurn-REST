#!/usr/bin/env bash
# Publishes one version of the docs to the gh-pages branch with mike.
# .github/workflows/docs.yml runs it; Cloudflare Pages serves gh-pages.
#
#   bash publish.sh v1.2.0   tag v1.2.0 -> version "1.2". If it is the newest
#                            v* tag, the "latest" alias moves to it.
#   bash publish.sh v1.0.3   an older line: rebuilds "1.0", latest stays put.
#   bash publish.sh main     the main branch -> version "dev".
#
# Patch tags share their minor version's folder: v1.2.1 replaces 1.2.
# Add --no-push as a second argument to commit to the local gh-pages branch
# only (for a dry run; inspect it with `mike serve` or `git show gh-pages`).
set -euo pipefail
cd "$(dirname "$0")"

REF="${1:?usage: publish.sh <vX.Y.Z tag | main> [--no-push]}"
PUSH=(--push)
[[ "${2:-}" == "--no-push" ]] && PUSH=()

ALIAS_TYPE=(--alias-type redirect)   # Cloudflare Pages does not follow symlinks

if [[ "$REF" == "main" ]]; then
    VERSION=dev
    TITLE="dev (unreleased)"
    LATEST=no
elif [[ "$REF" =~ ^v([0-9]+)\.([0-9]+)\.([0-9]+)$ ]]; then
    VERSION="${BASH_REMATCH[1]}.${BASH_REMATCH[2]}"
    TITLE="$VERSION"
    NEWEST=$(git tag --list 'v*.*.*' --sort=-version:refname | head -n 1)
    [[ "$REF" == "$NEWEST" ]] && LATEST=yes || LATEST=no
else
    echo "publish.sh: '$REF' is neither main nor a vX.Y.Z tag" >&2
    exit 1
fi

bash build.sh prepare

if [[ "$LATEST" == yes ]]; then
    mike deploy "${PUSH[@]}" "${ALIAS_TYPE[@]}" --update-aliases \
        --title "$TITLE" "$VERSION" latest
    mike set-default "${PUSH[@]}" latest
else
    mike deploy "${PUSH[@]}" "${ALIAS_TYPE[@]}" --title "$TITLE" "$VERSION"
fi

# Files that belong at the root of gh-pages rather than in a version:
# redirects from the old unversioned URLs. mike leaves them alone.
ROOT_FILES=gh-pages-root
WORKTREE=$(mktemp -d)
git worktree add --quiet "$WORKTREE" gh-pages
cp -R "$ROOT_FILES"/. "$WORKTREE"/
git -C "$WORKTREE" add --all
if ! git -C "$WORKTREE" diff --cached --quiet; then
    git -C "$WORKTREE" commit --quiet -m "Update root files from $REF"
fi
git worktree remove --force "$WORKTREE"
if [[ ${#PUSH[@]} -gt 0 ]]; then
    git push --quiet origin gh-pages
fi

echo "Published $REF as $VERSION (latest: $LATEST)"
