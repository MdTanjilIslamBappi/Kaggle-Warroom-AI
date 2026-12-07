"""
Tests for Agent and Skill Discovery
"""
import os
import yaml
import pytest
from pathlib import Path


class TestOpenCodeAgents:
    """Test OpenCode agent definitions (V2: agents as Markdown files in .opencode/agents/)"""
    
    def test_opencode_config_exists(self):
        """Test OpenCode config exists"""
        config_path = Path(".opencode/opencode.jsonc")
        assert config_path.exists(), "OpenCode config not found"
    
    def test_opencode_config_valid_json(self):
        """Test OpenCode config is valid JSON"""
        import json
        config_path = Path(".opencode/opencode.jsonc")
        content = config_path.read_text()
        # Remove comments for JSON parsing
        lines = [l for l in content.split('\n') if not l.strip().startswith('//')]
        json_content = '\n'.join(lines)
        config = json.loads(json_content)
        # V2 config has model, default_agent, permissions
        assert "model" in config
        assert "default_agent" in config
        assert config["default_agent"] == "competition-commander"
    
    def test_ten_agents_defined(self):
        """Test exactly 10 agent Markdown files exist"""
        agent_dir = Path(".opencode/agents")
        assert agent_dir.exists(), "Agent directory not found"
        
        agent_files = list(agent_dir.glob("*.md"))
        assert len(agent_files) == 10, f"Expected 10 agent files, got {len(agent_files)}"
        
        agent_ids = [f.stem for f in agent_files]
        expected = [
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
        for exp in expected:
            assert exp in agent_ids, f"Missing agent: {exp}"
    
    def test_commander_is_primary(self):
        """Test competition-commander is primary agent"""
        import yaml
        commander_file = Path(".opencode/agents/competition-commander.md")
        content = commander_file.read_text()
        parts = content.split("---", 2)
        frontmatter = yaml.safe_load(parts[1])

        assert frontmatter["mode"] == "primary"
        # Nemotron 3 Ultra is the mandated default model (task requirement).
        # OpenCode requires the expanded object form: a bare
        # 'provider/publisher/model' string does not resolve.
        model = frontmatter["model"]
        assert isinstance(model, dict), "use expanded {providerID, model} form"
        assert model["providerID"] == "nvidia"
        assert "nemotron-3-ultra" in model["model"]

    def test_all_agents_use_nemotron(self):
        """Test all agents use Nemotron 3 Ultra (NVIDIA free API, task default)"""
        import yaml
        agent_dir = Path(".opencode/agents")

        for agent_file in agent_dir.glob("*.md"):
            content = agent_file.read_text()
            parts = content.split("---", 2)
            frontmatter = yaml.safe_load(parts[1])

            model = frontmatter["model"]
            if isinstance(model, dict):
                combined = f"{model.get('providerID', '')}/{model.get('model', '')}"
            else:
                combined = str(model)
            assert "nemotron-3-ultra" in combined, (
                f"{agent_file.name}: expected Nemotron 3 Ultra, got {combined}"
            )
    
    def test_all_agents_have_mode(self):
        """Test all agents have mode defined (primary or subagent)"""
        import yaml
        agent_dir = Path(".opencode/agents")
        
        primary_count = 0
        for agent_file in agent_dir.glob("*.md"):
            content = agent_file.read_text()
            parts = content.split("---", 2)
            frontmatter = yaml.safe_load(parts[1])
            
            assert "mode" in frontmatter, f"{agent_file.name} missing mode"
            assert frontmatter["mode"] in ("primary", "subagent")
            if frontmatter["mode"] == "primary":
                primary_count += 1
        
        assert primary_count == 1, f"Expected exactly 1 primary agent, got {primary_count}"
    
    def test_red_team_read_only(self):
        """Test red-team-reviewer has read-only permissions via permissions field"""
        import yaml
        red_team_file = Path(".opencode/agents/red-team-reviewer.md")
        content = red_team_file.read_text()
        parts = content.split("---", 2)
        frontmatter = yaml.safe_load(parts[1])
        
        # Check permissions deny write/edit
        permissions = frontmatter.get("permissions", [])
        write_denied = any(
            p.get("action") == "edit" and p.get("effect") == "deny" 
            for p in permissions
        )
        edit_denied = any(
            p.get("action") == "edit" and p.get("effect") == "deny" 
            for p in permissions
        )
        web_denied = any(
            p.get("action") == "webfetch" and p.get("effect") == "deny" 
            for p in permissions
        )
        
        assert write_denied, "Red team should have edit denied in permissions"
        assert edit_denied, "Red team should have edit denied in permissions"
        assert web_denied, "Red team should have webfetch denied in permissions"
        
        # Should allow read/execute (wildcard allow)
        allow_all = any(
            p.get("action") == "*" and p.get("effect") == "allow" 
            for p in permissions
        )
        assert allow_all, "Red team should have read/execute allowed via wildcard"


class TestClaudeCodeAgents:
    """Test Claude Code agent definitions"""
    
    def test_agent_files_exist(self):
        """Test all 10 agent files exist"""
        agent_dir = Path(".claude/agents")
        assert agent_dir.exists()
        
        expected = [
            "competition-commander.md",
            "research-scientist.md",
            "data-intelligence.md",
            "ml-architect.md",
            "quantum-researcher.md",
            "algorithm-engineer.md",
            "data-engineer.md",
            "experiment-manager.md",
            "validation-auditor.md",
            "red-team-reviewer.md",
        ]
        
        for exp in expected:
            assert (agent_dir / exp).exists(), f"Missing agent file: {exp}"
    
    def test_agent_frontmatter_valid(self):
        """Test all agent files have valid frontmatter"""
        import yaml
        agent_dir = Path(".claude/agents")
        
        for agent_file in agent_dir.glob("*.md"):
            content = agent_file.read_text()
            assert content.startswith("---"), f"{agent_file.name}: missing frontmatter"
            
            # Parse frontmatter
            parts = content.split("---", 2)
            assert len(parts) >= 3, f"{agent_file.name}: invalid frontmatter format"
            
            frontmatter = yaml.safe_load(parts[1])
            assert "name" in frontmatter, f"{agent_file.name}: missing name"
            assert "description" in frontmatter, f"{agent_file.name}: missing description"
            assert "tools" in frontmatter, f"{agent_file.name}: missing tools"
            assert "model" in frontmatter, f"{agent_file.name}: missing model"
            # Nemotron 3 Ultra is the mandated default model (task requirement)
            assert "nemotron-3-ultra" in str(frontmatter["model"]), (
                f"{agent_file.name}: expected Nemotron 3 Ultra, got {frontmatter['model']}"
            )
    
    def test_commander_has_all_tools(self):
        """Test commander has all tools"""
        import yaml
        commander_file = Path(".claude/agents/competition-commander.md")
        content = commander_file.read_text()
        parts = content.split("---", 2)
        frontmatter = yaml.safe_load(parts[1])
        
        # Commander should have task tool for delegation
        assert "task" in frontmatter["tools"], "Commander missing task tool"
    
    def test_red_team_read_only_tools(self):
        """Test red team has only read/execute tools"""
        import yaml
        red_team_file = Path(".claude/agents/red-team-reviewer.md")
        content = red_team_file.read_text()
        parts = content.split("---", 2)
        frontmatter = yaml.safe_load(parts[1])
        
        tools = frontmatter["tools"]
        assert "write" not in tools, "Red team should not have write tool"
        assert "edit" not in tools, "Red team should not have edit tool"
        assert "read" in tools, "Red team should have read tool"
        assert "execute" in tools, "Red team should have execute tool"


class TestSkills:
    """Test skill definitions"""
    
    def test_opencode_skills_exist(self):
        """Test all 15 OpenCode skills exist"""
        skill_dir = Path(".opencode/skills")
        assert skill_dir.exists()
        
        expected = [
            "competition-discovery.md",
            "competition-rule-audit.md",
            "scientific-research.md",
            "dataset-forensics.md",
            "leakage-detection.md",
            "baseline-development.md",
            "algorithm-discovery.md",
            "feature-engineering.md",
            "model-optimisation.md",
            "quantum-algorithm-research.md",
            "experiment-management.md",
            "statistical-validation.md",
            "submission-validation.md",
            "resource-optimisation.md",
            "final-competition-audit.md",
        ]
        
        for exp in expected:
            assert (skill_dir / exp).exists(), f"Missing skill: {exp}"
    
    def test_claude_skills_exist(self):
        """Test all 15 Claude Code skills exist"""
        skill_dir = Path(".claude/skills")
        assert skill_dir.exists()
        
        expected = [
            "competition-discovery.md",
            "competition-rule-audit.md",
            "scientific-research.md",
            "dataset-forensics.md",
            "leakage-detection.md",
            "baseline-development.md",
            "algorithm-discovery.md",
            "feature-engineering.md",
            "model-optimisation.md",
            "quantum-algorithm-research.md",
            "experiment-management.md",
            "statistical-validation.md",
            "submission-validation.md",
            "resource-optimisation.md",
            "final-competition-audit.md",
        ]
        
        for exp in expected:
            assert (skill_dir / exp).exists(), f"Missing skill: {exp}"
    
    def test_skill_content_not_empty(self):
        """Test all skills have content"""
        for skill_dir in [Path(".opencode/skills"), Path(".claude/skills")]:
            for skill_file in skill_dir.glob("*.md"):
                content = skill_file.read_text()
                assert len(content) > 100, f"{skill_file}: content too short"
                assert "# Skill:" in content or "## Purpose" in content, f"{skill_file}: missing structure"


class TestSharedInstructions:
    """Test shared instruction files"""
    
    def test_agents_md_exists(self):
        """Test AGENTS.md exists"""
        assert Path("AGENTS.md").exists()
    
    def test_claude_md_exists(self):
        """Test CLAUDE.md exists"""
        assert Path("CLAUDE.md").exists()
    
    def test_agents_md_has_required_sections(self):
        """Test AGENTS.md has all required sections"""
        content = Path("AGENTS.md").read_text()
        
        required_sections = [
            "COMPETITION-WINNING MISSION",
            "MULTIDISCIPLINARY ROLES",
            "INDEPENDENT RESEARCH AND ORIGINAL INNOVATION",
            "COMPETITION-RULE COMPLIANCE",
            "DATA AUDITING AND LEAKAGE PREVENTION",
            "ML, DEEP LEARNING, REINFORCEMENT LEARNING AND MATHEMATICAL OPTIMISATION",
            "QUANTUM MECHANICS AND QUANTUM COMPUTING RESEARCH",
            "PYTHON, R, C++, CUDA AND DATA ENGINEERING",
            "EXPERIMENTAL VALIDATION AND REPRODUCIBILITY",
            "RESOURCE AND API COST RESTRICTIONS",
            "AUTONOMOUS DECISION-MAKING AND REPORTING",
            "AGENT COORDINATION PROTOCOLS",
            "WORKSPACE ISOLATION",
            "SKILL USAGE",
            "QUALITY GATES",
        ]
        
        for section in required_sections:
            assert section in content, f"Missing section: {section}"
    
    def test_claude_md_references_agents_md(self):
        """Test CLAUDE.md references AGENTS.md"""
        content = Path("CLAUDE.md").read_text()
        assert "@AGENTS.md" in content or "AGENTS.md" in content


class TestWarroomPackage:
    """Test warroom Python package"""
    
    def test_package_exists(self):
        """Test warroom package directory exists"""
        assert Path("warroom").exists()
        assert Path("warroom/__init__.py").exists()
    
    def test_package_modules_exist(self):
        """Test all package modules exist"""
        modules = [
            "experiment_tracker.py",
            "competition_init.py",
            "resource_monitor.py",
            "validation.py",
            "utils.py",
        ]
        for mod in modules:
            assert Path(f"warroom/{mod}").exists(), f"Missing module: {mod}"
    
    def test_package_imports(self):
        """Test package can be imported"""
        import sys
        sys.path.insert(0, ".")
        from warroom import ExperimentTracker, CompetitionInitializer, ResourceMonitor, CompetitionValidator
        assert ExperimentTracker is not None
        assert CompetitionInitializer is not None
        assert ResourceMonitor is not None
        assert CompetitionValidator is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])