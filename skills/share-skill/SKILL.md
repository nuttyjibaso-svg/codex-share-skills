---
name: share-skill
description: Package and share one or more local Codex skills as a git repo that includes the full skill folders, install scripts, dependency setup, and usage instructions. Use when the user wants to send a custom skill to another Codex user, publish skills to GitHub, sync multiple local skills into one shareable repo, or make sure recipients install Python dependencies such as PyYAML.
---

# Share Skill

Use this skill to turn local Codex skills into a shareable repository that another Codex user can clone and install in one step.

## Workflow

1. Identify the target local skill folders under `$CODEX_HOME/skills` or `~/.codex/skills`.
2. Export the full skill folders with `scripts/export_skills.py` so `SKILL.md`, `agents/`, `references/`, `scripts/`, and `assets/` all stay intact.
3. Include a top-level `requirements.txt` for maintenance dependencies. If the shared skills rely on skill validation or YAML tooling, include `PyYAML`.
4. Include top-level installers so the recipient can run one command and get both the dependencies and the skill folders copied into `$CODEX_HOME/skills`.
5. Add a short `README.md` that tells the recipient how to clone the repo, run the installer, restart Codex, and invoke the installed skill.
6. Validate the copied skills after export. If GitHub access is available, initialize git, commit, and publish the repo.

## Rules

- Never share only `SKILL.md`. Share the full skill directory.
- Never omit `agents/openai.yaml` when it exists.
- Put dependencies in the repo root, not buried inside the skill folder.
- Prefer an installer that both installs Python packages and copies skill folders.
- If the repo already exists, update only the requested skills and preserve unrelated shared skills.

## Script

Use `scripts/export_skills.py` to initialize or update a share repo.

Example:

```bash
python3 scripts/export_skills.py /path/to/repo mu-caption-style share-skill --requirement PyYAML==6.0.3 --clone-url https://github.com/OWNER/REPO.git --repo-dir REPO
```

The script will:

- Copy local skills into `repo/skills/<skill-name>`
- Write or update `requirements.txt`
- Generate `install.py`
- Generate `install.sh`
- Generate `README.md`

## Output Expectation

Produce a repo that another Codex user can install with:

```bash
python3 install.py
```

After install, tell them to restart Codex.
