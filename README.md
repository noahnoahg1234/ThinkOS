# ThinkOS

A Linux operating system with a classic desktop that **runs Windows programs directly**,
with no virtual machine.

![ThinkOS desktop: My Computer showing Linux, Program Files, Program Files (x86), Users and Windows](docs/screenshot.png)

- **Classic look:** silver 3D bevels, navy title bars, a bottom taskbar with a
  **Start** button, a clock in a sunken tray, double-click desktop icons
  ("My Computer", "My Documents", "Recycle Bin").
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
- **ThinkOS Windows Subsystem:** double-click a `.exe` or `.msi` and it runs as a normal
  window. Details below.

![Windows Notepad running on ThinkOS next to the Start menu's Windows entries](docs/windows-subsystem.png)

Based on Debian 13 "trixie" with XFCE, built with `live-build` as a bootable live ISO
that includes an installer (Calamares).

## The Windows Subsystem

There are only two ways to run Windows programs on another operating system: run
Windows itself (in a VM, or by rebooting), or re-implement the Windows API. ReactOS,
Wine, Proton and CrossOver all take the second route, and ThinkOS does too. It builds
on the same open-source core they share (Wine 10) and adds what Proton and CrossOver
add on top of it:

| Layer | What it does |
|-------|--------------|
| **A real `C:\Windows`** | `/Windows` holds a full Windows system tree with about 800 system DLLs, shared by every user. Programs install into the real `/Program Files`, and your home folder *is* `C:\Users\<you>`. |
| **Proton graphics stack** | Direct3D 8/9/10/11 run on **DXVK** and Direct3D 12 on **VKD3D-Proton** (Direct3D translated to Vulkan, as in Valve's Proton), with shader caches, **GameMode**, Proton's audio-latency setting and SteamOS's `vm.max_map_count`. Add `--hud` for a **MangoHud** FPS overlay. |
| **Genuine Microsoft components, automatically** | Before a program starts, ThinkOS reads its import table, like Windows' own loader. If it links against the Visual C++ runtimes, D3DX9/10/11, the DirectX shader compiler, XACT, PhysX, .NET Framework 4.8 / .NET 8–9, or XNA and doesn't ship them, ThinkOS offers to install the **real Microsoft redistributables**, downloaded from Microsoft. |
| **Import from your own Windows** | *Windows Components → import* takes a Windows `.iso`, `install.wim`, or a Windows drive or folder. It copies the genuine **fonts** (Segoe UI, Calibri, …) and a set of Microsoft DLLs that work natively on top of Wine (DirectX shader compilers, D3DX, XInput, MSXML6, RichEdit, MFC42, GDI+) into `C:\Windows`. |
| **Proton for games** | Right-click a game's `.exe` → *Open With* → **Proton (games)**. This runs it with the latest GE-Proton through Valve's container runtime (umu-launcher), including Proton's per-game fixes. |

What to expect: most applications and DirectX 9–12 games work well. Games with
kernel-level anti-cheat work only if their developer allows Proton. Windows drivers
can't be loaded.

### Using it

| You want to… | Do this |
|---|---|
| Run a program or installer | Double-click the `.exe` / `.msi`, or `thinkos-run setup.exe` |
| Run a game with Proton | Right-click → Open With → *Proton (games)*, or `thinkos-run --proton game.exe` |
| Show an FPS overlay | `thinkos-run --hud game.exe` |
| Install Microsoft runtimes yourself | Start → *Windows Components* |
| Import fonts and DLLs from your Windows | Start → *Windows Components* → import, or `thinkos-winsys import Win11.iso` |
| Uninstall a Windows program | Start → *Add or Remove Windows Programs* |
| Command Prompt, Registry Editor, Task Manager | In the Start menu |
| Change the Windows version or per-program DLLs | Start → *Windows Settings* |
| See what's installed | `thinkos-winsys status` |

Installed Windows programs appear in the Start menu by themselves.

Each user's registry lives in `~/.local/share/thinkos/winsys`. `C:\Windows` and
`C:\Program Files` are shared, and writable for members of the `users` group (every
account is added to it).
After a Wine upgrade, an administrator runs `sudo thinkos-winsys-build`.

## Building the ISO

You need Docker, or a Debian 13 machine with `live-build` (run as root).

```sh
./build.sh          # → iso/thinkos-amd64.hybrid.iso
./build.sh clean
```

Boot the ISO in a VM (`qemu-system-x86_64 -enable-kvm -m 4G -cdrom iso/thinkos-amd64.hybrid.iso`)
or write it to a USB stick (`sudo dd if=iso/thinkos-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress`).
The live user is `thinkos` and it logs in automatically. The live password, for `sudo`, is `live`.

GitHub Actions builds the ISO on every push to `main` and uploads it as a workflow artifact.

## Project layout

```
build.sh                    build wrapper (Docker or native live-build)
Dockerfile.build            Debian 13 + live-build build environment
tools/gen_theme.py          draws the window-frame pieces, buttons, wallpaper and logo
iso/auto/config             live-build options (trixie, amd64, hybrid ISO, boot options)
iso/config/package-lists/   packages in the image
iso/config/hooks/normal/    build-time scripts: Wine/DXVK + i386 packages, folder layout,
                            building C:\\Windows, icons/wallpaper, branding
iso/config/includes.chroot_after_packages/   files copied into the image:
    usr/local/sbin/thinkos-layout      creates /Users /Program Files /Windows /Linux
    usr/local/sbin/thinkos-winsys-build  builds C:\\Windows in /Windows, installs DXVK/VKD3D-Proton
    usr/local/bin/thinkos-run          runs a Windows program (Proton-style environment)
    usr/local/bin/thinkos-winsys       per-user setup, components, import, Proton
    usr/local/lib/thinkos/winsys-detect  reads a program's imports to find Microsoft runtimes
    usr/local/bin/thinkos-firstlogin   per-user first-login setup
    usr/share/themes/ThinkClassic/     GTK 2/3 + xfwm4 classic theme
    etc/skel/                          default desktop, taskbar and settings for new users
```

The taskbar and Start menu are configured in `etc/skel/.config/xfce4/`.

After editing `tools/gen_theme.py`, run `python3 tools/gen_theme.py` and commit the output.

## Artwork and credits

The ThinkClassic theme, window frames, buttons, wallpaper and logo are original and
drawn by `tools/gen_theme.py` and `gtk.css`. The build downloads the third-party
[Chicago95](https://github.com/grassmunk/Chicago95) retro icon set (GPL-3.0/MIT). If
that download fails, it falls back to `elementary-xfce` icons.
ThinkOS is not affiliated with Microsoft and ships no Microsoft files. Microsoft
redistributables are downloaded from Microsoft when you choose to install them. Import
files only from a Windows copy you have a license for.
