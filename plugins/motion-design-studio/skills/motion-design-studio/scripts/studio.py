"""Run from a film directory. See --help for commands."""

import argparse
import base64
import json
import math
import mimetypes
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import unquote, urlsplit

from director import ENGINES, choose, initialize

HERE = Path(__file__).resolve().parent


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

    from playwright.sync_api import sync_playwright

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


def render(a, t, ff):
    if not 1 <= a.sub <= 64 or not 0 <= a.shutter <= 1:
        raise ValueError("Use 1–64 samples and a shutter fraction between 0 and 1")
    fps, duration = t["fps"], t["duration"]
    count = round(fps * duration)

    def seconds(frame):
        s = frame / fps
        return s % duration if t["loop"] else max(0, min(s, duration))

    offsets = [a.shutter * ((i + 0.5) / a.sub - 0.5) for i in range(a.sub)]
    cmd = [
        ff,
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
    if a.action == "plate":
        cmd.extend(["-g", str(fps)])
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
    plan = actions.add_parser(
        "plan", help="Recommend a stack without writing a project"
    )
    plan.add_argument("brief")
    init = actions.add_parser(
        "init", help="Create a project with only the selected dependencies"
    )
    init.add_argument("directory", type=Path)
    init.add_argument("--brief", default="")
    for parser in (plan, init):
        parser.add_argument("--engine", choices=ENGINES)
        parser.add_argument(
            "--three",
            action=argparse.BooleanOptionalAction,
            help="Include or exclude a Three.js scene",
        )
    stills = actions.add_parser("stills")
    stills.add_argument("seconds", nargs="+", type=float)
    stills.add_argument(
        "--plate",
        action="store_true",
        help="Inspect the Three.js background before compositing",
    )
    movie = actions.add_parser("render")
    plate = actions.add_parser(
        "plate", help="Render the Three.js background for a composite"
    )
    for parser in (plate, movie):
        parser.add_argument("--sub", type=int)
        parser.add_argument("--shutter", type=float)
    for parser in (stills, movie):
        parser.add_argument("--props", type=Path, help="Remotion JSON props file")
    movie.add_argument(
        "--audio", type=Path, help="replace audio with an existing, aligned mix"
    )
    movie.add_argument("--out", type=Path, default=Path("film.mp4"))
    qa = actions.add_parser("check")
    qa.add_argument("file", nargs="?", type=Path, default=Path("film.mp4"))
    qa.add_argument("--expect-audio", action="store_true")
    a = cli.parse_args()
    if a.action in ("init", "plan"):
        recommendation = choose(a.brief, a.engine, a.three)
        if a.action == "plan":
            print(json.dumps(recommendation, indent=2))
        else:
            initialize(a.directory, a.brief, recommendation)
        return

    import imageio_ffmpeg

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    t = clock()
    if a.action == "check":
        from review import check

        if not check(ff, a.file, t, a.expect_audio):
            raise SystemExit(1)
        return

    manifest = Path("studio.json")
    engine = (
        json.loads(manifest.read_text())["engine"] if manifest.exists() else "canvas"
    )
    if engine not in ENGINES:
        cli.error("Unknown engine in studio.json")
    if a.action == "plate" or (a.action == "stills" and a.plate):
        if not t.get("plate") or engine not in ("remotion", "hyperframes"):
            cli.error("plate requires a composite initialized with --three")
        engine = "three"
        if a.action == "plate":
            Path("public").mkdir(exist_ok=True)
            a.audio, a.out, a.props = None, Path("public/plate.mp4"), None
    if a.props and engine != "remotion":
        cli.error("--props is only available for Remotion")
    if a.action == "stills":
        if any(not 0 <= sec <= t["duration"] for sec in a.seconds):
            cli.error("Still outside film")
    elif a.out.suffix.lower() != ".mp4" or (
        a.audio and a.out.resolve() == a.audio.resolve()
    ):
        cli.error("Choose an MP4 output distinct from the soundtrack")

    if engine in ("hyperframes", "remotion"):
        from composite import composite

        composite(a, t, engine, ff)
    elif a.action in ("render", "plate"):
        a.sub = 16 if a.sub is None else a.sub
        a.shutter = 0.5 if a.shutter is None else a.shutter
        render(a, t, ff)
    else:
        Path("qa").mkdir(exist_ok=True)
        with scene(t) as capture:
            for s in a.seconds:
                prefix = "plate" if a.plate else "still"
                path = Path(f"qa/{prefix}-{s:.6f}.png")
                path.write_bytes(capture([s]))
                print(path)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError, FileExistsError) as exc:
        raise SystemExit(f"Studio: {exc}") from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            f"Studio: {Path(exc.cmd[0]).name} failed ({exc.returncode})."
        ) from exc
