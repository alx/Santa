#!/usr/bin/env bash
# publish_release.sh: build the Hugo site, publish public/ as a rolling GitHub
# release asset on alx/girard-davila.net, then trigger the Pages deploy.
#
# Mirrors toulouse-airbus-tracker/scripts/publish_release.sh:
#   alx/girard-davila.net deploy.yml downloads this asset at Pages-deploy time
#   and extracts it to public/xmas-2026/.
#
# Env overrides:
#   GIRARD_REPO      repo slug (default alx/girard-davila.net)
#   RELEASE_TAG      rolling release tag (default xmas-build)
#   ASSET            asset filename (default xmas-2026-build.tar.gz)
#   DEPLOY_WORKFLOW  workflow to dispatch (default "Deploy to GitHub Pages")
#   NO_DEPLOY=1      upload only, skip the deploy dispatch
#   DEPLOY_TIMEOUT   seconds to wait for deploy (default 600)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"
REPO="${GIRARD_REPO:-alx/girard-davila.net}"
TAG="${RELEASE_TAG:-xmas-build}"
ASSET="${ASSET:-xmas-2026-build.tar.gz}"
WORKFLOW="${DEPLOY_WORKFLOW:-Deploy to GitHub Pages}"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

command -v hugo >/dev/null || { echo "publish: hugo CLI required" >&2; exit 1; }
command -v gh >/dev/null || { echo "publish: gh CLI required" >&2; exit 1; }

echo "publish: building Hugo site"
(cd "$ROOT" && hugo --minify)
[[ -f "$ROOT/public/index.html" ]] || { echo "publish: missing build output" >&2; exit 1; }

echo "publish: tarring public/"
tar -czf "$STAGE/$ASSET" -C "$ROOT/public" .

# Rolling release: create once (tag anchored at main), then replace the asset.
if ! gh release view "$TAG" --repo "$REPO" >/dev/null 2>&1; then
    gh release create "$TAG" --repo "$REPO" --target main \
        --title "Santa Xmas 2026 build (rolling)" \
        --notes "Rolling Hugo build of alx/Santa consumed by deploy.yml and served at /xmas-2026/. Updated by scripts/publish_release.sh. Do not delete."
fi
gh release upload "$TAG" "$STAGE/$ASSET" --repo "$REPO" --clobber

echo "publish: $ASSET -> $REPO@$TAG ($(du -h "$STAGE/$ASSET" | cut -f1))"

if [[ "${NO_DEPLOY:-0}" == "1" ]]; then
    echo "publish: NO_DEPLOY=1; asset uploaded but NO deploy was dispatched."
    exit 0
fi

previous="$(gh run list --repo "$REPO" --workflow "$WORKFLOW" --limit 1 \
            --json databaseId --jq '.[0].databaseId // 0' 2>/dev/null || echo 0)"

echo "publish: dispatching '$WORKFLOW' on $REPO"
gh workflow run "$WORKFLOW" --repo "$REPO" --ref main

run_id=""
for _ in $(seq 1 30); do
    sleep 4
    run_id="$(gh run list --repo "$REPO" --workflow "$WORKFLOW" --limit 1 \
                --json databaseId --jq '.[0].databaseId // 0' 2>/dev/null || echo 0)"
    [[ -n "$run_id" && "$run_id" != "0" && "$run_id" != "$previous" ]] && break
    run_id=""
done
if [[ -z "$run_id" ]]; then
    echo "publish: could not confirm a new deploy run started." >&2
    echo "publish: check: gh run list --repo $REPO --workflow '$WORKFLOW'" >&2
    exit 1
fi

echo "publish: waiting for deploy run $run_id (up to ${DEPLOY_TIMEOUT:-600}s)"
if gh run watch "$run_id" --repo "$REPO" --exit-status --interval 10 >/dev/null 2>&1; then
    echo "publish: deploy $run_id succeeded; https://www.girard-davila.net/xmas-2026/ updated."
else
    echo "publish: deploy $run_id FAILED (or timed out)." >&2
    echo "publish:   gh run view $run_id --repo $REPO --log-failed" >&2
    exit 1
fi
