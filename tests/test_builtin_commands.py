from nanobot.command.builtin import build_help_text


def test_help_text_matches_minimal_command_surface() -> None:
    help_text = build_help_text()

    assert "/new" in help_text
    assert "/stop" in help_text
    assert "/restart" in help_text
    assert "/status" in help_text
    assert "/help" in help_text

    lowered = help_text.lower()
    assert "dream" not in lowered
    assert "cron" not in lowered
    assert "mcp" not in lowered
