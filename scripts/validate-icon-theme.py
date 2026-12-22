#!/usr/bin/env python3
"""Validate the NeoWin icon theme for CI and local audits.

Checks:
- index.theme presence and required keys
- no broken symlinks
- no symlink targets that escape the theme root
- high-priority action/place/recent names exist in the expected contexts
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "icons" / "win11-kde"
INDEX = THEME / "index.theme"

# Names that must resolve inside the theme (not merely fall back to Breeze).
REQUIRED = {
    "actions": [
        "edit-cut",
        "edit-copy",
        "edit-paste",
        "edit-delete",
        "edit-rename",
        "document-new",
        "document-open",
        "document-save",
        "document-properties",
        "folder-new",
        "go-up",
        "go-home",
        "go-previous",
        "go-next",
        "view-refresh",
        "view-history",
        "application-exit",
        "help-contents",
        "zoom-in",
        "zoom-out",
        "window-close",
        "tab-new",
        "document-open-recent",
        "folder-open-recent",
        "recentdocuments",
        "recentfiles",
        "recentlocations",
    ],
    "places": [
        "document-open-recent",
        "folder-open-recent",
        "folder-recent",
        "recentdocuments",
        "recentfiles",
        "recentlocations",
        "user-home",
        "user-trash",
        "folder-download",
    ],
}

ACTION_SIZES = ("16", "22", "24")
PLACE_SIZES = ("16", "22", "24", "48")


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def parse_directories(index_text: str) -> list[str]:
    for line in index_text.splitlines():
        if line.startswith("Directories="):
            return [part.strip() for part in line.split("=", 1)[1].split(",") if part.strip()]
    return []


def icon_path(context: str, size: str, name: str) -> Path:
    return THEME / context / size / f"{name}.svg"


def check_index(errors: list[str]) -> list[str]:
    if not INDEX.is_file():
        fail(errors, f"missing {INDEX.relative_to(ROOT)}")
        return []
    text = INDEX.read_text(encoding="utf-8", errors="replace")
    if "Name=NeoWin" not in text:
        fail(errors, "index.theme must set Name=NeoWin")
    if "FollowsColorScheme=true" not in text:
        fail(errors, "index.theme must keep FollowsColorScheme=true")
    if "Inherits=breeze,hicolor" not in text:
        fail(errors, "index.theme must inherit breeze,hicolor")
    directories = parse_directories(text)
    if not directories:
        fail(errors, "index.theme is missing Directories=")
    for directory in directories:
        path = THEME / directory
        if not path.is_dir():
            fail(errors, f"declared directory missing: {directory}")
    return directories


def check_symlinks(errors: list[str]) -> None:
    theme_root = THEME.resolve()
    for path in THEME.rglob("*"):
        if not path.is_symlink():
            continue
        rel = path.relative_to(THEME)
        if not path.exists():
            fail(errors, f"broken symlink: {rel} -> {path.readlink()}")
            continue
        try:
            path.resolve().relative_to(theme_root)
        except ValueError:
            fail(errors, f"symlink escapes theme: {rel} -> {path.readlink()}")


def resolves_to_find_icon(path: Path) -> bool:
    try:
        final = path.resolve()
    except OSError:
        return False
    return final.name in {"edit-find.svg", "system-search.svg"}


def check_required(errors: list[str]) -> None:
    for size in ACTION_SIZES:
        for name in REQUIRED["actions"]:
            path = icon_path("actions", size, name)
            if not path.exists():
                fail(errors, f"missing actions/{size}/{name}.svg")
            elif name == "view-history" and resolves_to_find_icon(path):
                fail(errors, f"actions/{size}/view-history.svg resolves to a search icon")

    # Plasma 6 requests -symbolic variants for common toolbar/menu actions.
    for symbolic_name in (
        "edit-cut",
        "edit-copy",
        "edit-paste",
        "edit-delete",
        "edit-rename",
        "document-new",
        "document-open-recent",
    ):
        symbolic = THEME / "actions" / "symbolic" / f"{symbolic_name}-symbolic.svg"
        if not symbolic.exists():
            fail(errors, f"missing actions/symbolic/{symbolic_name}-symbolic.svg")

    for size in PLACE_SIZES:
        for name in REQUIRED["places"]:
            path = icon_path("places", size, name)
            if not path.exists():
                fail(errors, f"missing places/{size}/{name}.svg")

    # HiDPI recent aliases used by Dolphin / KIO
    for name in ("recentdocuments", "recentfiles", "recentlocations"):
        path = THEME / "places@2x" / "16" / f"{name}.svg"
        if not path.exists():
            fail(errors, f"missing places@2x/16/{name}.svg")


def main() -> int:
    errors: list[str] = []
    if not THEME.is_dir():
        print(f"ERROR: theme directory not found: {THEME}", file=sys.stderr)
        return 1

    check_index(errors)
    check_symlinks(errors)
    check_required(errors)

    if errors:
        print(f"Icon theme validation failed ({len(errors)} issue(s)):")
        for item in errors:
            print(f"  - {item}")
        return 1

    print("Icon theme validation passed.")
    print(f"  theme: {THEME.relative_to(ROOT)}")
    print(f"  required action names: {len(REQUIRED['actions'])}")
    print(f"  required place names: {len(REQUIRED['places'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
