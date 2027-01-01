#!/usr/bin/env python3
"""Every action a workflow here runs is named by a commit, with the version it is beside it.

A tag is a name its owner can move, and these workflows run in every repository of the
organisation, one of them beside the credential the review runs on. A commit cannot be moved. The
comment is for a reader and for Dependabot, which rewrites the commit and the version together.

The organisation's own workflows are called at `main` by design — a change here reaches every
caller on merge — so they are not held to this, and neither is a path in this repository.

Usage: action_pin_check.py [--root .]
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

USES = re.compile(r"^\s*(?:-\s+)?uses:\s*[\"']?([^\s\"'#]+)[\"']?\s*(#.*)?$")
PINNED = re.compile(r"^[^@]+@[0-9a-f]{40}$")
VERSION = re.compile(r"^#\s*v\d+(?:\.\d+)*\s*$")
OURS = ("./", "exeris-systems/")


def problems(text: str) -> list[str]:
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        m = USES.match(line)
        if not m or m.group(1).startswith(OURS):
            continue
        if not PINNED.match(m.group(1)):
            found.append(f"{number}: `{m.group(1)}` is not named by a full commit SHA")
        elif not VERSION.match(m.group(2) or ""):
            found.append(f"{number}: `{m.group(1)}` does not say which version the commit is")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    root = ap.parse_args().root
    paths = sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml")))
    bad = 0
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            for said in problems(fh.read()):
                bad += 1
                print(f"::error::action_pin_check: {os.path.basename(path)}:{said}")
    if not paths:
        print("::error::action_pin_check: no workflow found, so nothing was checked")
        return 1
    print(f"action_pin_check: {len(paths)} workflow(s), {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
