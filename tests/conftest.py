import shutil
import subprocess

import pytest

from mica_build.resources import ROOT, collect


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    root = tmp_path_factory.mktemp("checkout")
    for name in ("tools", "assets", "distributions", ".agents", ".claude-plugin", "plugins"):
        shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("LICENSE", ".mcp.json", "pyproject.toml", "uv.lock"):
        shutil.copyfile(ROOT / name, root / name)
    source = root / "skills/mica-gzh"
    for path, data in collect().items():
        (source / path).parent.mkdir(exist_ok=True, parents=True)
        (source / path).write_text(data, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "skills"], cwd=root, check=True)
    (source / "assets/local-draft.md").write_text("private")
    return root
