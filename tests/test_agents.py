"""
Tests for agent discovery, frontmatter validity, model selection and
delegation topology across OpenCode (.opencode/agents) and Claude Code
(.claude/agents).
"""
import json
import re
from pathlib import Path

import pytest

try:
    import yaml
    HAS_YAML = True
except ImportError:  # pragma: no cover
    HAS_YAML = False

ROOT = Path(__file__).resolve().parent.parent
OPENCODE_AGENTS = ROOT / ".opencode" / "agents"
CLAUDE_AGENTS = ROOT / ".claude" / "agents"
OPENCODE_CONFIG = ROOT / ".opencode" / "opencode.jsonc"

REQUIRED_AGENTS = [
    "competition-commander",
    "research-scientist",
    "data-intelligence",
    "ml-architect",
    "quantum-researcher",
    "algorithm-engineer",
    "data-engineer",
    "experiment-manager",
    "validation-auditor",
    "red-team-reviewer",
]

SPECIALISTS = [a for a in REQUIRED_AGENTS if a != "competition-commander"]

# Nemotron 3 Ultra via NVIDIA free API (task requirement: default model)
ULTRA_PATTERNS = ("nemotron-3-ultra-550b-a55b",)


def parse_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    assert match, f"{path.name}: no YAML frontmatter found"
    if HAS_YAML:
        meta = yaml.safe_load(match.group(1)) or {}
    else:  # minimal fallback parser
        meta = {}
        for line in match.group(1).splitlines():
            if ":" in line and not line.startswith((" ", "-", "\t")):
                key, _, value = line.partition(":")
                meta[key.strip()] = value.strip()
    return meta, match.group(2)


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("base", [OPENCODE_AGENTS, CLAUDE_AGENTS])
class TestAgentDiscovery:
    def test_agents_directory_exists(self, base):
        assert base.is_dir(), f"missing agent directory: {base}"

    def test_all_ten_agents_exist(self, base):
        for name in REQUIRED_AGENTS:
            assert (base / f"{name}.md").is_file(), f"missing agent file: {base.name}/{name}.md"

    def test_no_extra_native_agent_files(self, base):
        extras = [p.name for p in base.glob("*.md") if p.stem not in REQUIRED_AGENTS]
        assert extras == [], f"unexpected agent files: {extras}"

    def test_frontmatter_present_and_valid(self, base):
        for name in REQUIRED_AGENTS:
            meta, body = parse_frontmatter(base / f"{name}.md")
            assert meta.get("description"), f"{name}: missing description"
            assert len(str(meta["description"])) >= 20, f"{name}: description too short"
            assert body.strip(), f"{name}: empty body (system prompt)"


# ---------------------------------------------------------------------------
# Roles and modes
# ---------------------------------------------------------------------------

class TestAgentModes:
    def test_commander_is_primary_opencode(self):
        meta, _ = parse_frontmatter(OPENCODE_AGENTS / "competition-commander.md")
        assert meta.get("mode") == "primary"

    def test_commander_is_primary_claude(self):
        meta, _ = parse_frontmatter(CLAUDE_AGENTS / "competition-commander.md")
        assert meta.get("mode") in ("primary", "all", None)  # Claude default is primary

    @pytest.mark.parametrize("name", SPECIALISTS)
    def test_specialists_are_subagents_opencode(self, name):
        meta, _ = parse_frontmatter(OPENCODE_AGENTS / f"{name}.md")
        assert meta.get("mode") == "subagent", f"{name} must be mode: subagent"

    @pytest.mark.parametrize("name", SPECIALISTS)
    def test_specialists_are_subagents_claude(self, name):
        path = CLAUDE_AGENTS / f"{name}.md"
        text = path.read_text(encoding="utf-8")
        # Claude Code specialist files must not declare primary mode
        assert not re.search(r"^mode:\s*primary", text, re.MULTILINE), f"{name} declares primary mode"


# ---------------------------------------------------------------------------
# Model selection
# ---------------------------------------------------------------------------

