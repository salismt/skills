# salismt/skills

12 plugins containing 17 skills. Install a plugin in Codex or Claude Code, or pick individual skills for any agent that reads [Agent Skills](https://agentskills.io/).

## Codex

Add `salismt/skills` in the plugin directory and select **Salis Skills**. From the CLI, try one plugin with

```sh
codex plugin marketplace add salismt/skills
codex plugin list --marketplace salismt-skills --available --json
codex plugin add ambition-ladder@salismt-skills
```

If you already added this repository and only see Agent Pace, run `codex plugin marketplace upgrade salismt-skills` and reopen the plugin directory.

## Individual skills

```sh
npx skills add salismt/skills --list
npx skills add salismt/skills --skill ambition-ladder
```

Choose your agent in the installer, or copy a complete `plugins/<plugin>/skills/<skill>/` directory to its skill search path. Agent Pace includes `pace`, `claims` and `comprehension-gate`. DefnaFix includes `android-incident-triage`, `malware-static-analysis`, `evidence-handoff` and `passive-threat-intel`.

Each host supplies its own tools and permissions. For example, YouTube Slide Summary uses ego-browser, Python, Pillow and a signed-in Google account. Multi-Agent Debate needs independent sessions for its full protocol.

## Claude Code

```
/plugin marketplace add salismt/skills
/plugin install ambition-ladder@salismt-skills
```

## What's here

| Plugin | What it does | Repository |
|---|---|---|
| `motion-design-studio` | The v2 director picks HyperFrames with GSAP, Three.js, Remotion or Canvas from the brief. It can combine a reusable 3D shot with titles or personalized variants and checks the exported MP4. [Renderer setup](https://github.com/salismt/motion-design-studio#prerequisites) | [salismt/motion-design-studio](https://github.com/salismt/motion-design-studio) |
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

The portable Agent Pace skills include the Python checker and setup template. They run on request. Automatic enforcement requires [host-specific hooks](https://github.com/salismt/agent-pace). The original Claude plugin includes hooks.

## Updating the catalog

Claude Code uses upstream repositories listed in `.claude-plugin/marketplace.json`. Codex uses `.agents/plugins/marketplace.json` and the same packaged skill folders as the standalone installer.

To update a package, review the upstream commit and set its full SHA in `sources.json`. For a new plugin, also add its Claude entry and GitHub homepage. With Python 3.10+ and Git, run `python3 scripts/build.py build` into a fresh directory. Compare and replace the generated `plugins/` and `.agents/plugins/marketplace.json` together, including hidden files. Run `python3 scripts/check.py` with the Codex CLI installed. Upstream evaluation fixtures stay in their source repositories.

## License

MIT. Each packaged plugin includes its upstream license.
