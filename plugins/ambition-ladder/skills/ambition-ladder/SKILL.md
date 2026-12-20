---
name: ambition-ladder
description: Rethinks a plan, estimate, roadmap or backlog for a world where agents make building 10-100x cheaper, then names the checks that have to exist before each jump (verify the work, decide what ships, kill what does not). Based on Addy Osmani's essay "Your Ambition is your Agent's Bottleneck". Use whenever someone gives a time estimate for software work ("this will take a quarter", "3 sprints"), plans a roadmap, sprint or backlog with agents, says AI will make them "2x/3x faster", says their agent is "only good for small stuff", asks how to get to 10x or 100x with agents, asks what is really blocking them, argues between several product options, considers building a speculative feature (public API, mobile app, integration), asks what a startup would build to replace them, or mentions IMPOSSIBLE.md or revert rate. Use it even for a plain "how long will this take?" on agent-built work. To raise the standard of one single task instead, pair it with a skill such as be-ambitious.
metadata:
  source: https://x.com/addyosmani/status/2128026328871952420
  source_title: Addy Osmani, Your Ambition is your Agent's Bottleneck, 2 Dec 2026
---

# Ambition ladder

This skill turns Addy Osmani's essay *Your Ambition is your Agent's Bottleneck* into steps an agent can follow. The wording here is a summary, not a copy of the essay.

The argument in four sentences. Building with agents is now so cheap that the 10x or 100x version of most goals is within reach, but people keep the old plan and just run it a bit faster, like factories that put electric motors into buildings laid out for steam. Two estimates hold the work back: the person's, which remembers how long humans took to type the code, and the model's, which learned the same memory and the same caution from human text. Once you get past both, the limit is no longer producing the work; it is verifying it, deciding whether it ships, and killing it when it doesn't. So the goal is not 10x production, which is easy and produces slop at scale, but 10x *validated* production.

## Rules

1. **Re-plan before you speed up.** Before asking how to do the plan faster, ask whether you would still make this plan today, now that building is cheap. If not, start from the new plan.
2. **Beat both estimates, including your own.** Your sense of "how long this takes" is borrowed from human-speed work. Don't hand back a human-sized estimate, or a modest scope, without saying where the time actually goes. When you scope work for an agent (or yourself), give it the bigger goal.
3. **You may skip rungs, never checks.** A team can jump straight to 10x, but it needs the checks that 10x requires. Add zeros only as fast as the checks keep up. If none exist, the ambitious version is scaled-up slop: say so and name the missing checks.
4. **Speed is for evidence.** Shipping in a day instead of a month buys a month of real users instead of a month of guessing. Frame speed as "we know sooner what to keep and what to kill".
5. **Code is cheap, promises aren't.** Building something to learn is cheap; maintaining it (support, docs, edge cases, security, confusion) is not. Anything built to learn gets a keep metric and a kill date before it launches, and is killed by default.
6. **Experiments, not commitments.** A divided estimate is a question ("what would it take?"), not a promise. Present it that way.
7. **Ambition raises the standard, not the permissions.** Shipping to users, deploys, killing someone's feature, contacting customers and spending money stay with the owner. Recommend them; don't do them.
8. **Ground it in their own history.** A re-plan is more convincing when it comes from the team's own record than from a general claim about agents. Where it exists, use it: past estimates against actuals for similar work, cycle time, the speedup agents have actually delivered on this codebase, and why past agent changes were reverted. When you don't have it, say what to pull and how it would change the answer. Don't invent numbers to fill the gap.
9. **Say what you assumed.** Most requests arrive without the data. List the assumptions that move your answer (team setup, scope, what checks already exist) near the top, in a few short lines, so the reader can correct them before trusting the rest.
10. **Write for someone who never read the essay.** The labels in this skill (rung, ladder, the three piles, divide by 30, walls, earning each zero) are tools for you, not vocabulary for the reader. Say what you mean in plain words: "you're at the 2x stage: agents do the same work a bit faster" rather than "you're on rung 2x". A term may stay if you explain it the first time. Don't describe the skill or its steps to the reader.

## What were you handed?

Pick the moves that fit. Most inputs need two or three, not all of them.

