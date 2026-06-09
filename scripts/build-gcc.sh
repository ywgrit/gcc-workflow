#!/usr/bin/env bash
set -euo pipefail

# Build GCC from source for development work.
# Usage: ./build-gcc.sh [--bootstrap] [--prefix /path] [--languages c,c++]

GCC_REPO="${GCC_REPO:-https://gcc.gnu.org/git/gcc.git}"
GCC_SRC="${GCC_SRC:-/tmp/gcc-src}"
GCC_BUILD="${GCC_BUILD:-/tmp/gcc-build}"
PREFIX="${PREFIX:-/tmp/gcc-install}"
LANGUAGES="${LANGUAGES:-c,c++}"
ENABLE_BOOTSTRAP=false
JOBS="${JOBS:-$(nproc)}"

usage() {
    cat <<EOF
Usage: $0 [OPTIONS]

Options:
  --bootstrap        Perform a 3-stage bootstrap build (recommended for dev)
  --prefix DIR       Installation prefix (default: /tmp/gcc-install)
  --languages LANG   Comma-separated languages (default: c,c++)
  --src DIR          GCC source directory (default: /tmp/gcc-src)
  --build DIR        Build directory (default: /tmp/gcc-build)
  --jobs N           Parallel build jobs (default: nproc)

Development flags automatically enabled:
  --enable-checking=yes
  --enable-languages=\$LANGUAGES
  --disable-multilib  (for faster build during development)
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --bootstrap)   ENABLE_BOOTSTRAP=true ;;
        --prefix)      PREFIX="$2"; shift ;;
        --languages)   LANGUAGES="$2"; shift ;;
        --src)         GCC_SRC="$2"; shift ;;
        --build)       GCC_BUILD="$2"; shift ;;
        --jobs)        JOBS="$2"; shift ;;
        -h|--help)     usage; exit 0 ;;
        *) echo "Unknown option: $1"; usage; exit 1 ;;
    esac
    shift
done

# Clone GCC if not already present
if [[ ! -d "$GCC_SRC/.git" ]]; then
    echo "=== Cloning GCC trunk ==="
    git clone --depth=1 "$GCC_REPO" "$GCC_SRC"
else
    echo "=== GCC source already at $GCC_SRC ==="
fi

# Configure
mkdir -p "$GCC_BUILD"
cd "$GCC_BUILD"

CONFIGURE_ARGS=(
    "$GCC_SRC/configure"
    --prefix="$PREFIX"
    --enable-languages="$LANGUAGES"
    --enable-checking=yes
    --disable-multilib
)

if $ENABLE_BOOTSTRAP; then
    echo "=== Configuring with bootstrap ==="
    "${CONFIGURE_ARGS[@]}" --enable-bootstrap
    echo "=== Building (bootstrap, ${JOBS} jobs) ==="
    make -j"$JOBS" bootstrap
else
    echo "=== Configuring (no bootstrap) ==="
    "${CONFIGURE_ARGS[@]}"
    echo "=== Building (${JOBS} jobs) ==="
    make -j"$JOBS"
fi

echo "=== Installing to $PREFIX ==="
make -j"$JOBS" install

echo ""
echo "=== Build complete ==="
echo "GCC: $PREFIX/bin/gcc"
echo "cc1:  $(find "$PREFIX" -name cc1 -type f | head -1)"
"$PREFIX/bin/gcc" --version
