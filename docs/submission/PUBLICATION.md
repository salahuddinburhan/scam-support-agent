# Publication review

The assignment requires a public repository with MIT or Apache 2.0, a short video embedded in the README, run instructions, architecture, the project and a separate name/URL submission file. Check signed-out repository and video access before handing in. [Original brief §11](../../ASSIGNMENT_README.md#11-submit-through-github) · [GitHub guide](../../GITHUB_GUIDE.md#7-check-before-you-submit)

| Material | Proposed release treatment |
|---|---|
| Original student contributions, authored fictional datasets and tests | Use MIT for contributions the student confirms they can license. Confirm the holder and attribution before creating the licence |
| Lecturer's brief, URS, grading guide, baseline, interfaces, start scripts and starter skeleton | Retain original notices and provenance. Withhold copies without explicit redistribution permission. For mixed source, identify original additions and preserve the original scaffold's rights; obtain permission or agree on a reviewed patch. Repair affected README links and verify clean-copy installation before publishing |
| Simulator assets, runtime projects and restricted artefacts | Do not distribute the image, container, volumes, private exports, credentials or hidden material. Tell the reviewer to use the separately supplied simulator |
| Third-party components | Python standard library, Docker and optional Tesseract/English recognition data are installed separately. No binaries are vendored. Retain notices for any included material and record optional dependencies and versions accurately |
| AI-assisted output | Credit Codex and confirm the actual Claude Code use and scope. Explain which code, tests and documentation were assisted and how the student verified them. Keep model output and authored fixtures identified as evidence. Apply MIT only where the student is authorised to grant it |

No licence has been applied. Confirm the course distribution terms and the student's attribution before final packaging.

## Read-only release check

Run `python scripts/check_publication.py` from the project root. The scanner uses Git's existing ignore rules, checks high-confidence credential formats and exact locally configured values in memory, and reports rule and path only. The index is empty and there is no local HEAD/history. The scan identified one OpenAI-shaped fixture canary in the fictional pilot unit test, which did not match a configured credential. No live credential matches or prohibited candidate paths were detected. The private environment, ledger, receipt store, virtual environment and simulator image were ignored. [File-by-file classified inventory](../../evaluation/final-closure/publication-inventory.json)

Publication still requires a review of allowed lecturer files, binary/document metadata, sanitised case evidence and video. Pattern scanning cannot guarantee absence of all personal information. Confirm rights, final name, licence, chosen source and evidence, and the clean-clone steps. Withhold all raw audit exports and local custody files. Prepare the name-and-URL submission file once the published URL is verified. Staging, committing, pushing, uploading and publishing remain pending approval.

## Final release disposition

Use the existing [172-path inventory](../../evaluation/official-preflight/publication-inventory.json) for file-by-file selection. These are release-review categories. None implies approval to publish.

| Disposition | Files | Required decision |
|---|---:|---|
| Original student release candidates | 55 | Confirm copyright holder, licence scope and selected paths |
| Student changes mixed with lecturer scaffold | 26 | Confirm redistribution terms or publish eligible additions separately |
| Sanitised evidence under review | 63 | Select approved reports and fixtures after privacy and redistribution review |
| Internal working files to withhold pending review | 18 | Keep private unless intentionally selected and sanitised |
| Lecturer originals to withhold | 10 | Include only with explicit redistribution permission |

Keep `.env`, provider ledger and receipt, signing keys, private exports, simulator image/volumes, hidden case data, raw assessor results, virtual environments and caches out. Resolve README references to any withheld documents before public release. The existing scan identified one authored test canary and no configured-secret match. MIT is approved in principle for eligible original work. Confirm the copyright name and exact file scope, preserve existing third-party notices, and confirm whether Claude Code was used before finalising the AI-assistance wording. [Attribution scope](ATTRIBUTION.md)
