#!/usr/bin/env python3
"""Check every skill in skills/ and the generated files. Needs only the standard library.

    python3 scripts/check_skills.py            frontmatter, length and test cases
    python3 scripts/check_skills.py --stale    also rebuild and fail if dist/ or platforms/ changed

--stale rewrites dist/ and platforms/, so afterwards they are up to date and ready to commit.
"""
from pathlib import Path
import re
import sys

import build_platforms as build

MAX_LINES = 500
MAX_DESCRIPTION = 1024  # limit in the Agent Skills format
RUN_SETTINGS = ("tags:", "max_turns:", "timeout_seconds:", "allowed_tools:")


def check_frontmatter(skill_dir: Path):
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    lines = len(text.splitlines())
    if lines >= MAX_LINES:
        yield f"SKILL.md has {lines} lines, keep it under {MAX_LINES}"
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        yield "SKILL.md does not start with a --- frontmatter block"
        return
    meta = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            yield f"frontmatter line is not 'key: value': {line[:60]}"
            continue
        key, value = key.strip(), value.strip()
        meta[key] = value
        # The build script splits on the first colon, but the apps use a real YAML parser.
        if value[:1] not in ("'", '"') and (": " in value or " #" in value):
            yield f"{key} contains ': ' or ' #', which breaks YAML; reword it"
    if meta.get("name") != skill_dir.name:
        yield f"name is {meta.get('name')!r}, the folder is {skill_dir.name!r}"
    description = meta.get("description", "")
    if not description:
        yield "description is missing"
    elif len(description) > MAX_DESCRIPTION:
        yield f"description has {len(description)} characters, the limit is {MAX_DESCRIPTION}"


def check_cases(skill_dir: Path):
    cases = [d for d in sorted((skill_dir / "evals").glob("*")) if d.is_dir() and d.name != "results"]
    if not cases:
        yield "no test cases in evals/"
    for case in cases:
        where = f"evals/{case.name}"
        for name in ("case.yaml", "prompt.md"):
            if not (case / name).is_file():
                yield f"{where}: {name} is missing"
        if (case / "case.yaml").is_file():
            lines = (case / "case.yaml").read_text(encoding="utf-8").splitlines()
            if any(line.strip() == "---" or line.startswith(RUN_SETTINGS) for line in lines):
                yield f"{where}: case.yaml holds run settings that belong in the prompt.md frontmatter"
        if not list((case / "graders").glob("*.md")):
            yield f"{where}: no graders"


def generated():
    """Name and content of every generated file. CRLF is ignored, so a Windows checkout does not look stale."""
    files = {}
    for f in (f for d in (build.DIST, build.PLATFORMS) for f in d.rglob("*") if f.is_file()):
        data = f.read_bytes()
        files[f.relative_to(build.ROOT).as_posix()] = data if f.suffix == ".zip" else data.replace(b"\r\n", b"\n")
    return files


def check_stale():
    before = generated()
    build.main()
    after = generated()
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) != after.get(name):
            yield f"{name} was out of date; commit the rebuilt file"
    for z in sorted(build.DIST.glob("*.zip")):
        if not (build.SKILLS / z.stem / "SKILL.md").is_file():
            yield f"dist/{z.name} has no matching skill; delete it"


def main():
    problems = []
    skill_dirs = sorted(d for d in build.SKILLS.iterdir() if d.is_dir())
    for d in skill_dirs:
        if not (d / "SKILL.md").is_file():
            problems.append(f"{d.name}: SKILL.md is missing")
            continue
        problems += [f"{d.name}: {p}" for check in (check_frontmatter, check_cases) for p in check(d)]
    if "--stale" in sys.argv[1:] and not problems:
        problems += check_stale()
    for p in problems:
        print("FAIL", p)
    if problems:
        return 1
    print(f"OK: {len(skill_dirs)} skills checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
