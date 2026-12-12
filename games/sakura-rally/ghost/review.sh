# One-time diagnostic: only encrypted copies of the rendered frames, for this session's review.
set -euo pipefail
cd "$RUNNER_TEMP/shots"
for label in "$@"; do
    openssl cms -encrypt -aes-256-gcm -binary -outform DER -in "$label.webp" "$GITHUB_WORKSPACE/games/sakura-rally/ghost/review.pem" | base64 -w 57000 | awk -v key="$label" '{print "::notice title=frame-"key"-"NR"::"$0}'
done
