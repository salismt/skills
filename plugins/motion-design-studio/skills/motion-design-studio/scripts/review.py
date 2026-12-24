"""Measure decoded media and save visual evidence for a human or agent."""

import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def sheet(samples, columns, path):
    w, h = samples[0][0].size
    board = Image.new(
        "RGB",
        (columns * w, ((len(samples) + columns - 1) // columns) * (h + 24)),
        "#171922",
    )
    pen = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=15)
    for i, (picture, label) in enumerate(samples):
        x, y = i % columns * w, i // columns * (h + 24)
        board.paste(picture, (x, y))
        pen.text((x + 6, y + h + 3), label, font=font, fill="white")
    board.save(path)


def check(ff, movie, t, expect_audio):
    fps = t["fps"]
    count = round(t["duration"] * fps)
    qa = Path("qa") / movie.stem
    qa.mkdir(parents=True, exist_ok=True)
    failures = []

    def report(ok, label, value):
        print("PASS" if ok else "FAIL", label, value)
        if not ok:
            failures.append(label)

    def decode(*args):
        run = subprocess.run(
            [ff, "-nostdin", "-hide_banner", "-xerror", "-i", str(movie), *args],
            capture_output=True,
            check=False,
        )
        log = run.stderr.decode(errors="replace")
        if run.returncode:
            raise RuntimeError(log[-1500:])
        return run.stdout, log

    # Keep only small frames. Disable frame-rate conversion to expose dropped frames.
    scale = 320 / max(t["width"], t["height"])
    w, h = [max(2, round(t[key] * scale)) for key in ("width", "height")]
    raw, log = decode(
        "-map",
        "0:v:0",
        "-vf",
        f"scale={w}:{h}",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    )
    header = log.split("Stream mapping:")[0]
    stream = next(x for x in header.splitlines() if "Video:" in x)
    size = re.search(r"\b(\d{2,})x(\d{2,})\b", stream)
    rate = re.search(r"([\d.]+) fps", stream)
    report(
        size and size.group(0) == f"{t['width']}x{t['height']}",
        "dimensions",
        size and size.group(0),
    )
    report(rate and float(rate.group(1)) == fps, "fps", rate and rate.group(1))
    report(
        "bt709" in stream, "colour", "BT.709" if "bt709" in stream else "inspect tags"
    )
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    n = len(frames)
    report(n == count, "frames", f"{n}/{count}")
    if n < 2:
        return False

    def image(i):
        return Image.fromarray(frames[i])

    picks = np.linspace(0, n - 1, min(n, 24), dtype=int)
    sheet([(image(i), f"{i / fps:.3f} s") for i in picks], 6, qa / "sheet.png")
    gray = np.stack([np.asarray(image(i).convert("L")) for i in range(n)])
    means = gray.mean(axis=(1, 2))
    report(
        means.min() > 4,
        "darkest",
        f"{means.min():.1f}/255 at {means.argmin() / fps:.3f}s",
    )
    diffs = []
    longest = run = end = 0
    for i in range(n):
        delta = np.abs(gray[i].astype(np.int16) - gray[i - 1])
        diffs.append(delta.mean())
        run = run + 1 if i and delta.max() < 3 else 0
        if run > longest:
            longest, end = run, i
    report(
        longest <= fps // 10,
        "freeze",
        f"{longest} static intervals ending at {end / fps:.3f}s",
    )
    if t["loop"]:
        limit = 1.5 * max(diffs[1:4] + diffs[max(1, n - 3) :]) + 0.05
        report(diffs[0] <= limit, "seam", f"{diffs[0]:.3f} (limit {limit:.3f})")
        diff = np.abs(frames[0].astype(np.int16) - frames[-1])
        sheet(
            [
                (image(-1), "Last"),
                (image(0), "First"),
                (
                    Image.fromarray(np.clip(diff * 8, 0, 255).astype(np.uint8)),
                    "Difference x8",
                ),
            ],
            3,
            qa / "seam.png",
        )

    def index(i):
        return i % n if t["loop"] else max(0, min(n - 1, i))

    contacts = [round(e["t"] * fps) for e in t["events"] if e["kind"] == "contact"]
    if contacts:
        sheet(
            [
                (image(index(i + j)), f"{index(i + j) / fps:.3f} s")
                for i in contacts
                for j in range(-2, 3)
            ],
            5,
            qa / "contacts.png",
        )
    fast = []
    for i in np.argsort(diffs[1:])[::-1] + 1:
        if all(abs(i - j) > 8 for j in fast):
            fast.append(i)
        if len(fast) == 3:
            break

    def trail(i):
        return Image.fromarray(
            frames[[index(i + j) for j in range(-4, 5)]].mean(axis=0).astype(np.uint8)
        )

    sheet(
        [(trail(i), f"Motion near {i / fps:.3f} s") for i in fast],
        len(fast),
        qa / "arcs.png",
    )
    print("Evidence", qa)
    if "Audio:" in header:
        sound, stats = decode(
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true",
            "-ac",
            "1",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "pipe:1",
        )
        samples = np.abs(np.frombuffer(sound, np.float32))
        error = len(samples) / 48000 - t["duration"]
        report(abs(error) < 0.03, "audio length", f"{error * 1000:+.1f} ms vs timeline")
        summary = stats.split("Summary:")[-1]
        loud = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
        peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
        report(loud and abs(float(loud[1]) + 14) <= 0.7, "LUFS", loud and loud[1])
        report(peak and float(peak[1]) <= -1, "dBTP", peak and peak[1])
        for event in t["events"]:
            if event["kind"] != "impact":
                continue
            target = round(48000 * (event["t"] + event.get("offsetFrames", 1) / fps))
            window = np.arange(target - 1440, target + 1441)
            if t["loop"]:
                segment = samples[
                    window % min(len(samples), round(48000 * t["duration"]))
                ]
            else:
                window = window[(window >= 0) & (window < len(samples))]
                segment = samples[window]
            if not len(segment) or segment.max() < 0.001:
                report(False, "missing impact", event["t"])
                continue
            ms = (window[segment.argmax()] - target) / 48
            report(
                abs(ms) <= 8, f"peak near {event['t']}s", f"{ms:+.1f} ms from target"
            )
    else:
        report(
            not expect_audio and not any(e["kind"] == "impact" for e in t["events"]),
            "audio",
            "no track",
        )
    return not failures
