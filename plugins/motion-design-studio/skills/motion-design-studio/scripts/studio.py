"""Run from a film directory. See --help for commands."""

import argparse
import base64
import json
import math
import mimetypes
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import unquote, urlsplit

import imageio_ffmpeg
from playwright.sync_api import sync_playwright
from review import check

HERE = Path(__file__).resolve().parent
FF = imageio_ffmpeg.get_ffmpeg_exe()


def clock():
    t = json.loads(Path("timing.json").read_text())
    for key in ("fps", "width", "height"):
        if type(t[key]) is not int or t[key] <= 0:
            raise ValueError(f"Expected a positive integer for {key}")
    if t["width"] % 2 or t["height"] % 2:
        raise ValueError("H.264 delivery requires even width and height")
    n = t["fps"] * t["duration"]
    if not math.isfinite(n) or n < 2 or abs(round(n) - n) > 1e-6:
        raise ValueError("Duration must span a whole number of frames (at least two)")
    if type(t["loop"]) is not bool:
        raise ValueError("Set loop to true or false")
    last = 0
    for e in t["events"]:
        if not last <= e["t"] < t["duration"]:
            raise ValueError("Sort events by time inside [0, duration)")
        last = e["t"]
    return t


@contextmanager
def scene(t):
    # Serve local assets through Playwright without exposing a listening port.
    root = Path.cwd()
    origin = "http://studio.test/"

    def serve(route):
        url = route.request.url
        file = (root / unquote(urlsplit(url).path[1:])).resolve()
        if (
            not url.startswith(origin)
            or not file.is_relative_to(root)
            or not file.is_file()
        ):
            return route.abort()
        route.fulfill(
            path=file,
            content_type=mimetypes.guess_type(file)[0] or "application/octet-stream",
        )

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(service_workers="block")
        page.route("**/*", serve)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(origin + "film.html?render")
        try:
            page.wait_for_function("window.READY === true", timeout=30000)
        except Exception as exc:
            raise RuntimeError(
                errors or "Film did not set READY within 30 seconds"
            ) from exc
        size = page.evaluate((HERE / "capture.js").read_text())
        if size != [t["width"], t["height"]]:
            raise ValueError(f"Canvas {size} disagrees with timing.json")

        def capture(times):
            data = page.evaluate("ts => window.capture(ts)", times)
            if errors:
                raise RuntimeError(errors)
            return base64.b64decode(data)

        first = capture([0])
        capture([t["duration"] * 0.43])
        if capture([0]) != first:
            raise ValueError(
                "Frame zero changed after seeking. Remove stateful drawing."
            )
        if t["loop"] and capture([t["duration"]]) != first:
            raise ValueError("Loop endpoints differ. Check pose, camera and lighting.")
        yield capture
        browser.close()


def render(a, t):
    if not 1 <= a.sub <= 64 or not 0 <= a.shutter <= 1:
        raise ValueError("Use 1–64 samples and a shutter fraction between 0 and 1")
    fps, duration = t["fps"], t["duration"]
    count = round(fps * duration)

    def seconds(frame):
        s = frame / fps
        return s % duration if t["loop"] else max(0, min(s, duration))

    offsets = [a.shutter * ((i + 0.5) / a.sub - 0.5) for i in range(a.sub)]
    cmd = [
        FF,
        "-v",
        "error",
        "-f",
        "image2pipe",
        "-framerate",
        str(fps),
        "-c:v",
        "png",
        "-i",
        "pipe:0",
    ]
    if a.audio:
        cmd += [
            "-i",
            str(a.audio.resolve()),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-t",
            str(duration),
        ]
    cmd += [
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-movflags",
        "+faststart",
    ]
    if a.out.suffix.lower() != ".mp4" or (
        a.audio and a.out.resolve() == a.audio.resolve()
    ):
        raise ValueError("Choose an MP4 output distinct from the soundtrack")
    with scene(t) as capture, tempfile.TemporaryDirectory(dir=a.out.parent) as tmp:
        movie = Path(tmp) / "result.mp4"
        with subprocess.Popen(cmd + [str(movie)], stdin=subprocess.PIPE) as proc:
            for f in range(count):
                proc.stdin.write(capture([seconds(f + x) for x in offsets]))
                if (f + 1) % fps == 0:
                    print(f"{f + 1}/{count}", flush=True)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("Encoding failed")
        movie.replace(a.out)
    print(a.out, count, "frames,", a.sub, "samples/frame")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    actions.add_parser("init").add_argument("directory", type=Path)
    actions.add_parser("stills").add_argument("seconds", nargs="+", type=float)
    movie = actions.add_parser("render")
    movie.add_argument("--sub", type=int, default=16)
    movie.add_argument("--shutter", type=float, default=0.5)
    movie.add_argument(
        "--audio", type=Path, help="existing, aligned mix covering the film"
    )
    movie.add_argument("--out", type=Path, default=Path("film.mp4"))
    qa = actions.add_parser("check")
    qa.add_argument("file", nargs="?", type=Path, default=Path("film.mp4"))
    qa.add_argument("--expect-audio", action="store_true")
    a = cli.parse_args()
    if a.action == "init":
        shutil.copytree(
            HERE.parent / "assets/starter",
            a.directory,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        print("Created", a.directory)
        return
    t = clock()
    if a.action == "render":
        render(a, t)
    elif a.action == "check":
        if not check(FF, a.file, t, a.expect_audio):
            raise SystemExit(1)
    else:
        Path("qa").mkdir(exist_ok=True)
        with scene(t) as capture:
            for s in a.seconds:
                if not 0 <= s <= t["duration"]:
                    raise ValueError("Still outside film")
                path = Path(f"qa/still-{s:.6f}.png")
                path.write_bytes(capture([s]))
                print(path)


if __name__ == "__main__":
    main()
