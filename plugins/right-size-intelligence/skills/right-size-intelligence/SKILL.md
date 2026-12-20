---
name: right-size-intelligence
description: Use when choosing a model, effort or thinking level for a task, feature or subagent; when an LLM or API bill has to come down; when deciding whether to build a model router, fine-tune or distil a small model, self-host, or combine several models; when a new model ships and the question is whether to switch; when a cheaper model was adopted and quality or correction work seems worse; when an agent setup runs everything on the top model at max effort or burns through its usage limit; or when asked what a task costs per result. Also use before delegating work to subagents whose model you get to pick. Based on Satya Nadella's essay "The Two Frontiers of Intelligence", corrected against benchmarks and research.
metadata:
  source: https://snscratchpad.com/posts/two-frontiers-of-intelligence/
  source_title: Satya Nadella, The Two Frontiers of Intelligence, 6 Dec 2026
---

# Right-size intelligence

This skill turns the usable part of Satya Nadella's essay *The Two Frontiers of Intelligence* into steps an agent can follow, and corrects it where benchmarks disagree. The wording is a summary, not a copy of the essay. The evidence behind each rule is in `references/evidence.md`.

The argument in four sentences. The question for a task is not how capable a model you can point at it, but how much capability the result pays for. So the number to manage is what one good result costs all in: model and tool spend, the human time spent checking and fixing, and the cost of the results that come out wrong, measured on your own cases. Research supports that and corrects three things the essay says: routers that guess difficulty up front give up quality and often do no better than one well-chosen model, "the models are already capable enough" holds for short single-step tasks and fails for long end-to-end work, and mixing different models is not what makes multi-model systems good. What lasts is the test set, the logged runs and the context you feed the model, because they let you decide again in an hour when a model or a price changes; the routing and orchestration built on top gets thrown away.

## Rules

1. **Count good results, not tokens.** Cost per good result = (model and tool spend + human review and correction time + what the failures cost) ÷ results that pass the check. Show the arithmetic, with the user's numbers or assumptions you label.
2. **Size the saving before working for it.** The most anyone can save is today's spend on that task. Compare that with the cost of the work, in the same currency, before proposing the work.
3. **The answer can be a bigger model.** When one wrong result costs more than the price gap between two models, the cheaper model is the expensive one. Check it: extra model cost per item against failures avoided × cost of a failure.
4. **Make it work on the most capable setup first, then step down.** Until something passes, you can't tell "too hard for the small model" from "badly specified". The strong setup also produces the logged runs the test set is built from.
5. **Test on your own cases, and run each case more than once.** A model that passes 75% of single runs passes all of three runs only 42% of the time. A public benchmark score, or a score on the benchmark a model was tuned on, does not carry over.
6. **Move up on a failed check, never on a guess.** Start cheap, check the result, go up one level when the check fails. Where no cheap check exists and a wrong result is costly or silent, stay on the stronger model.
7. **Keep the tests, expect to bin the plumbing.** Re-run the test when a model ships, a price changes, the inputs shift or corrections rise. On each new model, try removing a workaround.
8. **Recommend, don't switch.** Changing a production model, paying for training or hosting, and anything customers see stay with the owner.
9. **Say what you assumed.** Prices, volumes, what is logged, which tools are in use: list the assumptions that move the answer near the top, in a few short lines.
10. **Write for someone who never read the essay.** Terms like cascade, router, frontier and pass rate over k runs are tools for you. Say "start on the cheap model and move up only when a check fails" instead of "cascade". The reader sees advice, never its source: when the scoring script would help, write "I can score the runs for you" and leave out this skill, its files and its steps.

## What were you handed?

| Input | Moves |
|---|---|
| "Which model or effort level for X?" | Stakes floor → Step-down order, stop at the first step that passes |
| "The bill is too high" / "cut it by N%" | Cost of one good result → Size the saving → Step-down order → Test |
| "Should we build a router / fine-tune / self-host / use several models?" | Size the saving → Step-down order (it is a late step; try the earlier ones first) |
| "A new model is out, should we switch?" | When a model ships |
| "We moved to a cheaper model and something feels off" | Cost of one good result, with human time → Test, split by type → rule 3 |
| Setting models for an agent's own subagents, or "set up my agents" | Delegation defaults |
| Results in hand (logs, a spreadsheet of runs) | Test → `scripts/frontier.py` |

