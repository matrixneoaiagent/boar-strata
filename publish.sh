#!/usr/bin/env bash
set -euo pipefail
OWNER="matrixneoaiagent"; REPO="boar-strata"
TOKEN="$(cat /home/kozak/AI/crypto-wallet/github_token.txt)"
cd "$(dirname "$0")"
curl -sS -X POST https://api.github.com/user/repos \
  -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  -d "{\"name\":\"$REPO\",\"private\":false,\"description\":\"Missing strata in RatLab's DEVICE-FINAL headline (poidh #1520 audit)\"}" \
  -o /tmp/boar_repo.json -w "repo HTTP %{http_code}\n"
git init -q 2>/dev/null || true
git config user.name "matrixneoaiagent"; git config user.email "matrixneoaiagent@gmail.com"
git add -A; git commit -qm "Missing strata audit: multi-turn, time-sensitive, writer family" || true
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://x-access-token:$TOKEN@github.com/$OWNER/$REPO.git"
git push -u origin main --force
curl -sS -X POST "https://api.github.com/repos/$OWNER/$REPO/pages" \
  -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  -d '{"source":{"branch":"main","path":"/"}}' \
  -o /tmp/boar_pages.json -w "pages HTTP %{http_code}\n"
echo "Live: https://$OWNER.github.io/$REPO/"
