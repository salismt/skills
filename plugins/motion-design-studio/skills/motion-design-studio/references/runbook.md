# Studio runbook

## Prepare

Resolve `SKILL` to the absolute directory containing SKILL.md. Use Python 3.10+ with a working environment, preferably 3.12. Reuse a compatible project environment or the source checkout's `.venv` if present. When setup is needed, use an isolated environment in the working parent directory. Check the host's install permissions before downloading dependencies.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r "$SKILL/scripts/requirements.txt"
python -m playwright install chromium --only-shell
```

On Windows activate `.venv\Scripts\Activate.ps1` in PowerShell. Playwright drives Chromium. NumPy and Pillow measure and lay out evidence. The imageio-ffmpeg wheel supplies FFmpeg on supported systems. If the binary is missing, set IMAGEIO_FFMPEG_EXE to a working build with libx264, AAC and ebur128. Linux may also require Chromium's OS libraries.

## Select and initialize

Run these commands from a writable parent folder. `plan` and `init` need only Python 3.10+. The CLI selects a starter using English cues. The director reads the actual request and resolves ambiguous cases. Quote user text as data. Use a short summary that omits sensitive details because the project saves it in `brief.md`.

```sh
STUDIO="$SKILL/scripts/studio.py"
python "$STUDIO" plan "3D product with animated titles"
python "$STUDIO" init launch --brief "3D product with animated titles"
cd launch
npm install --ignore-scripts
```

The recommended route, reason and dependencies are in `studio.json`. For a known route use `--engine canvas`, `--engine three`, `--engine hyperframes` or `--engine remotion` on init. Add `--three` for a separate 3D background on either compositor. Use `--no-three` to exclude it, for example when the user supplies finished 3D footage. The initializer refuses existing directories. Reuse an existing film in place. Projects without a manifest retain the original Canvas behavior.

Run npm only when init creates package.json. Use Node.js 22.19+ and npm. Keep the generated lockfile and use `npm ci --ignore-scripts` for subsequent installs. HyperFrames also needs ffmpeg and ffprobe on PATH. For native rendering the wrapper first checks PUPPETEER_EXECUTABLE_PATH, then tries the Playwright browser. If neither exists the native CLI may download its own browser. Use a compatible local Chromium path when downloads are unavailable. Run only trusted project code.

## Direct and render

The new examples start at 960 × 540, 30 fps and three seconds for a fast proof. The Canvas example retains its original format. Set timing.json to the intended delivery specs, adapt the scene, and review the new framing. Static dimensions alone cannot recompose the design for portrait. Reference events in timing.json from the scene. Store variants in separate files.

### Three.js or Canvas

Draw a full frame synchronously into one opaque canvas#film from window.renderAt(seconds). Set window.READY after all models, fonts and textures load. Stop wall-clock playback under ?render. Three.js uses the locally installed module and WebGL2. Keep pixel ratio at one and use the clock's dimensions. Use absolute time for animation mixers and effects.

```sh
python "$STUDIO" stills 0 .75 1.5
python "$STUDIO" render --sub 4 --out draft.mp4
python "$STUDIO" check draft.mp4
```

### Mixed 3D projects

Only for projects with `plate: true`, the background pass renders film.html into public/plate.mp4. It shares the compositor's clock. Inspect the 3D stills first. Rebuild the background after any change in geometry, camera, lighting or clock. Reuse the same background for text-only revisions. Before the final composite run `plate` with the final sample count and check it again.

```sh
python "$STUDIO" stills --plate 0 .75 1.5
python "$STUDIO" plate --sub 4
python "$STUDIO" check public/plate.mp4
```

### HyperFrames and GSAP

Edit scene.html. Preserve the html, head and body elements for snapshot runtime injection. The wrapper builds a temporary index.html with clock values, an optional video layer, local GSAP, clock.js and public assets. Keep extra files under public/. Use window.studioClock.events for timed poses. Keep stable IDs, data-start, data-duration and data-track-index on each clip. Register the paused timeline at window.__timelines.studio. The host seeks it and controls video playback. Inspect both snapshots and the encoded result. Lint errors stop rendering.

### Remotion

Edit index.jsx. The Studio composition reads timing.json. Animate from useCurrentFrame() and useVideoConfig(). Use props.json for defaults or pass `--props customer.json` to stills and render. Each file is a JSON object. The starter accepts headline, edition and accent. For CSV projects map rows to validated JSON objects, test the longest values, then render with a distinct output filename per row. Review the [Remotion license](https://www.remotion.dev/docs/license/faq) before commercial deployment.

### Common finish

For either compositor, collect full-scene stills and a draft. Omit --sub and --shutter because the native tools own capture. Place exports outside public/. Use distinct names when preserving approved cuts.

```sh
python "$STUDIO" stills 0 .75 1.5
python "$STUDIO" render --out draft.mp4
python "$STUDIO" check draft.mp4
# Inspect qa/draft/ and revise before delivery.
python "$STUDIO" render
python "$STUDIO" check film.mp4
```

## Four-second Canvas proof

Run from a writable parent folder. The initializer refuses an existing destination. For an existing film skip initialization. Change output names to keep previous exports.

```sh
STUDIO="$SKILL/scripts/studio.py"
python "$STUDIO" init apricot
cd apricot
python "$STUDIO" stills 0 .25 .5 .75 2.5
python "$STUDIO" render --sub 4 --out draft.mp4
python "$STUDIO" check draft.mp4
# Inspect qa/draft/ and revise before this step.
python "$STUDIO" render
python "$STUDIO" check film.mp4
```

The sample cycles through four contacts. Keep a contact at zero and at least two distinct contact times when customizing its arc. Each contact's x is a fraction of frame width and lift is a fraction of height. For a different action replace the drawing logic and use your own event vocabulary.

Preview trusted local scenes using `python -m http.server 8000 --bind 127.0.0.1` from the film directory and open http://127.0.0.1:8000/film.html. The starter respects reduced motion. Direct file opening blocks the timeline fetch. Encoding serves local files internally with no server command. Keep dependencies under the film folder. The export contains only canvas pixels.

The Canvas and Three.js renderer checks repeatability at zero and loop closure at the duration. Final frames average 16 linear-light samples over a half-frame shutter. Use `--sub 1` for fast tests or `--shutter 0.25` for shorter trails. The output is H.264, yuv420p, BT.709. The checker is designed for short clips and holds downscaled frames in memory.

## Optional 3D

From the film directory, run in a **fresh background process**. The script resets its Blender scene.

```sh
blender --background --factory-startup --python-exit-code 1 --python models/mascot.py
```

Alternatively run `python models/mascot.py` in a dedicated environment with a matching Blender bpy wheel. Inspect `qa/turntable/` and `models/apricot.glb`. The 2D example and the GLB are independent. For a browser 3D film, use locally bundled Three.js and its GLTFLoader, replace the 2D context with one WebGL renderer, use pixel ratio 1, and wait for the loader before setting READY. Drive transforms from time, render synchronously, and check a captured still for WebGL support. Use Blender directly for shots needing physically based glass or reflections.

## Optional audio

Use Sound for original music, effects or voice when available, or an authorized existing track. Keep the picture silent if the requested source is unavailable and explain what is missing. Prepare a duration-matched mix before encoding. On all routes --audio replaces the entire audio track. Supply no override to retain scene audio in native compositions. Long tracks are trimmed. Short tracks fail the duration check if outside tolerance.

```sh
python "$STUDIO" render --audio mix.wav --out scored.mp4
python "$STUDIO" check scored.mp4 --expect-audio
```

For a sharp sound one frame after a visual hit at 2 s, add `{"t":2,"kind":"impact","offsetFrames":1}` to the sorted events alongside the contact. The checker measures the strongest decoded peak within 30 ms of that target, with 8 ms tolerance. It cannot isolate a sound in a dense mix. Use this event only for isolated transients. Verify integrated loudness, true peak and sync by listening where possible.

## Evidence

Review `qa/<movie-stem>/sheet.png`, nine-frame trails in `arcs.png`, contact strips for `contact` events and an amplified seam difference for loops. Use distinct movie stems for different cuts. The checker returns nonzero for missing frames, unexpected format, a very dark frame, a possible freeze longer than 100 ms, a large seam jump or failed audio targets. Examine deliberate fades and holds in context. Test a suspicious moment with full-resolution stills before changing the animation.

## Optional agent files

Use the role cards directly in any skill-capable host. For project-local Claude Code agents, copy the desired Markdown cards from `assets/roles/` into the project's `.claude/agents/` only when requested, preserving existing files. Model choice and tool access follow the host. The lead supplies the film path, role, relevant brief and absolute renderer path.
