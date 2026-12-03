# Skill Collection

Skills for [Claude Code](https://claude.com/claude-code).

## Skills

| Skill | What it does |
|---|---|
| [codebase-tour](skills/codebase-tour/) | Reviews an unfamiliar repo and produces a C4-style architecture overview as an offline HTML report with Mermaid diagrams, then walks you through the codebase step by step with short quizzes. Covers onboarding, security, ops/deploy readiness and due-diligence lenses. |

## Install

Copy or symlink a skill folder into your personal skills directory:

```bash
git clone https://github.com/red-rackham/Skill-Collection.git
ln -s "$PWD/Skill-Collection/skills/codebase-tour" ~/.claude/skills/codebase-tour
```

Start a new Claude Code session; the skill triggers on requests like
"walk me through this codebase" or "review this repo for security".

## License

GPL-3.0, see [LICENSE](LICENSE). `skills/codebase-tour/assets/mermaid.min.js` is
[Mermaid](https://github.com/mermaid-js/mermaid) 11.17.2, MIT-licensed — see
[mermaid.LICENSE](skills/codebase-tour/assets/mermaid.LICENSE).
