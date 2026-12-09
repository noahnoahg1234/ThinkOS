#!/bin/bash
# shellcheck disable=SC2054  # QEMU options are comma-separated by design
# Boot the TiteOS ISO in QEMU and drive the live desktop like a person would:
# wait for the desktop, open a terminal with Ctrl+Alt+T, switch the theme and
# start Windows Notepad, taking screenshots along the way.
#
#   tests/boot-test.sh [ISO] [OUTDIR]
#
# Needs qemu-system-x86_64, socat and ImageMagick. Uses KVM when /dev/kvm exists
# (seconds), otherwise software emulation (minutes).
set -euo pipefail
cd "$(dirname "$0")/.."
ISO="${1:-iso/titeos-amd64.hybrid.iso}"
OUT="${2:-tests/boot-test-output}"
mkdir -p "$OUT"
OUT=$(realpath "$OUT")   # QEMU changes to / when it daemonizes
MON="$OUT/monitor.sock"
rm -f "$MON" "$OUT"/*.png

accel=(-accel tcg,thread=multi)
[ -w /dev/kvm ] && accel=(-enable-kvm -cpu host)

qemu-system-x86_64 "${accel[@]}" -m 4096 -smp 4 -cdrom "$ISO" -boot d -vga std \
    -display none -monitor "unix:$MON,server,nowait" -pidfile "$OUT/qemu.pid" -daemonize
trap 'kill "$(cat "$OUT/qemu.pid")" 2>/dev/null || true' EXIT

mon() { echo "$*" | socat - "UNIX-CONNECT:$MON" >/dev/null; }
shot() { mon "screendump $OUT/$1.ppm"; sleep 1; convert "$OUT/$1.ppm" "$OUT/$1.png"; rm -f "$OUT/$1.ppm"; echo "screenshot: $OUT/$1.png"; }
log() { printf '[%4ss] %s\n' "$SECONDS" "$*"; }

# type a string with QEMU key presses
type_text() {
    local s="$1" i c k
    for ((i = 0; i < ${#s}; i++)); do
        c="${s:i:1}"
        case "$c" in
            [a-z0-9]) k="$c" ;;
            [A-Z]) k="shift-${c,,}" ;;
            " ") k=spc ;; "-") k=minus ;; "_") k=shift-minus ;; ".") k="dot" ;; "/") k=slash ;;
            ";") k=semicolon ;; ":") k=shift-semicolon ;; "&") k=shift-7 ;; ">") k=shift-dot ;;
            "|") k=shift-backslash ;; "=") k=equal ;; "'") k=apostrophe ;; '"') k=shift-apostrophe ;;
            "\\") k=backslash ;; ",") k=comma ;; "!") k=shift-1 ;; "?") k=shift-slash ;;
            *) echo "cannot type '$c'" >&2; continue ;;
        esac
        mon "sendkey $k"
    done
}

# is the desktop up? The taskbar (classic silver, 1280x800 screen) is at the bottom
desktop_up() {
    mon "screendump $OUT/probe.ppm"; sleep 1
    local px
    px=$(convert "$OUT/probe.ppm" -format '%[pixel:p{60,788}]' info: 2>/dev/null || true)
    [[ "$px" == *"212,208,200"* ]]
}

log "booting $ISO"
sleep 8
shot 01-boot-menu
mon "sendkey ret"

for i in $(seq 120); do
    desktop_up && break
    (( i % 6 == 0 )) && log "waiting for the desktop"
    sleep 5
done
desktop_up || { shot 99-timeout; echo "desktop did not appear" >&2; exit 1; }
log "desktop is up"
sleep 20
shot 02-desktop

log "opening a terminal (Ctrl+Alt+T)"
mon "sendkey ctrl-alt-t"
sleep 15
type_text "titeos-themes --apply TiteBlue; titeos-winsys status; titeos-run notepad &"
mon "sendkey ret"
log "switched theme and started Windows Notepad"
sleep 20
shot 03-blue-theme

# the first Windows program may wait for first-time setup to finish
for _ in $(seq 36); do
    sleep 5
done
shot 04-notepad
rm -f "$OUT/probe.ppm"
log "done"
