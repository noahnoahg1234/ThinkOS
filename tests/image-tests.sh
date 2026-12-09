#!/bin/bash
# TiteOS image tests. Runs as root INSIDE the built image (iso/chroot), with an
# X server on $DISPLAY. Start it with tests/run-image-tests.sh from the host.
#
# Creates a throw-away account, exercises every TiteOS feature as that user and
# prints PASS/FAIL per check. Exit status = number of failed checks.
set -u
T=/tmp/titeos-tests
U=titeostest
export DISPLAY="${DISPLAY:-:97}"
PASS=0 FAIL=0 FAILED=()

ok()  { printf 'PASS  %s\n' "$1"; PASS=$((PASS + 1)); }
bad() { printf 'FAIL  %s\n' "$1"; FAIL=$((FAIL + 1)); FAILED+=("$1"); }
# check "description" command...   (output shown only on failure)
check() {
    local d="$1"; shift
    if "$@" > /tmp/check.out 2>&1; then ok "$d"; else bad "$d"; tail -6 /tmp/check.out | sed 's/^/        /'; fi
}
# as_user 'shell command'   run in the test account with a D-Bus session
as_user() {
    su - "$U" -c "export DISPLAY=$DISPLAY TITEOS_NOGUI=1 WINEPREFIX=$P XDG_RUNTIME_DIR=/tmp/rt-$U; mkdir -p /tmp/rt-$U; chmod 700 /tmp/rt-$U; dbus-run-session -- bash -c $(printf %q "$1")"
}
section() { printf '\n== %s\n' "$1"; }

# ------------------------------------------------------------------ setup
deluser --remove-home "$U" >/dev/null 2>&1
adduser --disabled-password --comment "" "$U" >/dev/null 2>&1
H=$(getent passwd "$U" | cut -d: -f6)
P="$H/.local/share/titeos/winsys"

section "Folder layout"
check "/Users is a folder"                         test -d /Users -a ! -L /Users
check "/home points to /Users"                     test "$(readlink /home)" = Users
check "/opt points to /Program Files"              test "$(readlink /opt)" = "Program Files"
check "/Program Files and (x86) exist"             test -d "/Program Files" -a -d "/Program Files (x86)"
check "/Windows exists"                            test -d /Windows
check "/Linux has shortcuts to the Linux folders"  test -L /Linux/etc -a -L /Linux/usr
check "/.hidden hides the Linux folders"           grep -qx usr /.hidden

section "Accounts"
check "new account's home is in /Users"            test "$H" = "/Users/$U"
check "new account is in the users group"          sh -c "id -nG $U | grep -qw users"
check "users can write to C:\\Windows"             su - "$U" -c "touch /Windows/.w && rm /Windows/.w"
check "users can write to C:\\Program Files"       su - "$U" -c "touch '/Program Files/.w' && rm '/Program Files/.w'"

section "C:\\Windows"
check "system32 holds the Windows system files"    test "$(ls /Windows/system32 | wc -l)" -ge 500
check "syswow64 (32-bit) exists"                   test -d /Windows/syswow64
check "explorer.exe, notepad.exe, regedit.exe"     test -f /Windows/explorer.exe -a -f /Windows/notepad.exe -a -f /Windows/regedit.exe
dxvk_links() {
    local d
    for d in $(cat /Windows/.titeos/native-dlls); do
        test -e "/Windows/system32/$d.dll" && test -e "/Windows/syswow64/$d.dll" || { echo "broken: $d"; return 1; }
    done
}
check "DXVK DLLs linked for 64- and 32-bit"        dxvk_links

section "Engine and tools"
check "Wine 10"                                    sh -c 'wine --version | grep -q "wine-10"'
check "32-bit Wine installed"                      test -x /usr/lib/wine/wine
check "GameMode, MangoHud, winetricks, wimlib"     sh -c 'test -x /usr/games/gamemoderun && command -v mangohud && command -v winetricks && command -v wimlib-imagex'
check "TiteOS commands installed"                  sh -c 'for c in titeos-run titeos-winsys titeos-winsys-settings titeos-themes titeos-dialog titeos-firstlogin; do command -v $c || exit 1; done'
check "Tahoma UI font"                             sh -c 'fc-list | grep -qi tahoma'
check "vm.max_map_count for games"                 grep -q 2147483642 /etc/sysctl.d/80-titeos-games.conf

