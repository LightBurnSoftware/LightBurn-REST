#!/usr/bin/env bash
# Builds apidocs.lightburnsoftware.com with Zensical.
#
#   bash build.sh            build one unversioned copy of the site into site/
#   bash build.sh serve      build, then serve site/ on http://localhost:8000
#                            (no live reload: rerun after editing)
#   bash build.sh prepare    only assemble the source tree in .build/src
#                            (CI runs this before mike builds a version)
#
# Published versions are built by mike, not by this script: see
# PUBLISHING.md.
#
# Needs Python 3 and Node. Run it from a virtualenv locally.
set -euo pipefail
cd "$(dirname "$0")"

REDOCLY_CLI_VERSION=2.71.2

pip install --quiet -r requirements.txt

# Assemble the Zensical source tree. The guides go one level down so that their
# links to the root documents (../SAFETY.md, ../CHANGELOG.md) resolve here
# exactly as they do on GitHub.
rm -rf .build site
mkdir -p .build/src/guide .build/src/reference
cp -R website/. .build/src/
cp docs/*.md docs/openapi.yaml .build/src/guide/
cp API-EULA.md CERTIFICATION.md CHANGELOG.md DISCLOSURE.md NOTICE.md \
   POLICY.md SAFETY.md SECURITY.md .build/src/

# The full reference: Redoc pre-renders the spec into one HTML page. It goes
# into the source tree, so Zensical copies it into every version as is. Its
# script still loads from cdn.redocly.com, pinned to the Redoc version this
# CLI release ships and checked with an integrity hash.
npx --yes "@redocly/cli@${REDOCLY_CLI_VERSION}" build-docs docs/openapi.yaml \
    --output .build/src/reference/index.html \
    --title "LightBurn / MillMage REST API reference"

if [[ "${1:-}" == "prepare" ]]; then
    exit 0
fi

# --strict turns broken links and anchors into errors.
zensical build --clean --strict

if [[ "${1:-}" == "serve" ]]; then
    python3 -m http.server --directory site 8000
fi
