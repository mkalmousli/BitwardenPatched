#!/usr/bin/env bash
# May this client be published?  check_builds.sh <target>
# A release missing a platform would count as built and never be retried, so publish all or nothing.
set -euo pipefail
failed=$(gh api --paginate "repos/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs" \
  --jq ".jobs[] | select((.name | startswith(\"build ($1,\")) and .conclusion != \"success\") | .name")
if [ -n "$failed" ]; then
  echo "::warning::Not publishing $1, these builds did not succeed: ${failed//$'\n'/; }"
elif compgen -G 'out/*' >/dev/null; then
  echo "yes=1" >> "$GITHUB_OUTPUT"
fi
