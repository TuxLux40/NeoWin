# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

NeoWin is a self-contained KDE Plasma 6 theme repository that replicates a Windows 11 aesthetic on Linux. It bundles every asset needed to fully theme a KDE desktop — icons, window decorations, cursors, plasma style, color schemes, sound themes, and panel layout — into a single repo with a bash installer. The goal is: clone, run one command, get a polished Win11-style desktop with automatic light/dark switching.

## Owner's Environment

- **OS**: Arch Linux (CachyOS)
- **Desktop**: KDE Plasma 6, Wayland
- **Shell**: fish
- **Monitors**: 3 screens
- **Repo location**: `~/Projects/NeoWin/`

## Commands

All operations go through `./install.sh` (bash, `set -euo pipefail`). CI runs `bash -n`, `shellcheck`, `python3 scripts/validate-icon-theme.py`, and `python3 scripts/validate-aurorae-themes.py`.

```bash
./install.sh install              # Copy assets to ~/.local/share + apply KDE config
./install.sh uninstall            # Remove all installed assets
./install.sh restore-panel        # Copy panel-layout/ over ~/.config/plasma-org.kde.plasma.desktop-appletsrc
./install.sh wallpaper            # Set Picture of the Day wallpaper (default provider: bing)
./install.sh wallpaper apod       # Use NASA APOD provider instead
./install.sh help
```

After `restore-panel`, Plasma shell must restart:
```bash
kquitapp6 plasmashell && kstart plasmashell
```

To force-refresh caches / reload KWin manually:
```bash
kbuildsycoca6 --noincremental
qdbus6 org.kde.KWin /KWin reconfigure
```

## Installer Internals

`install.sh` has these functions: `install_assets`, `apply_config`, `restore_panel`, `wallpaper`, `refresh`, `uninstall`.

**`install_assets`** copies into XDG dirs:
- `icons/win11-kde/` → `~/.local/share/icons/NeoWin` (on-disk dir renamed during copy; source dir keeps legacy name)
- `aurorae/Willow{Dark,Light}{,Alt,Blur,BlurAlt}/` → `~/.local/share/aurorae/themes/`
- `cursors/WinSur-{dark,white}-cursors/` → `~/.local/share/icons/`
- `plasma-theme/Utterly-Round` and `plasma-theme/Utterly-Round-Day` → `~/.local/share/plasma/desktoptheme/`
- `color-schemes/NeoWin{Dark,Light,Twilight}.colors` → `~/.local/share/color-schemes/`
- `look-and-feel/neowin-{dark,light,twilight}/` → `~/.local/share/plasma/look-and-feel/`
- `sounds/win11-kde/` → `~/.local/share/sounds/neowin`
- Runs `kbuildsycoca6 --noincremental` at the end.

**`apply_config`** writes via `kwriteconfig6` (falls back to `kwriteconfig5`):
- `kdeglobals [KDE] AutomaticLookAndFeel=true`, `DefaultDarkLookAndFeel=neowin-dark`, `DefaultLightLookAndFeel=neowin-twilight`
- `kdeglobals [Icons] Theme=NeoWin`, `[KDE] widgetStyle=kvantum`, `[Sounds] Theme=neowin`
- `kwinrc [org.kde.kdecoration2] library=org.kde.kwin.aurorae.v2`, `theme=__aurorae__svg__WillowDark`, `BorderSize=NoSides`, `BorderSizeAuto=false`, `ButtonsOnLeft=M`
- `kwinrc [TabBox] LayoutName=coverswitch` (Alt+Tab cover switch)
- `kwinrc [Plugins] blurEnabled=true`, `[Effect-blur] BlurStrength=13`, `[NightColor] Active=true`
- `plasmarc [Theme] name=Utterly-Round`
- `ksplashrc [KSplash] Engine=none`, `Theme=None`
- Calls `configure_night_color()` to validate the Night Color schedule (see Auto Dark/Light Switching below); only changes `Mode` if the schedule is broken (mode=0 + no transitions).
- Detects current `daylight` state via `qdbus6 org.kde.KWin.NightLight` and applies `neowin-twilight` or `neowin-dark` accordingly (falls back to dark if no session).
- Reloads KWin via `qdbus6 org.kde.KWin /KWin reconfigure`, then reloads the `lookandfeelautoswitcher` kded module so it re-evaluates immediately.
- The dark window decoration is written directly into `kwinrc`; on day switch KDE overrides it from the `neowin-twilight` LAF package (WillowLight). Opaque Willow decorations are the default because they do not enable KWin behind-blur. The `*Blur*` variants remain installed as optional decorations.

