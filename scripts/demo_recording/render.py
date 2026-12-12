"""Redact private scratch frames, set subtitle timings and render a silent H.264 demo."""

from datetime import timedelta
import json
import os
from pathlib import Path
import subprocess
import sys

SCRATCH = Path(os.environ["DEMO_SCRATCH"])
FFMPEG = os.environ["DEMO_FFMPEG"]
FFPROBE = os.environ["DEMO_FFPROBE"]
CAPTIONS = json.loads(Path(__file__).with_name("captions.json").read_text())
OUTPUT = Path(sys.argv[1])


def ffmpeg(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                   cwd=SCRATCH, check=True)


def redacted_frame(shot, index):
    result = f"safe-{index:02}.png"
    filters = ["[0:v]format=yuv444p[base]"]
    previous = "base"
    for i, (left, top, width, height) in enumerate(shot["boxes"]):
        if width < 2 or height < 2:
            continue
        filters.extend([
            f"[{previous}]split=2[keep{i}][patch{i}]",
            f"[patch{i}]crop={width}:{height}:{left}:{top},scale=2:2:flags=area,"
            f"scale={width}:{height}:flags=neighbor,boxblur=1:1[blur{i}]",
            f"[keep{i}][blur{i}]overlay={left}:{top}:format=yuv444[next{i}]",
        ])
        previous = f"next{i}"
    filters.append(f"[{previous}]scale=1280:800:flags=lanczos,pad=1280:896:0:0:color=0x101827[out]")
    ffmpeg("-i", shot["image"], "-filter_complex_threads", "1", "-filter_complex", ";".join(filters),
           "-map", "[out]", "-frames:v", 1, "-update", 1, result)
    return result


def seconds_text(seconds, separator, digits):
    hours, remainder = divmod(seconds, 3600)
    minutes, remainder = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{remainder:02}{separator}" + "0" * digits


def render():
    shots = json.loads((SCRATCH / "shots.json").read_text())
    elapsed = 0
    srt = []
    ass = ["""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 896
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,28,&H00FFFFFF,&H00FFFFFF,&H00101827,&H00101827,0,0,0,0,100,100,0,0,1,0,0,2,70,70,18,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    concat = ["ffconcat version 1.0"]
    for index, shot in enumerate(shots):
        text = CAPTIONS[shot["caption"]]["text"]
        end = elapsed + shot["seconds"]
        safe = redacted_frame(shot, index)
        concat.extend([f"file '{safe}'", f"duration {shot['seconds']}"])
        srt.append(f"{index + 1}\n{seconds_text(elapsed, ',', 3)} --> {seconds_text(end, ',', 3)}\n{text}")
        ass.append(f"Dialogue: 0,{seconds_text(elapsed, '.', 2)},{seconds_text(end, '.', 2)},Default,,0,0,0,,{text}")
        elapsed = end
    concat.append(f"file '{safe}'")
    (SCRATCH / "frames.ffconcat").write_text("\n".join(concat) + "\n")
    (SCRATCH / "captions.ass").write_text("\n".join(ass) + "\n")
    provisional = SCRATCH / "rendered.mp4"
    ffmpeg("-f", "concat", "-safe", 1, "-i", "frames.ffconcat", "-t", elapsed,
           "-vf", "fps=12,ass=captions.ass", "-an", "-c:v", "libx264", "-tune", "stillimage", "-preset", "medium",
           "-crf", 21, "-maxrate", "380k", "-bufsize", "760k", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", provisional)
    probe = subprocess.check_output([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", provisional])
    metadata = json.loads(probe)
    stream, = metadata["streams"]
    duration = float(metadata["format"]["duration"])
    byte_count = int(metadata["format"]["size"])
    if stream["codec_name"] != "h264" or stream["codec_type"] != "video" or duration > 180 or byte_count >= 10_000_000:
        raise SystemExit("Video failed submission codec, duration or size limits")
    if abs(duration - elapsed) > 0.2:
        raise SystemExit("Video duration differs from the caption plan")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "SelamatPay-demo.mp4").write_bytes(provisional.read_bytes())
    (OUTPUT / "SelamatPay-demo.srt").write_text("\n\n".join(srt) + "\n")
    (OUTPUT / "SelamatPay-demo.ass").write_text("\n".join(ass) + "\n")
    report = {
        "codec": stream["codec_name"], "duration_seconds": duration, "bytes": byte_count,
        "dimensions": [stream["width"], stream["height"]], "audio": False,
        "shot_count": len(shots), "blur_regions": sum(len(shot["boxes"]) for shot in shots),
    }
    (OUTPUT / "video-check.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Verified H.264, {timedelta(seconds=duration)}, {byte_count:,} bytes; "
          f"{len(shots)} shots and {report['blur_regions']} blur regions.")


if __name__ == "__main__":
    render()
