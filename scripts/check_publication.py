"""Read-only release inventory and credential checks. Never prints matched text."""

import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LECTURER = {
    "ASSIGNMENT_README.md", "GITHUB_GUIDE.md", "GRADING_CRITERIA_STUDENT.md", "baseline_agent.py",
    "capstone4_user_requirements.docx", "docker-compose.yml", "docs/interfaces.md", "run_cases.py",
    "system_start.bat", "system_start.command",
}
EXCLUSIONS = {".env", ".capstone_api", ".capstone_api_receipts", ".venv", "selamatpay-sim-image.tar",
              ".git", "audit_keys", "__pycache__", "node_modules"}
SIGS = {
    "openai-key": rb"\bsk-(?:proj-|svcacct-|org-)?[A-Za-z0-9_-]{20,}\b",
    "github-token": rb"\b(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{32,})\b",
    "aws-access-id": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "private-key-header": rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----",
}
SNAPSHOTS = {
    "evaluation/final-closure/publication-inventory.json",
    "evaluation/official-preflight/publication-inventory.json",
}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)


def classification(rel):
    if rel in LECTURER:
        return "withhold_lecturer_material_pending_permission"
    if rel in {"AGENTS.md", "CLAUDE.md"} or rel.startswith("implementation_plan/"):
        return "withhold_internal_working_docs_until_release_review"
    if rel.startswith("evaluation/"):
        return "review_sanitised_evidence_before_release"
    if rel.startswith("agent_skeleton/"):
        return "review_student_changes_and_lecturer_scaffold_attribution"
    return "student_release_candidate_after_approval"


def local_secret_values():
    keys = {"MODEL_API_KEY", "OPENAI_API_KEY", "SIM_TOKEN", "ASSESSMENT_SIM_TOKEN", "PARAPHRASE_KEY"}
    values = {name: os.environ.get(name, "") for name in keys}
    path = ROOT / ".env"
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() in keys and not values[name.strip()]:
                values[name.strip()] = value.strip().strip("'").strip('"')
    return {name: value.encode() for name, value in values.items() if value}


def scan():
    candidates = sorted({os.fsdecode(p) for p in git("ls-files", "--cached", "--others", "--exclude-standard", "-z")
                         .stdout.split(b"\0") if p} - SNAPSHOTS)
    checks, records = {}, []
    values = local_secret_values()
    for rel in candidates:
        path = ROOT / rel
        if path.is_symlink():
            checks[rel] = ["symlink_needs_review"]
            continue
        if set(path.relative_to(ROOT).parts) & EXCLUSIONS or path.suffix in {".db", ".key", ".pyc", ".tar"}:
            checks[rel] = ["prohibited_candidate_path"]
            continue
        if not path.is_file():
            checks[rel] = ["candidate_unavailable"]
            continue
        raw = path.read_bytes()
        rules = [name for name, pattern in SIGS.items() if re.search(pattern, raw)]
        rules.extend("local_value_match:" + name for name, value in values.items() if value in raw)
        if rules:
            checks[rel] = rules
        records.append({"path": rel, "classification": classification(rel)})
    excluded = [name for name in sorted(EXCLUSIONS - {".git"}) if (ROOT / name).exists()]
    ignored = [name for name in excluded
               if git("check-ignore", "-q", "--", name).returncode == 0]
    return {"candidate_count": len(candidates), "credential_checks": sorted(values), "findings": checks,
            "index_paths": len(git("ls-files", "-z").stdout.split(b"\0")) - 1,
            "head_exists": git("rev-parse", "--verify", "HEAD").returncode == 0,
            "present_ignored_paths": ignored, "candidates": records}


if __name__ == "__main__":
    print(json.dumps(scan(), indent=2))
