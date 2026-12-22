<div align="center">

# NeoWin

**A complete Windows 11 inspired theme for KDE Plasma 6.**

Light and dark variants for automatic day/night switching, plus a MacOS/Gnome style panel layout.

[![License: GPL v3+](https://img.shields.io/badge/License-GPLv3+-blue.svg)](LICENSE)
[![KDE Plasma 6](https://img.shields.io/badge/KDE-Plasma%206-1d99f3.svg)](https://kde.org/plasma-desktop/)
[![Qt 6](https://img.shields.io/badge/Qt-6-41cd52.svg)](https://www.qt.io/)
[![Wayland & X11](https://img.shields.io/badge/session-Wayland%20%7C%20X11-lightgrey.svg)](#requirements)

[Quick Start](#quick-start) · [Components](#components) · [Icon Theme](#icon-theme-coverage) · [License](#license)

</div>

---

## Components

All bundled components are free software; none were modified beyond packaging (the icon theme adds extra app-ID symlinks for full KDE coverage — see [Icon Theme Coverage](#icon-theme-coverage)).

| Component | Dark | Light | Author | Source | License |
|---|---|---|---|---|---|
| **Window Decoration** | Willow Dark (opaque default) | Willow Light (opaque default) | doncsugar | [willow-theme](https://github.com/doncsugar/willow-theme) · blur variants [2134749](https://store.kde.org/p/2134749) · [2134747](https://store.kde.org/p/2134747) | GPL-3.0 |
| **Icons** | NeoWin (adapts via color scheme) | ← same | zayronXIO | [1977340](https://store.kde.org/p/1977340) · [GitHub](https://github.com/ArcticLinguistics/Windows-Eleven) | AGPL-3.0 |
| **Application Style** | Breeze | Breeze | KDE | shipped with Plasma | LGPL-2.0+ |
| **Plasma Style** | Utterly-Round (dark shell) | Utterly-Round-Day (light widget cards, dark panel) | himdek (Himprakash Deka) | [1901768](https://store.kde.org/p/1901768) · [GitHub](https://github.com/HimDek/Utterly-Round-Plasma-Style) | GPL-2.0-or-later |
| **Color Scheme** | NeoWin Dark | NeoWin Light | TuxLux40 | this repo | GPL-3.0-or-later |
| **Cursors** | WinSur Dark | WinSur White | yeyushengfan258 | [1423341](https://store.kde.org/p/1423341) · [1381566](https://store.kde.org/p/1381566) | GPL-3.0 |
| **Sound Theme** | Win11 | ← same | Microsoft Corp. | various free download sites | see [disclaimer](#sound-samples-disclaimer) |
| **Splash Screen** | None | None | — | — | — |

---

## Quick Start

```bash
git clone https://github.com/TuxLux40/NeoWin.git ~/git/NeoWin
cd ~/git/NeoWin
./install.sh install          # Install assets, apply config, enable auto switching
```

> [!TIP]
> After install, tweak the dark/light schedule in **System Settings → Colors & Themes → Behavior**.

---

## Commands

```
./install.sh install              # Install all assets + configure KDE (panel included)
./install.sh install --no-panel   # Install without touching the panel layout
./install.sh refresh              # Clear caches + restart Plasma (apply changes live)
./install.sh wallpaper            # Bing Picture of the Day on all desktops
./install.sh wallpaper apod       # NASA APOD (or: unsplash, wcpotd, noaa, flickr)
./install.sh uninstall            # Remove everything
```

---

## Window decorations

NeoWin installs eight Willow Aurorae themes:

- **Default (Wayland-stable):** `Willow Dark` at night and `Willow Light` during the day. These titlebars are opaque and do not enable KWin behind-blur.
- **Optional:** `Willow Dark Blur`, `Willow Light Blur`, and the Alt button variants. The Blur themes keep the translucent titlebar look, but KWin may flicker or jitter those titlebars on Wayland.

To use a Blur variant, open **System Settings → Colors & Themes → Window Decorations** and select it. Re-running `./install.sh install` restores the opaque defaults.

## Auto Dark/Light Switching

The installer enables KDE's built-in `AutomaticLookAndFeel` feature, which switches between `neowin-dark` at night and `neowin-twilight` during the day. You can adjust the schedule in:

> **System Settings → Colors & Themes → Night Color**

Night Color **Mode=0** (automatic location) needs the `geoclue` / geoclue2 service. If that package is missing, `install.sh` warns and does **not** write `Mode=0`. Safe alternatives that work without geoclue2:

- **Fixed times** (`Mode=2`) — sunrise 07:00 / sunset 19:00 by default
- **Manual location** (`Mode=1`) — set latitude and longitude in Night Color settings

A non-interactive install applies fixed times when `Mode=0` has no working schedule, so switching is not left silently stuck.

---

## Desktop widget readability

Desktop plasmoids (clock, notes, and similar) use the window text color. In day/twilight mode that color is dark, so text disappears on a dark wallpaper when the widget has no background.

NeoWin now installs **Utterly-Round-Day** for light and twilight look-and-feel packages. Desktop widget cards use a light background with dark text, while the panel stays dark. The plasma theme also enables the Background Contrast effect.

If a widget is still hard to read over the wallpaper:

1. Right-click the widget → **Background** → enable the standard background, or
2. Choose the **shadow** background, which adds a drop shadow and inverts the text color.

Do not set `[Colors:Window] ForegroundNormal` to white in the light or twilight color schemes — that value is also used by application windows.

---

## Panel Layout

The saved panel layout includes:
- **Top panel**: App launcher (KickerDash with CachyOS icon), Virtual Desktop Pager, App Menu, spacers, Digital Clock, System Tray
- **Bottom panel**: Icon-only Task Manager

> [!NOTE]
> The panel layout is applied automatically during `install`. Pass `--no-panel` to skip it and leave your existing panels untouched.

---

## Icon Theme Coverage

The NeoWin icon theme is based on [Windows-Eleven](https://github.com/ArcticLinguistics/Windows-Eleven) by zayronxio, with additional symlinks for complete KDE coverage:

- **6,600+ icons** across actions, apps, categories, devices, emblems, mimes, places, status
- All `org.kde.*` app names mapped (Dolphin, Konsole, Kate, Okular, Discover, Spectacle, etc.)
- Flatpak app IDs mapped (Firefox, Thunderbird, LibreOffice, VLC, etc.)
- Full sidebar coverage for Dolphin, Discover, System Settings
- `FollowsColorScheme=true` — symbolic icons automatically adapt to light/dark
- Falls back to Breeze → hicolor for any remaining gaps
- Validate locally with `python3 scripts/validate-icon-theme.py`
- Validate window decorations with `python3 scripts/validate-aurorae-themes.py`

---

## Requirements

| Requirement | Notes |
|---|---|
| **Desktop** | KDE Plasma 6 (Qt 6 / KF6) |
| **Session** | Wayland or X11 |
| **Tools** | `kwriteconfig6`, `kbuildsycoca6`, `lookandfeeltool` (or `plasma-apply-lookandfeel`), `qdbus6` — all shipped with Plasma 6 |
| **Night Color location** | `geoclue` / geoclue2 is required only for automatic location (`Mode=0`). Fixed times and manual location work without it |

---

## License

**First-party work** in this repository — `install.sh`, the `look-and-feel/neowin-{dark,light}/` packages, the `color-schemes/NeoWin{Dark,Light}.colors` files, the icon-theme app-ID symlinks added on top of Windows-Eleven, the sound-event mappings, `panel-layout/`, and all documentation — is licensed under the **GNU General Public License v3.0 or later** (`SPDX: GPL-3.0-or-later`). See [LICENSE](LICENSE) for the full text.

You are free to use, study, modify, and redistribute NeoWin under the terms of that license. Attribution to the upstream authors listed in the Components table is required by their individual licenses and must be preserved in any redistribution.

**Bundled components** retain their upstream licenses as listed in the Components table — GPL-3.0, GPL-2.0-or-later, LGPL-2.0+, and AGPL-3.0 are all mutually compatible with GPL-3.0-or-later, so the combined repository can be redistributed as a whole under GPL-3.0-or-later.

### Sound samples disclaimer

> [!IMPORTANT]
> The `.wav` files under `sounds/win11-kde/`, `sounds/win10/`, `sounds/win7/`, and `sounds/winxp/` are original Microsoft Windows sound assets, collected from various free download sites on the web. They are bundled here purely for personal, non-commercial use as a nostalgia feature for Linux desktops. No ownership is claimed over these files — Microsoft retains all rights to the audio itself. NeoWin only claims authorship of the *mapping* of those files to freedesktop sound-event names (the `index.theme` files and directory layout), which is covered by the repository license above. If Microsoft or any rights holder objects to their inclusion, open an issue and they will be removed.
