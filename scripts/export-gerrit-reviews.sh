#!/usr/bin/env bash
set -euo pipefail

base_url="${GERRIT_BASE_URL:-https://gerrit.hygon.cn}"
repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

command -v opencli >/dev/null 2>&1 || {
  printf 'error: opencli is required to reuse the Chrome Gerrit login\n' >&2
  exit 1
}

opencli browser open "$base_url/dashboard/self" >/dev/null 2>&1
opencli browser wait time 1 >/dev/null 2>&1
cookie_output=$(opencli browser eval 'document.cookie' 2>/dev/null)
cookie=$(printf '%s\n' "$cookie_output" | awk '
  NF && $0 !~ /^  Update available:/ && $0 !~ /^  Run:/ { print; exit }
')
unset cookie_output

if [[ -z "$cookie" ]]; then
  printf 'error: Gerrit browser cookie is empty; sign in through Chrome first\n' >&2
  exit 1
fi

GERRIT_COOKIE="$cookie" python3 "$repo_root/scripts/export_gerrit_reviews.py" \
  --base-url "$base_url" \
  --project hgcc \
  --project hgcc-plugin \
  "$@"
unset cookie
