"""Build into a fresh directory from reviewed Git revisions. Python 3.10+."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def package(repo, name, dest):
    skills = dest / "skills"
    dest.mkdir(parents=True)
    shutil.copy2(repo / "LICENSE", dest)
    if name == "prd-to-prototype":
        folder = skills / name
        folder.mkdir(parents=True)
        shutil.copy2(repo / "SKILL.md", folder)
        for component in ("adapters", "agents", "assets", "examples", "references", "scripts"):
            shutil.copytree(repo / component, folder / component)
    elif name == "agent-pace":
        base = repo / "plugin"
        shutil.copytree(base / "skills", skills)
        for folder in skills.iterdir():
            shutil.copytree(base / "scripts", folder / "scripts")
            if folder.name == "pace":
                shutil.copytree(base / "templates", folder / "templates")
            file = folder / "SKILL.md"
            body = file.read_text().replace("<base>/../../", "<base>/").replace(
                "two folders above", "relative to").replace(
                "The session-start hook already lists", "Run `echo {} | pace.py session` to list").replace(
                "Hooks log what they would block and block nothing.",
                "Automatic logging and enforcement require separate hook setup.").replace(
                "the hook enforces them", "apply even without hooks").replace(
                "the pace hook runs every check", "run `python3 <base>/scripts/pace.py check` manually unless a configured hook does so")
            file.write_text(body)
    else:
        shutil.copytree(repo / "skills", skills, ignore=shutil.ignore_patterns("evals"))
    for file in skills.glob("*/SKILL.md"):
        body = file.read_text().replace("not by Claude", "not by the agent").replace(
            "Where the Claude artifacts tools are available", "With authorization and Claude artifacts tools available")
        if file.parent.name == "claims":
            body = body.replace("description: Use when", "description: >-\n  Use when")
        if file.parent.name == "factory-techniques":
            header, instructions = body.split("\n---\n", 1)
            body = header.split(" Use this whenever")[0] + "\n---\n" + instructions
        if name == "multi-agent-debate":
            body = body.replace("## Overview", """Use the host's permitted delegation tools and effort limits. If independent agents
are unavailable, offer separate prompts for fresh sessions or a clearly labeled
single-agent analysis. Never report independent review unless it happened.

## Overview""")
        file.write_text(body)


def build(out):
    catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    pins = json.loads((ROOT / "sources.json").read_text())
    entries = []
    for plugin in catalog["plugins"]:
        name = plugin["name"]
        path = f"./plugins/{name}"
        url = plugin["homepage"]
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", tmp], check=True)
            subprocess.run(["git", "fetch", "-q", "--depth=1", url + ".git", pins[name]], cwd=repo, check=True)
            subprocess.run(["git", "checkout", "-q", "--detach", "FETCH_HEAD"], cwd=repo, check=True)
            package(repo, name, out / path)
        description = plugin["description"]
        if name == "agent-pace":
            description = "Set up Pace, verify claims and run comprehension checks manually. Automatic hooks require separate setup."
        write(out / path / ".codex-plugin/plugin.json", {
            "name": name, "description": description, "homepage": url,
            "skills": "./skills/", "author": {"name": "salismt"},
            "interface": {"displayName": name.replace("-", " ").title(),
                          "shortDescription": description, "category": plugin["category"].title()},
        })
        entries.append({"name": name, "source": {"source": "local", "path": path},
                        "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                        "category": plugin["category"].title()})
    write(out / ".agents/plugins/marketplace.json", {
        "name": catalog["name"], "interface": {"displayName": "Salis Skills"}, "plugins": entries})


if __name__ == "__main__":
    build(Path(sys.argv[1]))
