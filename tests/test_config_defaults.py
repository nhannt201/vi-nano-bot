from nanobot.config import get_cli_history_path, get_workspace_path
from nanobot.config.loader import get_config_path
from nanobot.config.schema import Config


def test_default_workspace_uses_low_vi_bot_namespace(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr("nanobot.branding.Path.home", lambda: tmp_path)
    monkeypatch.setattr("nanobot.config.loader._current_config_path", None)

    workspace = get_workspace_path()
    history_path = get_cli_history_path()
    config_path = get_config_path()

    assert workspace == tmp_path / ".low-vi-bot" / "workspace"
    assert history_path == tmp_path / ".low-vi-bot" / "history" / "cli_history"
    assert config_path == tmp_path / ".low-vi-bot" / "config.json"


def test_existing_legacy_runtime_dir_is_reused(monkeypatch, tmp_path) -> None:
    legacy_dir = tmp_path / ".vi-nano-bot"
    legacy_dir.mkdir()
    (legacy_dir / "config.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr("nanobot.branding.Path.home", lambda: tmp_path)
    monkeypatch.setattr("nanobot.config.loader._current_config_path", None)

    assert get_config_path() == legacy_dir / "config.json"
    assert get_workspace_path() == legacy_dir / "workspace"
    assert get_cli_history_path() == legacy_dir / "history" / "cli_history"


def test_auto_provider_prefers_custom_endpoint_when_present() -> None:
    config = Config()
    config.agents.defaults.provider = "auto"
    config.agents.defaults.model = "qwen-local"
    config.providers.custom.api_base = "http://127.0.0.1:9000/v1"

    assert config.get_provider_name() == "custom"
    assert config.get_api_base() == "http://127.0.0.1:9000/v1"


def test_default_provider_stays_on_ollama() -> None:
    config = Config()

    assert config.get_provider_name() == "ollama"
    assert config.get_api_base() == "http://localhost:11434/v1"


def test_disabled_skills_defaults_to_empty_list() -> None:
    config = Config()

    assert config.agents.defaults.disabled_skills == []