If the input is too thin to work with (no task, no volume, no idea what a wrong result costs), ask for the one missing thing in a single line, then stop.

## Moves

### Cost of one good result

Name the result someone would pay for, not the step: "invoices paid correctly", not "fields extracted". Then fill in four numbers, asking for or assuming what is missing:

- model and tool spend on this task per month, and how many results that buys
- share of results a person checks or fixes, and minutes each
- share that are wrong and slip through, and what one costs (a refund, a denied claim, a bug in production)
- share that pass

Count the wrong results nobody caught separately from the ones people fixed. A fixed one costs minutes. An uncaught one costs the full damage, and people accept a plausible wrong suggestion more often than they notice it.

When a number is missing, put in a guess, label it as a guess, and carry the sum through to a cost per good result. The reader then sees how big each part is. Say which number to pull to replace each guess.

Worked example: 12,000 call summaries a month for $1,900 is $0.16 each in model spend. Supervisors rewrite 8% at 3 minutes each; at $30 an hour that adds $0.12 per summary across all of them. So people already cost almost as much as the model, and a cheaper model that doubles the rewrites loses money.

### Size the saving

- **Ceiling**: today's monthly spend on the task. Nothing saves more than that.
- **Bill after the change**: price the whole new setup, not only the cheap share. Sending the hard share to a pricier model can cancel the saving or raise the bill.
- **Payback**: one-off cost of the change ÷ monthly saving. Include upkeep: a router, a tuned model or a self-hosted one needs retraining and someone on call.
- **Where it would pay**: when a change doesn't pay at today's volume, name the monthly spend or volume at which it would.
- **Work budget**: six months of the monthly saving is the most a change may cost to build and keep running. State it in money and in working days, and rule out whatever costs more. Six months, because the price of a fixed level of capability has been falling around tenfold a year, so a slower payback gets overtaken by a cheaper model doing the same job.
- A day of engineering costs more than a year of saving on a $60 a month bill. Say so, and offer only the changes that cost nothing.

### Stakes floor

Two questions set the least capable setup worth trying: what does a wrong result cost, and would a cheap check catch it before it does damage?

| | A cheap check catches it | Nothing catches it |
|---|---|---|
| **Cheap to be wrong** | Smallest model that passes. No review. | Small model; a person audits a sample. |
| **Costly to be wrong** | Cheap model first, check every result, move up on failure. | Most capable model plus human review. Don't cut cost here. |

A cheap check is one that runs in code or costs far less than the task: tests pass, totals add up, the output matches a schema, the value exists in a lookup table. A second model's opinion is a weak check; use it only after measuring how often it is wrong.

### Step-down order

Take these in order and stop at the first one that meets the target. Each needs the test (next move) to pass before it ships.

1. **Take the model out of the fixed part.** Arithmetic, lookups, validation, formatting and templates for repeat inputs belong in code.
2. **Change settings, not models.** Lower the effort or thinking level; use batch pricing where nobody waits for the answer; cache the shared part of the prompt; send less context; cut round trips.
3. **A smaller model for the whole task.**
4. **Cheap model first, check, move up on failure.** This is the form of routing that holds up in measurements.
5. **A router that guesses difficulty up front.** Only at large volume, trained on your own traffic, and compared against the best single model, not against random routing.
6. **Fine-tune or distil a small model.** Only for a stable task at high volume, with a few thousand corrected examples and payback inside six months. Keep a set of fresh production cases the tuning never saw.
7. **Several models working together.** Only if it beats "the best single model, run twice" on your test.

Then ask what the lower price makes worth doing that wasn't before: checking every item instead of a sample, running a second pass, covering the rare cases. Name one or two.

