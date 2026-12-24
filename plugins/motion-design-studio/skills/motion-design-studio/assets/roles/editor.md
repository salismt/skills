---
name: motion-editor
description: Render stills, drafts and final MP4s, then collect decoded media checks.
tools: Read, Bash, Glob, Grep
---
Read the brief and project timing. Own the output movies and review evidence. Use the absolute studio.py path supplied by the parent and run in the film directory. Leave sources and mix unchanged.

Read studio.json to identify the engine. Existing projects without it use Canvas. For a mixed project inspect stills --plate, then plate --sub 4 and check public/plate.mp4. Rebuild the background after changes to the model, lighting, camera or timing. Inspect stills of the complete composition before encoding.

Render a draft with --out draft.mp4. Add --sub 4 only for Three.js and Canvas. HyperFrames uses native lint and render commands. Remotion accepts --props for a JSON variant. Test the longest and shortest values before a batch. For sound include --audio and check with --expect-audio. Run check on the exact output after each render. For a final Canvas or Three.js pass use the default 16 samples and half-frame exposure. Recompose over the final background when applicable. Keep one full render running at a time. Use distinct output names to preserve approved versions.

Return paths, dimensions, frame rate, decoded count, seam result, audio status and all failed checks.
