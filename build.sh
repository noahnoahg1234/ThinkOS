#!/bin/bash
# Build the ThinkOS live ISO.
#
#   ./build.sh          build (uses Docker unless run as root on Debian with live-build)
#   ./build.sh clean    remove build output
#
# Result: iso/thinkos-amd64.hybrid.iso  (boot it in a VM or write it to a USB stick)
set -euo pipefail
cd "$(dirname "$0")"

native() {
    cd iso
    if [ "${1:-}" = clean ]; then lb clean --purge; exit 0; fi
    lb clean
    lb config
    lb build
}

if [ "${THINKOS_NATIVE:-}" = 1 ] || { [ "$(id -u)" = 0 ] && command -v lb >/dev/null && [ -f /etc/debian_version ]; }; then
    native "$@"
    exit 0
fi

command -v docker >/dev/null || { echo "Install Docker, or run as root on Debian 12 with live-build installed." >&2; exit 1; }
docker build -t thinkos-builder -f Dockerfile.build .
exec docker run --rm --privileged -v "$PWD":/build -w /build -e THINKOS_NATIVE=1 thinkos-builder ./build.sh "$@"