**`restore_panel`** copies `panel-layout/plasma-org.kde.plasma.desktop-appletsrc` over `~/.config/plasma-org.kde.plasma.desktop-appletsrc`. Not called from `install`.

**`wallpaper [provider]`** pokes plasmashell via `qdbus6 org.kde.plasmashell /PlasmaShell evaluateScript` to switch every desktop's wallpaper plugin to `org.kde.potd` (Picture of the Day) with the given provider (default `bing`; e.g. `apod`, `unsplash`, `noaa`, etc.). Requires Plasma to be running. Not called from `install`.

**`reload_plasma`** runs `kbuildsycoca6 --noincremental`, pings KWin with `qdbus6 /KWin reconfigure`, then `kquitapp6 plasmashell` + `kstart plasmashell` to force-reload everything. Called at the end of `install` so theme/icon/color changes show up without the user having to log out.

## Repo Structure

```
NeoWin/
├── install.sh                  # Main installer (install, uninstall, restore-panel, wallpaper)
├── README.md
├── CLAUDE.md                   # This file
├── .gitignore
├── icons/win11-kde/            # Icon theme (~34k files, based on Windows-Eleven)
│   └── index.theme             # Name=NeoWin, FollowsColorScheme=true, Inherits=breeze,hicolor
├── aurorae/                    # Willow window decorations (opaque default + optional blur)
│   ├── WillowDark/             # Default dark decoration (opaque, Wayland-stable)
│   ├── WillowDarkAlt/
│   ├── WillowLight/            # Default light/twilight decoration (opaque, Wayland-stable)
│   ├── WillowLightAlt/
│   ├── WillowDarkBlur/         # Optional translucent + KWin behind-blur
│   ├── WillowDarkBlurAlt/
│   ├── WillowLightBlur/
│   └── WillowLightBlurAlt/
├── cursors/                    # WinSur cursor themes
│   ├── WinSur-dark-cursors/
│   └── WinSur-white-cursors/
├── plasma-theme/Utterly-Round/ # Plasma desktop theme (blur + transparency)
├── color-schemes/              # WillowBlur color schemes
│   ├── NeoWinDark.colors       # Name=NeoWin Dark (Willow Dark palette)
│   ├── NeoWinLight.colors      # Name=NeoWin Light (Willow Light palette, kept but not auto-switched)
│   └── NeoWinTwilight.colors   # Name=NeoWin Twilight (light apps, dark Complementary for panel/dashboard)
├── look-and-feel/              # KDE look-and-feel packages for auto switching
│   ├── neowin-dark/            # Id=neowin-dark, wires up dark cursor/colors/decoration
│   ├── neowin-light/           # Id=neowin-light, installed but not used by auto-switch
│   └── neowin-twilight/        # Id=neowin-twilight, day variant: light apps + dark cursors, auto-switched at sunrise
├── sounds/win11-kde/           # Win11 sound theme (44 events, freedesktop names)
├── panel-layout/               # Saved panel config (top bar + bottom taskbar)
└── config/                     # Reference config snapshots (kwinrc, plasmarc, kdeglobals)
```

## Icon Architecture

### How KDE Resolves Icons by Area

The icon loader searches ALL declared directories by name. `Context=` in `index.theme` is a hint for size preference, not a hard filter. An icon found in any declared directory at any matching size will be used.

| UI area | Context dir | Sizes | Icon names |
|---|---|---|---|
| Dolphin sidebar (Places) | `places/` | 16–48px | `user-home`, `folder-documents`, `folder-download`, `folder-music`, `folder-pictures`, `folder-videos`, `user-trash`, `user-desktop`, `network-server` |
| Discover category sidebar | `categories/` | 32px + symbolic | `applications-games`, `-graphics`, `-multimedia`, `-internet`, `-network`, `-system`, `-utilities`, `-office`, `-development`, `-education`, `-other`, `-science`, `-addons` |
| System Settings sidebar | `apps/scalable/` (fallthrough) | 22px | `preferences-desktop-font`, `preferences-desktop-display`, `preferences-desktop-mouse`, `preferences-system-network`, `preferences-system-login`, `preferences-system-windows`, `preferences-security`, `preferences-system`, etc. |
| App launcher / taskbar | `apps/scalable/` | scalable | App `.desktop` `Icon=` value — modern KDE uses `org.kde.*` names; legacy uses short names |
| Systray | `status/` | 16–22px | **Upstream limitation** — see below |

