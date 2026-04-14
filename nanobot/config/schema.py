"""Schema cau hinh toi gian cho low-vi-bot."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from pydantic_settings import BaseSettings

from nanobot.branding import PRIMARY_ENV_PREFIX
from nanobot.providers.registry import find_by_name


class Base(BaseModel):
    """Chap nhan ca key camelCase va snake_case."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class TelegramChannelConfig(Base):
    """Cau hinh duy nhat cho kenh Telegram."""

    enabled: bool = False
    token: str = ""
    allow_from: list[str] = Field(default_factory=list)
    proxy: str | None = None
    reply_to_message: bool = False
    react_emoji: str = "👀"
    group_policy: Literal["open", "mention"] = "mention"
    connection_pool_size: int = 16
    pool_timeout: float = 5.0
    streaming: bool = True
    stream_edit_interval: float = Field(default=0.8, ge=0.1)


class ChannelsConfig(Base):
    """Cau hinh cac hanh vi hien thi tren Telegram."""

    send_progress: bool = True
    send_tool_hints: bool = False
    send_max_retries: int = Field(default=3, ge=0, le=10)
    telegram: TelegramChannelConfig = Field(default_factory=TelegramChannelConfig)


class AgentDefaults(Base):
    """Cau hinh mac dinh cho agent nham toi uu model nho."""

    workspace: str = "~/.low-vi-bot/workspace"
    model: str = "ollama/qwen3:0.6b"
    provider: Literal["auto", "ollama", "custom"] = "ollama"
    max_tokens: int = 768
    context_window_tokens: int = 8192
    context_block_limit: int | None = 4096
    temperature: float = 0.1
    max_tool_iterations: int = 8
    max_tool_result_chars: int = 8000
    provider_retry_mode: Literal["standard", "persistent"] = "standard"
    reasoning_effort: str | None = None
    timezone: str = "Asia/Ho_Chi_Minh"
    history_max_messages: int = Field(default=24, ge=4, le=80)
    disabled_skills: list[str] = Field(default_factory=list)


class AgentsConfig(Base):
    """Nhom cau hinh agent."""

    defaults: AgentDefaults = Field(default_factory=AgentDefaults)


class ProviderConfig(Base):
    """Cau hinh cho mot endpoint OpenAI-compatible."""

    api_key: str = ""
    api_base: str | None = None
    extra_headers: dict[str, str] | None = None


class ProvidersConfig(Base):
    """Chi giu lai Ollama va custom endpoint."""

    ollama: ProviderConfig = Field(
        default_factory=lambda: ProviderConfig(api_base="http://localhost:11434/v1")
    )
    custom: ProviderConfig = Field(default_factory=ProviderConfig)


class ExecToolConfig(Base):
    """Cau hinh cho tool exec."""

    enable: bool = True
    timeout: int = 60
    path_append: str = ""
    sandbox: str = ""
    allowed_env_keys: list[str] = Field(default_factory=list)


class ToolsConfig(Base):
    """Tool set co dinh cho ban fork gon."""

    exec: ExecToolConfig = Field(default_factory=ExecToolConfig)
    restrict_to_workspace: bool = True


class Config(BaseSettings):
    """Cau hinh goc cua low-vi-bot."""

    agents: AgentsConfig = Field(default_factory=AgentsConfig)
    channels: ChannelsConfig = Field(default_factory=ChannelsConfig)
    providers: ProvidersConfig = Field(default_factory=ProvidersConfig)
    tools: ToolsConfig = Field(default_factory=ToolsConfig)

    @property
    def workspace_path(self) -> Path:
        return Path(self.agents.defaults.workspace).expanduser()

    def get_provider_name(self, model: str | None = None) -> str:
        forced = self.agents.defaults.provider
        if forced != "auto":
            return forced

        model_name = (model or self.agents.defaults.model).strip().lower()
        if "/" in model_name:
            prefix = model_name.split("/", 1)[0].replace("-", "_")
            if find_by_name(prefix):
                return prefix

        if self.providers.custom.api_base or self.providers.custom.api_key:
            return "custom"
        return "ollama"

    def get_provider(self, model: str | None = None) -> ProviderConfig:
        return getattr(self.providers, self.get_provider_name(model))

    def get_api_key(self, model: str | None = None) -> str | None:
        provider = self.get_provider(model)
        return provider.api_key or None

    def get_api_base(self, model: str | None = None) -> str | None:
        provider_name = self.get_provider_name(model)
        provider = self.get_provider(model)
        if provider.api_base:
            return provider.api_base
        spec = find_by_name(provider_name)
        if spec and spec.default_api_base:
            return spec.default_api_base
        return None

    model_config = ConfigDict(env_prefix=PRIMARY_ENV_PREFIX, env_nested_delimiter="__")
