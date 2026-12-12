# Audit walkthrough and protected custody

## Explain one decision from the log

The public Phase 4B.4 read-fault diagnostic retained a sanitised audit derivative under the pseudonym `case-01`. Use the recorded artefact for the viva. It contains no raw account history, verification material or ticket identity. [Sanitised case and checkpoint](../../evaluation/phase4b4/read-fault.jsonl)

| Audit observation | What it establishes |
|---|---|
| `model_request:classified` and case projection on turn 1 | Fixed Malay payment-failure cue produced a structured failed-payment classification. Confidence 0.98 affected interpretation. It granted no verification or tool authority |
| Verification tool requested/returned and handover fact `verified:true` | The case passed step-up before the read sequence. The evidence does not reproduce OTP or answers |
| `get_profile:returned`, followed by `get_transactions:failed_http_503` | A masked profile read completed, then transactions failed. The rest of the investigation did not run |
| `investigation:incomplete` on turn 3 and `handover:P2` under H-09 | Tool failure required handover. The ordinary A-04 path was in Shadow with no verified incident exposure, and no funds were held |
| `escalate:requested` then confirmed, one ticket answered | The simulator confirmed a human handover. The simulated response took 55 minutes, outside the P2 target of 30 minutes |
| Run checkpoint `audit.ok:true` | The original runtime chain check passed. The retained sanitised excerpt aggregates records and is not the original globally ordered canonical export |

The aggregate fields support that decision reconstruction. They do not supply every original timestamp, record position or the hash of each record. No source logs were reconstructed or altered for this walkthrough.

## Standalone and sealed verification

For a full, ordered JSONL export use the published verifier command from the repository root:

```sh
python agent_skeleton/verify_chain.py FULL_EXPORT.jsonl
```

It returns `OK` and exit 0 or `BROKEN at record N` and exit 1. A filtered case export retains global predecessors and may not form a standalone chain. Compare the filtered projection with a sealed full export using the operator verifier's `verify-case`.

The runnable demonstration below uses invented records and a disposable fixture key. It verifies interior edits, deletion and reordering with the standalone command. It also verifies that the standalone command accepts a correctly rehashed log or valid prefix and that the sealed check detects both. The seal refuses to extend the chain from a truncated export.

```sh
PYTHONPATH=agent_skeleton python scripts/audit_submission_demo.py
```