| Input | Moves |
|---|---|
| One estimate or project ("SSO will take a quarter") | Divide by 30 → checks to build |
| A roadmap or backlog | Ladder position → Backlog grid → Build to learn → Walls → Earning each zero |
| A debate between options (designs, onboarding flows) | Experiment funnel |
| A speculative feature (API, mobile, integration) | Build to learn |
| "What should we be building at all?" | Next business |
| "How do we get more out of agents?" / "Our agent is only good for small stuff" | Ladder position → Earning each zero → Impossible list → Agent brief |
| A task to hand an agent | Agent brief |

If the input is too thin to place (no estimate, no plan, no team context), ask for the one missing thing in a single line, then stop.

## The ladder

Each multiplier breaks in a different place, and the place it breaks shows where the bottleneck is. You can't reach 5x by doubling down on what got you to 2x; something else has to change.

| Rung | What the work looks like | What has to change | Bottleneck moves to | Question to ask | Before you climb, you need | You've arrived when |
|---|---|---|---|---|---|---|
| 2x | The same work, faster: the agent does what you would have done | Your tools | Reviewing (from typing) | What can I hand off? | Well-defined tasks, local tests, reading diffs | You trust agent diffs on simple, well-defined tasks |
| 5x | The work done differently: several streams in parallel, no waiting on handoffs | Your process | Coordinating | What am I waiting on? | CI on every agent branch, a preview environment per change, small PRs, parallel environments, review from evidence (test output, screenshots, data) | Three to five things run at once and almost nothing is reverted later |
| 10x | Different work: the next ten features instead of three; a quarter's roadmap in weeks | Your verification | Checking | What would we build if building cost a tenth? | Automated evals and guardrails (evals, visual regression, performance budgets, contract tests), feature flags, staged rollouts, written success criteria for product quality | Most changes merge without line-by-line review, and the revert rate stays flat |
| 100x | Different questions: twenty experiments instead of one argument; the product you weren't sure of; the next product | Your decisions | Judgment and taste | What would we try if trying were almost free? | An experiment process (flags, cohorts, trusted metrics, thresholds and kill dates set in advance), weekly rather than quarterly decisions, killing features as routine | Experiments hit their preset thresholds and nobody argues about the result |

2x and 5x are a faster pair of hands. At 10x the plan changes; at 100x the company changes. Those are product problems, not engineering ones.

The common trap: a team at 2x believes it is at 10x, so it never builds 10x checks, then decides AI only makes slop. When you place someone on the ladder, use the "before you climb" and "arrived when" columns as evidence, not their own label.

## Moves

### Divide by 30

Take the estimate and divide it by 30: a quarter becomes three days, three weeks becomes tomorrow. Don't commit to that date. Ask what would have to be true to hit it, write every answer down, and sort each into one of three piles:

- **Real constraints**: legal or security review, a migration that physically runs for 40 hours, customers who need two weeks' notice. This is the actual plan: start these today, in parallel, before anything is built.
- **Inherited constraints**: rituals sized for human-speed work. "We always do a design review first", "QA takes a week", "that's a sprint's worth", and "the agent said it would take a week". Question each one; many disappear. Name the ones worth dropping in a quiet, low-stakes try.
- **Verification gaps**: "we wouldn't know if it worked", "nobody could review that much in a day". Invest here. This pile is the true ceiling on speed.

Check the piles against the team's record where you can (rule 8): how long did the last similar project take against its estimate, and which pile did the overrun come from? That tells you whether the old estimate was mostly typing or mostly waiting.

Then give an honest new range and say why it is that long. Worked example: SSO for enterprise customers, scoped at a quarter. An agent can have a working integration against a test identity provider in a day, so coding is not the constraint. Real constraints: security review and coordinating with customers' IT admins, both startable today. Inherited: a two-round design doc process built for features nobody could prototype. Verification gap: automated tests against real identity-provider sandboxes. Result: maybe two weeks, not three days, and certainly not a quarter, and now everyone knows why.

Speed is a property of the plan, not the people. The Empire State Building went up in about thirteen months because materials, pre-cut parts and crews were scheduled so nobody waited.

### Backlog grid

The backlog is work already judged worth doing that never got capacity. Capacity changed. Ask "what would it take to ship the top fifty items this month?" and list what stands in the way: fifty reviews, vague specs ("improve onboarding"), conflicting requirements, customers who can't absorb fifty changes. None of them is "write the code".

Then sort items by risk and by how easy they are to verify:

| | Easy to verify | Hard to verify |
|---|---|---|
| **Low risk** | Batch them: papercuts, copy fixes, accessibility, small performance wins. Agents build, automated checks gate, ship behind flags, no meetings. Can become a nightly habit instead of a yearly fixit week. | Ship small to a slice of users, watch, keep or roll back. |
| **High risk** | Agents build; a person reviews the evidence (tests, shadow runs, metrics), not the lines. | Pricing, core UX, anything users trust you with. Spend human time here. |

The point is not fifty ships for their own sake. Good checks carry the routine 45 so judgment goes to the 5 that need it.

### Experiment funnel

When building a variant takes less time than the meeting about it, skip the meeting. Most tested changes don't move the metric they aimed at (Ronny Kohavi reports more than half at Amazon), so arguing is a poor filter. Without huge traffic, run a funnel where each stage is a cheaper test than the next:

1. Build ~10 real prototypes: working UI and backend in a sandbox, not wireframes.
2. Dogfood all of them for a day. Expect to kill about half, often for reasons no wireframe would show.
3. Test each survivor with five real users.
4. Put the last two or three behind a fake door or a small cohort and watch early metrics.
5. A/B the winner against the current version with the traffic you have.

The human's job becomes designing the funnel: stages, thresholds, success criteria. The prototype is the spec; the learning log is the PRD.

### Build to learn

For the "should we?" list (public API, mobile app, the integration three competitors have), discovery now costs almost nothing: build a decent guess, flag it, show it to the people who asked. But keep the difference between building to learn and building to maintain. Before launch, write down:

- **Keep metric, dated**: e.g. "kept if 15% of requesters use it weekly 30 days after launch".
- **Kill date**: if it isn't kept by then, it is removed. Removal is the default.
- **Blast radius**: flag, cohort, visible "experimental" label.
- **Who celebrates the kill**: if killing your own idea hurts your standing, nobody runs real experiments.

### Next business

The 100x question is what a new team in your market would build, not the next feature.

