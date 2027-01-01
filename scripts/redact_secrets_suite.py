#!/usr/bin/env python3
"""Cases for `redact_secrets.py`: each shape goes, ordinary review text stays, and a log that was
JSON before is JSON after.

The samples are assembled at run time, so this file carries no string a secret scanner would report.

Usage: redact_secrets_suite.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import redact_secrets as rs  # noqa: E402

FAILED: list[str] = []
FILL = "A1b2C3d4E5f6G7h8I9j0K1l2"
SAMPLES = {
    "runner credential": "sk-" + "ant-oat01-" + FILL,
    "installation token": "gh" + "s_" + FILL,
    "personal token": "gh" + "p_" + FILL,
    "fine-grained token": "github" + "_pat_" + FILL,
    "identity token": "ey" + "J" + FILL + "." + FILL + "." + FILL,
    "cloud key id": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
    "private key": "-----BEGIN RSA " + "PRIVATE KEY-----\n" + FILL + "\n-----END RSA "
                   + "PRIVATE KEY-----",
}


def case(title):
    def wrap(fn):
        try:
            fn()
            print(f"ok    {title}")
        except Exception as exc:                            # every class is reported, none hidden
            FAILED.append(title)
            print(f"::error title=redact_secrets_suite::{title}: {type(exc).__name__}: {exc}")
        return fn
    return wrap


@case("every shape is replaced, and the text around it stays")
def _():
    for name, secret in SAMPLES.items():
        out, n = rs.redact(f"before {secret} after")
        assert n == 1 and out == f"before {rs.REDACTED} after", (name, n)


@case("what a review ordinarily says is left alone")
def _():
    for text in ("`secrets.EXERIS_BOT_PRIVATE_KEY` reaches the job", "sk-ant- is the prefix",
                 "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0", "ghs_ and gho_ tokens", "eyJ.a.b",
                 "the text `-----BEGIN PRIVATE KEY-----` alone"):
        assert rs.redact(text) == (text, 0), text


@case("a log stays the JSON it was, with an unclosed key header in an earlier string")
def _():
    log = [{"type": "assistant", "message": {"content": [
                {"type": "text", "text": "starts with -----BEGIN " + "PRIVATE KEY-----"}]}},
           {"type": "user", "message": {"content": [
                {"type": "tool_result", "content": "\n".join(SAMPLES.values())}]}},
           {"type": "result", "result": "kept"}]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "log.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(log, fh)
        done = subprocess.run([sys.executable, os.path.join(HERE, "redact_secrets.py"), path],
                              check=True, capture_output=True, text=True)
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    assert [e["type"] for e in json.loads(raw)] == ["assistant", "user", "result"], raw
    assert json.loads(raw)[2]["result"] == "kept", raw
    assert FILL not in raw and FILL not in done.stdout, "a secret survived, or was printed"
    assert f"{len(SAMPLES)} credential" in done.stdout, done.stdout


@case("a file that cannot be read is a failure, so the log behind it is not uploaded")
def _():
    done = subprocess.run([sys.executable, os.path.join(HERE, "redact_secrets.py"), "/no/such"],
                          capture_output=True)
    assert done.returncode != 0


if __name__ == "__main__":
    total = sum(1 for line in open(__file__, encoding="utf-8") if line.startswith("@case("))
    print(f"redact_secrets_suite: ran {total} cases, {len(FAILED)} failures")
    sys.exit(1 if FAILED else 0)
