#!/usr/bin/env bash
set -euo pipefail
umask 077

xtrace_was_enabled=0
case $- in
  *x*)
    xtrace_was_enabled=1
    set +x
    ;;
esac

allexport_was_enabled=0
case $- in
  *a*)
    allexport_was_enabled=1
    set +a
    ;;
esac
unset cookie GERRIT_COOKIE

base_url="${GERRIT_BASE_URL:-https://gerrit.hygon.cn}"
repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

for argument in "$@"; do
  case "$argument" in
    --proj*|--base*|--corpus|--corpus=*|--cookie-stdin*)
      printf 'error: project, corpus, Gerrit URL, and internal transport overrides are not allowed by this wrapper\n' >&2
      exit 2
      ;;
  esac
done

if ! base_url=$(PYTHONDONTWRITEBYTECODE=1 python3 -c '
import sys
sys.path.insert(0, sys.argv[1])
from scripts.gerrit_review_lib import normalize_https_base_url
sys.stdout.write(normalize_https_base_url(sys.argv[2]))
' "$repo_root" "$base_url" 2>/dev/null); then
  printf 'error: Gerrit URL must use HTTPS without authentication data\n' >&2
  exit 2
fi
export GERRIT_BASE_URL="$base_url"

opencli_path=$(command -v opencli) || {
  printf 'error: opencli is required to reuse the Chrome Gerrit login\n' >&2
  exit 1
}
command -v node >/dev/null 2>&1 || {
  printf 'error: node is required to read the OpenCLI Chrome cookie jar\n' >&2
  exit 1
}

opencli_entry=$(readlink -f "$opencli_path")
opencli_page_module="$(dirname "$opencli_entry")/browser/page.js"
if [[ ! -r "$opencli_page_module" ]]; then
  printf 'error: OpenCLI cookie-jar API is unavailable\n' >&2
  exit 1
fi

cookie=""
cleanup() {
  unset cookie GERRIT_COOKIE
  if (( allexport_was_enabled )); then
    set -a
  fi
  if (( xtrace_was_enabled )); then
    set -x
  fi
}
trap cleanup EXIT

if ! opencli browser open "$base_url/dashboard/self" >/dev/null 2>&1; then
  printf 'error: failed to open Gerrit through OpenCLI\n' >&2
  exit 1
fi
if ! opencli browser wait time 1 >/dev/null 2>&1; then
  printf 'error: Gerrit page did not become ready through OpenCLI\n' >&2
  exit 1
fi
if ! cookie=$(node --input-type=module - "$opencli_page_module" "$base_url" \
  2>/dev/null <<'JS'
import {pathToFileURL} from 'node:url';

const modulePath = process.argv[2];
const baseUrl = process.argv[3];
const {Page} = await import(pathToFileURL(modulePath).href);
const page = new Page('browser:default');
const cookies = await page.getCookies({url: baseUrl});
if (!Array.isArray(cookies))
  throw new Error('OpenCLI returned an invalid cookie jar');
const parts = [];
for (const item of cookies) {
  if (!item || typeof item.name !== 'string' || typeof item.value !== 'string')
    throw new Error('OpenCLI returned an invalid cookie');
  if (!item.name || /[\x00-\x20\x7f;=]/.test(item.name)
      || /[\x00-\x1f\x7f;]/.test(item.value))
    throw new Error('OpenCLI returned an unsafe cookie');
  parts.push(`${item.name}=${item.value}`);
}
process.stdout.write(parts.join('; '));
JS
); then
  printf 'error: failed to read the Chrome cookie jar through OpenCLI\n' >&2
  exit 1
fi

if [[ -z "$cookie" ]]; then
  printf 'error: Gerrit browser cookie is empty; sign in through Chrome first\n' >&2
  exit 1
fi

printf '%s' "$cookie" | python3 "$repo_root/scripts/gerrit_review_context.py" \
  --cookie-stdin \
  --base-url "$base_url" \
  --corpus "$repo_root/review-data" \
  --project hgcc \
  --project hgcc-plugin \
  "$@"
