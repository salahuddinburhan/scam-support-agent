"""Exercise both audit verifiers using isolated, invented records."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from audit import AuditLog, GENESIS, canonical, decode_record, record_hash

AGENT = Path(__file__).resolve().parents[1] / "agent_skeleton"


def run(command, expected):
    result = subprocess.run([sys.executable, str(AGENT / command[0]), *map(str, command[1:])],
                            check=False, capture_output=True, text=True)
    if result.returncode != expected:
        raise RuntimeError(f"Unexpected verifier status: {result.returncode}\n{result.stdout}")
    return result.stdout.strip()


def export(path, rows):
    path.write_text("".join(canonical(row) + "\n" for row in rows), encoding="utf-8")


def demonstrate(work):
    log = AuditLog(work / "fixture.db")
    for minute, (action, outcome, rule) in enumerate((
        ("check_verification", "returned", None),
        ("get_transactions", "failed_http_503", None),
        ("handover", "P2", "H-09"),
        ("escalate", "confirmed", None),
    )):
        log.append(case_id="authored-fixture", time=f"2026-12-11T12:0{minute}:00", actor="agent",
                   action=action, evidence={"fixture": True}, policy_rule=rule,
                   policy_version="1.0", model_version="mock", prompt_version="fixture-v1",
                   stage="shadow", outcome=outcome)
    full = work / "full.jsonl"
    full.write_text(log.export(), encoding="utf-8")
    rows = [decode_record(line) for line in log.export().splitlines()]
    edited = dict(rows[1], outcome="returned")
    rehashed = []
    previous = GENESIS
    for original in [rows[0], edited, *rows[2:]]:
        new = dict(original, prev_hash=previous)
        new["hash"] = previous = record_hash(new)
        rehashed.append(new)
    examples = {
        "intact": (rows, 0), "edit": ([rows[0], edited, *rows[2:]], 1),
        "interior deletion": ([rows[0], *rows[2:]], 1),
        "reorder": ([rows[1], rows[0], *rows[2:]], 1),
        "tail removal": (rows[:-1], 0), "edited and rehashed": (rehashed, 0),
    }
    key, empty, genesis, seal = (work / name for name in ("operator.key", "empty.jsonl", "genesis", "sealed"))
    with os.fdopen(os.open(key, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as handle:
        handle.write(bytes(range(32)))  # Public fixture bytes. Never reuse for operator custody.
    empty.touch()
    first = run(("audit_checkpoint.py", "seal", empty, genesis, key, "--initial"), 0)
    receipt = run(("audit_checkpoint.py", "seal", full, seal, key,
                   "--previous-checkpoint", genesis, "--previous-receipt", first), 0)
    for case, (data, ordinary_status) in examples.items():
        path = work / "check.jsonl"
        export(path, data)
        ordinary = run(("verify_chain.py", path), ordinary_status)
        anchored = run(("audit_checkpoint.py", "verify", path, seal, key, receipt), int(case != "intact"))
        print(f"{case}: standalone={ordinary}; sealed={anchored}")
    truncated = work / "short.jsonl"
    export(truncated, rows[:-1])
    rejection = run(("audit_checkpoint.py", "seal", truncated, work / "invalid-seal", key,
                     "--previous-checkpoint", seal, "--previous-receipt", receipt), 1)
    print(f"reseal truncated: {rejection}")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="capstone-audit-example-") as folder:
        demonstrate(Path(folder))
