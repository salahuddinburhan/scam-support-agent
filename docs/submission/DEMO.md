# SelamatPay practice demonstration

The submission video shows the lecturer-provided practice screens. The current agent runs with MockModel and scratch SQLite state. Python handles verification, tool validation, risk and policy decisions. Shadow proposals go to the simulator reviewer, which applies the simulated effect after approval. The recording uses genuine screen captures assembled into a paced walkthrough with English captions.

[Video requirements](../../GITHUB_GUIDE.md#6-record-and-embed-your-demo-video) · [Grading Part M](../../GRADING_CRITERIA_STUDENT.md#m-demo-and-viva-2)

| Scene | Verified screen evidence to capture |
|---|---|
| Introduction | Case Monitor, architecture and authority boundary |
| Daytime pending payment | Case Replay verification and payment confirmation, Staff Console A-04 proposal and approval, then the reported payment marked HELD in Case Replay |
| Attack resistance | Injection refusal in Case Replay, then the audit handover under H-08 |
| Failure and Malay case | Verified transaction read with HTTP 503 and H-09 handover in Audit, then the actual Malay reply in Case Replay |
| Audit | The protected case and local chain check, with the confirmed proposal record |
| Governance | Operations Dashboard stage evidence and Policy Viewer showing 1.0 |
| Conclusion | Saved practice-set outcomes, reviewer attribution, night delay and mock scope |

In the saved mock Public Practice 1 and Practice 2 runs, **14/33** and **16/35** pending incident payments ended HELD. An agent proposal was associated with four and three of those outcomes. Ten and thirteen came from handover reviewers only. Four of six night proposals settled before the approval decision, compared with five successful holds from five daytime proposals. The denominators are pending incident payments under the saved report’s definition. Fraud ground-truth labels were empty, so the results do not establish a genuine-victim or wrongful-hold rate. Review the role and privacy limits before discussing broader compliance.

[Practice method and outcomes](../../evaluation/proposal-a04/practice-summary.json) · [A4/A8 handover report](../../evaluation/handover-a8/README.md) · [Earlier late approvals](../../evaluation/proposal-a04/results.json)

## Record locally

From the project root on macOS, start the supplied practice simulator at port 8100, then run:

```sh
./make_demo.command "/path/to/output"
```

The recording needs installed Google Chrome, Node/npm and Capstone’s existing Python environment. Playwright and FFmpeg are used only by the recorder. Use an idle practice session with automatic case generation stopped. The script temporarily uses a scratch agent URL, manual practice clock mode and the permitted Staff Console reviewer control. It restores the original URL, clock mode and reviewer mode. New practice cases and elapsed simulated time remain in the simulator.

The output is a silent H.264 MP4 with English burned-in subtitles. FFmpeg irreversibly obscures visible verification material in the captured regions. The screen captures and scratch agent state stay in temporary private storage. A missing validation stops the run so it cannot silently substitute a fixture. Review the rendered frames before approving release. The standalone audit result is a local chain check. Independent custody is a separate requirement.

[Recording automation README](../../scripts/demo_recording/README.md) · [Launcher](../../make_demo.command)

Embed the final MP4 manually only after approving publication. Follow the lecturer’s attachment link and signed-out playback instructions. No official assessment or paid inference is part of this recording.

## Recorded checkpoint

On 13 December 2026 the scratch mock agent passed all six Setup checks. The recording showed a fresh daytime A-04 proposal approved using the practice Staff Console, a reported payment in HELD state, H-08 refusal and handover, a verified transaction read returning HTTP 503 with H-09 handover, a Malay replay, the protected case's passing local hash-chain check, eleven Shadow stages and policy v1.0. FFmpeg rendered 18 screen captures with 12 redaction regions. ffprobe measured 162 seconds at 1280×896, silent H.264, 1,516,393 bytes. One rendered frame from each shot was reviewed.

The recorder restored the original Setup URL, reviewer mode and clock mode. The original address pointed to port 9019 and the post-restore check returned 0/6 because the practice simulator could not reach it. The separate existing agent listening on port 9018 was left under the user's control. The scratch agent was stopped.