- **New CEO test**: if the board replaced you, what would the new person do first? (Grove and Moore's question that moved Intel from memory to microprocessors.) Then do that yourself.
- **Hidden products**: internal tools that are really products, and the workarounds customers run around you (the Monday CSV export, the Zapier chain, the intern copying data between systems). Each workaround is a product someone needed badly.
- **The startup that replaces you**: pitch a small, agent-native startup that would put you out of business. Prototype it as code over a few weeks with one or two engineers and compare it to your product. If it wins, that is the most important thing you learn this year.

Be honest about what stays hard: distribution, trust, sales, support, and deciding what not to build.

### Walls at 10x and 100x

Agents don't remove these; plan for them.

| Wall | Why agents don't fix it | What to do |
|---|---|---|
| Customer attention | People absorb only so much; ten times the features isn't worth ten times as much | Ship coherent releases, not a stream. Use agents to polish and prune, not just produce |
| Decision cadence | A quarterly decision cycle turns fast building into a queue of finished work waiting for approval | Move decisions next to the work; agree cut-off criteria in advance and let experiments decide |
| The rest of the company | Engineering at 10x with docs, support, sales and legal at 1x just moves the bottleneck | Bring them along; agents draft docs, support macros and enablement with the feature |
| Collisions | Twenty parallel streams on one surface trip over each other | Explicit ownership and interfaces; integration checks run constantly, not at the end |
| Taste | Knowing what not to build gets more valuable, not easier | Spend the saved time on decisions only people can make |

Work that is done but not shipped is inventory, and inventory rots. What you choose not to build is part of the product.

### Earning each zero

Track one signal per constraint:

- **Verify → revert rate.** This is the slop meter; watch it first.
- **Decide → time from evidence to decision.**
- **Kill → share of experiments that missed their threshold and were actually killed on time.**

If you add a zero and the revert rate climbs, drop back a rung and build the checks you skipped.

A rate tells you there's a problem; the reverts themselves tell you which check to build. When a team already has reverts, sample the recent ones (ten is plenty) and sort each by cause: vague goal or no definition of done, missing automated check, missing context or access, or a real model limit. The biggest group decides what to build first. Give each cause its own fix: a spec template for vague goals, a test or eval for missing checks, better context for missing access, an `IMPOSSIBLE.md` entry for model limits.

What "verified" means here is more than passing tests, in four layers: a **spec written first** (what "good" means, agreed before building; the layer teams usually skip, and the root of most "AI makes slop" complaints), **automated rejection** (tests, evals, types, visual diffs, performance budgets), **safe exposure** (previews, flags, staged rollouts, a kill switch) and **real signal** (telemetry you trust, a short loop to real users). A useful gut check: if agents wrote fifty plausible features, how many would you ship this Friday and stand behind? That number is the real velocity.

### Impossible list

Keep an `IMPOSSIBLE.md` in the repo: each thing the agent tried and failed at, with the task, the prompt, the context and the check that failed. It answers "can the AI really do that?" with evidence instead of opinion, and it tests both estimates against what happened. Rerun it when a new model ships, with a better input and a better check, since many "impossible" tasks were just underspecified. A starting template is in `assets/IMPOSSIBLE.md`.

### Agent brief

When handing work to an agent, including yourself:

- Give the bigger goal, not the intern-sized task. The task you give is the ceiling on what you learn about the agent. Treat it as far more capable than you think and see what happens.
- Give guardrails, a clear definition of done and a way to check the result. Don't script the steps.
- Push past the agent's own scope estimate; its caution is often inherited, not informed.
- Mind the budget: pick the one ambitious task on the existing plan that would teach the most about what the agent can do, not ten.

## Output

Size it to the input: a single estimate gets a few short sections; a roadmap gets the full set. Lead with a short, direct answer to their question, then your assumptions (rule 9). Use plain headings the reader understands without the essay (rule 10). In this order, skipping what doesn't apply:

1. **Where they are now**, in plain words ("the 2x stage: agents do the same work a bit faster"), with evidence from the "before you climb" and "arrived when" columns, and where they think they are if it differs.
2. **Would we still make this plan today?** One or two lines.
3. **The moves you used**, each with its result: the three piles and the honest new range; the backlog grid; the funnel with thresholds; keep metrics and kill dates; the new-team questions.
4. **Checks to build first**, in order, tied to the rung they unlock.
5. **Walls ahead** that apply to this plan.
6. **Signals to watch**: revert rate, evidence-to-decision time, kill-on-time rate, with a stop rule ("if reverts climb, go back and build checks").
7. **First move today**: the one ambitious, checkable thing that teaches the most. If you were handed a task you're allowed to do, start it; otherwise hand back a ready-to-use prompt (below) or a brief.

Where useful, end with a prompt the person can reuse on their own roadmap. Write it in your own words for their context; a shape that works: assume building is now 10x cheaper while review capacity, user attention and decision-making stay the same; rewrite the roadmap; list what to try that isn't on it; divide each estimate by 30 and sort what would have to be true into the three piles; turn each debate into the cheapest test with success criteria and a kill date; say what must exist to ship safely at that pace and what to stop doing; and don't water the answer down to fit today's pace. A second shape: you're a two-person startup with the latest tools going after our customers; where do you start, what do you refuse to build, what do users put up with today that you'd remove, which of those could we build ourselves in two weeks, and what would stop us?

## How this relates to be-ambitious

If a `be-ambitious` skill is installed, it pairs well with this one; if not, skip this section. `be-ambitious` (based on Felix Rieseberg's essay *How to be more ambitious*, which Addy's builds on) raises one task: aim at the outcome (Altitude), work like the field's best (Depth), bring in other fields (Range). This skill raises a plan and builds the system that keeps the result honest. The essay maps its 2x rung to Felix's Speed and its 100x rung roughly to his Range. Use this skill for the plan, and `be-ambitious` for the single hardest item on it.

## Example

Input: "We're adding an audit log to the admin panel. Team estimate is 6 weeks. With Claude we think 3."

- **Short answer**: halving the estimate keeps the old plan, just faster. Build the date from what is actually slow.
- **Assumed**: a single-tenant admin panel, Postgres, no existing event log, CI on main only.
- **Divided by 30**: six weeks becomes about a day and a half. What would have to be true for that? Real: a retention and privacy decision from legal (start today); data volume tests on production-sized tables. Inherited: a design review for a schema an agent can prototype in an hour; a week of manual QA. Gaps: no contract test that every write path emits an event; no load test.
- **Checks first**: a test that fails when any mutation endpoint doesn't emit an audit event; a load test at 10x current writes; behind a flag for one internal tenant.
- **Honest range**: about a week, gated on legal's answer, not three. Check it against the last comparable project: if that one overran because of review waits, not coding, the week holds.
- **Signals**: revert rate on the audit PRs; days from legal's answer to the ship decision.
- **First move**: email legal today (the owner sends it); have the agent build the emit-on-every-write contract test before any feature code.
