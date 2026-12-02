#!/usr/bin/env bash
# Deploys every site under sites/ whose files changed in this push (or all sites if ALL=1).
set -euo pipefail
BASE="${BASE_SHA:-}"
if [[ "${ALL:-0}" == "1" || -z "$BASE" || "$BASE" =~ ^0+$ ]]; then
  SITES=$(ls -d sites/*/ | xargs -n1 basename)
else
  SITES=$(git diff --name-only "$BASE" HEAD -- sites/ | cut -d/ -f2 | sort -u)
fi
[[ -z "$SITES" ]] && { echo "No site changes."; exit 0; }
for s in $SITES; do
  [[ -f "sites/$s/wrangler.jsonc" ]] || { echo "Skipping $s (removed or no config)"; continue; }
  echo "::group::Deploying $s"
  (cd "sites/$s" && npx wrangler deploy)
  echo "::endgroup::"
done
