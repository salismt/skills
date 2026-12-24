"""Select a starter from a brief. No rendering dependencies or network needed."""

import json
import re
import shutil
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
ENGINES = ("canvas", "three", "hyperframes", "remotion")
PACKAGES = {
    "canvas": {},
    "three": {"three": "0.187.0"},
    "hyperframes": {"hyperframes": "0.10.46", "gsap": "3.15.1"},
    "remotion": {
        "react": "19.3.1",
        "react-dom": "19.3.1",
        "remotion": "4.0.550",
        "@remotion/cli": "4.0.550",
    },
}


def choose(brief, engine=None, three=None):
    """Prefer stated tools, then output constraints, then subject matter."""
    text = re.sub(r"[-_]", " ", brief.casefold())
    avoided = set()
    names = {
        "three.js": "three",
        "threejs": "three",
        "gsap": "hyperframes",
        "hyperframes": "hyperframes",
        "remotion": "remotion",
        "canvas": "canvas",
    }

    def omit(match):
        term = match[1]
        avoided.add(names.get(term, term))
        return " "

    text = re.sub(
        r"\b(?:no|avoid|without|do not use|don't use|skip)\s+(three\.?js|remotion|hyperframes|gsap|canvas|3d|react|node(?:\.js)?)\b",
        omit,
        text,
    )
    text = re.sub(
        r"\b(?:no|without|skip|avoid) (?:animated )?(?:text|titles?|captions?|overlays?|subtitles?|labels?|callouts?|templates?|variants?)\b",
        " ",
        text,
    )
    if "react" in avoided:
        avoided.add("remotion")
    if avoided & {"node", "node.js"}:
        avoided.update(("three", "remotion", "hyperframes"))
    if re.search(
        r"\b(?:dependency free|zero dependencies|no (?:npm|dependencies))\b", text
    ):
        avoided.update(("three", "remotion", "hyperframes"))
    if "3d" in avoided:
        avoided.add("three")

    def has(words):
        return bool(re.search(r"\b(?:" + words + r")\b", text))

    spatial = has(
        r"3d|3 d|three\.?js|webgl2?|gltf|glb|turntable|orbit(?:ing)?|shaders?|model viewer|product spin"
    )
    if three is True and (engine == "canvas" or "three" in avoided):
        raise ValueError(
            "The requested Three.js scene conflicts with the exclusions or Canvas route."
        )
    if three is False and engine == "three":
        raise ValueError("Cannot combine --engine three with --no-three.")
    if three is not None:
        spatial = three
    spatial = spatial and "three" not in avoided
    choices = [
        ("remotion", has("remotion"), "The brief specifies Remotion."),
        (
            "hyperframes",
            has("hyperframes|gsap"),
            "The brief calls for an HTML or GSAP timeline.",
        ),
        (
            "canvas",
            has(
                r"(?:use|only|vanilla|plain|pure) (?:html5 )?canvas|canvas (?:only|2d)"
            ),
            "The brief asks for a Canvas scene.",
        ),
        (
            "remotion",
            has(
                r"react(?! to\b)|jsx|tsx|csv|json|batch|personaliz\w*|personalis\w*|variants?|data driven|templates?|bulk|variable data|mail merge|dynamic props|parameterized|parameterised|programmatic|per (?:customer|client|user|clinic)|localized|localised"
            ),
            "React props support data and repeatable variants.",
        ),
        (
            "hyperframes",
            has(
                r"html|css|dom|svg|typography|titles?|text overlays?|on screen text|headlines?|labels?|captions?|lower thirds?|overlays?|kinetic type|subtitles?|callouts?"
            ),
            "Timed text and layers benefit from a seekable HTML timeline.",
        ),
        ("three", spatial, "The subject needs a 3D scene, camera or materials."),
        (
            "canvas",
            has(
                r"canvas|2d|hand drawn|sprite|apricot|bounc\w*|doodle|simple loop|particles?"
            ),
            "A single drawing surface is sufficient.",
        ),
        (
            "hyperframes",
            bool(text.strip()),
            "Use the general motion graphics timeline for this brief.",
        ),
        ("canvas", True, "Use the dependency-light Canvas starter."),
    ]
    if engine in avoided:
        raise ValueError(
            f"The brief excludes the selected {engine} route. Resolve the conflict first."
        )
    if engine:
        selected, reason = engine, "The director specified this engine."
    else:
        selected, reason = next(
            (
                (name, why)
                for name, match, why in choices
                if match and name not in avoided
            ),
            (None, None),
        )
    if not selected:
        raise ValueError("No compatible starter. Resolve the brief's tool exclusions.")
    plate = spatial and selected in ("hyperframes", "remotion")
    if plate:
        reason += " Render a Three.js background for the composite."
    deps = dict(PACKAGES[selected])
    if plate:
        deps.update(PACKAGES["three"])
    return {"engine": selected, "plate": plate, "reason": reason, "dependencies": deps}


def initialize(directory, brief, plan):
    engine = plan["engine"]
    if engine == "canvas":
        shutil.copytree(
            ASSETS / "starter", directory, ignore=shutil.ignore_patterns("__pycache__")
        )
    else:
        directory.mkdir(parents=True)
        timing = {
            "width": 960,
            "height": 540,
            "fps": 30,
            "duration": 3,
            "loop": True,
            "events": [],
        }
        if plan["plate"] or engine == "three":
            shutil.copy2(ASSETS / "three/film.html", directory / "film.html")
        if engine in ("hyperframes", "remotion"):
            (directory / "public").mkdir()
            for file in (ASSETS / engine).iterdir():
                if file.is_file():
                    shutil.copy2(file, directory / file.name)
        timing["plate"] = plan["plate"]
        (directory / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")
        package = {
            "name": "studio-film",
            "private": True,
            "dependencies": plan["dependencies"],
        }
        (directory / ".gitignore").write_text("node_modules/\nqa/\n.hyperframes/\n")
        (directory / "package.json").write_text(json.dumps(package, indent=2) + "\n")
    (directory / "studio.json").write_text(json.dumps(plan, indent=2) + "\n")
    if brief:
        (directory / "brief.md").write_text(brief + "\n\n" + plan["reason"] + "\n")
    print(engine, plan["reason"])
    if plan["dependencies"]:
        print("In the new project run npm install --ignore-scripts")
