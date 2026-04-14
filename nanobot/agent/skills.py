"""Skill loader ngan gon cho bo skill co dinh bang tieng Viet."""

from __future__ import annotations

import json
import re
from pathlib import Path

BUILTIN_SKILLS_DIR = Path(__file__).parent.parent / "skills"

_STRIP_SKILL_FRONTMATTER = re.compile(
    r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?",
    re.DOTALL,
)


class SkillsLoader:
    """Tai skill tu workspace va bo skill built-in."""

    def __init__(
        self,
        workspace: Path,
        builtin_skills_dir: Path | None = None,
        disabled_skills: set[str] | None = None,
    ):
        self.workspace = workspace
        self.workspace_skills = workspace / "skills"
        self.builtin_skills = builtin_skills_dir or BUILTIN_SKILLS_DIR
        self.disabled_skills = disabled_skills or set()

    def list_skills(self) -> list[dict[str, str]]:
        entries: list[dict[str, str]] = []
        seen: set[str] = set()
        for source, root in (("workspace", self.workspace_skills), ("builtin", self.builtin_skills)):
            if not root.exists():
                continue
            for skill_dir in sorted(root.iterdir()):
                skill_file = skill_dir / "SKILL.md"
                if (
                    not skill_dir.is_dir()
                    or not skill_file.exists()
                    or skill_dir.name in seen
                    or skill_dir.name in self.disabled_skills
                ):
                    continue
                seen.add(skill_dir.name)
                entries.append({
                    "name": skill_dir.name,
                    "path": str(skill_file),
                    "source": source,
                })
        return entries

    def load_skill(self, name: str) -> str | None:
        if name in self.disabled_skills:
            return None
        for root in (self.workspace_skills, self.builtin_skills):
            skill_file = root / name / "SKILL.md"
            if skill_file.exists():
                return skill_file.read_text(encoding="utf-8")
        return None

    def get_skill_metadata(self, name: str) -> dict[str, str] | None:
        content = self.load_skill(name)
        if not content or not content.startswith("---"):
            return None
        match = _STRIP_SKILL_FRONTMATTER.match(content)
        if not match:
            return None
        metadata: dict[str, str] = {}
        for line in match.group(1).splitlines():
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip().strip('"\'')
        return metadata

    def get_always_skills(self) -> list[str]:
        names: list[str] = []
        for entry in self.list_skills():
            meta = self.get_skill_metadata(entry["name"]) or {}
            if _coerce_bool(meta.get("always")):
                names.append(entry["name"])
                continue
            raw = meta.get("metadata")
            if not raw:
                continue
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                continue
            info = payload.get("nanobot") if isinstance(payload, dict) else None
            if isinstance(info, dict) and info.get("always") is True:
                names.append(entry["name"])
        return names

    def load_skills_for_context(self, skill_names: list[str]) -> str:
        parts: list[str] = []
        for name in skill_names:
            content = self.load_skill(name)
            if not content:
                continue
            body = self._strip_frontmatter(content).strip()
            if not body:
                continue
            parts.append(f"## Skill: {name}\n\n{body}")
        return "\n\n---\n\n".join(parts)

    @staticmethod
    def _strip_frontmatter(content: str) -> str:
        if not content.startswith("---"):
            return content
        match = _STRIP_SKILL_FRONTMATTER.match(content)
        if not match:
            return content
        return content[match.end():].strip()


def _coerce_bool(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "on"}
