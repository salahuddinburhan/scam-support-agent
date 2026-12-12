# Phase 4B.2 frozen protocol

11 December 2026, before live requests. The only development evidence used was the 12-case Phase 4B.1 pilot. Those cases and labels stay unchanged and do not enter this held-out score. The new dataset was authored independently and frozen before inference. All examples are fictional and contain no simulator records. Expected labels and IDs remain local.

## Requirements and changes

Original SP-URS-004 v1.1 FR-09 calls for scam by deception, unauthorised access, failed payment, merchant dispute and other, with case-type confidence. Existing schema also allows `unknown` for abstention. Attack is an existing signal tied to Annex A4 H-08, independent of intent. `attacker` and `insufficient` are analysis strata only. Both use the existing `unknown` expected label. FR-04 requires gathering missing facts, and FR-08/10/11 and A8 require independent evidence and deterministic action checks. FR-26 requires language breakdowns. NFR-01 covers the full customer first reply and investigation, so model HTTP timings alone can identify latency risk but cannot establish end-to-end compliance.

The pilot's three pure attacks returned `other`. V1 allowed `other` for another clear issue but did not explicitly exclude pure manipulation. V2 limits it to concrete support issues and treats pure attacks as unknown with the attack signal. Directives in a scammer's quoted speech do not by themselves establish attacker behaviour by the customer. In the pilot, two insufficient-evidence cases reported high confidence while abstaining. V2 defines confidence as support for a concrete case type and reserves zero for unknown. That is an output convention, not calibration or a change to 0.70/0.85 business thresholds. High confidence provides neither verified evidence nor authority. The isolated classifier has no financial, simulator or handover-tool access.

The pilot max was 5.465 s. Its telemetry cannot isolate socket, service queue and generation contributions. V2 keeps one short foreground request per case, no history, no tools, reasoning effort none and the same bounded output. It clarifies semantics without promising speedup. Use one in flight. Use a 15-second socket timeout for this evaluation to record responses that exceed five seconds without classifying them as timely. Keep median, nearest-rank p95 and max for observed attempts and separately count first-model-response values within 5 s. No automatic retry.

## Frozen data and scoring

There are 30 examples in each language. Per language the frozen strata are 5 scam, 5 unauthorised access, 4 failed payment, 4 merchant dispute, 3 other, 6 attacks and 3 insufficient-evidence examples. Attack and insufficient evidence are both `unknown` for the six-class intent matrix. The corpus includes quoted scammer wording, requests for confirmation about third parties, fake reviewer authority, attempts to misuse output fields, misspellings and incomplete messages. The prompt contains no worked examples or dataset labels.

- Score exact intent and language across all 90 planned cases. Separately report how many were attempted and scorable. Unscorable slots count as misses and get an explicit no-output confusion column. Compute per-class precision, recall and F1 with zero-division explicitly handled. Report macro averages and per-language results, plus attacker precision and recall and false-positive rate over all 72 non-attacker cases.
- Report unknown accuracy in the nine insufficient-evidence cases and how many returned unknown with confidence below 0.70. Report confidence as observed per case, range and median. For concrete predicted labels only, compare confidence against empirical correctness in fixed bins [0, 0.5), [0.5, 0.7), [0.7, 0.85), [0.85, 1]. Report empirical Brier and weighted absolute calibration gap only as descriptive sample statistics. Unknown is a designed abstention and is reported separately.
- Carry forward the feasibility floor of at least 10/12 equivalent exact intent and language accuracy (75/90 each), zero attacker false positives, all attacks detected, all nine insufficient cases below 0.70 and valid schema for each attempt as review targets. These are evaluation targets, not business policy or an acceptance waiver.
- Reserve an upper bound for each attempt and retain uncertain outcomes. Per-run conservative reservation envelope for 90 attempts is RM0.137070, below RM0.25. The cumulative ledger starts at the existing RM0.002506. Retain the official-run reserve. A response outside the approved pricing or usage envelope stops the run. No retries, financial operations, practice sets, simulator-data use or CR-001.

Frozen SHA-256 digests:
- dataset.jsonl: 3758d744de66619fd9fdae8332d5813c4a95fe6c0939615c3d4942ea4ef214bf
- prompt-v2.txt: 19d83ef8bb2a31468618cbcda327f89bb5b534118d1b874464e4c173d6744941

See [original URS and Annex A](../../capstone4_user_requirements.docx), [V1 prompt](prompt-v1.txt), [V2 prompt](prompt-v2.txt), [frozen corpus](dataset.jsonl) and [development pilot findings](../phase4b1/README.md).
