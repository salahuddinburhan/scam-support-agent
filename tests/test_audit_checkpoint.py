from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from audit import AuditLog, GENESIS, canonical, record_hash, verified_chain
from audit_checkpoint import CheckpointError, seal, verify, verify_case_export
from verify_chain import first_broken_record


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name)
        self.log = AuditLog(path / "audit.db")
        for case in ("case-a", "case-b", "case-a"):
            self.log.append(case_id=case, actor="agent", action="policy_check",
                            outcome="shadow", evidence={"decision": "handover"}, policy_version="1.0")
        self.export = path / "full.jsonl"
        self.export.write_text(self.log.export(), encoding="utf-8")
        self.anchor = path / "checkpoint"
        self.key = path / "key"
        self.key.touch(mode=0o600)
        self.key.write_bytes(b"x" * 32)
        genesis = path / "genesis.jsonl"
        genesis.touch()
        initial = path / "initial.checkpoint"
        receipt = seal(genesis, initial, self.key, initial=True)
        self.receipt = seal(self.export, self.anchor, self.key, previous_checkpoint=initial,
                            previous_receipt=receipt)

    def test_normal_edit_middle_deletion_reordering_and_duplicate_fields(self):
        lines = self.log.export().splitlines()
        changed = json.loads(lines[0])
        changed["outcome"] = "modified"
        self.assertEqual(first_broken_record([canonical(changed), *lines[1:]]), 1)
        self.assertEqual(first_broken_record([lines[0], lines[2]]), 2)
        self.assertEqual(first_broken_record([lines[1], lines[0], lines[2]]), 1)
        self.assertEqual(first_broken_record([lines[0].replace("{", '{"actor":"agent",', 1), *lines[1:]]), 1)

    def test_anchor_detects_tail_removal_and_full_recomputation(self):
        verify(self.export, self.anchor, self.key, self.receipt)
        lines = self.log.export().splitlines()
        truncated = lines[:-1]
        self.assertIsNone(first_broken_record(truncated))
        self.export.write_text("\n".join(truncated), encoding="utf-8")
        with self.assertRaises(CheckpointError):
            verify(self.export, self.anchor, self.key, self.receipt)
        previous, rehashed = GENESIS, []
        for line in lines:
            record = json.loads(line)
            record.update(prev_hash=previous, outcome="changed")
            previous = record["hash"] = record_hash(record)
            rehashed.append(canonical(record))
        self.assertIsNone(first_broken_record(rehashed))
        self.export.write_text("\n".join(rehashed), encoding="utf-8")
        with self.assertRaises(CheckpointError):
            verify(self.export, self.anchor, self.key, self.receipt)

    def test_checkpoint_signature_tampering_rollback_and_key_permissions(self):
        old = self.anchor.read_bytes()
        tampered = old.replace(b'"record_count":3', b'"record_count":4')
        self.anchor.write_bytes(tampered)
        with self.assertRaises(CheckpointError):
            verify(self.export, self.anchor, self.key, hashlib.sha256(tampered).hexdigest())
        self.anchor.write_bytes(old)
        self.log.append(case_id="case-c", action="handover", evidence={}, outcome="P2")
        self.export.write_text(self.log.export(), encoding="utf-8")
        latest_receipt = seal(self.export, self.anchor.with_suffix(".new"), self.key,
                              previous_checkpoint=self.anchor, previous_receipt=self.receipt)
        with self.assertRaises(CheckpointError):
            verify(self.export, self.anchor, self.key, latest_receipt)
        self.key.chmod(0o644)
        with self.assertRaises(CheckpointError):
            verify(self.export, self.anchor.with_suffix(".new"), self.key, latest_receipt)

    def test_case_filter_uses_original_global_order_and_verified_snapshot(self):
        filtered = self.export.with_name("case.jsonl")
        filtered.write_text(self.log.export("case-a"), encoding="utf-8")
        verify_case_export(self.export, filtered, "case-a", self.anchor, self.key, self.receipt)
        self.assertIsNotNone(first_broken_record(filtered.read_text().splitlines()))
        filtered.write_text("\n".join(reversed(filtered.read_text().splitlines())), encoding="utf-8")
        with self.assertRaises(CheckpointError):
            verify_case_export(self.export, filtered, "case-a", self.anchor, self.key, self.receipt)

    def test_reseal_refuses_tail_loss_recomputed_prefix_and_missing_predecessor(self):
        original = self.log.export().splitlines()
        target = self.anchor.with_name("next.checkpoint")
        for lines in (original[:-1], self._rehash(original)):
            self.export.write_text("\n".join(lines), encoding="utf-8")
            with self.assertRaises(CheckpointError):
                seal(self.export, target, self.key, previous_checkpoint=self.anchor,
                     previous_receipt=self.receipt)
            self.assertFalse(target.exists())
        with self.assertRaises(CheckpointError):
            seal(self.export, target, self.key)
        with self.assertRaises(CheckpointError):
            seal(self.export, target, self.key, initial=True)
        self.assertFalse(target.exists())

    def test_reseal_cannot_reuse_superseded_receipt_or_missing_lineage(self):
        self.log.append(case_id="case-a", action="handover", evidence={}, outcome="P2")
        self.export.write_text(self.log.export(), encoding="utf-8")
        target = self.anchor.with_name("extended.checkpoint")
        new_receipt = seal(self.export, target, self.key, previous_checkpoint=self.anchor,
                           previous_receipt=self.receipt)
        verify(self.export, target, self.key, new_receipt)
        another = self.anchor.with_name("out.checkpoint")
        with self.assertRaises(CheckpointError):
            seal(self.export, another, self.key, previous_checkpoint=self.anchor,
                 previous_receipt=self.receipt)
        Path(f"{self.key}.audit-seals").unlink()
        with self.assertRaises(CheckpointError):
            seal(self.export, another, self.key, previous_checkpoint=target, previous_receipt=new_receipt)
        self.assertFalse(another.exists())

    @staticmethod
    def _rehash(lines):
        previous, changed = GENESIS, []
        for line in lines:
            row = json.loads(line)
            row.update(prev_hash=previous, outcome="rewritten")
            previous = row["hash"] = record_hash(row)
            changed.append(canonical(row))
        return changed

    def test_concurrent_appends_and_standalone_cli(self):
        def append(index):
            self.log.append(case_id=f"fixture-{index}", action="policy_check", outcome="shadow", evidence={})
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(append, range(24)))
        count, _, broken = verified_chain(self.log.export().splitlines())
        self.assertEqual((count, broken), (27, None))
        self.export.write_text(self.log.export(), encoding="utf-8")
        script = Path(__file__).resolve().parents[1] / "agent_skeleton" / "verify_chain.py"
        result = subprocess.run([sys.executable, str(script), str(self.export)], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "OK"))
        self.export.write_text("{}\n", encoding="utf-8")
        result = subprocess.run([sys.executable, str(script), str(self.export)], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (1, "BROKEN at record 1"))
