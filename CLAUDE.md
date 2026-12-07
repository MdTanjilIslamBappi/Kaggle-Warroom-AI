# CLAUDE CODE INTEGRATION – KAGGLE WARROOM AI

@AGENTS.md

**Version:** 1.1  
**References:** AGENTS.md is imported above as the canonical shared instructions — do not duplicate its content anywhere in this file or in agent definitions.

---

## CLAUDE CODE-SPECIFIC CONFIGURATION

### Agent Definitions
Claude Code agents are defined in `.claude/agents/` as Markdown files with frontmatter.

Each agent file must contain:
```markdown
---
name: agent-name
description: When to use this agent
tools: [tool1, tool2, ...]
model: nvidia/nemotron-3-ultra-550b-a55b
---

# Agent instructions (supplements AGENTS.md)
```

### Skill Definitions
Claude Code skills are defined in `.claude/skills/` as Markdown files.

### Project Structure
```
.kaggle-warroom/
├── AGENTS.md                    # Canonical instructions (shared)
├── CLAUDE.md                    # This file
├── .claude/
│   ├── agents/                  # 10 specialist agents
│   │   ├── competition-commander.md
│   │   ├── research-scientist.md
│   │   ├── data-intelligence.md
│   │   ├── ml-architect.md
│   │   ├── quantum-researcher.md
│   │   ├── algorithm-engineer.md
│   │   ├── data-engineer.md
│   │   ├── experiment-manager.md
│   │   ├── validation-auditor.md
│   │   └── red-team-reviewer.md
│   └── skills/                  # 15 reusable skills
│       ├── competition-discovery.md
│       ├── competition-rule-audit.md
│       ├── scientific-research.md
│       ├── dataset-forensics.md
│       ├── leakage-detection.md
│       ├── baseline-development.md
│       ├── algorithm-discovery.md
│       ├── feature-engineering.md
│       ├── model-optimisation.md
│       ├── quantum-algorithm-research.md
│       ├── experiment-management.md
│       ├── statistical-validation.md
│       ├── submission-validation.md
│       ├── resource-optimisation.md
│       └── final-competition-audit.md
├── .opencode/                   # OpenCode equivalents (separate config)
│   ├── opencode.jsonc
│   ├── agents/
│   └── skills/
├── warroom/                     # Core Python package
│   ├── __init__.py
│   ├── experiment_tracker.py    # SQLite experiment tracking
│   ├── competition_init.py      # Workspace initialization
│   ├── resource_monitor.py      # Resource policy enforcement
│   ├── validation.py            # Competition integrity checks
│   └── utils.py
├── tests/                       # Automated tests
│   ├── test_agents.py
│   ├── test_skills.py
│   ├── test_experiment_tracker.py
│   ├── test_competition_init.py
│   ├── test_submission_validation.py
│   └── test_secret_protection.py
└── competitions/                # Per-competition workspaces (created at runtime)
    └── <competition-name>/
        ├── COMPETITION_BRIEF.md
        ├── RESEARCH_LOG.md
        ├── DATA_AUDIT.md
        ├── ARCHITECTURE.md
        ├── EXPERIMENT_LOG.md
        ├── DECISION_LOG.md
        ├── VALIDATION_REPORT.md
        ├── RESOURCE_REPORT.md
        ├── TODO.md
        ├── src/
        ├── data/
        ├── experiments/
        ├── tests/
        ├── submissions/
        └── reports/
```

---

## CLAUDE CODE AGENT INVOCATION

### Primary Agent (Competition Commander)
```bash
# In Claude Code, the commander is invoked by default
# or explicitly with:
> /agent competition-commander
```

### Specialist Delegation
The commander delegates using the Task tool:
```
Task(
  subagent_type: "research-scientist",
  prompt: "Conduct literature review for [competition] focusing on [topic]...",
  description: "Literature review for [competition]"
)
```

### Agent Discovery
Agents are auto-discovered from `.claude/agents/*.md`

---

## CLAUDE CODE SKILL USAGE

Skills are loaded via the `skill` tool or referenced in agent instructions:
```
> /skill competition-rule-audit
```

Or programmatically:
```python
# In agent prompts, reference skill methodology
"Follow the competition-rule-audit skill methodology..."
```

---

## SHARED RESOURCE ACCESS

Both OpenCode and Claude Code share:
- `AGENTS.md` (canonical instructions)
- `warroom/` Python package (experiment tracking, competition init, etc.)
- `competitions/` workspaces
- `.gitignore` protections

---

## CLAUDE CODE SPECIFIC RESTRICTIONS

### Do Not Duplicate
- Never copy AGENTS.md content into CLAUDE.md or agent files
- Reference with `@AGENTS.md` or "Per AGENTS.md Section X"

### Model Configuration
- Default model: `nvidia/nemotron-3-ultra-550b-a55b` (via NVIDIA provider)
- Fallback: `google/gemini-2.5-flash-lite` for lighter tasks
- Never use paid models without commander approval

### Tool Permissions
- Agents declare required tools in frontmatter
- Commander has all tools
- Specialists have minimal necessary tools
- Red-team reviewer has read-only access to all artifacts

---

## WORKFLOW INTEGRATION

### Starting a Competition
```bash
# In Claude Code terminal
python -m warroom.competition_init <competition-name> --path ./competitions
```

### Experiment Tracking
```python
from warroom.experiment_tracker import ExperimentTracker

tracker = ExperimentTracker("./competitions/my-comp/experiments.db")
exp_id = tracker.log_experiment(
    hypothesis="...",
    model="...",
    params={...},
    seed=42,
    validation_method="StratifiedKFold(5)",
    metric="AUC",
    score=0.89,
    runtime_seconds=120,
    memory_mb=2048,
    findings="...",
    decision="promote"
)
```

### Resource Monitoring
```python
from warroom.resource_monitor import ResourceMonitor

monitor = ResourceMonitor()
monitor.check_api_limits()  # Raises if free tier exhausted
monitor.estimate_experiment_cost(model="nemotron-3-ultra", tokens=100000)
```

---

## TESTING IN CLAUDE CODE

Run tests before declaring completion:
```bash
python -m pytest tests/ -v
```

Required test coverage:
- Agent file discovery and parsing
- Skill file discovery and parsing
- Experiment tracker CRUD operations
- Competition workspace generation
- Submission format validation
- Secret detection in git staging

---

## ENVIRONMENT VARIABLES

Required in `.env` (gitignored):
```
NVIDIA_API_KEY=your_free_tier_key
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_kaggle_api_key
```

Never commit these. Use `.env.example` for template.

---

## GIT HOOKS

Install pre-commit hooks:
```bash
pre-commit install
```

Hooks check:
- No secrets in staged files
- No large files (>10MB)
- Python formatting (ruff)
- Type hints (pyright)
- Markdown linting

---

*This file supplements AGENTS.md for Claude Code-specific integration only. All substantive instructions remain in AGENTS.md.*