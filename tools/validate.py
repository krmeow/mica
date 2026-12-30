"""Check published metadata, tracked Codex files and optional release tag without writing packages."""

import argparse

from mica_build import codex
from mica_build.metadata import validate_metadata, validate_release
from mica_build.resources import check_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="all")
    parser.add_argument("--tag")
    args = parser.parse_args()
    current = validate_metadata()
    if args.tag:
        validate_release(args.target, args.tag)
    _, files = codex.entries()
    check_files(files)
    codex.check_repo_sync(files)
    for name, version in current.items():
        print(name, version)


if __name__ == "__main__":
    main()
