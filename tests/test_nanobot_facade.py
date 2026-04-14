import json

from nanobot.nanobot import Nanobot


def test_facade_builds_loop_from_config_file(tmp_path) -> None:
    workspace = tmp_path / "workspace"
    config_path = tmp_path / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "agents": {
                    "defaults": {
                        "workspace": str(workspace),
                        "model": "ollama/qwen3:0.6b",
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    bot = Nanobot.from_config(config_path=config_path)

    assert bot._loop.workspace == workspace
    assert bot._loop.model == "ollama/qwen3:0.6b"
