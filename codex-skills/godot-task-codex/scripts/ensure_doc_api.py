#!/usr/bin/env python3
"""Bootstrap doc_api for the Codex Godot task skill."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> None:
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def main() -> int:
    skill_dir = Path(__file__).resolve().parent.parent
    scripts_dir = skill_dir / "scripts"
    doc_source = skill_dir / "doc_source"
    doc_api = skill_dir / "doc_api"
    godot_doc_dir = doc_source / "godot" / "doc" / "classes"

    if (doc_api / "_common.md").exists():
        print(f"doc_api already ready at {doc_api}")
        return 0

    print("Bootstrapping doc_api...")
    if not godot_doc_dir.exists():
        doc_source.mkdir(parents=True, exist_ok=True)
        run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                "--filter=blob:none",
                "--sparse",
                "https://github.com/godotengine/godot.git",
                str(doc_source / "godot"),
            ]
        )
        run(["git", "sparse-checkout", "set", "doc/classes"], cwd=doc_source / "godot")

    env = dict(**__import__("os").environ)
    env["PYTHONPATH"] = str(scripts_dir)
    run(
        [
            sys.executable,
            str(scripts_dir / "godot_api_converter.py"),
            "-i",
            str(godot_doc_dir),
            "--split-dir",
            str(doc_api),
            "--class-desc",
            "first",
        ],
        env=env,
    )

    print(f"doc_api ready at {doc_api}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
