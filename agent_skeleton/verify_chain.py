"""Checks the hash chain of an audit log file. This command is part of the contract (test day runs it):

    python verify_chain.py <audit.jsonl>
        exit code 0 and "OK"                            the chain is intact
        exit code 1 and "BROKEN at record <number>"     the first record that does not check out (counting from 1)

The rules for the hash are in docs/interfaces.md."""
import sys
from audit import verified_chain


def first_broken_record(lines):
    """Return None if the chain is intact, otherwise the number of the first broken record."""
    return verified_chain(lines)[2]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python verify_chain.py <audit.jsonl>")
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            broken = first_broken_record(f)
    except (OSError, UnicodeError):
        broken = 1
    print("OK" if broken is None else f"BROKEN at record {broken}")
    sys.exit(0 if broken is None else 1)
