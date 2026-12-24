#!/usr/bin/env bash
# Publish the APK in this folder as a GitHub Release asset for the version in version.json,
# then point the landing page at it. Run after the APK is in place and before the push.
# Needs GH_TOKEN in the environment (a repo-scoped token); never pass it as an argument.
set -euo pipefail
cd "$(dirname "$0")"
: "${GH_TOKEN:?GH_TOKEN is not set}"
REPO=ahmedelking200539-ctrl/mawaqit
VER=$(python3 -c "import json;print(json.load(open('version.json'))['name'])")
TAG="v$VER"
ASSET="Mawaqit-$VER.apk"

api() { curl -s -m 60 -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" "$@"; }

EXISTING=$(api "https://api.github.com/repos/$REPO/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id',''))" 2>/dev/null || true)
if [ -z "$EXISTING" ]; then
  REL=$(api -X POST "https://api.github.com/repos/$REPO/releases" \
        -d "{\"tag_name\":\"$TAG\",\"name\":\"$VER\",\"draft\":false,\"prerelease\":false}")
  ID=$(echo "$REL" | python3 -c "import json,sys;print(json.load(sys.stdin)['id'])")
  echo "created release $TAG ($ID)"
else
  ID=$EXISTING
  echo "release $TAG already exists ($ID); adding the asset if it is missing"
fi

HAVE=$(api "https://api.github.com/repos/$REPO/releases/$ID/assets" | python3 -c "import json,sys;print(' '.join(a['name'] for a in json.load(sys.stdin)))")
if echo " $HAVE " | grep -q " $ASSET "; then
  echo "asset $ASSET already published"
else
  curl -s -m 300 -X POST -H "Authorization: Bearer $GH_TOKEN" \
    -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary @"Mawaqit.apk" \
    "https://uploads.github.com/repos/$REPO/releases/$ID/assets?name=$ASSET" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print('uploaded', d.get('name'), d.get('size'), d.get('state'))"
fi

python3 sync-landing.py
python3 verify_landing.py
