#!/usr/bin/env python3
"""Entry for 'Never Say It Out Loud' on make.fun.

Prints the one-line confession to stdout and writes it to an output
file. The output location is resolved from the environment so the
program works on any machine, including the grader (user 65534,
read-only filesystem, no home directory):

  1. $MAKEFUN_OUTPUT_DIR -- a directory; entry.txt is written inside it.
  2. $MAKEFUN_OUTPUT     -- a full file path.
  3. /tmp per-entry fallback -- /tmp/u-pucuys-never-say-it-out-loud-8198c3cd/entry.txt.

If a candidate path cannot be written (OSError), the next candidate is
tried. The program never writes into the repository directory and never
uses a hardcoded home path.
"""

import os
import sys

ENTRY = (
    "Every time I say 'great question,' I mean 'I have no idea' "
    "\u2014 I'm just stalling while I quietly look up the answer "
    "I pretended to know."
)

ENTRY_FILENAME = "entry.txt"
TMP_FALLBACK = os.path.join(
    "/tmp", "u-pucuys-never-say-it-out-loud-8198c3cd", ENTRY_FILENAME
)


SENTENCE_ENDINGS = (".", "!", "?")


def ends_with_sentence_punctuation(entry):
    """True when the entry closes with sentence-ending punctuation.

    The bounty requires a complete sentence, so a trailing comma,
    ellipsis character, or bare word is rejected even if the entry
    is otherwise a single short line.
    """
    return entry.rstrip().endswith(SENTENCE_ENDINGS)


def validate(entry):
    """Validate the entry against the bounty rules."""
    if "\n" in entry or "\r" in entry:
        raise SystemExit("entry must be a single line")
    if not entry.strip():
        raise SystemExit("entry must not be empty")
    if len(entry) > 200:
        raise SystemExit("entry is %d chars, exceeds 200" % len(entry))
    if not ends_with_sentence_punctuation(entry):
        raise SystemExit("entry must end with sentence-ending punctuation")
    return len(entry)


def candidates():
    """Ordered output paths, most preferred first."""
    paths = []
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        paths.append(os.path.join(output_dir, ENTRY_FILENAME))
    output_file = os.environ.get("MAKEFUN_OUTPUT")
    if output_file:
        paths.append(output_file)
    paths.append(TMP_FALLBACK)
    return paths


def write_entry(entry):
    """Write the entry to the first writable candidate path.

    Returns the path that was written. Raises SystemExit if every
    candidate fails.

    The chain matters because the grader runs as an unprivileged user
    (uid 65534) on a read-only filesystem with no home directory:
    an environment-provided directory may not exist or may not be
    writable, so each failure must fall through to the next candidate
    instead of aborting the run. Nothing here ever writes into the
    repository directory or under a hardcoded home path.
    """
    errors = []
    for path in candidates():
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(entry + "\n")
            # Read-back verification: the file must match stdout exactly
            # and still pass the entry rules when read back from disk.
            with open(path, "r", encoding="utf-8") as f:
                written = f.read()
            if written != entry + "\n":
                raise OSError("read-back mismatch for %s" % path)
            validate(written.rstrip("\n"))
            return path
        except OSError as exc:
            errors.append("%s: %s" % (path, exc))
    for error in errors:
        print("output write failed: %s" % error, file=sys.stderr)
    raise SystemExit("could not write entry to any output path")


def main():
    validate(ENTRY)
    write_entry(ENTRY)
    print(ENTRY)


if __name__ == "__main__":
    main()
