import subprocess

import pytest

from mica_build.resources import check_files, collect
from mica_build.skill import block, render


@pytest.mark.parametrize(
    "target,label",
    [
        ("codex/plugin", "在 Codex 中连接米卡"),
        ("antigravity/plugin", "在 Antigravity 中连接米卡"),
        ("workbuddy/skill", "在 WorkBuddy 中接入米卡"),
        ("qwenwork/skill", "在千问办公中接入米卡"),
        ("workbuddy/connector", "接入（工具不可见时先做这步）"),
        ("workbuddy/expert", "接入（工具不可见时先做这步）"),
    ],
)
def test_onboarding(target, label):
    _, files = render(target)
    assert label.encode() in files["SKILL.md"]
    if target.endswith("/plugin"):
        assert b"Bearer <API key>" not in b"".join(files.values())
    if target.endswith("/skill"):
        assert "优先使用已授权的米卡连接器".encode() in files["references/tools.md"]
        assert "手动配置 MCP 时核对地址".encode() in files["references/troubleshooting.md"]


def test_markers_ignore_prose_and_reject_ambiguous_blocks():
    start, end = "<!-- mica:intro:start -->", "<!-- mica:intro:end -->"
    text = f"before{start}arbitrary text{end}after"
    assert block(text, "intro", "ok") == "beforeokafter"
    for invalid in [text + text, end + start, end, start, ""]:
        with pytest.raises(ValueError):
            block(invalid, "intro")


def test_unreviewed_files_and_symlinks(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True)

    git("init", "-q")
    skill = tmp_path / "SKILL.md"
    skill.write_text("hello")
    git("add", "SKILL.md")
    (tmp_path / "draft.txt").write_text("private")
    assert collect(tmp_path) == {"SKILL.md": "hello"}
    git("add", "draft.txt")
    with pytest.raises(ValueError, match="draft.txt"):
        collect(tmp_path)
    skill.unlink()
    skill.symlink_to("draft.txt")
    with pytest.raises(ValueError, match="SKILL.md"):
        collect(tmp_path)


def test_secrets_are_rejected():
    with pytest.raises(ValueError, match="credential"):
        check_files({"notes.md": b"Bearer " + b"x" * 18})