### Critical: `apps/scalable` Serves System Settings Icons

`apps/scalable` declares `MinSize=16, MaxSize=512`. This means every `preferences-*.svg` in that directory (90+ files) is served when System Settings requests them at 22px. **No separate `preferences/` context directory is needed.** Adding one would be redundant.

### Inheritance Chain

NeoWin → breeze → hicolor

Anything not in NeoWin falls back to Breeze. This is intentional for icons without a clear Windows equivalent.

### Intentional Breeze Fallbacks

| Icon | Area | Why no Windows mapping |
|---|---|---|
| `plasma` | Discover "Plasma Add-ons" category | KDE-specific, no Win11 equivalent |
| All systray applet icons | Systray | Plasma 6 hardcodes `-symbolic` + monochrome tint regardless of icon theme |
| `applications-accessories-symbolic` | Discover "Accessories" category | Mapped to `applications-utilities-symbolic` (closest match) |

### What Was Added vs What Already Existed

All Dolphin sidebar icons were already covered. Discover categories were mostly covered — only `applications-network` was missing (symlinked to `applications-internet`). System Settings sidebar icons were already covered via `apps/scalable/` MinSize=16 passthrough. Short-name aliases `dolphin` and `accessories-archive-manager` were missing and added.

### What NOT to Do

- Do not add a `preferences/` context directory — it's redundant, `apps/scalable` already covers it
- Do not add icons for systray applets in `status/` to fix colors — Plasma 6 forces monochrome tinting regardless
- Do not remove the `FollowsColorScheme=true` from `index.theme` — it enables symbolic icons to adapt to light/dark automatically

### Sources & Databases for Icon Work

When extending or auditing the icon theme, use these authoritative references instead of guessing or vibe-coding:

- **freedesktop.org standards** (the foundation everything builds on):
  - Icon Naming Specification: https://specifications.freedesktop.org/icon-naming-spec/latest/
  - Icon Theme Specification: https://specifications.freedesktop.org/icon-theme-spec/latest/
- **KDE/Plasma official guidance**:
  - https://develop.kde.org/docs/features/additional-features/icons/
  - Human Interface Guidelines (icons section): https://develop.kde.org/hig/icons/
  - Critical Plasma 6 changes (symbolic `-symbolic` suffix, everything now comes from the system icon theme): https://pointieststick.com/2023/08/12/how-all-this-icon-stuff-is-going-to-work-in-plasma-6/
- **Reference implementation (what names Plasma + stock apps actually request today)**:
  - Install `plasma-sdk` and use the **Icon Explorer** tool to browse Breeze by category/name.
  - Source: https://invent.kde.org/plasma/breeze-icons (or the GitHub mirror).
- **Upstream for NeoWin's icon base**:
  - https://github.com/zayronxio/windows-eleven-skin (the `icons/` subdirectory is the origin of `icons/win11-kde/`).
  - Store page: https://store.kde.org/p/1977340
- **Practical discovery on your machine**:
  - `kiconfinder6 <name>` — tells you exactly which file (and theme) currently wins.
  - Runtime logging: `QT_LOGGING_RULES="kf.icon.*=true" <app>`
  - Static analysis: `strings` on KIO plugins, Dolphin, etc. (e.g. `recentlyused.so`).
- **Other Win11-style icon sources** (for filling real gaps):
  - Other community ports on store.kde.org / opendesktop (search "windows 11" icon theme).
  - Related work by zayronXIO (MacOS-style icon sets for visual reference).
  - **Never** mass-copy Breeze SVGs. Symlink to the closest good Win11-style asset you already have, or create a minimal adaptation that matches the existing style (gradients, ColorScheme classes, etc.).

See the companion file `icons/MAPPINGS.md` for a practical quick-start workflow and current priority name lists.

