#!/usr/bin/env python3
"""Validate bundled Aurorae window decorations for CI and local audits.

Checks:
- opaque Willow defaults and optional Blur variants are present
- metadata.json / metadata.desktop / <Theme>rc files exist and agree
- decoration and button SVGs parse as XML and expose required FrameSvg IDs
- non-blur variants disable blur (Blur=false, no mask-* elements, opaque titlebar)
- blur variants keep a complete mask FrameSvg
- install.sh and look-and-feel defaults select the opaque Willow decorations
- install.sh passes bash -n
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AURORAE = ROOT / "aurorae"
INSTALL = ROOT / "install.sh"

OPAQUE_THEMES = ("WillowDark", "WillowDarkAlt", "WillowLight", "WillowLightAlt")
BLUR_THEMES = (
    "WillowDarkBlur",
    "WillowDarkBlurAlt",
    "WillowLightBlur",
    "WillowLightBlurAlt",
)
ALL_THEMES = OPAQUE_THEMES + BLUR_THEMES

REQUIRED_BUTTONS = (
    "close.svg",
    "minimize.svg",
    "maximize.svg",
    "restore.svg",
)
OPTIONAL_BUTTONS = (
    "alldesktops.svg",
    "keepabove.svg",
    "keepbelow.svg",
)
DECORATION_IDS = (
    "decoration-topleft",
    "decoration-top",
    "decoration-topright",
    "decoration-left",
    "decoration-center",
    "decoration-right",
    "decoration-bottomleft",
    "decoration-bottom",
    "decoration-bottomright",
)
MASK_IDS = (
    "mask-topleft",
    "mask-top",
    "mask-topright",
    "mask-left",
    "mask-center",
    "mask-right",
    "mask-bottomleft",
    "mask-bottom",
    "mask-bottomright",
)
SHADOW_HINT_IDS = (
    "shadow-hint-top-margin",
    "shadow-hint-left-margin",
    "shadow-hint-right-margin",
    "shadow-hint-bottom-margin",
)
BUTTON_STATE_IDS = ("active-center", "active")

LAF_DEFAULTS = {
    ROOT / "look-and-feel" / "neowin-dark" / "contents" / "defaults": "WillowDark",
    ROOT / "look-and-feel" / "neowin-light" / "contents" / "defaults": "WillowLight",
    ROOT / "look-and-feel" / "neowin-twilight" / "contents" / "defaults": "WillowLight",
}

def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def local_id(element: ET.Element) -> str | None:
    return element.attrib.get("id")


def collect_ids(tree: ET.ElementTree) -> set[str]:
    ids: set[str] = set()
    for element in tree.iter():
        value = local_id(element)
        if value:
            ids.add(value)
    return ids


def parse_svg(path: Path, errors: list[str]) -> ET.ElementTree | None:
    try:
        return ET.parse(path)
    except ET.ParseError as exc:
        fail(errors, f"invalid XML: {path.relative_to(ROOT)} ({exc})")
        return None


def parse_rc(path: Path) -> dict[str, dict[str, str]]:
    groups: dict[str, dict[str, str]] = {}
    current = ""
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            groups.setdefault(current, {})
            continue
        if "=" in line and current:
            key, value = line.split("=", 1)
            groups[current][key.strip()] = value.strip()
    return groups


def parse_desktop(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    in_entry = False
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            in_entry = line == "[Desktop Entry]"
            continue
        if in_entry and "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def titlebar_is_opaque(svg_text: str) -> bool:
    match = re.search(
        r'id="decoration-center"\s+style="([^"]+)"|style="([^"]+)"\s+id="decoration-center"',
        svg_text,
    )
    if not match:
        # Attribute order in these themes puts style before id on some files
        # and id before style on others; fall back to a nearby window.
        idx = svg_text.find('id="decoration-center"')
        if idx < 0:
            return False
        window = svg_text[max(0, idx - 240) : idx + 240]
        match_style = re.search(r'style="([^"]+)"', window)
        if not match_style:
            return False
        style = match_style.group(1)
    else:
        style = match.group(1) or match.group(2)
    opacity = re.search(r"(?:^|;)\s*opacity:([0-9.]+)", style)
    fill_opacity = re.search(r"fill-opacity:([0-9.]+)", style)
    opacity_ok = opacity is None or float(opacity.group(1)) >= 0.999
    fill_ok = fill_opacity is None or float(fill_opacity.group(1)) >= 0.999
    return opacity_ok and fill_ok


def check_theme(theme: str, errors: list[str], *, blur: bool) -> None:
    directory = AURORAE / theme
    if not directory.is_dir():
        fail(errors, f"missing aurorae theme directory: aurorae/{theme}")
        return

    desktop_path = directory / "metadata.desktop"
    json_path = directory / "metadata.json"
    rc_path = directory / f"{theme}rc"
    decoration_path = directory / "decoration.svg"

    for required in (desktop_path, json_path, rc_path, decoration_path):
        if not required.is_file():
            fail(errors, f"missing {required.relative_to(ROOT)}")

    if desktop_path.is_file():
        desktop = parse_desktop(desktop_path)
        if desktop.get("Name") in (None, ""):
            fail(errors, f"{theme}: metadata.desktop is missing Name=")
        plugin = desktop.get("X-KDE-PluginInfo-Name", "")
        if not plugin:
            fail(errors, f"{theme}: metadata.desktop is missing X-KDE-PluginInfo-Name")
        if blur and "Blur" not in desktop.get("Name", ""):
            fail(errors, f"{theme}: metadata.desktop Name should include Blur")
        if not blur and "Blur" in desktop.get("Name", ""):
            fail(errors, f"{theme}: opaque metadata.desktop Name should not include Blur")

    if json_path.is_file():
        try:
            payload = json.loads(json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(errors, f"{theme}: metadata.json is not valid JSON ({exc})")
            payload = {}
        plugin_info = payload.get("KPlugin") if isinstance(payload, dict) else None
        if not isinstance(plugin_info, dict):
            fail(errors, f"{theme}: metadata.json is missing KPlugin object")
        else:
            name = str(plugin_info.get("Name", ""))
            plugin_id = str(plugin_info.get("Id", ""))
            if not name:
                fail(errors, f"{theme}: metadata.json is missing KPlugin.Name")
            if not plugin_id:
                fail(errors, f"{theme}: metadata.json is missing KPlugin.Id")
            if blur and "Blur" not in name:
                fail(errors, f"{theme}: metadata.json Name should include Blur")
            if not blur and "Blur" in name:
                fail(errors, f"{theme}: opaque metadata.json Name should not include Blur")
            if desktop_path.is_file():
                desktop_name = parse_desktop(desktop_path).get("Name", "")
                if desktop_name and name and desktop_name != name:
                    fail(
                        errors,
                        f"{theme}: metadata.desktop Name={desktop_name!r} "
                        f"does not match metadata.json Name={name!r}",
                    )

    if rc_path.is_file():
        groups = parse_rc(rc_path)
        general = groups.get("General", {})
        layout = groups.get("Layout", {})
        blur_value = general.get("Blur", "").lower()
        if blur:
            if blur_value not in {"true", "1"}:
                fail(errors, f"{theme}: blur variant rc must set Blur=true")
        else:
            if blur_value not in {"false", "0"}:
                fail(errors, f"{theme}: opaque variant rc must set Blur=false")
        if general.get("Animation", "0") not in {"0", "0.0"}:
            fail(errors, f"{theme}: Animation should stay 0 to avoid extra titlebar repaints")
        for key in ("TitleHeight", "ButtonHeight", "PaddingTop", "PaddingBottom"):
            if key not in layout:
                fail(errors, f"{theme}: {theme}rc is missing Layout/{key}")
        if layout.get("TitleHeightMaximized") != layout.get("TitleHeight"):
            fail(
                errors,
                f"{theme}: TitleHeightMaximized should match TitleHeight "
                "to avoid maximize/restore titlebar jumps",
            )

    decoration_ids: set[str] = set()
    if decoration_path.is_file():
        tree = parse_svg(decoration_path, errors)
        svg_text = decoration_path.read_text(encoding="utf-8", errors="replace")
        if tree is not None:
            decoration_ids = collect_ids(tree)
            for element_id in DECORATION_IDS:
                if element_id not in decoration_ids:
                    fail(errors, f"{theme}: decoration.svg missing {element_id}")
            for element_id in SHADOW_HINT_IDS:
                if element_id not in decoration_ids:
                    fail(errors, f"{theme}: decoration.svg missing {element_id}")
            mask_ids = {item for item in decoration_ids if item == "mask" or item.startswith("mask-")}
            if blur:
                for element_id in MASK_IDS:
                    if element_id not in decoration_ids:
                        fail(errors, f"{theme}: blur decoration.svg missing {element_id}")
            else:
                if mask_ids:
                    fail(
                        errors,
                        f"{theme}: opaque decoration.svg must not include blur mask IDs: "
                        + ", ".join(sorted(mask_ids)),
                    )
                if not titlebar_is_opaque(svg_text):
                    fail(errors, f"{theme}: opaque decoration-center titlebar is not fully opaque")

    for button in REQUIRED_BUTTONS + OPTIONAL_BUTTONS:
        path = directory / button
        if button in REQUIRED_BUTTONS and not path.is_file():
            fail(errors, f"{theme}: missing required button {button}")
            continue
        if not path.is_file():
            continue
        tree = parse_svg(path, errors)
        if tree is None:
            continue
        ids = collect_ids(tree)
        if not any(state in ids for state in BUTTON_STATE_IDS):
            fail(errors, f"{theme}: {button} is missing an active/active-center element")


def check_install_defaults(errors: list[str]) -> None:
    if not INSTALL.is_file():
        fail(errors, "missing install.sh")
        return

    text = INSTALL.read_text(encoding="utf-8", errors="replace")
    if '__aurorae__svg__WillowDark"' not in text and "__aurorae__svg__WillowDark'" not in text:
        fail(errors, "install.sh must default kwinrc decoration to WillowDark")
    if "__aurorae__svg__WillowDarkBlur" in text:
        fail(errors, "install.sh still references WillowDarkBlur as a configured default")

    for theme in ALL_THEMES:
        if theme not in text:
            fail(errors, f"install.sh does not install/uninstall {theme}")

    bash_n = subprocess.run(
        ["bash", "-n", str(INSTALL)],
        check=False,
        capture_output=True,
        text=True,
    )
    if bash_n.returncode != 0:
        detail = (bash_n.stderr or bash_n.stdout).strip() or "bash -n failed"
        fail(errors, f"install.sh failed bash -n: {detail}")

    for path, expected in LAF_DEFAULTS.items():
        if not path.is_file():
            fail(errors, f"missing look-and-feel defaults: {path.relative_to(ROOT)}")
            continue
        laf_text = path.read_text(encoding="utf-8", errors="replace")
        needle = f"theme=__aurorae__svg__{expected}"
        if needle not in laf_text:
            fail(errors, f"{path.relative_to(ROOT)} must set {needle}")
        if "Blur" in laf_text:
            fail(errors, f"{path.relative_to(ROOT)} still selects a Blur decoration")


def main() -> int:
    errors: list[str] = []
    if not AURORAE.is_dir():
        print(f"ERROR: aurorae directory not found: {AURORAE}", file=sys.stderr)
        return 1

    present = sorted(path.name for path in AURORAE.iterdir() if path.is_dir())
    for theme in ALL_THEMES:
        check_theme(theme, errors, blur=theme in BLUR_THEMES)

    extra = [name for name in present if name not in ALL_THEMES]
    if extra:
        fail(errors, "unexpected aurorae theme directories: " + ", ".join(extra))

    check_install_defaults(errors)

    if errors:
        print(f"Aurorae theme validation failed ({len(errors)} issue(s)):")
        for item in errors:
            print(f"  - {item}")
        return 1

    print("Aurorae theme validation passed.")
    print(f"  opaque defaults: {', '.join(OPAQUE_THEMES)}")
    print(f"  optional blur variants: {', '.join(BLUR_THEMES)}")
    print("  install.sh default decoration: WillowDark")
    return 0


if __name__ == "__main__":
    sys.exit(main())