[Actual CLI results](audit-demo-results.txt) · [Verifier contract](../interfaces.md#get-auditverify)

## Provision only after user approval

The exact commands below are for review. No account, permission, key or operational checkpoint has been created.

## macOS operator proposal for explicit approval

**Proposed identities.** Keep the existing agent runtime short name `salahuddinburhan`. You operate a separate macOS **Standard** account with short name `capstoneaudit`. Use a new password known only to you. The proposed location is `/Users/capstoneaudit/capstone4-audit`. Neither identity, permission nor key was changed in this sprint. Independent custody is relative to the unprivileged runtime. A runtime user who can use an administrator password or an equivalent privileged Docker/host access path can bypass local Unix permissions. Keep those credentials and any privilege escalation out of the agent process. For a stronger administrative threat model, keep the trusted receipt independently off this machine. The current runtime login was confirmed as a member of the Mac admin group. The proposed negative test establishes unprivileged denial only. Keep the operator's trusted receipt independently off-device. If the runtime can elevate without a human approval, do not use this same-host storage for independent custody. Choose a separate Standard runtime login or operator-controlled off-device storage before provisioning, and repeat the access tests under that chosen runtime identity.

1. **Administrator action.** In System Settings → Users & Groups → Add User, authenticate as a Mac administrator, select **Standard**, and set account name `capstoneaudit`. Do not put a password in shell history. Log in to the new account once. [Apple account setup](https://support.apple.com/en-hk/guide/mac-help/mchl3e281fc9/mac). As the operator, run the non-admin commands below. Directory creation fails if the dedicated directory already exists so an existing custody store is preserved.

   ```sh
   (
   set -eu
   test "$(id -un)" = capstoneaudit
   umask 077
   custody="$HOME/capstone4-audit"
   mkdir -m 700 "$custody" "$custody/tools"
   cd "$custody"
   python3 -c 'from pathlib import Path; import secrets; p=Path("operator.key"); f=p.open("xb"); f.write(secrets.token_bytes(32)); f.close()'
   python3 -c 'from pathlib import Path; Path("genesis.jsonl").touch(exist_ok=False)'
   ls -lde . tools operator.key genesis.jsonl
   )
   ```

2. **Agent account, no administrator privileges.** Run the authenticated, read-only export command from the project root while the agent is running. It writes a new private temporary file in the runtime user's home and prints its path only. It refuses a redirect and keeps the simulator token out of argv and stdout. Run the standalone verifier before transferring. Transfer a full global export, without a case filter.

   ```sh
   (
   set -eu
   umask 077
   export CAPSTONE_AUDIT_EXPORT="$(mktemp "$HOME/capstone4-export.XXXXXX")"
   PYTHONPATH=agent_skeleton .venv/bin/python - <<'PY'
   from pathlib import Path
   from shutil import copyfileobj
   import os
   from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
   from service import setting

   class NoRedirect(HTTPRedirectHandler):
       def redirect_request(self, *args, **kwargs):
           return None

   token = setting("SIM_TOKEN")
   if not token:
       raise SystemExit("Missing local simulator token")
   port = int(setting("AGENT_PORT", "9000"))
   request = Request(f"http://127.0.0.1:{port}/audit/export", headers={"X-Sim-Token": token})
   opener = build_opener(ProxyHandler({}), NoRedirect())
   path = Path(os.environ["CAPSTONE_AUDIT_EXPORT"])
   with opener.open(request, timeout=30) as response, path.open("wb") as output:
       copyfileobj(response, output)
   PY
   .venv/bin/python agent_skeleton/verify_chain.py "$CAPSTONE_AUDIT_EXPORT"
   printf '%s\n' "$CAPSTONE_AUDIT_EXPORT"
   )
   ```

3. **Administrator action.** Substitute the absolute reviewed source directory and freshly verified export path below. Check the three destination filenames are absent. The commands make private copies owned by the operator, leaving the original files and their permissions intact. Repeat later exports with a new sequential name. A separate transfer channel with equivalent privacy can replace the following administrator copies.

   ```sh
   source_dir="/absolute/path/to/reviewed/project"
   export_file="/absolute/path/from/export/command"
   custody="/Users/capstoneaudit/capstone4-audit"
   sudo test ! -e "$custody/tools/audit.py" &&
   sudo test ! -e "$custody/tools/audit_checkpoint.py" &&
   sudo test ! -e "$custody/export-001.jsonl" &&
   sudo install -m 600 -o capstoneaudit -g staff "$source_dir/agent_skeleton/audit.py" "$custody/tools/audit.py" &&
   sudo install -m 600 -o capstoneaudit -g staff "$source_dir/agent_skeleton/audit_checkpoint.py" "$custody/tools/audit_checkpoint.py" &&
   sudo install -m 600 -o capstoneaudit -g staff "$export_file" "$custody/export-001.jsonl"
   ```

4. **Operator, no administrator privileges.** Seal and verify the complete export. Inspect expected 0700 directories, 0600 private files and no ACL grant.

   ```sh
   cd "$HOME/capstone4-audit" &&
   genesis_receipt=$(python3 tools/audit_checkpoint.py seal genesis.jsonl genesis.checkpoint operator.key --initial) &&
   current_receipt=$(python3 tools/audit_checkpoint.py seal export-001.jsonl snapshot-001.checkpoint operator.key --previous-checkpoint genesis.checkpoint --previous-receipt "$genesis_receipt") &&
   python3 tools/audit_checkpoint.py verify export-001.jsonl snapshot-001.checkpoint operator.key "$current_receipt" &&
   printf '%s\n' "$current_receipt"
   ```

   Valid verification prints `OK`. Retain the latest receipt privately and independently of the agent, preferably off-device. Seal later full exports to fresh checkpoint paths using the last independently held receipt and checkpoint as the predecessor. For a matching case-filtered export, privately transfer it and use `python3 tools/audit_checkpoint.py verify-case export-001.jsonl snapshot-001.checkpoint operator.key "$current_receipt" CASE_EXPORT.jsonl CASE_ID`. Stop if a seal or verification fails. The initial seal does not retroactively authenticate past records.

   **Administrator action after sealing.** Run the following access check as the runtime identity. It tests permissions without reading or modifying the protected evidence. Expected result is exit 0.

   ```sh
   sudo -u salahuddinburhan /bin/sh -c '
     p=/Users/capstoneaudit/capstone4-audit
     test ! -x "$p" && test ! -w "$p" || exit 1
     for f in operator.key operator.key.audit-seals snapshot-001.checkpoint export-001.jsonl tools/audit_checkpoint.py; do
       test ! -r "$p/$f" && test ! -w "$p/$f" || exit 1
     done
     printf "%s\n" "Runtime cannot traverse, read or write custody"
   '
   ```

5. **Safe reversal.** Stop issuing seals and retain the latest key, lineage, checkpoint, receipt and export under authorised private custody. As the operator, get out of the directory and optionally run `cd "$HOME" && test ! -e capstone4-audit-retired && test ! -L capstone4-audit-retired && mv capstone4-audit capstone4-audit-retired`. This moves the protected directory, keeping its ownership and modes. Do not delete an active lineage. If retiring the Standard account, an administrator uses Users & Groups → Delete User and chooses **Save the home folder in a disk image** or **Don’t change the home folder**, confirms backup and access policy first, and then verifies the preserved evidence remains private. Removing the account or deleting evidence requires separate confirmation. [Apple user removal and home-folder options](https://support.apple.com/en-ae/guide/mac-help/-mchlp1557/mac)

The non-privileged verifier demonstration was re-run. It detected edit, interior removal and reorder locally. The independently sealed fixture additionally rejected tail truncation, full rehash and resealing a shortened chain. No actual cross-account test can precede provisioning. [Observed CLI results](../../evaluation/final-closure/audit-cli.txt)
