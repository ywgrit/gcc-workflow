#!/usr/bin/env bash
# Run the unchanged Humanize stop gate with Gerrit-grounded Codex review enabled.

set -euo pipefail

die() {
    printf 'Error: %s\n' "$1" >&2
    exit 20
}

script_path="$(readlink -f -- "${BASH_SOURCE[0]:-$0}")" \
    || die "cannot resolve the GCC review wrapper"
workflow_root="$(cd "$(dirname "$script_path")/../../.." && pwd -P)"
shim_source="$workflow_root/skills/gcc-skill/helpers/gcc-review-codex-shim"
gate_module="$workflow_root/scripts/review_gate.py"

[[ -f "$shim_source" && -x "$shim_source" ]] \
    || die "repository-owned Codex shim is missing or not executable"
[[ -f "$gate_module" ]] || die "review gate module is missing"

config_argument="$workflow_root/review-config/gerrit-review-gate.json"
config_explicit=false
declare -a humanize_arguments=()
while [[ $# -gt 0 ]]; do
    case "$1" in
        --config)
            [[ "$config_explicit" == false ]] \
                || die "--config may be supplied only once"
            [[ $# -ge 2 && -n "$2" ]] || die "--config requires a path"
            config_argument="$2"
            config_explicit=true
            shift 2
            ;;
        --config=*)
            die "use --config PATH, not --config=PATH"
            ;;
        --session-id|--transcript-path|--project-root)
            [[ $# -ge 2 ]] || die "$1 requires a value"
            humanize_arguments+=("$1" "$2")
            shift 2
            ;;
        --json|-h|--help)
            humanize_arguments+=("$1")
            shift
            ;;
        *)
            die "unknown Humanize gate option: $1"
            ;;
    esac
done

python_command="$(command -v python3 || true)"
[[ -n "$python_command" ]] || die "python3 is required"
if ! config_path="$($python_command "$gate_module" \
    validate-config --config "$config_argument")"; then
    die "review gate config validation failed"
fi
[[ -n "$config_path" ]] || die "review gate config did not resolve"

# Resolve the real executable before the private shim directory changes PATH.
codex_locator="$(command -v codex || true)"
[[ -n "$codex_locator" ]] || die "codex is not available on PATH"
real_codex="$(readlink -f -- "$codex_locator")" \
    || die "cannot resolve the real Codex executable"
[[ -f "$real_codex" && -x "$real_codex" ]] \
    || die "resolved Codex path is not an executable regular file"
[[ "$real_codex" != "$(readlink -f -- "$shim_source")" ]] \
    || die "Codex PATH already resolves to the GCC review shim"

[[ -n "${HOME:-}" ]] || die "HOME is required to locate Humanize"
humanize_locator="$HOME/.agents/skills/humanize/scripts/rlcr-stop-gate.sh"
[[ -x "$humanize_locator" ]] || die "Humanize RLCR stop gate is unavailable"
humanize_gate="$(readlink -f -- "$humanize_locator")" \
    || die "cannot resolve the Humanize RLCR stop gate"

[[ -n "${XDG_RUNTIME_DIR:-}" ]] || die "XDG_RUNTIME_DIR is required"
[[ -d "$XDG_RUNTIME_DIR" && ! -L "$XDG_RUNTIME_DIR" ]] \
    || die "XDG_RUNTIME_DIR must be a real directory"
shim_directory="$(mktemp -d "$XDG_RUNTIME_DIR/gcc-review-shim.XXXXXX")" \
    || die "cannot create the private Codex shim directory"
chmod 700 "$shim_directory"

cleanup() {
    rm -rf -- "$shim_directory"
}
trap cleanup EXIT HUP INT TERM
ln -s -- "$shim_source" "$shim_directory/codex"

export GCC_REVIEW_REAL_CODEX="$real_codex"
export GCC_REVIEW_GATE_CONFIG="$config_path"

status=0
PATH="$shim_directory:$PATH" "$humanize_gate" "${humanize_arguments[@]}" \
    || status=$?
exit "$status"
