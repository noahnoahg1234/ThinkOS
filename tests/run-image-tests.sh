#!/bin/bash
# Run tests/image-tests.sh inside the built image (iso/chroot) under a virtual
# X server. Build the image first (./build.sh). Needs root, Xvfb, and for the
# Direct3D checks the MinGW cross compilers (x86_64-w64-mingw32-gcc, i686-w64-mingw32-gcc).
set -euo pipefail
cd "$(dirname "$0")/.."
C=iso/chroot
[ -d "$C/usr/share/titeos" ] || { echo "Build the image first: ./build.sh" >&2; exit 1; }

work=$(mktemp -d)
cp tests/image-tests.sh tests/check_*.py "$work/"
if command -v x86_64-w64-mingw32-gcc >/dev/null && command -v i686-w64-mingw32-gcc >/dev/null; then
    x86_64-w64-mingw32-gcc tests/d3dtest.c -o "$work/d3dtest64.exe" -ld3d11 -ldxgi -luuid
    i686-w64-mingw32-gcc tests/d3dtest.c -o "$work/d3dtest32.exe" -ld3d11 -ldxgi -luuid
    x86_64-w64-mingw32-gcc tests/needs-runtimes.c -o "$work/needs-runtimes.exe" -ld3dx9_43 -lmsvcr120
fi

cleanup() {
    kill "${xvfb:-0}" 2>/dev/null || true
    for m in tmp/.X11-unix dev/pts dev sys proc; do umount "$C/$m" 2>/dev/null || true; done
    rm -rf "$work" "$C/tmp/titeos-tests"
}
trap cleanup EXIT

Xvfb :97 -screen 0 1280x800x24 -nolisten tcp >/dev/null 2>&1 & xvfb=$!
sleep 1
for m in proc sys dev dev/pts; do mountpoint -q "$C/$m" || mount --bind "/$m" "$C/$m"; done
mkdir -p "$C/tmp/.X11-unix"
mountpoint -q "$C/tmp/.X11-unix" || mount --bind /tmp/.X11-unix "$C/tmp/.X11-unix"
rm -rf "$C/tmp/titeos-tests" && cp -r "$work" "$C/tmp/titeos-tests"
chroot "$C" env DISPLAY=:97 bash /tmp/titeos-tests/image-tests.sh
