---
name: motion-design-studio
description: Direct and render short animations, product demos, 3D loops and personalized videos. Choose HyperFrames with GSAP, Three.js, Remotion or Canvas from the brief, produce editable scenes and inspect decoded MP4s.
metadata:
  version: "2.0.0"
---

# Motion Design Studio v2

Work up to the requested deliverable. A pitch or storyboard stops there. For a finished film proceed through review, respecting explicit approval points. Resolve `SKILL` to the directory containing this file and `STUDIO` to its `scripts/studio.py`. Keep the templates unchanged and work in a dedicated film folder.

## Choose the stack automatically

Start as [director](assets/roles/director.md). Interpret the full request, existing project, supplied assets and exclusions. Make the choice yourself and explain it in one sentence. Use an existing project’s renderer unless changing it serves the brief. For a new film, apply the following in order.

| Dominant requirement | Route | Editable source |
| --- | --- | --- |
| Named technology | Honor it when compatible | Corresponding route below |
| Many versions, structured input, React components or localization | `remotion` with JSON props | `index.jsx`, `props.json` |
| Motion typography, demo footage, marketing, titles and overlay choreography | `hyperframes` with a paused GSAP timeline | `scene.html` |
| Procedural 3D, materials, camera motion or an existing GLB | `three` in the seekable canvas renderer | `film.html` |
| Simple drawn loop or no Node.js | `canvas` | `film.html` |

For a 3D scene with an independently edited overlay or data variants, combine Three.js with the chosen compositor via `--three`. Render the 3D background once per distinct motion or camera setup. For an ordinary one-off promo default to HyperFrames and GSAP. Reserve Blender for asset modeling or an explicitly requested offline render.

Use `python "$STUDIO" plan "short production brief"` for a read-only recommendation. This local helper uses English cues. Resolve ambiguity, negation and non-English requests from context. Supply a concise production summary and use `--engine` and `--three` or `--no-three` on `init` when the recommendation needs correction. Skip CLI setup for planning-only requests. Do not ask the user to choose a framework unless there is a material unresolved constraint.

## Make the film

Follow [the runbook](references/runbook.md) for setup, native commands, stills, audio and checks. Use the role cards as sequential passes. Delegate only when permitted and useful. Assign one writer per file and serialize clock edits. Keep creative decisions with the lead.

1. **Director** — Start a new project with `python "$STUDIO" init shot --brief "short production brief"`. Read `studio.json`. Write the concept, stack, exclusions, framing and poses to `brief.md`. Set dimensions, frame rate, duration and beats in `timing.json`. Replace the sample with the requested content. The scaffold alone is a test scene.
2. **[Animator](assets/roles/animator.md)** — Block a pose per beat. Render and inspect the weakest still at thumbnail size before refining timing. Include contacts, apexes and changes of direction where useful.
3. **[3D artist](assets/roles/artist.md)** — When needed, build geometry or load an authorized model. For a mixed scene inspect the background with `stills --plate` before running `plate`.
4. **[Camera and light](assets/roles/camera.md)** — Compare lighting at a fixed pose when the look is open. Measure framing at the extremes. Refine anticipation, motion and settling.
5. **[Sound](assets/roles/sound.md)** — Respect silence. For requested audio, align an authorized mix or Sound plugin output to the clock. Record isolated impact targets. A supplied `--audio` mix replaces native sound from time zero.
6. **[Editor](assets/roles/editor.md)** — Capture full-composition stills, then a draft with the selected renderer. Check the exact MP4 after each export. Use `--sub` and `--shutter` only for Canvas, Three.js and background passes.
7. **[Reviewer](assets/roles/reviewer.md)** — Review draft and final against the brief before reading implementation. Prioritize up to three visible problems with times, measurements and owners. Distinguish self-review from independent review.

## Shared timing and delivery

Use positive even dimensions, integer fps and a whole frame count. Default finished landscape films to 1920 × 1080 at 60 fps unless another format suits the brief. Sort events by seconds. Make every seek reproducible. Use seeded variation, analytic motion or precomputed simulation. For a loop match pose, velocity, light and camera at the boundary. Omit the duplicate endpoint. For a linear film disable looping and replace cyclic motion with a designed ending.

Deliver editable sources, lockfiles for Node projects, the requested export, a representative still or sheet and measured results. Exclude dependencies and private material. Explain deliberate holds, failed checks and missing audio. Report a draft when unresolved problems affect delivery.

Inspired by [wood's motion design guide](https://x.com/woodxbt/status/2135151437453631831). The included workflows and scenes are independent implementations.
