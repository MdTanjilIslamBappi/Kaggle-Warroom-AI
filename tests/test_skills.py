"""
Tests for skill discovery and format validity across OpenCode
(.opencode/skills) and Claude Code (.claude/skills).

OpenCode natively discovers .opencode/skills and .claude/skills; Claude Code
discovers .claude/skills. Skills without a description frontmatter are NOT
advertised to the model, so frontmatter validity is a discovery requirement.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
OPENCODE_SKILLS = ROOT / ".opencode" / "skills"
CLAUDE_SKILLS = ROOT / ".claude" / "skills"

REQUIRED_SKILLS = [
    "competition-discovery",
    "competition-rule-audit",
    "scientific-research",
    "dataset-forensics",
    "leakage-detection",
    "baseline-development",
    "algorithm-discovery",
    "feature-engineering",
    "model-optimisation",
    "quantum-algorithm-research",
    "experiment-management",
    "statistical-validation",
    "submission-validation",
    "resource-optimisation",
    "final-competition-audit",
]

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter_block(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"{path.name}: frontmatter missing (skill will not be advertised)"
    return match.group(1)


def field(fm: str, name: str) -> str:
    match = re.search(rf"^{name}:\s*(.+)$", fm, re.MULTILINE)
    return match.group(1).strip() if match else ""


@pytest.mark.parametrize("base", [OPENCODE_SKILLS, CLAUDE_SKILLS])
class TestSkillDiscovery:
    def test_skills_directory_exists(self, base):
        assert base.is_dir(), f"missing skills directory: {base}"

    def test_all_fifteen_skills_exist(self, base):
        for skill in REQUIRED_SKILLS:
            assert (base / f"{skill}.md").is_file(), f"missing skill: {base.name}/{skill}.md"

    def test_no_extra_skill_files(self, base):
        extras = [p.name for p in base.glob("*.md") if p.stem not in REQUIRED_SKILLS]
        assert extras == [], f"unexpected skill files: {extras}"

    def test_frontmatter_has_name_and_description(self, base):
        for skill in REQUIRED_SKILLS:
            fm = frontmatter_block(base / f"{skill}.md")
            assert field(fm, "name"), f"{skill}: frontmatter 'name' missing"
            desc = field(fm, "description")
            assert desc, f"{skill}: frontmatter 'description' missing"
            assert len(desc) >= 40, f"{skill}: description too short to be useful"

    def test_skill_id_is_kebab_case(self, base):
        for skill in REQUIRED_SKILLS:
            assert KEBAB.match(skill), f"{skill}: not kebab-case"

    def test_body_has_methodology_content(self, base):
        for skill in REQUIRED_SKILLS:
            text = (base / f"{skill}.md").read_text(encoding="utf-8")
            body = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)
            assert len(body.strip()) > 500, f"{skill}: body too short to be a methodology"
            assert "#" in body, f"{skill}: body has no structure (headings)"


class TestSkillParity:
    def test_opencode_and_claude_skill_ids_match(self):
        oc = {p.stem for p in OPENCODE_SKILLS.glob("*.md")}
        cc = {p.stem for p in CLAUDE_SKILLS.glob("*.md")}
        assert oc == cc == set(REQUIRED_SKILLS), "skill sets differ between platforms"

    def test_content_not_conflicting_between_platforms(self):
        """Bodies must be identical (shared content) or one must clearly be a
        native wrapper. Identical bodies keep a single source of truth."""
        for skill in REQUIRED_SKILLS:
            oc = (OPENCODE_SKILLS / f"{skill}.md").read_text(encoding="utf-8")
            cc = (CLAUDE_SKILLS / f"{skill}.md").read_text(encoding="utf-8")
            assert oc == cc, f"{skill}: bodies diverge between platforms"


class TestSkillCoverage:
    def test_every_agent_can_find_relevant_skills(self):
        """Spot-check: skills referenced by agent files must exist."""
        for agents_dir in (ROOT / ".opencode" / "agents", ROOT / ".claude" / "agents"):
            for agent in agents_dir.glob("*.md"):
                text = agent.read_text(encoding="utf-8")
                for skill in REQUIRED_SKILLS:
                    if skill in text:
                        assert (OPENCODE_SKILLS / f"{skill}.md").is_file(), (
                            f"{agent.name} references missing skill {skill}"
                        )
