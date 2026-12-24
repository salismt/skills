"""Render native HTML or React compositions, using only project-local tools."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def browser_path():
    from playwright.sync_api import sync_playwright

    if os.environ.get("PUPPETEER_EXECUTABLE_PATH"):
        return os.environ["PUPPETEER_EXECUTABLE_PATH"]
    with sync_playwright() as pw:
        browser = Path(pw.chromium.executable_path)
    # Playwright's --only-shell installs a sibling of its full Chromium build.
    for path in browser.parents:
        if path.name.startswith("chromium-"):
            shell = path.with_name(
                path.name.replace("chromium-", "chromium_headless_shell-")
            )
            for name in (
                "chrome-headless-shell",
                "chrome-headless-shell.exe",
                "headless_shell",
            ):
                found = next(shell.glob("*/" + name), None)
                if found:
                    return str(found)
    return str(browser) if browser.is_file() else None


def build_html(t, directory):
    """Materialize timing in a disposable composition. Never overwrite scene.html."""
    shutil.copy2("node_modules/gsap/dist/gsap.min.js", directory / "gsap.min.js")
    if Path("public").exists():
        shutil.copytree("public", directory / "public")
    (directory / "clock.js").write_text("window.studioClock = " + json.dumps(t) + ";\n")
    body = Path("scene.html").read_text()
    background = '<video id="model" class="clip" src="public/plate.mp4" data-start="0" data-duration="__DURATION__" data-track-index="0" muted playsinline></video>'
    body = body.replace("__BACKGROUND__", background if t.get("plate") else "")
    for key in ("width", "height", "duration", "fps"):
        body = body.replace(f"__{key.upper()}__", str(t[key]))
    (directory / "index.html").write_text(body)


def composite(a, t, engine, ff):
    if t.get("plate") and not Path("public/plate.mp4").is_file():
        raise ValueError("Render the Three.js background first with studio.py plate")
    tool = Path("node_modules/.bin") / (engine + (".cmd" if os.name == "nt" else ""))
    if not tool.is_file():
        raise FileNotFoundError(
            f"Missing {tool}. Run npm install --ignore-scripts in the project."
        )
    browser = browser_path()
    env = os.environ.copy()
    if browser:
        env["PUPPETEER_EXECUTABLE_PATH"] = browser

    def run(*args):
        subprocess.run([str(tool.absolute()), *args], check=True, env=env)

    stills = a.action == "stills"
    if stills:
        Path("qa").mkdir(exist_ok=True)
    elif a.out.resolve().is_relative_to(Path("public").resolve()):
        raise ValueError(
            "Choose a movie output outside public/, which holds source assets."
        )
    elif a.sub is not None or a.shutter is not None:
        raise ValueError(
            "--sub and --shutter apply to Canvas, Three.js and plate renders only."
        )
    with tempfile.TemporaryDirectory(dir=None if stills else a.out.parent) as tmp:
        folder = Path(tmp).resolve()
        output = folder / "movie.mp4"
        if engine == "hyperframes":
            scene = folder / "composition"
            scene.mkdir()
            build_html(t, scene)
            run("lint", str(scene))
            if stills:
                run(
                    "snapshot",
                    str(scene),
                    "--at",
                    ",".join(map(str, a.seconds)),
                    "--no-end",
                    "--keep",
                    "--output",
                    str(Path("qa").resolve()),
                )
            else:
                run(
                    "render",
                    str(scene),
                    "--strict",
                    "--fps",
                    str(t["fps"]),
                    "--output",
                    str(output),
                )
        else:
            props = a.props or Path("props.json")
            if not isinstance(json.loads(props.read_text()), dict):
                raise ValueError("Remotion props must be a JSON object.")
            opts = ["--props=" + str(props.resolve())]
            if browser:
                opts.append("--browser-executable=" + browser)
            if stills:
                count = round(t["fps"] * t["duration"])
                for sec in a.seconds:
                    frame = round(sec * t["fps"])
                    frame = frame % count if t["loop"] else min(frame, count - 1)
                    run(
                        "still",
                        "index.jsx",
                        "Studio",
                        f"qa/still-{sec:.6f}.png",
                        f"--frame={frame}",
                        *opts,
                    )
            else:
                run(
                    "render",
                    "index.jsx",
                    "Studio",
                    str(output),
                    "--color-space=bt709",
                    *opts,
                )
        if stills:
            return
        if a.audio:
            muxed = folder / "mixed.mp4"
            subprocess.run(
                [
                    ff,
                    "-v",
                    "error",
                    "-i",
                    str(output),
                    "-i",
                    str(a.audio.resolve()),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-b:a",
                    "192k",
                    "-t",
                    str(t["duration"]),
                    "-movflags",
                    "+faststart",
                    str(muxed),
                ],
                check=True,
            )
            output = muxed
        output.replace(a.out)
        print("Rendered", a.out)
