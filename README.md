# ThinkOS

A Linux operating system with a classic desktop and a **real-Windows subsystem**.

![ThinkOS desktop: Start menu, classic taskbar, and My Computer showing Linux, Program Files, Users and Windows](docs/screenshot.png)

- **Classic look:** silver 3D bevels, navy title bars, a bottom taskbar with a
  **Start** button, a clock in a sunken tray, double-click desktop icons
  ("My Computer", "My Documents", "Recycle Bin").
- **C:\\-style folders at the top of the disk:**

  | Folder           | What's in it |
  |------------------|--------------|
  | `/Users`         | everyone's home folders (`/home` points here) |
  | `/Program Files` | third-party applications (`/opt` points here) |
  | `/Windows`       | the real-Windows subsystem: Windows VM disk, installers, tools, plus `Fonts`, `Temp`, `System32` shortcuts |
  | `/Linux`         | shortcuts to the standard Linux folders (`bin`, `etc`, `usr`, `var` …) |

  The standard Linux folders stay where they are (programs need them there).
  A `/.hidden` file hides them in file managers that read it, so the top of the disk
  shows the four folders above.
- **Genuine Windows, not Wine.** ThinkOS runs real Microsoft Windows 10/11 in a
  hardware-accelerated KVM virtual machine (UEFI, Secure Boot, TPM 2.0). Windows
  programs then open **as ordinary windows on the ThinkOS desktop** through RDP
  RemoteApp, and double-clicking a `.exe` or `.msi` opens it in Windows.

Based on Debian 12 "bookworm" with XFCE, built with `live-build` as a bootable live ISO
that includes an installer (Calamares).

## About "real Windows"

ThinkOS does **not** include Windows. Windows is Microsoft's software: you supply your
own installer `.iso` (Microsoft offers it as a free download) and a license.
ReactOS takes a different route: it re-implements Windows from scratch. Wine translates
Windows calls to Linux. ThinkOS runs the actual Windows code, unmodified, in a
virtual machine. It costs some RAM and disk, and in return everything that runs
on Windows runs here.

What you need:

- A CPU with virtualization turned on (Intel VT-x / AMD-V) in the BIOS/UEFI settings.
- 8 GB of RAM or more, and about 64 GB of free disk for Windows.
- **Windows Pro, Enterprise or Education** for single apps in their own windows
  (RemoteApp). Windows Home can't accept Remote Desktop: it still works, but only
  as a full desktop in a console window (`Windows (console)`).
- Use an **installed** ThinkOS for the Windows VM. In the live session everything is
  held in RAM.

## Using Windows on ThinkOS

1. Put your Windows `.iso` in `/Windows/Installers` (or anywhere).
2. Double-click **Windows Setup** on the desktop. Choose the `.iso`, a disk size and
   the amount of memory. The Windows installer opens in a window. Install as usual and
   **create an account with a password**.
3. In Windows, open the **THINKOS_TOOLS** CD drive. Right-click
   `enable-remoteapp.bat` and choose **Run as administrator**. Restart Windows.
4. Double-click **Windows Desktop** and enter your Windows user name and password.

From then on:

| You want to…                          | Do this |
|---------------------------------------|---------|
| Open a Windows program in its own window | Start → *Windows File Explorer*, or `thinkos-windows app notepad`, or `thinkos-windows app "C:\Program Files\App\app.exe"` |
| Run a downloaded `.exe` / `.msi`         | Double-click it anywhere under `/Users` |
| See the whole Windows desktop            | **Windows Desktop** icon, or `thinkos-windows desktop` |
| Shut Windows down                        | Start → *Shut Down Windows*, or `thinkos-windows stop` |
| Change the saved Windows password        | `thinkos-windows credentials` |

Windows starts automatically (headless) the first time you open a Windows program,
and while connected, your ThinkOS `/Users` folder appears in Windows as
`\\tsclient\Users`.

The Windows user name and password are saved in `~/.config/thinkos/windows.conf`,
readable only by you.

## Building the ISO

You need Docker, or a Debian 12 machine with `live-build` (run as root).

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
Dockerfile.build            Debian 12 + live-build build environment
tools/gen_theme.py          draws the window-frame pieces, buttons, wallpaper and logo
iso/auto/config             live-build options (bookworm, amd64, hybrid ISO, boot options)
iso/config/package-lists/   packages in the image
iso/config/hooks/normal/    build-time scripts: folder layout, icons/wallpaper, branding
iso/config/includes.chroot_after_packages/   files copied into the image:
    usr/local/sbin/thinkos-layout      creates /Users /Program Files /Windows /Linux
    usr/local/bin/thinkos-windows      the real-Windows subsystem (QEMU/KVM + FreeRDP)
    usr/local/bin/thinkos-firstlogin   per-user first-login setup
    usr/local/share/thinkos/windows-tools/   files used inside Windows (enable-remoteapp.bat/.reg)
    usr/share/themes/ThinkClassic/     GTK 2/3 + xfwm4 classic theme
    etc/skel/                          default desktop, taskbar and settings for new users
```

The Start menu (whiskermenu 2.7 in Debian 12) is configured in
`etc/xdg/xfce4/whiskermenu/defaults.rc`. The taskbar layout is in `etc/skel/.config/xfce4/`.

After editing `tools/gen_theme.py`, run `python3 tools/gen_theme.py` and commit the output.

## Artwork and credits

The ThinkClassic theme, window frames, buttons, wallpaper and logo are original and
drawn by `tools/gen_theme.py` and `gtk.css`. The build downloads the third-party
[Chicago95](https://github.com/grassmunk/Chicago95) retro icon set (GPL-3.0/MIT). If
that download fails, it falls back to `elementary-xfce` icons.
ThinkOS is not affiliated with Microsoft. "Windows" refers to the software you install
yourself.
