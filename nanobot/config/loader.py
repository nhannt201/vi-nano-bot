"""Tien ich doc/ghi cau hinh cho low-vi-bot."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pydantic
from loguru import logger

from nanobot.branding import config_path_candidates, select_runtime_dir
from nanobot.config.schema import Config

_current_config_path: Path | None = None


def set_config_path(path: Path) -> None:
    """Dat duong dan config dang hoat dong."""

    global _current_config_path
    _current_config_path = path


def get_config_path() -> Path:
    """Tra ve duong dan config mac dinh."""

    if _current_config_path is not None:
        return _current_config_path
    for candidate in config_path_candidates():
        if candidate.exists():
            return candidate
    return select_runtime_dir() / "config.json"


def load_config(config_path: Path | None = None) -> Config:
    """Doc cau hinh tu file, loi thi fallback ve mac dinh."""

    path = config_path or get_config_path()
    config = Config()
    if not path.exists():
        return config

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return Config.model_validate(data)
    except (json.JSONDecodeError, ValueError, pydantic.ValidationError) as exc:
        logger.warning("Khong the doc config tu {}: {}", path, exc)
        return config


def save_config(config: Config, config_path: Path | None = None) -> None:
    """Ghi cau hinh ra file JSON UTF-8."""

    path = config_path or get_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = config.model_dump(mode="json", by_alias=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def resolve_config_env_vars(config: Config) -> Config:
    """Resolve cac bien moi truong dang ${VAR} trong config."""

    data = config.model_dump(mode="json", by_alias=True)
    return Config.model_validate(_resolve_env_vars(data))


def _resolve_env_vars(obj: object) -> object:
    if isinstance(obj, str):
        return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", _env_replace, obj)
    if isinstance(obj, dict):
        return {key: _resolve_env_vars(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [_resolve_env_vars(value) for value in obj]
    return obj


def _env_replace(match: re.Match[str]) -> str:
    name = match.group(1)
    value = os.environ.get(name)
    if value is None:
        raise ValueError(f"Bien moi truong '{name}' trong config chua duoc dat")
    return value