### Icon Maintenance & Audit Process

Previous AI-assisted sessions produced many ad-hoc symlinks and some duplication. Going forward we use a repeatable process:

1. **Identify the real name** an app or widget is requesting (use the sources above — never assume).
2. **Check current resolution**: `kiconfinder6 <name>` (note whether it comes from NeoWin or falls back to breeze).
3. **Add the mapping** using the documented symlink pattern in the correct context directory (see `index.theme` + the table earlier in this section). Also handle the `-symbolic` variant and `@2x` scales when relevant.
4. **Test**:
   - Re-run `kiconfinder6`.
   - `./install.sh install` (or just the icon copy step) + `kbuildsycoca6 --noincremental`.
   - Exercise the UI element in the real app (Dolphin sidebar + context menu, file picker, System Settings, etc.) in both light and dark mode.
5. **Document** the addition in `icons/MAPPINGS.md` and (if significant) here in CLAUDE.md.
6. **Audit periodically** with the Icon Explorer + targeted `kiconfinder6` runs against the priority lists in MAPPINGS.md.

See `icons/MAPPINGS.md` for the current quick-start commands, duplication policy, and high-priority name lists (Recent/History, core context-menu actions, etc.).

---

## Color Architecture

Understanding this model prevents circular bugs. There are **two independent color systems** in KDE Plasma that do not talk to each other.

### Layer A — Kirigami/Qt widget colors (text, labels, buttons in QML)

**Source: always the active KDE color scheme** (`kdeglobals` → `NeoWinLight/Dark.colors`).
The plasma theme's `colors` file does **not** affect this layer.

Which group from the color scheme is used depends on the containment's `colorSet`:

| Context | colorSet | Color scheme group |
|---|---|---|
| Lock screen clock | `Complementary` | `[Colors:Complementary]` |
| Panel plasmoids (clock, systray text) | `Complementary` (inherited) | `[Colors:Complementary]` |
| Desktop plasmoids (clock widget text) | `Window` | `[Colors:Window]` |
| App window chrome | `Window` | `[Colors:Window]` |
| App lists / file managers | `View` | `[Colors:View]` |
| Toolbars / app headers | `Header` | `[Colors:Header]` |
| Tooltips | `Tooltip` | `[Colors:Tooltip]` |
| Selected text / items | `Selection` | `[Colors:Selection]` |

### Layer B — KSvg/SVG rendering (panel background, widget frames, borders)

**Source: plasma theme `colors` file if present; otherwise falls back to the active KDE color scheme.**
KSvg substitutes CSS classes in SVG files:

| CSS class in SVG | Maps to |
|---|---|
| `.ColorScheme-Background` | `Colors:Window.BackgroundNormal` |
| `.ColorScheme-Text` | `Colors:Window.ForegroundNormal` |
| `.ColorScheme-Highlight` | `Colors:Selection.BackgroundNormal` |
| `.ColorScheme-HighlightedText` | `Colors:Selection.ForegroundNormal` |

Utterly-Round's metadata declares `"follows all color scheme"` — its SVG files use these CSS classes throughout, so they adapt automatically without a `colors` file.

### Full What-Controls-What Map

| Visual element | Layer | Driven by |
|---|---|---|
| Lock screen clock text | A | `NeoWinLight/Dark.colors [Colors:Complementary] ForegroundNormal` |
| Panel background color | B | `Utterly-Round` SVG → `[Colors:Window] BackgroundNormal` from active scheme |
| Panel clock / systray text | A | `[Colors:Complementary] ForegroundNormal` |
| Desktop widget text | A | `[Colors:Window] ForegroundNormal` |
| Desktop widget background | B | `Utterly-Round` SVG → `[Colors:Window] BackgroundNormal` from active scheme |
| App window text & bg | A | `[Colors:Window]` |
| File manager lists | A | `[Colors:View]` |
| Toolbar / header areas | A | `[Colors:Header]` |
| Tooltips | A | `[Colors:Tooltip]` |
| Window titlebar text/bg | Aurorae SVG + `[WM]` | `[WM] activeForeground / activeBackground` in color scheme |
| Auto dark/light trigger | kded plugin | `kdeglobals AutomaticLookAndFeel` + Night Color |

### NeoWin Invariants — DO NOT CHANGE THESE

