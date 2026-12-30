"""Build a platform, one distribution, or all Mica packages."""

import argparse
from functools import partial

from mica_build import antigravity, codex, connectors, expert, markets

TARGETS = {
    "codex/plugin": codex.build,
    "antigravity/plugin": antigravity.build,
    "workbuddy/connector": connectors.workbuddy,
    "workbuddy/skill": partial(markets.build, "workbuddy"),
    "workbuddy/expert": expert.build,
    "qwenwork/connector": connectors.qwenwork,
    "qwenwork/skill": partial(markets.build, "qwenwork"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    platforms = {name.split("/")[0] for name in TARGETS}
    parser.add_argument("target", choices=["all", *sorted(platforms), *TARGETS])
    parser.add_argument("--sync-repo", action="store_true", help="Refresh the tracked Codex plugin")
    parser.add_argument("--check-repo", action="store_true", help="Verify the tracked Codex plugin")
    args = parser.parse_args()
    selected = {
        name: build for name, build in TARGETS.items() if args.target in ("all", name, name.split("/")[0])
    }
    if (args.sync_repo or args.check_repo) and "codex/plugin" not in selected:
        parser.error("Repository sync and verification require a Codex target")
    for target, build in selected.items():
        if target == "codex/plugin":
            build(sync_repo=args.sync_repo, check_repo=args.check_repo)
        else:
            build()


if __name__ == "__main__":
    main()
