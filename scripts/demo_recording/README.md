# SelamatPay local demo recording

The automation records the lecturer-provided practice UI using Playwright with installed Google Chrome. It starts the current tool-backed MockModel agent in temporary storage, then captures selected live UI states from the actual interactions. FFmpeg assembles the captures into a paced screen walkthrough, redacts verification material and burns English subtitles into a silent H.264 MP4.

## Run

1. Start the original local practice simulator on port 8100. Use an idle instance with automatic case generation stopped and clear any pending practice drills you created before starting. Keep the existing working local simulator token setup. The script will restore the Setup address, reviewer mode and clock mode. The practice clock and case history will have advanced by the new practice runs.
2. Use macOS with Google Chrome, Node.js/npm and the existing Capstone Python 3.10+ environment. The script installs pinned Playwright and FFmpeg packages into scratch storage on first use. Set `DEMO_TOOLS_DIR` to reuse an already provisioned directory, or set `DEMO_FFMPEG` and `DEMO_FFPROBE` to existing binaries with libass and libx264. It uses a separate free agent port, 9037 by default. Change it with `DEMO_AGENT_PORT` if needed.
3. In the Capstone 4 project, run `record.cjs` with Node.js and then `render.py` with the output folder. The one-command launcher that set the scratch folder and tool paths is not in this repository, so set `DEMO_SCRATCH`, `DEMO_TOOLS_DIR`, `DEMO_FFMPEG` and `DEMO_FFPROBE` yourself. When running the extracted automation archive, keep its layout and set `CAPSTONE4_ROOT=/path/to/Capstone4_student`. Set `DEMO_PYTHON` if Python is outside the project’s `.venv`.

The output directory contains the final MP4, English SRT/ASS captions and ffprobe summary. The script stops if it cannot validate a required scene. Only the requested A-04 approval for an identified fresh fictional case is clicked. The Staff Console override and kill switch controls are outside the recording procedure.

Review the redacted video before external use, focusing on replay and audit scenes. Keep raw screenshots, scratch databases, tokens, OTPs, private exports and the simulator image outside the release. Embed the final video manually after publication approval as specified in GITHUB_GUIDE.md §6.
