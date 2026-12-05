#!/usr/bin/env python3
"""Rapid BTC Call Sprint — one committed call on where BTC goes next.

The entry program writes exactly one line (1-160 chars) to
/output/entry.txt: direction + concrete level + timeframe + the read
behind it, after BTC's drop below $46,000.

Stdlib only, deterministic, no network, no clock reads: the same
constant is written on every run, so two runs are byte-identical.
"""

import os
import sys

# The call. Direction: up (reclaim). Level: $48,500. Timeframe: by
# Sunday (tomorrow — the drop happened on Saturday 5 December 2026).
# Reason: the sub-$46k move was a leverage flush, and dip buyers
# defend $44,800, so the reclaim, not a breakdown, is the sharp read.
CALL = (
    "BTC reclaims $48,500 by Sunday as the sub-$46k flush resets "
    "leverage; dip buyers defend $44,800."
)

OUTPUT_NAME = "entry.txt"
MAX_CHARS = 160


def validate_call(call):
    """Boundary validation for the competition's line rule."""
    if not isinstance(call, str):
        raise ValueError("call must be a string")
    if not call.strip():
        raise ValueError("call must not be only whitespace")
    if len(call) > MAX_CHARS:
        raise ValueError("call is %d chars, over the 160-char limit" % len(call))
    if "\n" in call or "\r" in call:
        raise ValueError("call must be a single line")
    call.encode("utf-8")  # must be valid UTF-8
    return call


def clear_output_dir(output_dir):
    """Remove only the *contents* of the output dir, never the dir itself.

    The grader mounts /output and forbids removing, renaming or
    chmod-ing it; clearing means removing the entries inside it.
    Entries left by an earlier run may be read-only, so make each
    one writable before removing it instead of failing on it.
    """
    os.makedirs(output_dir, exist_ok=True)
    for name in os.listdir(output_dir):
        path = os.path.join(output_dir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            for sub in os.listdir(path):
                sub_path = os.path.join(path, sub)
                os.chmod(sub_path, 0o644)
                os.unlink(sub_path)
            os.chmod(path, 0o755)
            os.rmdir(path)
        else:
            os.chmod(path, 0o644)
            os.unlink(path)


def self_test():
    """Validate the call without touching /output (dev aid only)."""
    call = validate_call(CALL)
    print("call OK (%d chars): %s" % (len(call), call))
    return 0


def main(argv):
    if len(argv) > 1 and argv[1] == "--self-test":
        try:
            return self_test()
        except ValueError as exc:
            print("invalid call: %s" % exc, file=sys.stderr)
            return 2
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        call = validate_call(CALL)
    except ValueError as exc:
        print("invalid call: %s" % exc, file=sys.stderr)
        return 2
    try:
        clear_output_dir(output_dir)
    except OSError as exc:
        print("cannot clear output dir: %s" % exc, file=sys.stderr)
        return 4
    target = os.path.join(output_dir, OUTPUT_NAME)
    try:
        with open(target, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(call + "\n")
    except OSError as exc:
        print("cannot write entry: %s" % exc, file=sys.stderr)
        return 5
    # The grader reads /output as another user: the file must be
    # world-readable when the program exits.
    os.chmod(target, 0o644)
    # Verify what landed: re-read and re-validate.
    with open(target, "r", encoding="utf-8") as fh:
        written = fh.read()
    if written != call + "\n":
        print("verification failed: entry.txt content mismatch", file=sys.stderr)
        return 3
    validate_call(written.strip())
    print("wrote %s (%d chars)" % (target, len(call)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
