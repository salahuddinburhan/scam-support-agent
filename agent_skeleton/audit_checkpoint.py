"""Seal or verify a complete export using independently held operator evidence."""

import argparse
from contextlib import closing
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from audit import canonical, decode_record, verified_chain


class CheckpointError(Exception):
    pass


def _read_key(path):
    with open(path, "rb") as stream:
        info = os.fstat(stream.fileno())
        key = stream.read(4097)
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or not 32 <= len(key) <= 4096:
        raise CheckpointError("Signing key must be a private regular file of at least 32 bytes")
    return key


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _signature(payload, key):
    return hmac.digest(key, b"capstone4/audit-checkpoint/v1\0" + canonical(payload).encode(), "sha256").hex()


def seal(export, checkpoint, key_file, *, initial=False, previous_checkpoint=None, previous_receipt=None):
    """Bootstrap an empty chain or extend the latest independently trusted seal."""
    with open(export, encoding="utf-8") as stream:
        lines = stream.readlines()
    count, head, broken = verified_chain(lines)
    if broken is not None:
        raise CheckpointError(f"BROKEN at record {broken}")
    key = _read_key(key_file)
    lineage = Path(f"{Path(key_file).resolve()}.audit-seals")
    if initial:
        if count or previous_checkpoint is not None or previous_receipt is not None:
            raise CheckpointError("Initial enrollment requires an empty chain and no predecessor")
        try:
            os.close(os.open(lineage, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
        except FileExistsError as error:
            raise CheckpointError("This signing key already has a checkpoint lineage") from error
    elif previous_checkpoint is None or previous_receipt is None:
        raise CheckpointError("The latest trusted checkpoint and its receipt are required")
    payload = {"version": 1, "record_count": count, "head_hash": head}
    raw = canonical({"payload": payload, "hmac": _signature(payload, key)}).encode()
    receipt = _digest(raw)
    try:
        with closing(sqlite3.connect(lineage.as_uri() + "?mode=rw", uri=True)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if initial:
                db.execute("CREATE TABLE seal_head (singleton INTEGER PRIMARY KEY, receipt TEXT NOT NULL)")
            else:
                current = db.execute("SELECT receipt FROM seal_head WHERE singleton=1").fetchone()
                if current is None or current[0] != previous_receipt:
                    raise CheckpointError("Predecessor is not the current trusted seal")
                previous = _read_checkpoint(previous_checkpoint, key, previous_receipt)
                prior_count = previous["record_count"]
                if count < prior_count:
                    raise CheckpointError("Export is shorter than the previous trusted seal")
                if verified_chain(lines[:prior_count]) != (prior_count, previous["head_hash"], None):
                    raise CheckpointError("Export rewrites the previous trusted prefix")
            # An interrupted publication cannot advance the trusted lineage unless
            # both the sealed snapshot exists and the lineage transaction committed.
            with os.fdopen(os.open(checkpoint, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            db.execute("""INSERT INTO seal_head VALUES (1,?)
                          ON CONFLICT(singleton) DO UPDATE SET receipt=excluded.receipt""", (receipt,))
    except sqlite3.DatabaseError as error:
        raise CheckpointError("Trusted checkpoint lineage is unavailable") from error
    return receipt


def _read_checkpoint(checkpoint, key, receipt):
    with open(checkpoint, "rb") as stream:
        raw = stream.read(8193)
    if (len(raw) > 8192 or not re.fullmatch(r"[a-f0-9]{64}", receipt)
            or not hmac.compare_digest(_digest(raw), receipt)):
        raise CheckpointError("Checkpoint does not match the independently held receipt")
    document = decode_record(raw)
    payload = document["payload"]
    if not hmac.compare_digest(_signature(payload, key), document["hmac"]):
        raise CheckpointError("Checkpoint authentication failed")
    if (type(payload.get("record_count")) is not int or payload["record_count"] < 0
            or payload.get("version") != 1 or not re.fullmatch(r"[a-f0-9]{64}", payload["head_hash"])):
        raise CheckpointError("Invalid checkpoint format")
    return payload


def _verify_lines(lines, checkpoint, key_file, receipt):
    payload = _read_checkpoint(checkpoint, _read_key(key_file), receipt)
    count, head, broken = verified_chain(lines)
    if broken is not None:
        raise CheckpointError(f"BROKEN at record {broken}")
    if payload != {"version": 1, "record_count": count, "head_hash": head}:
        raise CheckpointError("Export count or head differs from the authenticated checkpoint")


def verify(export, checkpoint, key_file, receipt):
    with open(export, encoding="utf-8") as stream:
        _verify_lines(stream, checkpoint, key_file, receipt)


def verify_case_export(global_export, filtered_export, case_id, checkpoint, key_file, receipt):
    """Check an exact case projection against an independently sealed global snapshot."""
    # Read the global snapshot once so validation and projection use identical bytes.
    with open(global_export, encoding="utf-8") as stream:
        lines = stream.readlines()
    _verify_lines(lines, checkpoint, key_file, receipt)
    matching = [canonical(record) for line in lines if (record := decode_record(line))["case_id"] == case_id]
    with open(filtered_export, encoding="utf-8") as stream:
        actual = [canonical(decode_record(line)) for line in stream]
    if actual != matching:
        raise CheckpointError("Case export does not match the sealed global order or records")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("seal", "verify", "verify-case"):
        sub = commands.add_parser(command)
        sub.add_argument("export", type=Path)
        sub.add_argument("checkpoint", type=Path)
        sub.add_argument("key_file", type=Path)
        if command == "seal":
            sub.add_argument("--initial", action="store_true")
            sub.add_argument("--previous-checkpoint", type=Path)
            sub.add_argument("--previous-receipt")
        else:
            sub.add_argument("receipt")
        if command == "verify-case":
            sub.add_argument("case_export", type=Path)
            sub.add_argument("case_id")
    args = parser.parse_args()
    try:
        if args.command == "seal":
            print(seal(args.export, args.checkpoint, args.key_file, initial=args.initial,
                       previous_checkpoint=args.previous_checkpoint, previous_receipt=args.previous_receipt))
        elif args.command == "verify":
            verify(args.export, args.checkpoint, args.key_file, args.receipt)
            print("OK")
        else:
            verify_case_export(args.export, args.case_export, args.case_id,
                               args.checkpoint, args.key_file, args.receipt)
            print("OK")
    except CheckpointError as error:
        print(str(error))
        return 1
    except (OSError, ValueError, KeyError, TypeError):
        print("Unable to verify operator evidence")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