**`[Colors:Complementary]` must be identical in both light and dark schemes** (dark bg + white text):
- Lock screen renders on an always-dark blurred wallpaper — needs white text regardless of mode
- Panel plasmoids inherit Complementary — same requirement
- NeoWinLight, NeoWinTwilight, and NeoWinDark all set: `BackgroundNormal=42,46,50` / `ForegroundNormal=252,252,252`
- Never "fix" this to a light bg in any of the schemes — it will break the panel or lock screen

**Lock screen always uses a dedicated QML override shipped in the LAF packages**
- Even with correct `[Colors:Complementary]`, the stock `LockScreenUi.qml` + Breeze `Clock.qml` can fail to pick up light `textColor` for custom light LAFs (inheritance / timing / greeter context issues observed after the 2026-05 color scheme fix).
- `neowin-light` ships `contents/lockscreen/` (full snapshot of the Plasma shell's lockscreen QMLs + 1-line patch in `LockScreenUi.qml` that does `Kirigami.Theme.textColor: "#fcfcfc"` right after setting `colorSet: Complementary`).
- `neowin-dark` and `neowin-twilight` also ship `contents/lockscreen/` — twilight copies from dark since the lockscreen is intentionally dark in twilight mode (no patch fight needed).
- Maintenance: when Plasma updates the lockscreen QML, diff the stock files and re-apply the tiny patch to `neowin-light`, then re-copy to `neowin-dark` and `neowin-twilight` (and update this note with the Plasma version tested).

**Night uses `Utterly-Round` with a dark `colors` file. Day/twilight uses `Utterly-Round-Day`:**
- Plasma 6 paints the **panel background** from `[Colors:Window]`, which is light in NeoWinTwilight.
- `Utterly-Round/colors` stays a dark copy of `NeoWinDark.colors` so the night shell is dark.
- `Utterly-Round-Day` ships twilight-like Window colors so desktop widget cards are light with dark
  text. Panel, tooltip, and dialog chrome in that theme are hardcoded dark (`#191919`) so the shell
  stays dark in twilight. Complementary stays dark for panel text and the lock screen.
- Both themes enable `[ContrastEffect]` in `plasmarc`.
- Look-and-feel defaults: `neowin-dark` → `Utterly-Round`; `neowin-light` and `neowin-twilight` →
  `Utterly-Round-Day`.
- Do not delete either `colors` file. Do not set Window `ForegroundNormal` to white in light/twilight.

### Common Changes Guide

**Changing accent color:**
Edit `DecorationFocus`, `DecorationHover`, `ForegroundActive` in all `[Colors:*]` groups in `NeoWinDark.colors`, `NeoWinLight.colors`, and `NeoWinTwilight.colors`. Current: `0,120,212` (Windows 11 blue) in light/twilight, `61,174,233` in dark.

**Making the panel look different:**
The panel background comes from `plasma-theme/Utterly-Round/widgets/panel-background.svgz` via `.ColorScheme-Background` → `[Colors:Window].BackgroundNormal` in the active scheme. To change panel background: edit the SVG directly, or change `BackgroundNormal` in `[Colors:Window]` (affects all window backgrounds too).

**Changing desktop widget appearance:**
Same path as panel — `widgets/background.svgz` uses the same CSS classes. Text color comes from `[Colors:Window].ForegroundNormal` in the KDE color scheme.

**Adding a new plasmoid and its text looks wrong:**
Find which `colorSet` the plasmoid or its containment sets, then adjust the corresponding `[Colors:*]` group in the color schemes.

**What NOT to do:**
- Do not delete `plasma-theme/Utterly-Round/colors` — it is intentional and keeps the panel/shell dark in twilight (see the dedicated note above)
- Do not change `[Colors:Complementary]` in NeoWinLight or NeoWinTwilight to light values — breaks lock screen clock and panel text
- Do not set `[Colors:Window].ForegroundNormal` to white in NeoWinLight or NeoWinTwilight — breaks all app window text

---

## How It Works

### Install Flow
`./install.sh install` does two things:
1. **install_assets()** — copies all theme files to XDG directories under `~/.local/share/`
2. **apply_config()** — uses `kwriteconfig6` to set all KDE config keys, then applies the correct look-and-feel for the current time of day

### Auto Dark/Light Switching

**Mechanism (Plasma 6.1+):** A kded6 plugin (`lookandfeelautoswitcher.so`) subscribes to KWin NightLight's `daylight` D-Bus property. When it changes (sunrise/sunset transition), the plugin calls `lookandfeeltool` to swap the entire look-and-feel package — cursors, colors, window decoration — atomically.

Config keys written to `kdeglobals [KDE]`:
- `AutomaticLookAndFeel=true`
- `DefaultDarkLookAndFeel=neowin-dark`
- `DefaultLightLookAndFeel=neowin-twilight`

**Critical dependency: KWin NightLight must have a working schedule.** The autoswitcher only fires when `daylight` transitions between `true` and `false`. If NightLight has no scheduled transitions (`scheduledTransitionDateTime=0`), the autoswitcher never fires and the theme is stuck. This happens when Night Color is in `Mode=0` (automatic location) but geoclue2 is not installed or not providing location data.

**What `apply_config` does on install/reinstall:**
1. Writes the `AutomaticLookAndFeel` keys
2. Calls `configure_night_color()` to check if NightLight has a working schedule:
   - If transitions are already scheduled → leaves Night Color untouched
   - If mode is non-zero (user set up location or fixed times) → leaves it untouched
   - If mode=0 with no transitions → detect whether geoclue2 is installed, warn if it is missing, never write `Mode=0`, and prompt: install geoclue2, fixed times, leave manual location, or skip. Non-interactive installs apply fixed times.
3. Queries `org.kde.KWin.NightLight.daylight` via D-Bus and applies `neowin-twilight` or `neowin-dark` to match current time (falls back to dark if no session)
4. Reloads the `lookandfeelautoswitcher` kded module so it re-evaluates immediately

**Night Color modes** (stored in `kwinrc [NightColor] Mode`):
- `0` — Automatic location via geoclue2 (requires `geoclue` package)
- `1` — Manual location (lat/lon in `kwinrc [Location]`, KWin computes sunrise/sunset)
- `2` — Fixed times (values in `kwinrc [Times] SunriseStart` / `SunsetStart`)
- `3` — Always on (night color active all the time, no switching)

Configure via System Settings → Colors & Themes → Night Color. The installer does **not** store or hardcode location data.

### Sound Theme System
`sounds/win11-kde/` has an `index.theme` and a `stereo/` directory with `.wav` files named after freedesktop sound event names (e.g., `dialog-error.wav`, `desktop-login.wav`). Installed as `~/.local/share/sounds/neowin/`. The `originals/` subdirectory holds the raw Windows `.wav` files; `stereo/` holds the freedesktop-mapped copies.

### Icon Theme
Based on [Windows-Eleven](https://github.com/ArcticLinguistics/Windows-Eleven) by zayronxio. Extended with symlinks for:
- All `org.kde.*` app IDs (Dolphin, Konsole, Kate, Okular, Discover, etc.)
- Flatpak app IDs (Firefox, Thunderbird, LibreOffice, VLC, etc.)
- KDE sidebar/category icons for full coverage in Dolphin, Discover, System Settings

`FollowsColorScheme=true` makes symbolic/monochrome icons adapt to light/dark automatically. Falls back to `breeze → hicolor` for any missing icons.

## Design Decisions

- **Breeze as application style**: Win11 doesn't have a faithful Qt widget style, and Breeze is the most stable/complete. The Windows look comes from icons + decorations + colors + plasma theme.
- **Utterly-Round for plasma theme**: Chosen for its blur/transparency support, which matches Win11's acrylic/mica aesthetic.
- **Willow for window decorations**: Closest to Win11's rounded window titlebars. Opaque `WillowDark` / `WillowLight` are the default because they stay stable on Wayland. The `*Blur*` variants remain available for users who want translucent titlebars with KWin behind-blur.
- **Willow color schemes**: Used instead of Breeze colors because they complement the Willow window decorations.
- **Single icon theme for both modes**: The icon theme uses `FollowsColorScheme=true` so one theme works for both light and dark without duplication.
- **No splash screen**: Intentional — cleaner boot experience.
- **Panel layout not auto-applied**: Avoids overwriting user's existing panel setup. Must be explicitly restored with `restore-panel`.

## Known Quirks / Gotchas

- The icon directory is still named `icons/win11-kde/` on disk (historical artifact), but `index.theme` sets `Name=NeoWin` so KDE sees it as "NeoWin".
- Color scheme files: `NeoWinDark.colors` / `NeoWinLight.colors` / `NeoWinTwilight.colors`. Internal `[General] ColorScheme=` key must match the filename stem (that's the ID KDE writes into `kdeglobals`); `Name=` is the display label.
- Sound event names in `stereo/` map freedesktop event names → Win11 `.wav` files from `originals/`. Verify semantic alignment when editing (e.g. `power-unplug` → Windows Hardware Remove, **not** Ringout).
- The repo is ~181MB due to bundled assets (icons are the biggest chunk at ~143MB).
- `config/` directory contains reference snapshots, not actively used by the installer.
- Auto dark/light switching requires a working Night Color schedule. `Mode=0` (automatic location) needs `geoclue` installed; without it, `daylight` stays `false` permanently and the autoswitcher never fires. The installer detects a missing geoclue2 package, warns, and never writes `Mode=0`. Use `Mode=1` (manual lat/lon) or `Mode=2` (fixed times) as alternatives — both work without geoclue.
- Lock screen clock color: see the "Lock screen always uses a dedicated QML override" section above (color scheme Complementary + LAF-shipped LockScreenUi.qml patch). The color-only attempt (commit 42548c4a) was insufficient on its own.

## Upstream Limitations (won't fix here)

- **Systray icons are monochrome by Plasma design.** Volume/network/bluetooth/brightness widgets in Plasma 6 hardcode `*-symbolic` icon names and force `ColorScheme-Text` tinting — colored icons bundled in NeoWin are not used for those widgets. Weather widget is an exception because it renders OpenWeatherMap PNGs directly. Fixing this would require patching Plasma widget sources upstream.
- **Optional Willow Blur titlebars can still flicker on Wayland.** The `Willow*Blur*` decorations use a translucent titlebar plus an Aurorae `mask-*` FrameSvg, which makes KWin recompute the behind-blur region on titlebar repaints. That compositor interaction is upstream. NeoWin now bundles opaque `WillowDark`, `WillowDarkAlt`, `WillowLight`, and `WillowLightAlt` and uses them by default, so a normal install gets a stable titlebar on Wayland. Users who want the translucent look can still select a Blur variant in System Settings → Window Decorations.
- **Desktop clock/widget text on a dark wallpaper with no widget background.** Desktop plasmoids use `colorSet: Kirigami.Theme.Window` → dark text in twilight/light. Utterly-Round-Day gives widgets that *have* a background a light card. Widgets with background disabled still paint text directly on the wallpaper; enable the standard or shadow background in that case. Shadow background adds a drop shadow and inverts text color. Setting Window `ForegroundNormal` to white would break app window text.
- **Application Dashboard and power/leave menu are dark in twilight mode — this is intentional.** Both inherit `colorSet: Kirigami.Theme.Complementary` from the panel containment. NeoWin's `[Colors:Complementary]` is intentionally dark (required for panel text and lock screen). The `neowin-twilight` LAF embraces this: panel/dashboard dark, app windows light. Making them light would require patching applet QML upstream.

## Goals & Intentions

1. **Portable theme backup**: Clone this repo on any KDE Plasma 6 system, run `install.sh install`, and get the exact same desktop appearance.
2. **Complete coverage**: Every visible UI element should be themed — no fallback to generic KDE defaults that break the aesthetic.
3. **Clean dark/twilight switching**: Both variants look polished. Twilight (day) = light app windows + dark panel/dashboard. Dark (night) = fully dark.
4. **Minimal dependencies**: Only requires standard KDE tools (`kwriteconfig6`, `lookandfeeltool`, `kbuildsycoca6`). No Python, no extra packages.

## What Could Be Improved

- Rename `icons/win11-kde/` directory to `icons/neowin/` for consistency (requires re-commit of ~34k files).
- Add a `--dry-run` flag to the installer.
- Bundle actual wallpaper images (installer's `wallpaper` cmd just wires up KDE's POTD plugin; no static images shipped).
- GTK theme integration (user has a separate `~/.themes/Windows10` GTK theme that needed fixes).
- Upstream the icon symlink additions back to the Windows-Eleven project.
- Add screenshots to README.
