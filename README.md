# TiteOS

A Linux operating system with a classic desktop that **runs Windows programs directly**,
with no virtual machine.

![TiteOS desktop: My Computer showing Linux, Program Files, Program Files (x86), Users and Windows](docs/screenshot.png)

- **ReactOS-style classic look:** silver 3D bevels, title bars that fade from navy to
  light blue (grey to silver when inactive), the Tahoma 8 UI font, the classic desktop
  blue, and a bottom taskbar with a **Start** button, Quick Launch (Show Desktop,
  browser, files, Command Prompt), task buttons and a sunken clock. Desktop icons are
  double-click: "My Computer", "My Documents", "Recycle Bin".
- **Windows-style themes** (Start → *Themes*): pick a look per Windows era. Window
  frames, controls, taskbar, Start button, fonts, wallpaper *and* the colours inside
  Windows programs all change together:

  | Theme | Style |
  |-------|-------|
  | TiteOS Classic | ReactOS / Windows 2000: silver bevels, navy-to-blue gradient captions (default) |
  | Classic Teal | Windows 95: solid navy captions, teal desktop |
  | High Contrast Black | white on black for low vision |
  | Blue (XP style) | rounded glossy blue captions, beige controls, blue taskbar, green Start button |
  | Flat (10/11 style) | flat white captions, accent blue, dark taskbar |

  Original artwork, drawn by `tools/gen_theme.py`; no Microsoft theme files are used.

  | Blue (XP style) | Flat (10/11 style) |
  |---|---|
  | ![Blue theme with the theme picker](docs/theme-blue.png) | ![Flat theme with Notepad and the Start menu](docs/theme-flat.png) |

  `titeos-themes --apply TiteBlue` switches themes from a terminal.
- **C:\\-style folders at the top of the disk:**

  | Folder                 | What's in it | Windows programs see it as |
  |------------------------|--------------|----------------------------|
  | `/Users`               | everyone's home folders (`/home` points here) | `C:\Users` |
  | `/Program Files`       | applications (`/opt` points here) | `C:\Program Files` |
  | `/Program Files (x86)` | 32-bit Windows applications | `C:\Program Files (x86)` |
  | `/Windows`             | a complete Windows system folder: `system32`, `syswow64`, `Fonts`, `inf`, `winsxs` … | `C:\Windows` |
  | `/Linux`               | shortcuts to the standard Linux folders (`bin`, `etc`, `usr`, `var` …) | |

  The standard Linux folders stay where they are (programs need them there).
  A `/.hidden` file hides them in file managers that read it.
- **TiteOS Windows Subsystem:** double-click a `.exe` or `.msi` and it runs as a normal
  window. Details below.

