"""Update the shared release or one independently versioned manifest."""

import argparse
import re

from mica_build import codex
from mica_build.metadata import CATALOG, CLAUDE, MANIFESTS, PLUGINS, SKILL, VERSION, validate_metadata


def update(version, target):
    if not VERSION.fullmatch(version):
        raise ValueError("Expected version X.Y.Z")
    current = validate_metadata()
    paths = [SKILL, CLAUDE, CATALOG, *PLUGINS.values()] if target == "core" else [MANIFESTS[target]]
    changes = {}
    originals = {}
    for path in paths:
        text = path.read_text(encoding="utf-8")
        pattern = r'(?m)^(  version: ")[^"]+(")$' if path == SKILL else r'("version"\s*:\s*")[^"]+(")'
        updated, count = re.subn(pattern, lambda m: m[1] + version + m[2], text)
        if count != (2 if path == CATALOG else 1):
            raise ValueError(f"Unexpected version fields in {path}")
        if updated != text:
            originals[path] = text
            changes[path] = updated
    try:
        for path, text in changes.items():
            path.write_text(text, encoding="utf-8")
        updated_versions = validate_metadata()
        if SKILL in changes or PLUGINS["codex/plugin"] in changes:
            codex.build(sync_repo=True, check_repo=True)
    except Exception:
        for path, text in originals.items():
            path.write_text(text, encoding="utf-8")
        raise
    for name, value in updated_versions.items():
        if current[name] != value:
            print(f"{name}: {current[name]} -> {value}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--target", default="core", choices=["core", *MANIFESTS])
    args = parser.parse_args()
    update(args.version, args.target)
