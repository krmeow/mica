"""Installation contracts, independent of the build target registry."""

import re
import subprocess
from zipfile import ZipFile

import pytest

from mica_build.resources import ROOT

SKILL = {
    "SKILL.md",
    "assets/article-template.md",
    "assets/preferences-template.md",
    "references/themes.md",
    "references/tools.md",
    "references/troubleshooting.md",
    "scripts/check_draft.py",
    "scripts/check_html.py",
    "scripts/upload_image.py",
}
BUNDLED = {f"skills/mica-gzh/{p}" for p in SKILL}
EXPERT = "mica-wechat-expert"
PUBLISHER = "mica-wechat-publisher"
PACKAGES = {
    "mica-codex-plugin": BUNDLED | {".codex-plugin/plugin.json", ".mcp.json", "assets/icon.png", "LICENSE"},
    "mica-antigravity-plugin": {
        f"mica/{p}"
        for p in BUNDLED | {"plugin.json", "mcp_config.json", "assets/logo.svg", "README.md", "LICENSE"}
    },
    "mica-workbuddy-connector": {
        f"mica/{p}" for p in BUNDLED | {"connector-meta.json", "mcp.json", "icon.svg"}
    },
    EXPERT: {
        f"{EXPERT}/{p}"
        for p in BUNDLED
        | {".codebuddy-plugin/plugin.json", "avatars/expert.png", f"agents/{EXPERT}.md", "README.md"}
    },
    "mica-qwenwork-connector": {"connector.json", ".mcp.json", "assets/icon.png"},
    f"{PUBLISHER}-workbuddy-skill": {f"{PUBLISHER}/{p.replace('assets/', 'templates/')}" for p in SKILL},
    f"{PUBLISHER}-qwenwork-skill": {f"{PUBLISHER}/{p}" for p in SKILL},
}


@pytest.fixture(scope="module")
def packages(repo):
    for target in (
        "codex/mica",
        "antigravity/mica",
        "workbuddy/mica-skill",
        "workbuddy/mica-expert",
        "qwenwork/mica-connector",
        "qwenwork/mica-skill",
    ):
        subprocess.run(["uv", "run", f"distributions/{target}/build.py"], check=True, cwd=repo)
    subprocess.run(["bash", "distributions/workbuddy/mica/build.sh"], check=True, cwd=repo)
    archives = list((repo / "dist").glob("*.zip"))
    assert len(archives) == len(PACKAGES)
    return {re.fullmatch(r"(.+)-v\d+\.\d+\.\d+\.zip", p.name)[1]: p for p in archives}


@pytest.mark.parametrize("prefix", PACKAGES)
def test_archive(packages, prefix):
    with ZipFile(packages[prefix]) as z:
        assert z.testzip() is None
        paths = [p for p in z.namelist() if not p.endswith("/")]
        assert sorted(paths) == sorted(PACKAGES[prefix])
        if prefix == "mica-workbuddy-connector":
            assert "mica/skills/mica-gzh/scripts/" in z.namelist()
            assert z.getinfo("mica/skills/mica-gzh/scripts/check_html.py").external_attr >> 16 & 0o111
        for p in paths:
            if p.endswith(".md"):
                assert b"<!-- mica:" not in z.read(p)
            if prefix == "mica-codex-plugin":
                assert z.read(p) == (ROOT / "plugins/mica" / p).read_bytes()


def test_new_cli_matches_legacy_packages(repo, packages):
    before = {p.name: p.read_bytes() for p in packages.values()}
    subprocess.run(["uv", "run", "--locked", "tools/build.py", "all", "--check-repo"], cwd=repo, check=True)
    assert before == {p.name: p.read_bytes() for p in (repo / "dist").glob("*.zip")}
