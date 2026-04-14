"""low-vi-bot - fork gon cho Telegram + Ollama."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version as _pkg_version
from pathlib import Path
import tomllib

from nanobot.branding import APP_LOGO, APP_NAME, PACKAGE_NAME_CANDIDATES


def _read_pyproject_version() -> str | None:
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    if not pyproject.exists():
        return None
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    return data.get("project", {}).get("version")


def _resolve_version() -> str:
    for package_name in PACKAGE_NAME_CANDIDATES:
        try:
            return _pkg_version(package_name)
        except PackageNotFoundError:
            continue
    return _read_pyproject_version() or "0.1.0"


__version__ = _resolve_version()
__app_name__ = APP_NAME
__logo__ = APP_LOGO

from nanobot.nanobot import Nanobot, RunResult

__all__ = ["Nanobot", "RunResult"]