section "Themes"
check "five themes listed"                         python3 -c "import json,sys; sys.exit(len(json.load(open('/usr/share/titeos/themes.json'))) != 5)"
check "every theme's XPM images are well-formed"   python3 "$T/check_xpm.py"
check "every theme's GTK stylesheet parses"        python3 "$T/check_gtk.py"
check "every wallpaper and preview loads"          python3 "$T/check_svg.py"

section "Menu entries"
check "TiteOS .desktop files are valid"            sh -c 'desktop-file-validate /usr/share/applications/titeos-*.desktop /etc/skel/Desktop/*.desktop'
check "installer is called Install TiteOS"         grep -q "^Name=Install TiteOS" /usr/share/applications/calamares-install-debian.desktop

section "First login"
check "first-login script runs"                    as_user 'titeos-firstlogin; sleep 1; test -f ~/Desktop/02-my-documents.desktop'

section "Windows Subsystem setup"
check "per-user setup (titeos-winsys init)"        as_user 'timeout 300 titeos-winsys init'
check "C:\\Windows is /Windows"                    test "$(readlink "$P/drive_c/windows")" = /Windows
check "C:\\Users\\<you> is the home folder"        test "$(readlink "$P/drive_c/users/$U")" = "$H"
check "C:\\Program Files is /Program Files"        test "$(readlink "$P/drive_c/Program Files")" = "/Program Files"
check "DXVK overrides registered"                  as_user 'wineserver -w; grep -q "\"d3d11\"=\"native,builtin\"" "$WINEPREFIX/user.reg"'
check "AppData hidden in the home folder"          grep -qx AppData "$H/.hidden"

