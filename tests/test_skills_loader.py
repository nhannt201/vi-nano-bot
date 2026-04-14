from nanobot.agent.skills import SkillsLoader


def test_builtin_skills_are_always_loaded(tmp_path) -> None:
    loader = SkillsLoader(tmp_path)

    always_skills = set(loader.get_always_skills())

    assert always_skills == {"code-workflow", "tool-discipline"}

    content = loader.load_skills_for_context(sorted(always_skills))
    assert "## Skill: code-workflow" in content
    assert "## Skill: tool-discipline" in content


def test_disabled_skills_are_filtered_from_context_loading(tmp_path) -> None:
    loader = SkillsLoader(tmp_path, disabled_skills={"tool-discipline"})

    listed = {entry["name"] for entry in loader.list_skills()}

    assert "tool-discipline" not in listed
    assert "code-workflow" in listed
    assert loader.load_skill("tool-discipline") is None