import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .archive import write_zip
from .skill import render


def smoke_test(archive):
    cases = [
        ("check_draft", "---\ntitle: 测试稿\ndigest: 测试摘要\ncover: 封面\n---\n正文", 0),
        ("check_html", '<p style="color:#121212">正文</p>', 0),
        ("check_draft", "---\ntitle: " + "长" * 33 + "\n---\n正文", 1),
        ("upload_image", "", 2),
    ]
    with TemporaryDirectory() as tmp, ZipFile(archive) as package:
        package.extractall(tmp)
        (scripts,) = Path(tmp).rglob("scripts")
        sample = Path(tmp) / "sample"
        for script, content, expected in cases:
            sample.write_text(content, encoding="utf-8")
            args = ["http://invalid.example", sample] if script == "upload_image" else [sample]
            result = subprocess.run(
                [sys.executable, scripts / f"{script}.py", *args],
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode != expected or result.stderr:
                raise RuntimeError(f"{script} failed: {result.stdout}{result.stderr}")


def build(platform):
    meta, files = render(f"{platform}/skill")
    name = meta["name"]
    return write_zip(
        f"{name}-{platform}-skill",
        meta["version"],
        {f"{name}/{p}": data for p, data in files.items()},
        limit=3_000_000 if platform == "workbuddy" else 50_000_000,
        smoke_test=smoke_test,
    )
