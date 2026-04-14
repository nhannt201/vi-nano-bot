"""User-facing branding and runtime compatibility helpers."""

from __future__ import annotations

from pathlib import Path

APP_NAME = "low-vi-bot"
LEGACY_APP_NAMES = ("vi-nano-bot",)
APP_LOGO = "LVB"

PRIMARY_PACKAGE_NAME = APP_NAME
PACKAGE_NAME_CANDIDATES = (PRIMARY_PACKAGE_NAME, *LEGACY_APP_NAMES)

PRIMARY_RUNTIME_DIRNAME = ".low-vi-bot"
LEGACY_RUNTIME_DIRNAMES = (".vi-nano-bot",)

PRIMARY_ENV_PREFIX = "LOWVIBOT_"
LEGACY_ENV_PREFIXES = ("VINANOBOT_",)

_RUNTIME_STATE_MARKERS = (
    "config.json",
    "workspace",
    "sessions",
    "history",
    "memory",
    "media",
)


def runtime_dir_candidates(home: Path | None = None) -> tuple[Path, ...]:
    home_path = home or Path.home()
    dirnames = (PRIMARY_RUNTIME_DIRNAME, *LEGACY_RUNTIME_DIRNAMES)
    return tuple(home_path / name for name in dirnames)


def runtime_dir_has_state(path: Path) -> bool:
    return any((path / marker).exists() for marker in _RUNTIME_STATE_MARKERS)


def select_runtime_dir(home: Path | None = None) -> Path:
    candidates = runtime_dir_candidates(home)
    primary = candidates[0]
    if runtime_dir_has_state(primary):
        return primary
    for candidate in candidates[1:]:
        if runtime_dir_has_state(candidate):
            return candidate
    return primary


def config_path_candidates(home: Path | None = None) -> tuple[Path, ...]:
    return tuple(path / "config.json" for path in runtime_dir_candidates(home))