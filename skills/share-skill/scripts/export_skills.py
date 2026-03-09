#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path


INSTALL_PY_TEMPLATE = """#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def install_requirements(repo_root: Path, skip_pip: bool) -> None:
    requirements = repo_root / "requirements.txt"
    if skip_pip or not requirements.exists():
        return

    cmd = [sys.executable, "-m", "pip", "install", "--user", "-r", str(requirements)]
    print("Installing Python dependencies:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def install_skills(repo_root: Path, codex_home: Path) -> None:
    source_root = repo_root / "skills"
    destination_root = codex_home / "skills"
    destination_root.mkdir(parents=True, exist_ok=True)

    for source_dir in sorted(source_root.iterdir()):
        if not source_dir.is_dir():
            continue
        destination_dir = destination_root / source_dir.name
        if destination_dir.exists():
            shutil.rmtree(destination_dir)
        shutil.copytree(source_dir, destination_dir, ignore=shutil.ignore_patterns(".DS_Store"))
        print(f"Installed {source_dir.name} -> {destination_dir}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install shared Codex skills from this repo.")
    parser.add_argument(
        "--dest",
        help="Override CODEX_HOME. Defaults to $CODEX_HOME or ~/.codex",
    )
    parser.add_argument(
        "--no-pip",
        action="store_true",
        help="Skip pip install for requirements.txt",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent
    codex_home = Path(args.dest or os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()

    install_requirements(repo_root, args.no_pip)
    install_skills(repo_root, codex_home)

    print("Restart Codex to pick up the installed skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""


INSTALL_SH_TEMPLATE = """#!/usr/bin/env sh
set -eu
python3 install.py "$@"
"""


README_TEMPLATE = """# {repo_name}

Shareable Codex skills for our workflow.

## Quick share message

Hey install this skill for our work:

{share_url}

## Included skills

{skill_bullets}

## Install

```bash
git clone {clone_url}
cd {repo_dir}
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
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export local Codex skills into a shareable repo.")
    parser.add_argument("repo_root", help="Path to the share repo root.")
    parser.add_argument("skills", nargs="+", help="Local skill names to export.")
    parser.add_argument(
        "--source-root",
        default=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")) + "/skills",
        help="Path to the local Codex skills root. Defaults to $CODEX_HOME/skills or ~/.codex/skills.",
    )
    parser.add_argument(
        "--requirement",
        action="append",
        default=[],
        help="Python requirement to add to requirements.txt. May be passed multiple times.",
    )
    parser.add_argument(
        "--repo-name",
        help="Human-facing repo name used in README. Defaults to the repo directory name.",
    )
    parser.add_argument(
        "--clone-url",
        default="<REPO_URL>",
        help="Clone URL placeholder to include in README.",
    )
    parser.add_argument(
        "--repo-dir",
        help="Directory name users should cd into after cloning. Defaults to the repo root directory name.",
    )
    return parser.parse_args()


def copy_skill(source_root: Path, destination_root: Path, skill_name: str) -> None:
    source_dir = source_root / skill_name
    destination_dir = destination_root / "skills" / skill_name
    if not source_dir.exists():
        raise FileNotFoundError(f"Skill not found: {source_dir}")
    if destination_dir.exists():
        shutil.rmtree(destination_dir)
    destination_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_dir, destination_dir, ignore=shutil.ignore_patterns(".DS_Store"))


def write_requirements(repo_root: Path, requirements: list[str]) -> None:
    unique = sorted({req.strip() for req in requirements if req.strip()})
    lines = ["# Python dependencies for shared Codex skills."]
    lines.extend(unique)
    (repo_root / "requirements.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_installers(repo_root: Path) -> None:
    install_py = repo_root / "install.py"
    install_sh = repo_root / "install.sh"
    install_py.write_text(INSTALL_PY_TEMPLATE, encoding="utf-8")
    install_sh.write_text(INSTALL_SH_TEMPLATE, encoding="utf-8")
    install_sh.chmod(0o755)


def write_readme(
    repo_root: Path,
    repo_name: str,
    clone_url: str,
    repo_dir: str,
    skills: list[str],
) -> None:
    skill_bullets = "\n".join(f"- `{skill}`" for skill in skills)
    readme = README_TEMPLATE.format(
        repo_name=repo_name,
        repo_dir=repo_dir,
        clone_url=clone_url,
        share_url=clone_url.replace(".git", ""),
        skill_bullets=skill_bullets,
    )
    (repo_root / "README.md").write_text(readme, encoding="utf-8")


def main() -> int:
    args = parse_args()
    repo_root = Path(args.repo_root).expanduser().resolve()
    source_root = Path(args.source_root).expanduser().resolve()
    repo_root.mkdir(parents=True, exist_ok=True)

    for skill_name in args.skills:
        copy_skill(source_root, repo_root, skill_name)

    write_requirements(repo_root, args.requirement)
    write_installers(repo_root)
    write_readme(
        repo_root=repo_root,
        repo_name=args.repo_name or repo_root.name,
        clone_url=args.clone_url,
        repo_dir=args.repo_dir or repo_root.name,
        skills=args.skills,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