![Windows Notepad running on TiteOS next to the Start menu's Windows entries](docs/windows-subsystem.png)

Based on Debian 13 "trixie" with XFCE, built with `live-build` as a bootable live ISO
that includes an installer (Calamares).

## The Windows Subsystem

There are only two ways to run Windows programs on another operating system: run
Windows itself (in a VM, or by rebooting), or re-implement the Windows API. ReactOS,
Wine, Proton and CrossOver all take the second route, and TiteOS does too. It builds
on the same open-source core they share (Wine 10) and adds what Proton and CrossOver
add on top of it:

| Layer | What it does |
|-------|--------------|
| **A real `C:\Windows`** | `/Windows` holds a full Windows system tree with about 800 system DLLs, shared by every user. Programs install into the real `/Program Files`, and your home folder *is* `C:\Users\<you>`. |
| **Proton graphics stack** | Direct3D 8/9/10/11 run on **DXVK** and Direct3D 12 on **VKD3D-Proton** (Direct3D translated to Vulkan, as in Valve's Proton), with shader caches, **GameMode**, Proton's audio-latency setting and SteamOS's `vm.max_map_count`. Add `--hud` for a **MangoHud** FPS overlay. |
| **Genuine Microsoft components, automatically** | Before a program starts, TiteOS reads its import table, like Windows' own loader. If it links against the Visual C++ runtimes, D3DX9/10/11, the DirectX shader compiler, XACT, PhysX, .NET Framework 4.8 / .NET 8–9, or XNA and doesn't ship them, TiteOS offers to install the **real Microsoft redistributables**, downloaded from Microsoft. |
| **Import from your own Windows** | *Windows Components → import* takes a Windows `.iso`, `install.wim`, or a Windows drive or folder. It copies the genuine **fonts** (Segoe UI, Calibri, …) and a set of Microsoft DLLs that work natively on top of Wine (DirectX shader compilers, D3DX, XInput, MSXML6, RichEdit, MFC42, GDI+) into `C:\Windows`. |
| **Proton for games** | Right-click a game's `.exe` → *Open With* → **Proton (games)**. This runs it with the latest GE-Proton through Valve's container runtime (umu-launcher), including Proton's per-game fixes. |

What to expect: most applications and DirectX 9–12 games work well. Games with
kernel-level anti-cheat work only if their developer allows Proton. Windows drivers
can't be loaded.

### Windows Settings

Start → **Windows Settings** collects the Windows Subsystem's options on nine tabs:

| Tab | Settings |
|-----|----------|
| General | Windows version (95 → 11), default runner (subsystem or Proton), runtime check, Start-menu entries, crash dialog |
| Graphics | Direct3D 8–11 backend (DXVK / WineD3D-OpenGL / WineD3D-Vulkan), Direct3D 12 backend, V-Sync, frame-rate limit, anisotropic filtering, max frame latency, GPU vendor spoofing, HDR, background shader compilation, CSMT, reported video memory, off-screen rendering, strict shader math |
| Gaming | GameMode, 4 GB for 32-bit programs, CPU-core limit, MangoHud, DXVK overlay, full-screen mouse grab, mouse warping, audio latency |
| Desktop | Windows theme, font smoothing / ClearType, DPI, window frames, window management, virtual desktop and its size |
| Audio & Display | PipeWire/PulseAudio or ALSA, X11 or Wayland |
| Drives | drive letters D:–Y: mapped to any folder |
| Libraries | per-DLL native/built-in overrides |
| Per-Program | Windows version, WineD3D instead of DXVK, and virtual desktop for a single `.exe` |
| Advanced | debug messages, per-program log files, Registry Editor, winecfg, Task Manager, reset |

Registry settings go into your Windows registry. The DXVK/VKD3D/MangoHud/GameMode
options are applied by `titeos-run` each time a program starts, including programs
started from their Start-menu shortcuts.

### Using it

| You want to… | Do this |
|---|---|
| Run a program or installer | Double-click the `.exe` / `.msi`, or `titeos-run setup.exe` |
| Run a game with Proton | Right-click → Open With → *Proton (games)*, or `titeos-run --proton game.exe` |
| Show an FPS overlay | `titeos-run --hud game.exe` |
| Install Microsoft runtimes yourself | Start → *Windows Components* |
| Import fonts and DLLs from your Windows | Start → *Windows Components* → import, or `titeos-winsys import Win11.iso` |
| Uninstall a Windows program | Start → *Add or Remove Windows Programs* |
| Command Prompt, Registry Editor, Task Manager | In the Start menu |
| Change any Windows setting | Start → *Windows Settings*, or `titeos-winsys-settings` |
| See what's installed | `titeos-winsys status` |

Installed Windows programs appear in the Start menu by themselves.

Each user's registry lives in `~/.local/share/titeos/winsys`. `C:\Windows` and
`C:\Program Files` are shared, and writable for members of the `users` group (every
account is added to it).
After a Wine upgrade, an administrator runs `sudo titeos-winsys-build`.

## Building the ISO

You need Docker, or a Debian 13 machine with `live-build` (run as root).

```sh
./build.sh          # → iso/titeos-amd64.hybrid.iso
./build.sh clean
```

Boot the ISO in a VM (`qemu-system-x86_64 -enable-kvm -m 4G -cdrom iso/titeos-amd64.hybrid.iso`)
or write it to a USB stick (`sudo dd if=iso/titeos-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress`).
The live user is `titeos` and it logs in automatically. The live password, for `sudo`, is `live`.

GitHub Actions builds the ISO on every push to `main` and uploads it as a workflow artifact.

### Testing

After a build, `sudo tests/run-image-tests.sh` runs about 55 checks inside the built
image as a fresh user under a virtual X server. They cover the folder layout,
permissions, `C:\Windows`, DXVK with real 64- and 32-bit Direct3D 11 programs,
GameMode, runtime detection, Windows Settings reaching the registry, switching every
theme, the dialogs and the menu entries. It prints PASS/FAIL per check. The Direct3D
checks need the MinGW cross compilers (`gcc-mingw-w64`).

## Project layout

```
build.sh                    build wrapper (Docker or native live-build)
Dockerfile.build            Debian 13 + live-build build environment
tools/gen_theme.py          draws every theme: window frames, buttons, GTK styles, wallpapers,
                            previews and Windows colours (edit THEMES to add one)
tools/gtk-base.css          the GTK stylesheet shared by all themes
iso/auto/config             live-build options (trixie, amd64, hybrid ISO, boot options)
iso/config/package-lists/   packages in the image
iso/config/hooks/normal/    build-time scripts: Wine/DXVK + i386 packages, folder layout,
                            building C:\\Windows, icons/wallpaper, branding
iso/config/includes.chroot_after_packages/   files copied into the image:
    usr/local/sbin/titeos-layout      creates /Users /Program Files /Windows /Linux
    usr/local/sbin/titeos-winsys-build  builds C:\\Windows in /Windows, installs DXVK/VKD3D-Proton
    usr/local/bin/titeos-run          runs a Windows program (Proton-style environment)
    usr/local/bin/titeos-winsys       per-user setup, components, import, Proton
    usr/local/bin/titeos-winsys-settings  the Windows Settings app (GTK)
    usr/local/bin/titeos-themes        the theme picker (Display Properties)
    usr/local/bin/titeos-dialog        themed GTK 3 dialogs (Debian 13's zenity is GTK 4)
    usr/local/lib/titeos/winsys-detect  reads a program's imports to find Microsoft runtimes
    usr/local/bin/titeos-firstlogin   per-user first-login setup
    usr/share/themes/Tite*/            the five themes (GTK 2/3, xfwm4, wallpaper, preview, Windows colours)
    etc/skel/                          default desktop, taskbar and settings for new users
```

The taskbar and Start menu are configured in `etc/skel/.config/xfce4/`.

After editing `tools/gen_theme.py`, run `python3 tools/gen_theme.py` and commit the output.

## Name

The project is now called **TiteOS** (formerly ThinkOS). The GitHub repository keeps its old name.

## Artwork and credits

The TiteClassic theme, window frames, buttons, wallpaper and logo are original and
drawn by `tools/gen_theme.py` and `gtk.css`. They follow the classic Windows 2000 / ReactOS
style but contain no ReactOS or Microsoft artwork. The UI font is Wine's open-source Tahoma. The build downloads the third-party
[Chicago95](https://github.com/grassmunk/Chicago95) retro icon set (GPL-3.0/MIT). If
that download fails, it falls back to `elementary-xfce` icons.
TiteOS is not affiliated with Microsoft and ships no Microsoft files. Microsoft
redistributables are downloaded from Microsoft when you choose to install them. Import
files only from a Windows copy you have a license for.
