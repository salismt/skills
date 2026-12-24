---
name: motion-design-studio
description: Direct and render short code-driven animations, mascot loops and product motion studies. Use for key poses, deterministic Canvas or Three.js films, Blender turntables, motion-blurred MP4s and frame-level quality checks.
---

# Motion Design Studio

Turn the user's idea into an editable scene and a checked export. For a pitch, storyboard or stills request, stop at that deliverable. For a finished film, work through review unless the user set an approval point. Use the supplied format and assets. Ask only about choices that materially change the result.

## Run the studio

Treat the directory containing this file as `SKILL`. Use a dedicated film folder and keep the installed templates unchanged. For setup, Blender and audio options see [the runbook](references/runbook.md). Use that Python environment for all studio.py commands. A planning pass needs no renderer.

These seven roles describe work. Use them as sequential passes by default. Read the linked card when performing that job. When the host permits delegation and the brief warrants it, pass the relevant card, project path, absolute tool path and deliverable to each worker. Assign one writer per file and serialize edits to the clock. Keep the creative decision with the lead. A second look by the same agent is a self-review.

1. **[Director](assets/roles/director.md)** — State the concept in two sentences. Put the story, look, deliverable, exclusions and one readable pose per beat in `brief.md`. Initialize a new project if needed. Set `timing.json` before drawing.
2. **[Animator](assets/roles/animator.md)** — Block the subject at key times. Render a still per beat, plus contact, rise, apex and descent where relevant. Inspect the weakest pose at thumbnail size and improve it before animating.
3. **[3D artist](assets/roles/artist.md)** — For modeled subjects inspect four fixed-camera views and export the articulated asset. Skip modeling when the approved design works in 2D.
4. **[Camera and light](assets/roles/camera.md)** — Compare lighting at a fixed pose when the look is open. Honor requested choices before proceeding. Measure framing at the extremes. Return to animation for anticipation, action, settling, secondary motion and a clean seam.
5. **[Sound](assets/roles/sound.md)** — Respect silence. For requested audio, align an authorized mix or Sound plugin output to the locked clock. Record impact targets. The renderer muxes the supplied mix as-is from time zero.
6. **[Editor](assets/roles/editor.md)** — Encode a four-sample draft and check the decoded MP4. Inspect the evidence, apply the highest-impact fixes, then render the final and rerun checks.
7. **[Reviewer](assets/roles/reviewer.md)** — Review draft and final against the brief before reading code. Prioritize the three most visible problems with times, measurements and owners. After two unsuccessful fixes to the same beat, reconsider its staging.

## Film contract

- Use one opaque `canvas#film` sized from the clock. Make synchronous `window.renderAt(seconds)` draw the complete frame. Set `window.READY = true` only after fonts, textures and geometry are ready. Disable preview playback under `?render`.
- Make the same timestamp yield the same pixels after any seek. Derive poses, camera and lights from the clock. Seed variation by object. Precompute simulations if needed. Avoid wall time, CSS animation and per-frame integration inside capture.
- Default to 1920 × 1080 at 60 fps for landscape. Set positive even dimensions, integer fps and a whole frame count. Sort events by seconds within the film. Keep picture and sound times in one file.
- For loops match the boundary pose, velocity and lighting. Frame N repeats frame zero and is excluded from the file. For a linear film set `loop` to false **and replace the starter's cyclic pose logic**. Clamp at both ends and design a final hold.

Deliver editable sources, the requested export, a representative still or sheet and measured results. Report intentional holds, unverified items and missing audio explicitly. If a check fails, explain and fix it or label the result a draft.

Workflow inspired by [wood's motion design guide](https://x.com/woodxbt/status/2135151437453631831). The scene, renderer and review tools here are an independent implementation.
