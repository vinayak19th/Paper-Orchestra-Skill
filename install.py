"""Install the portable skill and native agent adapters into a project."""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "skills"
SKILL = ROOT / "paper-orchestra"
SKILLS = (SKILL, ROOT / "paper-orchestra-batch", ROOT / "paper-orchestra-retry")
HARNESS_PATHS = {
    "agy": (Path(".agents/skills"), Path(".agents/agents")),
    "claude": (Path(".claude/skills"), Path(".claude/agents")),
    "codex": (Path(".agents/skills"), Path(".codex/agents")),
}


def role_metadata(role):
    _, header, _ = role.read_text(encoding="utf-8").split("---", 2)
    fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
    if fields["name"] != role.stem:
        raise ValueError(f"Agent name does not match its filename: {role}")
    return fields


def native_agent(harness, role, skill_path):
    fields = role_metadata(role)
    name, description = fields["name"], fields["description"]
    instructions = (
        f"Read {skill_path}/agents/{role.name} for your role and "
        f"{skill_path}/references/artifacts.md for its handoff contract. "
        "These paths are relative to the project root. Use the coordinator's "
        "absolute paths if supplied. Use only the assigned inputs and write "
        "only the assigned outputs. Return their paths and report material gaps."
    )
    if harness == "codex":
        return (
            f"name = {json.dumps(name)}\n"
            f"description = {json.dumps(description)}\n"
            f"developer_instructions = {json.dumps(instructions)}\n"
        )
    settings = ""
    if harness == "agy":
        tools = ["read_file", "write_file", "edit_file", "run_command"]
        if name == "paper-orchestra-literature":
            tools.append("search_web")
        settings = "subagent: true\nmainAgent: false\ntools:\n"
        settings += "".join(f"  - {tool}\n" for tool in tools)
    return (
        f"---\nname: {name}\ndescription: {json.dumps(description)}\n"
        f"{settings}---\n\n{instructions}\n"
    )


def installation(harnesses, *, agents_only=False):
    files = {}
    for harness in harnesses:
        skills_dir, agents_dir = HARNESS_PATHS[harness]
        skill_path = skills_dir / SKILL.name
        if not agents_only:
            for skill in SKILLS:
                for source in skill.rglob("*"):
                    relative = source.relative_to(skill)
                    if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
                        continue
                    if source.is_file():
                        files[skills_dir / skill.name / relative] = source.read_bytes()

        for role in sorted((SKILL / "agents").glob("*.md")):
            filename = role.with_suffix(".toml").name if harness == "codex" else role.name
            files[agents_dir / filename] = native_agent(harness, role, skill_path).encode()
    return files


def install(project, files):
    # Check every destination before writing, so a conflict does not leave half an install.
    pending = {}
    for relative, content in files.items():
        destination = project / relative
        for parent in relative.parents:
            directory = project / parent
            if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                raise ValueError(f"Cannot install through {directory}")
        if destination.is_symlink():
            raise ValueError(f"Cannot install over symlink {destination}")
        if destination.exists():
            if not destination.is_file() or destination.read_bytes() != content:
                raise ValueError(f"Different content already exists at {destination}")
        else:
            pending[destination] = content

    for destination, content in pending.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation also preserves a file added after preflight.
        with destination.open("xb") as output:
            output.write(content)
    return len(pending)


def check_installed_skills(project, harnesses):
    checked = set()
    for harness in harnesses:
        skills_dir, _ = HARNESS_PATHS[harness]
        if skills_dir in checked:
            continue
        checked.add(skills_dir)
        for skill in SKILLS:
            entry = project / skills_dir / skill.name / "SKILL.md"
            if not entry.is_file():
                raise ValueError(f"Install this project skill first: {entry}")
        core = project / skills_dir / SKILL.name
        required = [Path("references/artifacts.md")]
        required.extend(role.relative_to(SKILL) for role in (SKILL / "agents").glob("*.md"))
        for relative in required:
            if not (core / relative).is_file():
                raise ValueError(f"Installed PaperOrchestra is missing {core / relative}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("harness", choices=(*HARNESS_PATHS, "all"))
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--agents-only", action="store_true",
                        help="Register native agents alongside skills already installed in the project")
    args = parser.parse_args()
    project = args.project.resolve()
    if not project.is_dir():
        parser.error(f"Project directory does not exist: {project}")
    harnesses = HARNESS_PATHS if args.harness == "all" else (args.harness,)
    try:
        if args.agents_only:
            check_installed_skills(project, harnesses)
        files = installation(harnesses, agents_only=args.agents_only)
        added = install(project, files)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"PaperOrchestra installed for {', '.join(harnesses)} in {project} "
          f"({added} new files).")


if __name__ == "__main__":
    main()
