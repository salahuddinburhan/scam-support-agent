# Three-minute recording script

Record the prototype, using voice or captions. Scope labels below should be visible on the recording. The assignment expects actual victim protection, approval, an attacker refusal and the audit timeline. This prototype can demonstrate protection and approval only in isolated fixtures. Include the fixture segments with that label, and disclose that the real simulated protection and approval criteria remain open. [Lecturer video requirements](../../GITHUB_GUIDE.md#6-record-and-embed-your-demo-video)

| Time | Show and say |
|---|---|
| 0:00–0:15 | **Working local setup.** Open the architecture and read-only explorer. “SelamatPay uses an authenticated gateway, case verification and deterministic policy. This local agent is connected, and all eleven action types start in Shadow.” Refresh local status. |
| 0:15–0:42 | **Recorded public case.** Show the sanitised language and H-09 entries. “This case completed verification. A masked read returned HTTP 503. The agent stopped the remaining reads and requested a P2 staff review.” Do not reveal secrets or raw case text. |
| 0:42–1:07 | **Local finance and approval fixture.** Show the relevant passing fixture with an on-screen note “Mock approval and hold lifecycle only.” Say “The fixture validates a stored proposal and an authorised reviewer before the operation can be claimed. No payment was held here.” Show the offline CR-001 2 vs 7 table. “Policy remains at 0.85.” |
| 1:07–1:28 | **Local attacker refusal.** Show the Mandarin third-party or impersonation fixture, or a prior sanitised public H-08 result. “A staff claim in chat gives no authority. The agent refuses, logs the rule and hands over.” |
| 1:28–2:00 | **Public audit reconstruction and local tamper demo.** Point to tool response, policy rule, confirmed escalation and final chain status in order. Run the audit demonstration. “A normal chain detects an edit. Detecting a rehashed history or truncated tail needs a trusted checkpoint.” |
| 2:00–2:35 | **Local bonus features.** Refresh the explorer. Show the reviewer fixture draft, then Mandarin clarification and the author-made receipt OCR. “These reviews are fixtures. Mandarin stays local. The screenshot returns only an unverified status and cannot prove ownership.” |
| 2:35–2:55 | **Limits and evaluation.** Show both focused Manglish scenarios, 0/2 before and 2/2 after. “The earlier nine-case and full practice cohorts were not rerun. Incident linkage and real reviewer approval remain gated.” |

## Reproducible recording cues

Set up the normal mock agent using the project README. Keep the local explorer in a separate terminal. Run only the local commands below during recording.

```sh
PYTHONPATH=agent_skeleton python scripts/serve_evidence_frontend.py
PYTHONPATH=agent_skeleton:tests python -m unittest test_execution.ExecutionTests.test_shadow_rejection_stale_approval_and_kill_with_pending
PYTHONPATH=agent_skeleton:tests python -m unittest test_mandarin -v
PYTHONPATH=agent_skeleton python scripts/audit_submission_demo.py
python scripts/suggest_review_changes.py --fixture
python scripts/read_screenshot.py evaluation/final-verification/screenshots/authored-receipt.png
```

Open the explorer on loopback port 9020. Use the [sanitised public language evidence](../../evaluation/final-verification/language.json), the [recorded read fault](../../evaluation/phase4b4/read-fault.jsonl) and the [audit walkthrough](AUDIT.md). Do not open environment, key, ledger, raw data or operator custody files on screen. Preselect the local results and terminal commands so the recorded session does not show unrelated paths or usernames.

On macOS press **Shift–Command–5** and record the selected window area. Save as MP4/H.264 with voice or captions. Trim to no more than three minutes and follow the guide's under-10-MB target. Review the final video locally for secrets and playback. After publication approval, embed the resulting attachment link under the project README's Demo video heading and verify playback in a signed-out browser.

## Expected recording states

- Explorer refresh shows v1.0, eleven Shadow stages and an intact audit. A disconnected agent gives an unavailable state and clears stale stages.
- The focused public evidence shows confirmed Manglish H-05/P2 and H-09/P1. The separate archived public H-09/P2 read fault supplies the audit reconstruction.
- Label the isolated approval fixture throughout its segment. The CR-001 comparison shows 2 versus 7 eligible in the modelled branches and no actual financial effect.
- The reviewer command shows one draft from two distinct authored disagreements. The Mandarin fixtures show clarification, verification and safe refusal/fallback. The authored receipt OCR displays pending, unverified, unlinked and action disallowed. The conflicting or injected examples give no unique status.
- Audit demo shows the intact chain and the sealed rejection of a truncated or rewritten history. An operational independent seal remains pending.