class TestModelSelection:
    @pytest.mark.parametrize("base", [OPENCODE_AGENTS, CLAUDE_AGENTS])
    def test_all_agents_default_to_nemotron_ultra(self, base):
        for name in REQUIRED_AGENTS:
            meta, _ = parse_frontmatter(base / f"{name}.md")
            model = meta.get("model")
            if isinstance(model, dict):
                model_id = str(model.get("model", ""))
                provider = str(model.get("providerID", ""))
            else:
                model_id = str(model or "")
                provider = ""
            combined = f"{provider}/{model_id}"
            assert any(p in combined for p in ULTRA_PATTERNS), (
                f"{base.name}/{name}: model is not Nemotron 3 Ultra (got: {combined})"
            )

    def test_opencode_model_object_form_resolvable(self):
        """String form 'provider/publisher/model' fails to resolve in OpenCode;
        the expanded object form must be used. See docs/agents."""
        for name in REQUIRED_AGENTS:
            meta, _ = parse_frontmatter(OPENCODE_AGENTS / f"{name}.md")
            model = meta.get("model")
            assert isinstance(model, dict), (
                f"{name}: use expanded model object form "
                "{providerID, model} - bare string form does not resolve"
            )
            assert model.get("providerID") == "nvidia"
            assert "nemotron-3-ultra" in str(model.get("model", ""))

    def test_project_config_defaults_to_ultra(self):
        raw = OPENCODE_CONFIG.read_text(encoding="utf-8")
        # strip // comments for JSON parsing
        cleaned = re.sub(r"^\s*//.*$", "", raw, flags=re.MULTILINE)
        config = json.loads(cleaned)
        assert "nvidia/nemotron-3-ultra" in config.get("model", "")
        assert config.get("default_agent") == "competition-commander"

    def test_project_config_has_no_invented_fields(self):
        """Task requirement: do not invent configuration properties."""
        raw = OPENCODE_CONFIG.read_text(encoding="utf-8")
        cleaned = re.sub(r"^\s*//.*$", "", raw, flags=re.MULTILINE)
        config = json.loads(cleaned)
        documented = {
            "$schema", "model", "default_agent", "permissions", "agents",
            "skills", "instructions", "providers", "mcp", "commands",
            "plugins", "formatter", "lsp", "references", "share", "autoupdate",
        }
        unknown = set(config) - documented
        assert unknown == set(), f"undocumented config fields present: {sorted(unknown)}"


# ---------------------------------------------------------------------------
# Permissions / delegation topology
# ---------------------------------------------------------------------------

class TestPermissions:
    def test_commander_can_launch_subagents(self):
        meta, _ = parse_frontmatter(OPENCODE_AGENTS / "competition-commander.md")
        perms = meta.get("permissions") or []
        assert any(
            p.get("action") == "*" and p.get("effect") == "allow" for p in perms
        ), "commander must allow all actions (including subagent)"

    @pytest.mark.parametrize("name", SPECIALISTS)
    def test_specialists_cannot_spawn_subagents(self, name):
        meta, _ = parse_frontmatter(OPENCODE_AGENTS / f"{name}.md")
        perms = meta.get("permissions") or []
        denied = any(
            p.get("action") == "subagent" and p.get("effect") == "deny" for p in perms
        )
        wildcard_allow = any(
            p.get("action") == "*" and p.get("effect") == "allow" for p in perms
        )
        assert denied or not wildcard_allow, (
            f"{name}: specialists must not have unrestricted subagent permission"
        )

    def test_red_team_is_read_only(self):
        meta, _ = parse_frontmatter(OPENCODE_AGENTS / "red-team-reviewer.md")
        perms = meta.get("permissions") or []
        assert any(
            p.get("action") == "edit" and p.get("effect") == "deny" for p in perms
        ), "red-team-reviewer must deny edit/write actions"

    def test_every_agent_declares_permissions(self):
        for base in (OPENCODE_AGENTS,):
            for name in REQUIRED_AGENTS:
                meta, _ = parse_frontmatter(base / f"{name}.md")
                assert meta.get("permissions"), f"{name}: missing permissions block"


# ---------------------------------------------------------------------------
# Content requirements (mission / deliverables / restrictions)
# ---------------------------------------------------------------------------

class TestAgentContent:
    @pytest.mark.parametrize("base", [OPENCODE_AGENTS, CLAUDE_AGENTS])
    def test_required_sections(self, base):
        for name in REQUIRED_AGENTS:
            _, body = parse_frontmatter(base / f"{name}.md")
            lower = body.lower()
            assert "mission" in lower, f"{name}: body missing Mission section"
            assert "deliverable" in lower, f"{name}: body missing Deliverables section"
            assert "restriction" in lower or "explicit restrictions" in lower, (
                f"{name}: body missing Restrictions section"
            )

    @pytest.mark.parametrize("name", SPECIALISTS)
    def test_specialist_references_shared_instructions(self, name):
        _, body = parse_frontmatter(OPENCODE_AGENTS / f"{name}.md")
        assert "AGENTS.md" in body, f"{name}: must reference canonical AGENTS.md"
