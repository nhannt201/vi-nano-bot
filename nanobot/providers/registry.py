"""Provider registry toi gian cho low-vi-bot."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic.alias_generators import to_snake


@dataclass(frozen=True)
class ProviderSpec:
    """Mo ta metadata toi thieu cua mot provider."""

    name: str
    keywords: tuple[str, ...]
    env_key: str
    display_name: str = ""
    backend: str = "openai_compat"
    default_api_base: str = ""
    strip_model_prefix: bool = False
    is_local: bool = False
    is_direct: bool = False
    is_oauth: bool = False
    is_gateway: bool = False
    detect_by_key_prefix: str = ""
    detect_by_base_keyword: str = ""
    env_extras: tuple[tuple[str, str], ...] = ()
    supports_max_completion_tokens: bool = False
    supports_prompt_caching: bool = False
    model_overrides: tuple[tuple[str, dict[str, Any]], ...] = ()

    @property
    def label(self) -> str:
        return self.display_name or self.name.title()


PROVIDERS: tuple[ProviderSpec, ...] = (
    ProviderSpec(
        name="ollama",
        keywords=("ollama", "qwen", "llama", "gemma", "mistral"),
        env_key="",
        display_name="Ollama",
        backend="openai_compat",
        default_api_base="http://localhost:11434/v1",
        strip_model_prefix=True,
        is_local=True,
        detect_by_base_keyword="11434",
    ),
    ProviderSpec(
        name="custom",
        keywords=("custom",),
        env_key="",
        display_name="OpenAI-Compatible",
        backend="openai_compat",
        is_direct=True,
    ),
)


def find_by_name(name: str | None) -> ProviderSpec | None:
    """Tim provider theo ten cau hinh."""

    if not name:
        return None
    normalized = to_snake(name.replace("-", "_"))
    for spec in PROVIDERS:
        if spec.name == normalized:
            return spec
    return None
