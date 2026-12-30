import json
import subprocess

import pytest
import yaml

from mica_build.metadata import validate_release, versions
from mica_build.resources import ROOT


@pytest.mark.parametrize(
    ("workflow", "target", "version_key"),
    [
        ("codex-mica", "codex/plugin", "codex/plugin"),
        ("antigravity-mica", "antigravity/plugin", "antigravity/plugin"),
        ("workbuddy-mica", "workbuddy/connector", "workbuddy/connector"),
        ("workbuddy-mica-skill", "workbuddy/skill", "workbuddy/skill"),
        ("workbuddy-mica-expert", "workbuddy/expert", "workbuddy/expert"),
        ("qwenwork-mica", "qwenwork", "qwenwork/connector"),
        ("qwenwork-mica", "qwenwork", "qwenwork/skill"),
        ("release-all", "all", "workbuddy/skill"),
    ],
)
def test_tag_matches_workflow(workflow, target, version_key):
    path = ROOT / ".github/workflows" / f"{workflow}.yml"
    config = yaml.load(path.read_bytes(), Loader=yaml.BaseLoader)
    prefix = "v" if target == "all" else workflow + "-v"
    assert config["on"]["push"]["tags"] == [prefix + "*"]
    if target != "all":
        assert config["jobs"]["package"]["with"]["target"] == target
    validate_release(target, prefix + versions()[version_key])
    with pytest.raises(ValueError, match="Tag"):
        validate_release(target, prefix + "999999.1.2")


def run(repo, *args, success=True):
    result = subprocess.run(
        ["uv", "run", "--locked", *args], cwd=repo, check=False, text=True, capture_output=True
    )
    assert (result.returncode == 0) == success, result.stderr
    return result.stderr


def test_version_groups_and_stale_plugin(repo):
    def read(path):
        return json.loads((repo / path).read_bytes())

    connector = "distributions/workbuddy/connector/connector-meta.json"
    original = read(connector)
    run(repo, "tools/version.py", "12.34.56")
    run(repo, "tools/validate.py", "--tag", "v12.34.56")
    assert read(connector) == original
    for path in [
        "plugins/mica/.codex-plugin/plugin.json",
        ".claude-plugin/plugin.json",
        "distributions/antigravity/plugin/plugin.json",
        "distributions/workbuddy/expert/plugin.json",
    ]:
        assert read(path)["version"] == "12.34.56"
    run(repo, "tools/version.py", "3.4.5", "--target", "workbuddy/connector")
    assert read(connector)["version"] == "3.4.5"
    run(repo, "tools/validate.py", "--tag", "v12.34.56")
    run(repo, "tools/version.py", "1.2", success=False)
    stale = repo / "plugins/mica/skills/mica-gzh/SKILL.md"
    stale.write_text("outdated")
    assert "out of sync" in run(repo, "tools/build.py", "codex", "--check-repo", success=False)
    assert stale.read_text() == "outdated"
    run(repo, "distributions/codex/mica/build.py", "--sync-repo", "--check-repo")
    run(repo, "tools/validate.py")