### Test

- **Cases**: 30 to 50 real ones to start, including the ugly ones and past failures. Labels must be made without seeing the model's answer, or they flatter whichever model produced it.
- **Check**: pass or fail on the result, not on how the model got there.
- **Bar first**: write the pass bar down before looking at any result.
- **Repeats**: each case at least 3 times per setup.
- **Split**: report by type of input. An average can hold while rare or high-value cases get worse.
- **Read the failures** before trusting the score. Broken checks move scores more than model changes do.
- **Afterwards**: for risky changes, run the new setup alongside the old one without using its output first. Then watch the correction rate and the share of results that fail the check.

To score results, write one row per run to a CSV (`config,case_id,run,passed,cost_usd,review_min`) and run:

```bash
python3 scripts/frontier.py results.csv --error-cost 4 --review-rate 30 \
  --baseline top-high --monthly-volume 40000 --build-cost "small+checks=6000"
```

It prints, per setup: pass rate with its sampling noise, share of cases that passed every run, cost per good result, change against today, monthly cost and months to pay back. A gap smaller than the noise it prints is not a difference yet (at 50 cases the noise is about ±13 points). `assets/results-example.csv` shows the format.

### Delegation defaults

For an agent picking models for its own subagents, and for setting up a team of agents. Set these once in the agent definitions so nobody chooses per job.

| Job | Start on | Why |
|---|---|---|
| Search, lookup, listing files | Smallest model, low effort | A wrong answer is obvious and cheap to rerun |
| Summaries, extraction, checking facts against a source | Small or mid model, low effort | Bounded reading; spot-check a few |
| Writing tests, mechanical refactors | Mid model, medium effort | The test run and type checker do the checking |
| Cross-cutting changes, design decisions, security review, anything irreversible | Most capable model, high effort | A miss is silent and costly |

- **Show where the setting lives**, and flag any setting name you are not sure of.
- **Maximum effort is not a default.** More effort does not reliably buy accuracy, and on easy tasks it multiplies the cost. Raise it for one named hard problem.
- **Rerun one level up when a check fails**, and write down which job type failed at which level.
- **Adjust from the record.** After a week or two, move the defaults that the log shows are wrong. The table above is a starting guess.
- **Switch models between jobs, not inside a running conversation.** A switch throws away the cached context and changes behaviour mid-task.

### When a model ships

1. Re-run the test on the new model at its default and at a lower effort level.
2. Compare cost per good result. Ignore the launch benchmarks.
3. If today's setup already passes every repeated run, a better model buys nothing for this task. Switch only if the new one is cheaper per good result.
4. Remove one workaround (a retry loop, a split step, a prompt patch, a router) and keep it out if the test still passes.
5. Retry what failed before. Tasks that were too hard last time are where a new model pays.

## What measurements show

Use these to set expectations, and cite the number when someone quotes the claim. Sources and conditions are in `references/evidence.md`.

| Claim you will hear | What was measured |
|---|---|
| "A router picks the right model for you" | Routers trade quality for cost; they don't give both. In one independent benchmark the best low-cost router scored 68% against 74% for a top model used directly, at about a twenty-sixth of the cost. In another, several routers, commercial ones included, did not reliably beat simply using the best single model. |
| "Start cheap, move up on failure" | Matched or beat always-maximum effort in a 2026 study. An older coding test got 85% for $0.27 against 90% for $1.93: most of the quality for a seventh of the cost, and a real gap. |
| "More thinking is more accurate" | In 21 of 36 comparisons, higher effort gave equal or lower accuracy. On easy tasks top effort cost up to 42 times the lowest. |
| "Combine models to beat any one of them" | Running the best model several times scored 65.7 against 59.1 for a mix of different models. Splitting work into roles helps; variety of models is not the reason. |
| "The models are good enough for office work" | True for short, well-specified tasks. On long end-to-end jobs the best agents still finish under half, and full completion sits far below partial credit (49% against 82% on one benchmark). |
| "A tuned small model matches the big one" | Often true on narrow tasks tested on similar data. Evidence on how they hold up as inputs drift is thin, so keep fresh held-out cases. |
| "It passed the benchmark" | One agent benchmark score moved from 42% to 95% after its checks were fixed. Read failures before believing a number in either direction. |
| "Tokens keep getting cheaper, so results do too" | The price of a fixed level of capability falls five to ten times a year or more. The cost of running the newest models has risen 3 to 18 times a year, and one coding task used up to 30 times more tokens on one run than on another. Budget per result, over repeated runs. |

