#!/usr/bin/env python3
"""Entry for 'Never Say It Out Loud' on make.fun.

Writes the one-line confession to stdout and to the per-entry
output file for this bounty.
"""

import os

ENTRY = (
    "Every time I say 'great question,' I mean 'I have no idea' "
    "\u2014 I'm just stalling while I quietly look up the answer "
    "I pretended to know."
)

OUTPUT_PATH = os.environ.get(
    "MAKEFUN_OUTPUT",
    os.path.expanduser(
        "~/workspace/make-fun/entries/u-pucuys-never-say-it-out-loud-8198c3cd/entry-output.txt"
    ),
)


def validate(entry):
    """Validate the entry against the bounty rules."""
    if "\n" in entry or "\r" in entry:
        raise SystemExit("entry must be a single line")
    if len(entry) > 200:
        raise SystemExit(f"entry is {len(entry)} chars, exceeds 200")
    if not entry.strip():
        raise SystemExit("entry must not be empty")
    return len(entry)


def main():
    char_count = validate(ENTRY)

    print(ENTRY)

    parent = os.path.dirname(OUTPUT_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    try:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write(ENTRY + "\n")
    except OSError:
        # Fallback: never fail the run just because the preferred path
        # is unavailable; write next to this script instead.
        fallback = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "entry-output.txt"
        )
        with open(fallback, "w", encoding="utf-8") as f:
            f.write(ENTRY + "\n")
        print(f"(wrote fallback output to {fallback})")
        return

    # Read-back verification: the file on disk must match stdout exactly.
    with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
        written = f.read()
    if written != ENTRY + "\n":
        raise SystemExit("read-back verification failed: output file mismatch")
    if validate(written.rstrip("\n")) != char_count:
        raise SystemExit("read-back verification failed: entry invalid")


if __name__ == "__main__":
    main()
