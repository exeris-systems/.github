#!/usr/bin/env python3
"""Credential-shaped strings taken out of what a review leaves behind — ADR-087 §A.3.

The reviewer is a model reading text anyone who can open a pull request may write, in a job that
holds the runner's credential. What it may read is bounded elsewhere; this is the layer behind that
one. The execution log becomes an artefact any signed-in account can download, and the verdict
becomes a public comment, and the host's own masking covers neither.

By SHAPE and not by value: the step that runs this is not handed the secrets it looks for, since
handing them over would put them where it is trying to keep them from being.

Usage: redact_secrets.py FILE
  Rewrites FILE in place and prints how many strings it replaced, never what they were.
"""
from __future__ import annotations

import re
import sys

REDACTED = "[REDACTED CREDENTIAL]"

# No pattern can match a double quote, and neither can the replacement contain one: the log is JSON,
# and a match running over the end of one string into the next would leave a file nothing parses.
SHAPES = tuple(re.compile(p) for p in (
    r"sk-ant-[A-Za-z0-9_-]{16,}",
    r"gh[a-z]_[A-Za-z0-9_]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}",
    r"AKIA[A-Z0-9]{16}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----[^\"]*?-----END [A-Z ]*PRIVATE KEY(?: BLOCK)?-----",
))


def redact(text: str) -> tuple[str, int]:
    """`text` with every credential-shaped string replaced, and how many there were."""
    total = 0
    for shape in SHAPES:
        text, n = shape.subn(REDACTED, text)
        total += n
    return text, total


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: redact_secrets.py FILE", file=sys.stderr)
        return 2
    with open(args[0], encoding="utf-8", newline="") as fh:
        text, count = redact(fh.read())
    if count:
        with open(args[0], "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        print(f"::warning title=redact_secrets::{count} credential-shaped string(s) removed from "
              f"the execution log")
    else:
        print("redact_secrets: nothing credential-shaped in the execution log")
    return 0


if __name__ == "__main__":
    sys.exit(main())
