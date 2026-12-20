"""Smoke-test discovery and complete installs without changing the user's Codex profile."""
import filecmp
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(home):
    def plugin(*args):
        return json.loads(subprocess.check_output(
            ["codex", "plugin", *args, "--json"], cwd=ROOT,
            env={**os.environ, "CODEX_HOME": home}))

    catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    market = catalog["name"]
    expected = {entry["name"] for entry in catalog["plugins"]}
    plugin("marketplace", "add", str(ROOT))
    available = plugin("list", "--marketplace", market, "--available")["available"]
    assert {item["name"] for item in available} == expected
    skills = set()
    for name in sorted(expected):
        installed = Path(plugin("add", f"{name}@{market}")["installedPath"])
        source = ROOT / "plugins" / name
        files = list(source.glob("skills/*/SKILL.md"))
        assert files, name
        for file in files:
            skill = file.parent.name
            assert skill not in skills, skill
            skills.add(skill)
        for file in source.rglob("*"):
            if file.is_file():
                assert filecmp.cmp(file, installed / file.relative_to(source), shallow=False), file
    print(f"Installed {len(expected)} plugins with {len(skills)} distinct skills")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as home:
        check(home)
