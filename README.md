# codex-share-skills

Shareable Codex skills for our workflow.

## Quick share message

Hey install this skill for our work:

https://github.com/nuttyjibaso-svg/codex-share-skills

## Included skills

- `mu-caption-style`
- `share-skill`

## Install

```bash
git clone https://github.com/nuttyjibaso-svg/codex-share-skills.git
cd codex-share-skills
python3 install.py
```

The installer will:

- install Python dependencies from `requirements.txt`
- copy the skill folders into `$CODEX_HOME/skills` (or `~/.codex/skills` if `CODEX_HOME` is unset)

If the repo includes YAML-based skill tooling, `requirements.txt` includes `PyYAML` so the recipient gets it during setup.

After install, restart Codex.

## Use

Example:

```text
Use $mu-caption-style to revise this MU caption.
```

## Manual install

If needed, copy any folder under `skills/` into `$CODEX_HOME/skills/` manually, then install Python packages with:

```bash
python3 -m pip install -r requirements.txt
```