section "Direct3D (DXVK)"
cp "$T"/*.exe /tmp/ 2>/dev/null
if [ -f /tmp/d3dtest64.exe ]; then
    check "64-bit Direct3D 11 runs on DXVK"        as_user 'DXVK_LOG_LEVEL=info timeout 120 titeos-run --no-components /tmp/d3dtest64.exe </dev/null 2>&1 | tee /dev/stderr | grep -q "DXVK: 2" && DXVK_LOG_LEVEL=info timeout 120 titeos-run --no-components /tmp/d3dtest64.exe </dev/null 2>&1 | grep -q "hr=0x00000000"'
    check "32-bit Direct3D 11 runs on DXVK"        as_user 'DXVK_LOG_LEVEL=info timeout 120 titeos-run --no-components /tmp/d3dtest32.exe </dev/null 2>&1 | grep -q "DXVK: 2"'
    check "programs start with GameMode"           as_user 'bash -x "$(command -v titeos-run)" --no-components /tmp/d3dtest64.exe </dev/null 2>&1 | grep -q "gamemoderun wine"'
    check "--wined3d switches DXVK off"            as_user 'out=$(DXVK_LOG_LEVEL=info timeout 120 titeos-run --wined3d --no-components /tmp/d3dtest64.exe </dev/null 2>&1); echo "$out" | grep -q "hr=0x00000000" && ! echo "$out" | grep -q "DXVK: 2"'
else
    echo "SKIP  Direct3D programs (build them with x86_64/i686-w64-mingw32-gcc)"
fi

section "Microsoft runtime detection"
if [ -f /tmp/needs-runtimes.exe ]; then
    check "finds D3DX9 and Visual C++ 2013"        sh -c 'out=$(/usr/local/lib/titeos/winsys-detect /tmp/needs-runtimes.exe); echo "$out" | grep -qx d3dx9 && echo "$out" | grep -qx vcrun2013'
    check "titeos-run names what is missing"       as_user 'timeout 120 titeos-run /tmp/needs-runtimes.exe </dev/null 2>&1 | grep -q "Visual C++ 2013"'
fi
check "ignores files that are not programs"        sh -c 'echo hi > /tmp/x.exe; /usr/local/lib/titeos/winsys-detect /tmp/x.exe; test -z "$(/usr/local/lib/titeos/winsys-detect /tmp/x.exe)"'

section "Windows Settings"
check "settings reach the registry"                as_user 'mkdir -p ~/.config/titeos; echo "{\"version\":\"win7\",\"dpi\":120,\"virtual_desktop\":true,\"desktop_size\":\"1024x768\",\"apps\":{\"game.exe\":{\"version\":\"winxp\"}}}" > ~/.config/titeos/winsys-settings.json; titeos-winsys-settings --apply; wineserver -w; R=~/.local/share/titeos/winsys/user.reg; grep -q "\"Version\"=\"win7\"" $R && grep -q "\"Default\"=\"1024x768\"" $R && grep -q "\"LogPixels\"=dword:00000078" $R && grep -A2 "AppDefaults\\\\\\\\game.exe\]" $R | grep -q winxp'
check "graphics settings reach titeos-run"         as_user 'echo "{\"fps_limit\":75,\"vsync\":\"off\"}" > ~/.config/titeos/winsys-settings.json; titeos-winsys-settings --apply; grep -q "DXVK_FRAME_RATE=75" ~/.config/titeos/winsys.conf && grep -q "syncInterval = 0" ~/.config/titeos/winsys.conf'
if [ -f /tmp/d3dtest64.exe ]; then
    check "DXVK uses the V-Sync setting"           as_user 'DXVK_LOG_LEVEL=info timeout 120 titeos-run --no-components /tmp/d3dtest64.exe </dev/null 2>&1 | grep -q "syncInterval = 0"'
fi
check "settings window opens without errors"       as_user 'timeout 10 titeos-winsys-settings 2>/tmp/s.err; rc=$?; ! grep -q Traceback /tmp/s.err && [ $rc = 124 ]'

section "Themes switching"
apply_theme() {
    as_user "titeos-themes --apply $1 && test \"\$(xfconf-query -c xsettings -p /Net/ThemeName)\" = $1 && test \"\$(xfconf-query -c xfwm4 -p /general/theme)\" = $1 && wineserver -w; grep -q \"\\\"ActiveTitle\\\"=\\\"$2\\\"\" ~/.local/share/titeos/winsys/user.reg"
}
check "apply Classic Teal (95)"                    apply_theme TiteNinetyFive "0 0 128"
check "apply High Contrast"                        apply_theme TiteHighContrast "128 0 128"
check "apply Blue (XP style)"                      apply_theme TiteBlue "94 155 245"
check "apply Flat (10/11 style)"                   apply_theme TiteFlat "255 255 255"
check "apply TiteOS Classic"                       apply_theme TiteClassic "10 36 106"
check "theme picker opens without errors"          as_user 'timeout 10 titeos-themes 2>/tmp/t.err; rc=$?; ! grep -q Traceback /tmp/t.err && [ $rc = 124 ]'

section "Dialogs"
check "titeos-dialog progress closes at the end"   as_user 'echo "# working" | timeout 15 titeos-dialog --progress --pulsate --auto-close --no-cancel --title=Test'
check "titeos-dialog shows usage without options"  sh -c 'titeos-dialog; test $? = 2'

section "Start-menu shortcuts"
check "Wine shortcuts go through titeos-run"       as_user 'd=~/.local/share/applications/wine/Programs; mkdir -p $d; printf "[Desktop Entry]\nName=X\nExec=env WINEPREFIX=\"/x\" wine C:\\\\\\\\x.lnk\nType=Application\n" > $d/x.desktop; titeos-winsys fix-shortcuts; grep -q "^Exec=titeos-run --wine " $d/x.desktop'

# ------------------------------------------------------------------ cleanup
su - "$U" -c 'wineserver -k' >/dev/null 2>&1
deluser --remove-home "$U" >/dev/null 2>&1
printf '\n%d passed, %d failed\n' "$PASS" "$FAIL"
for f in "${FAILED[@]}"; do printf '  failed: %s\n' "$f"; done
exit "$FAIL"
