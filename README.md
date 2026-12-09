# salismt/skills

My agent skills and plugins in one place. Each one lives in its own repository, so you can read, fork or star it on its own. This repository is a Claude Code plugin marketplace that points at all of them.

## Install

Claude Code:

```
/plugin marketplace add salismt/skills
/plugin install <name>@salismt-skills
```

Other agents (Codex, Cursor, OpenCode, Amp and [others](https://github.com/vercel-labs/skills#supported-agents)): install any repository below with `npx skills add salismt/<repo>`. You can also copy its `skills/<name>/` folder into your agent's skills folder.

## What's here

| Plugin | What it does | Repository |
|---|---|---|
| `cinematic-explainer` | Turns any content into a short cinematic explainer film, with ray-marched 3D places, captions, narration and sound, as one HTML page and an MP4. It starts by asking for the theme, audience, key message, duration, voice and references. | [salismt/cinematic-explainer](https://github.com/salismt/cinematic-explainer) |
| `multi-agent-debate` | For high-stakes, contested decisions. Opposed personas debate as parallel subagents, a judge who must cite evidence decides, and a chain-of-verification pass checks the claims the verdict rests on. | [salismt/multi-agent-debate](https://github.com/salismt/multi-agent-debate) |
| `ambition-ladder` | Rethinks a plan, estimate, roadmap or backlog for a world where agents make building 10 to 100 times cheaper, then names the checks each step needs first: verify the work, decide what ships, kill what doesn't. Based on Addy Osmani's essay *Your Ambition is your Agent's Bottleneck*. | [salismt/ambition-ladder](https://github.com/salismt/ambition-ladder) |
| `youtube-slide-summary` | Turns a YouTube talk with slides into a slide-by-slide summary in Google Docs, with a real screenshot of every slide, clickable timestamps, numbers read off the slides and claims checked against the transcript. Needs [ego lite](https://lite.ego.app/). | [salismt/youtube-slide-summary](https://github.com/salismt/youtube-slide-summary) |
| `agent-pace` | Lets coding agents run and interrupts only when one breaks a promise you made. It has a claims ledger, a cap on reply length and a comprehension gate. | [salismt/agent-pace](https://github.com/salismt/agent-pace) |
| `prd-to-prototype` | Turns a web PRD into a clickable prototype of the existing app, with a stateful mock backend and Playwright acceptance evidence. | [salismt/prd-to-prototype](https://github.com/salismt/prd-to-prototype) |
| `defnafix-skills` | Defensive incident response for Android banking-fraud cases: read-only device triage, static malware analysis, evidence packaging and passive threat intelligence. | [salismt/defnafix-skills](https://github.com/salismt/defnafix-skills) |
| `viral-hooks` | Writes the opening hook of a TikTok, Reels or Shorts video (spoken line, on-screen text, first frame) from the ten formats that broke out most in Volume's December 2026 library, then tests each against your account's usual reach. It never puts a number or claim in a hook that you didn't give it. | [salismt/viral-hooks](https://github.com/salismt/viral-hooks) |
| `map-story` | Turns a voiceover into a collage-style map explainer video drawn entirely in code: an engraved paper map, a flying camera, halftone cut-outs, one accent colour and ransom-note letters. It asks the format questions first, then renders 16:9, 9:16, 1:1 and 4:5 versions, checking each one's layout against the platform safe areas. | [salismt/map-story](https://github.com/salismt/map-story) |
| `right-size-intelligence` | Decides how much model a task is worth: which model, which effort level, whether to build a router or fine-tune, or whether to use no model at all. It judges each option by the measured cost of one good result on your own cases, and includes a script that computes it. Based on Satya Nadella's essay *The Two Frontiers of Intelligence*, corrected against benchmarks and research. | [salismt/right-size-intelligence](https://github.com/salismt/right-size-intelligence) |
| `factory-techniques` | Turns agent rules into checks your codebase owns. When an agent repeats a mistake, it picks the most deterministic fix (a type, lint or architecture rule, codemod, property or mutation test, formal model, runtime invariant or CI gate), proves the check fails on the bad code and wires it into CI. It can also audit how well a repo polices itself, or teach one technique on your own code. | [salismt/factory-techniques](https://github.com/salismt/factory-techniques) |

`agent-pace` installs hooks that run a Python script before edits and shell commands. In a project without `pace.toml` the script does nothing. Read [its README](https://github.com/salismt/agent-pace) before you install it.

## How this repository works

`.claude-plugin/marketplace.json` lists each plugin with a pointer to its source repository. Installing a plugin pulls it from that repository's default branch, so a fix there reaches you on your next plugin update. To add a skill, put it in its own repository under `skills/<name>/SKILL.md`, then add one entry here.

## License

MIT. Each repository carries its own licence.
