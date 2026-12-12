"""Optional offline screenshot reader using an already-installed Tesseract binary."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess

STATUS = re.compile(r"\s*(?:status|payment status|displayed status):\s*(pending|completed|failed|reversed)\s*", re.I)
MAX_BYTES = 5_000_000


def inspect(path):
    binary = shutil.which("tesseract")
    if binary is None:
        raise ValueError("Optional local OCR is unavailable")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Unsupported screenshot")
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or len(data) < 24 or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError("Unsupported screenshot")
    width, height = struct.unpack(">II", data[16:24])
    if not (1 <= width <= 4000 and 1 <= height <= 4000 and width * height <= 8_000_000):
        raise ValueError("Unsupported screenshot size")
    result = subprocess.run([binary, "stdin", "stdout", "-l", "eng", "--psm", "6"], input=data,
                            capture_output=True, timeout=10, check=True)
    lines = result.stdout.decode("utf-8", errors="replace").splitlines()
    statuses = {match[1].lower() for line in lines if (match := STATUS.fullmatch(line))}
    status = next(iter(statuses)) if len(statuses) == 1 else None
    return {"source": "untrusted_screenshot", "displayed_status": status, "verified": False, "linked": False,
            "action_allowed": False, "review": ("Verify independently before relying on the visible status." if status
                                                else "No unique supported status. Ask for clarification.")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screenshot", type=Path)
    try:
        print(json.dumps(inspect(parser.parse_args().screenshot), sort_keys=True))
    except (OSError, ValueError, subprocess.SubprocessError):
        parser.exit(1, "Screenshot unavailable or unsupported. Review manually.\n")