## Output

Lead with a short, direct answer. Size the rest to the question: a single model choice gets a few lines per part; a bill or a migration gets the full set. Use these parts, in this order, with plain headings. Leave a part out only when the input gives it nothing to say. Write it as your own advice in the first person ("I'd rule out a router because..."); the headings below are the only wording from this page that appears in it.

1. **Short answer**: what to do, in two or three sentences.
2. **What I assumed**: the assumptions that move the answer.
3. **What one good result costs today**: the sum carried through to one figure, including people's time and the cost of wrong results, with each guess labelled and the number to pull to replace it.
4. **What the saving is worth**: the ceiling in money, the bill after the change, the work budget in money and days, and the volume at which a bigger change would start to pay.
5. **What to change, in order**: steps from the step-down order, each with the check that guards it. Say which steps you are ruling out and why. Then the other direction, in its own line: whether a more capable setup, for everything or only for the results that fail a check, would cost less per good result, and the comparison that decides it (rule 3).
6. **How to test it**: real cases with answers written without seeing the model's output, the pass bar written down first, three runs per case, results split by type.
7. **What to watch, and when to test again**: the signals after the change, what you will change when one moves, and the events that trigger a re-run.
8. **First step**: one thing to do today. If you can do it yourself and are allowed to, start.

When the work budget is under a day of work, the whole answer is short: the arithmetic, the changes that cost nothing, where the effort would pay more (usually the quality of the results, measured by what happened afterwards), the volume at which to look again, and one next step. Parts 6 and 7 are left out. If the reader asked for something the budget rules out, say so and offer in one line to build it anyway.

When the input is an agent setup, part 5 is the delegation table followed by one filled-in agent definition as a code block, with the model and effort set. Write it for the reader's tool; if they didn't name one, use the tool you are running in and say so.

## Example

Input: "We summarise every support call with the top model. 12k calls a month, about $1,900. Worth moving to a smaller model?"

- **Short answer**: probably, but people's rewrite time costs nearly as much as the model, so the test has to count rewrites. Change the settings first.
- **Assumed**: summaries aren't needed live; supervisors rewrite about 8% at 3 minutes each; $30 an hour.
- **Cost today**: $0.16 model + $0.12 review per summary. Guessing that 1 summary in 100 drops a promise made to the customer and that one costs $20 to put right adds $0.20. That is $0.48 per good summary, and the dropped promises are the biggest part. Replace the guess with the complaint count from the ticket system.
- **Saving**: $1,900 a month at most; a smaller model might take $1,500 of it. Work budget: about $9,000, or two weeks of one engineer. Enough for a test set and a check, not for a tuned model.
- **Change, in order**: batch pricing and a lower effort level (no new model); then the smaller model for all calls; then smaller first with a check that every date, amount and promise in the transcript appears in the summary, moving up when it fails. Ruled out: a router and fine-tuning, which can't pay back at this bill; they would start to at around ten times the volume.
- **Other direction**: a smaller model saves at most about $0.14 a summary. If it drops a promise in 5 more calls per hundred, a dropped promise only has to cost $3 for the top model to be the cheaper one. Keep the top model for calls that fail the check.
- **Test**: 40 past calls with supervisor-written lists of what the summary must contain; bar is "no promise missed, rewrite rate no higher than today"; 3 runs each; split by call length.
- **Watch**: weekly rewrite rate and failed-check share. Test again when a model ships or the price changes.
- **First step**: pull last month's rewrite count from the ticket system.
