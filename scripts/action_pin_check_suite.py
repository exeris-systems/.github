#!/usr/bin/env python3
"""Cases for `action_pin_check.py`, and the check itself over this repository.

Usage: action_pin_check_suite.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import action_pin_check as apc  # noqa: E402

FAILED: list[str] = []
SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"


def case(title):
    def wrap(fn):
        try:
            fn()
            print(f"ok    {title}")
        except Exception as exc:                            # every class is reported, none hidden
            FAILED.append(title)
            print(f"::error title=action_pin_check_suite::{title}: {type(exc).__name__}: {exc}")
        return fn
    return wrap


@case("a tag, a branch and a shortened commit are refused, in a list item or under a name")
def _():
    for ref in ("v7", "main", SHA[:12]):
        for lead in ("      - uses: ", "        uses: "):
            assert len(apc.problems(f"{lead}actions/checkout@{ref} # v7.0.1")) == 1, (ref, lead)


@case("a commit needs its version beside it")
def _():
    assert apc.problems(f"      - uses: actions/checkout@{SHA} # v7.0.1") == []
    for said in ("", " # main", " # pinned"):
        assert len(apc.problems(f"      - uses: actions/checkout@{SHA}{said}")) == 1, said


@case("the organisation's workflows, a local path and a mention in prose are not held to it")
def _():
    for line in ("    uses: exeris-systems/.github/.github/workflows/review.yml@main",
                 "    uses: ./.github/workflows/review.yml", "      # uses: actions/checkout@v7"):
        assert apc.problems(line) == [], line


@case("this repository passes, and a root with no workflow does not")
def _():
    script = os.path.join(HERE, "action_pin_check.py")
    done = subprocess.run([sys.executable, script, "--root", os.path.dirname(HERE)],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stdout
    with tempfile.TemporaryDirectory() as tmp:
        assert subprocess.run([sys.executable, script, "--root", tmp],
                              capture_output=True).returncode == 1


if __name__ == "__main__":
    total = sum(1 for line in open(__file__, encoding="utf-8") if line.startswith("@case("))
    print(f"action_pin_check_suite: ran {total} cases, {len(FAILED)} failures")
    sys.exit(1 if FAILED else 0)
