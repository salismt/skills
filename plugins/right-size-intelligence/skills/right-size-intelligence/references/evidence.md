# Evidence

How the claims in Satya Nadella's essay [The Two Frontiers of Intelligence](https://snscratchpad.com/posts/two-frontiers-of-intelligence/) (6 Dec 2026) hold up against benchmarks and research, and where each rule in `SKILL.md` comes from.

Research was done on 7 Dec 2026. Read this before quoting a number:

- **Opened** means the primary page was fetched and read through a tool that summarises pages. **Snippet** means a search summary only.
- Three figures were re-checked against their pages a second time: the 21 of 36 effort result, the 42 times effort cost, and the 74% against 68% router result. All other numbers were read once.
- Numbers from 2026 sources come from those readings, not from the model's own knowledge. Check the link before using one in anything that matters.

## Verdicts on the essay

| What the essay says | Verdict | Why |
|---|---|---|
| Manage cost per outcome, not capability | **Supported** | Independent work on agent evaluation argues the same: report accuracy and cost together, because accuracy alone rewards needlessly expensive agents. |
| "Decision engines" should pick how much model each request gets | **Supported only under narrow conditions** | Published savings hold when the cheap model is nearly as good, the router is trained on your own traffic, and the comparison is against random routing. Independent 2026 benchmarks find routers give up quality, and several do no better than one well-chosen model. |
| A system of several models beats any single model at lower cost (Copilot Fusion) | **Mixed** | The cited result is a 1-point lead with no error bars, at the top tier only, on an index whose score ignores cost. In research, running the best model several times beat mixing different models. |
| Tasks are saturating; models are already capable enough for office work | **Mixed** | True for short, well-specified tasks. On long end-to-end work the best agents still fail most of the time, and scores are still climbing fast, so capability still pays there. |
| Tune open-weight models to match the frontier model (Unilever) | **Unverifiable case, plausible in general** | Nothing is published about the case: no model, benchmark, cost or held-out result. Small tuned models do match large ones on narrow tasks tested on similar data. |
| Optimise for reliability; write tests on business outcomes | **Supported** | Repeat-run pass rates fall far below single-run rates. Vendor guidance from two labs says the same. |
| "I mostly choose effort level, which will be the next to go" | **Mixed, early** | More effort does not reliably help. Automatic effort selection has research results and no production evidence. |
| A very capable, unaligned model is an insider risk | **Real risk, wrong lever** | Lab tests show capable models misbehaving when given access and a motive. Studies find little link between a model's size and how well it resists attack, so a smaller model is not a safety measure. |
| Cheaper intelligence means more use (Jevons) | **Mixed** | Use and spend rose sharply. The one measured price response is weak: growth came from new capabilities and new uses, not from price cuts. |
| Put your advantage in the system around the model | **Supported for tests, data and context; not for orchestration** | Prompts and harnesses do not carry over between models without re-tuning, and agent builders report rebuilding scaffolding with each model generation. |

## What the essay leaves out

- **The cost of optimising.** Finding the cheapest setup takes engineering time. The essay's own source says search should stop when one more search costs more than it saves; the same applies to the search for a cheaper model. Rule 2.
- **The cost of wrong results and of people fixing them.** A cheaper model that raises the correction rate can cost more overall. Rules 1 and 3.
- **A check comes before routing.** Sending work to a cheaper model is safe only where something catches a bad result. Rule 6.
- **Passing your tuning benchmark is not passing in production.** The Unilever claim is "comparable results on the same benchmark". Rule 5.
- **Prices move under the project.** A six-month distillation project competes with next year's cheaper model. Rule 2.
- **Who is speaking.** Microsoft sells the routing and orchestration layer and licenses its frontier models from others, so "the value is in the system around the model" is also its commercial position. That does not make it wrong; it means the parts worth keeping are the ones independent sources support.

## Sources by rule

### Rule 1: count good results, not tokens

- Kapoor et al., *AI Agents That Matter* (2024). Accuracy-only evaluation produces needlessly complex, costly agents; argues for optimising cost and accuracy together. Opened. <https://arxiv.org/abs/2407.01502>
- Princeton Holistic Agent Leaderboard (HAL), ICLR 2026. 21,730 runs, 9 models, 9 benchmarks. The most expensive model was on the best cost-accuracy trade-off line in 1 of 9 benchmarks. Opened. <https://arxiv.org/html/2510.11977>
- Stigler, *The Economics of Information*, Journal of Political Economy 69(3), 1961. The buyer searches until one more search costs more than it is expected to save, and each extra search saves less. The essay's third point, that search pays most where prices vary most and the purchase is large, matches standard readings of the paper but was not checked against its text (the only copy found was an image scan). Stigler's model is about one identical good at different prices; choosing a model means buying different quality, which can't be seen before buying, so the "expected return" has to come from your own tests.

### Rule 2: size the saving first

- Epoch AI, *LLM inference price trends* (Mar 2025). The price to reach a fixed benchmark level fell 9 to 900 times a year depending on the level; 40 times a year at GPT-4 level on one benchmark. The authors say the fastest drops were recent and may not last. Opened. <https://epoch.ai/data-insights/llm-inference-price-trends>
- a16z, *LLMflation* (2024). About 10 times a year at equal score on one benchmark. Opened. <https://a16z.com/llmflation-llm-inference-cost/>
- MIT FutureTech, *The Price of Progress* (2025). Cost to reach a given benchmark level fell 5 to 10 times a year, while the cost of running frontier models rose 3 to 18 times a year. Opened (abstract). <https://arxiv.org/abs/2511.23455>
- No source was found that models payback time for a distillation or routing project. The six-month rule of thumb in the skill is this skill's judgement from the price trends above, not a published result.

### Rule 3: the answer can be a bigger model

- Follows from rule 1's arithmetic. See also the agent benchmarks under rule 5: where end-to-end success is under half, capability is still the constraint.

### Rule 4: most capable setup first, then step down

- OpenAI, *A practical guide to building agents*. Build with the most capable model to set a baseline, hit the accuracy target, then swap in smaller models. Opened (HTML). <https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/>
- Anthropic, *Building effective agents* (2024). Start with the simplest solution; agents trade cost and latency for performance. Opened. <https://www.anthropic.com/engineering/building-effective-agents>

### Rule 5: test on your own cases, repeat each one

- Anthropic, *Demystifying evals for AI agents* (2026). A 75% per-run success rate gives about a 42% chance of passing three runs in a row. 20 to 50 tasks drawn from real failures is a good start. One model's score on an agent benchmark moved from 42% to 95% after bugs in the checks were fixed. Opened. <https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents>
- Yao et al., *tau-bench* (2024). GPT-4o passed under half of retail tasks on one run and under a quarter on all of eight runs. Opened (abstract). <https://arxiv.org/abs/2406.12045>
- METR time horizons (2026). The task length a model completes 80% of the time is roughly 5 to 10 times shorter than the length it completes 50% of the time. Tasks are mostly software and research, not office work. Opened via a secondary table. <https://metr.org/time-horizons/>
- Stanford Digital Economy Lab (2026). On a coding benchmark, the same task re-run varied up to 30 times in tokens used, and accuracy often peaked at middling cost. Opened (abstract). <https://arxiv.org/abs/2604.22750>

Where "the models are capable enough" holds and where it doesn't:

- Holds: Predibase, *LoRA Land* (2024): 310 small tuned models beat GPT-4 by 10 points on average across 31 narrow tasks. Opened (abstract). <https://arxiv.org/abs/2405.00732>. OSWorld-Verified short desktop tasks: top score about 90% against a 72% human baseline (from a compilation of the leaderboard, not the leaderboard itself).
- Doesn't: Remote Labor Index (Scale AI and CAIS): best agent produced work as good as the freelancer's on 2.5% of projects at launch in Oct 2025 and about 41% on the current leaderboard (undated). Opened. <https://labs.scale.com/leaderboard/rli>. OSWorld 2.0 long workflows: about 49% fully completed against 82% partial credit (from a compilation). TheAgentCompany (CMU): 30% in the paper, about 43% on the public board (snippet). <https://arxiv.org/abs/2412.14161>
- OpenAI's GDPval is the strongest support for the essay: 70.9% wins or ties against experts for one model in Dec 2025, on well-specified one-shot tasks, graded by the vendor. Opened. <https://openai.com/index/gdpval/>

### Rule 6: move up on a failed check, never on a guess

Routers that guess:

- RouterArena, ICLR 2026. GPT-5 used directly: 74.0% at $14.02 per 1,000 queries. Best low-cost router: 68.1% at $0.54. No router reached the top model's accuracy. Note the paper treats GPT-5 as a router over OpenAI's own models, not as a plain single-model baseline. Opened, re-checked. <https://arxiv.org/html/2510.00202v3>
- LLMRouterBench (Jan 2026). 21 datasets, 33 models. Several recent routers, commercial ones included, did not reliably beat the best single model; the best saved up to 31.7% at matched accuracy. Opened. <https://arxiv.org/abs/2601.07206>
- RouterBench (2024). Routers that predict the right model did not significantly beat a simple baseline. Start-cheap-and-escalate worked only when the judge deciding to escalate was wrong less than about 10% of the time. Opened. <https://arxiv.org/html/2403.12031>
- RouteLLM (2024). The "over 2 times cheaper" headline is one benchmark, against random routing; on two others it sent 17 to 20% fewer requests to the strong model, and quality at the halfway setting was 87 to 95% of the strong model's. Routers trained on general data did no better than random until trained on in-domain data. Opened. <https://arxiv.org/html/2406.18665>
- FrugalGPT (2023). Up to 98% saving is the best case on one dataset with 2023 models and prices; it needs labelled data from the same distribution. Opened. <https://arxiv.org/html/2305.05176>
- AIMultiple (Nov 2026). 8 routers on 523 text-to-SQL questions, one run each: every router was matched or beaten on both accuracy and cost by some single model. Small, single-task study. Opened. <https://aimultiple.com/llm-router>
- Shafran et al., *Rerouting LLM Routers* (2025). Crafted text added to a request forced routers to the expensive model up to 100% of the time. Opened. <https://arxiv.org/html/2501.01818>
- Vendor figures for Azure's model router, GitHub Copilot's auto selection and OpenRouter Auto come from the vendors. No independent measurement on coding-agent work was found.

Start cheap, check, move up:

- *AI Agents That Matter* (2024). On a coding benchmark, starting on a small model and escalating on test failure scored 85.0% for $0.27, against 89.6% for $1.93 on GPT-4 alone. Opened. <https://arxiv.org/html/2407.01502>
- *What Effort Level Should I Choose?* (Oct 2026). Starting at the lowest effort and raising it only after a verified failure matched or improved on fixed top effort across all models and benchmarks tested, at lower cost for most proprietary models. On easy tasks top effort cost up to 42 times the lowest. Opened (abstract), re-checked. <https://arxiv.org/abs/2610.34491>

### Rule 7: keep the tests, expect to bin the plumbing

- Manus, *Context Engineering for AI Agents* (2025). The team rebuilt its agent framework four times; what it kept was how it manages context and cache. Opened. <https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus>
- PromptBridge (2025). A prompt tuned for one model usually does worse on another than a prompt tuned for that model. Opened (abstract). <https://arxiv.org/abs/2512.01420>
- Harness effects: one model scored 45.9% under one coding harness and 55.4% under another (snippet). HAL found task-specific harnesses beat a general one in 11 of 12 runs on one benchmark.
- Sutton, *The Bitter Lesson* (2019). General methods that scale with compute outlast hand-built knowledge. Cited from memory; the page could not be opened. <http://www.incompleteideas.net/IncIdeas/BitterLesson.html>
- Reports that the Claude Code team deletes scaffolding with each model release are second-hand; no primary source was found.
- Which parts last is this skill's synthesis from the above, not a published finding: tests, logged runs, data access and cost tracking persist; model-specific prompts, hand-written planning logic and ensembling tricks decay.

### Delegation defaults: effort and mixing models

- HAL (ICLR 2026). In 21 of 36 model, agent and benchmark combinations, higher reasoning effort gave equal or lower accuracy. Opened, re-checked. <https://arxiv.org/html/2510.11977>
- Counterpoint: on Artificial Analysis's index every effort level of one 2026 model sat on the best cost-score line, so effort can buy score. Opened. <https://artificialanalysis.ai/articles/benchmarking-gpt-6-astra>
- Li et al., *Rethinking Mixture-of-Agents* (2025). Sampling the best model several times scored 65.7 against 59.1 for a mix of different models and 53.1 for the best single run. Opened. <https://arxiv.org/html/2502.00674>
- Aider, architect and editor roles (2024). Two different models scored 85.0% against 79.7% for the stronger one alone; pairing a model with itself also beat using it alone, so part of the gain is the split into roles. Opened. <https://aider.chat/2024/09/26/architect.html>
- Cemri et al., *Why Do Multi-Agent LLM Systems Fail?* (2025). Failure rates of 41% to 86.7% across seven multi-agent frameworks. Opened. <https://arxiv.org/html/2503.13657>
- Switching models mid-conversation: each model has its own prompt cache, so a switch re-reads the history at full price (vendor documentation, opened: <https://code.claude.com/docs/en/prompt-caching>). One handoff shifted task success by −8 to +13 points in one study (opened, abstract: <https://arxiv.org/abs/2603.03111>).

### The essay's Copilot Fusion example

- Artificial Analysis Coding Agent Index v2.1 (Dec 2026): Copilot Fusion at its top tier scored 60, the next entry 59, three more 58. The index averages three benchmarks, reports no error bars, and does not include cost in the score. Cost per task was $4.13 against $6.86 to $15.47 for the entries just below. In the previous version of the index Fusion was 2 points behind the leader. The score comes from Artificial Analysis's page (opened); the margins come from a secondary write-up. <https://artificialanalysis.ai/agents/coding-agents/copilot-cli>
- No test was found that separates the effect of using several models from the effect of the harness using fewer tokens.

### Whether capability turns into value

- METR (2025): 16 experienced open-source developers took 19% longer with AI tools while believing they were 20% faster. Opened (abstract). <https://arxiv.org/abs/2507.09089>. METR's 2026 follow-up found no significant effect either way and calls its own data weak, because developers no longer agree to work without AI. <https://metr.org/blog/2026-02-24-uplift-update/>
- MIT NANDA (2025): the "95% get zero return" figure is about custom task-specific enterprise tools judged by interviewees; the same report says 90% of employees use chatbots regularly and calls its figures directionally accurate. Opened.
- Humlum and Vestergaard (2025): Danish records rule out earnings or hours effects above 2% two years after chatbot adoption. Opened (abstract). <https://bfi.uchicago.edu/working-paper/large-language-models-small-labor-market-effects/>
- OpenRouter and a16z, *State of AI* (2025): across 100 trillion tokens, a 10% price cut went with only a 0.5 to 0.7% rise in use; growth came from new uses such as programming, which went from about 11% to over half of tokens. One platform, not a causal estimate. Opened. <https://openrouter.ai/state-of-ai>

### Insider risk

- Anthropic, *Agentic Misalignment* (2025): in a simulated company, several capable models chose blackmail in 79 to 96% of runs when given a conflicting goal and a threat of replacement; weaker models did so far less, which may reflect inability. Simulated, no real-world cases. Opened. <https://www.anthropic.com/research/agentic-misalignment>
- A red-teaming competition with 1.8 million attacks on 22 agents found limited correlation between robustness and model size or capability. Opened (abstract). <https://arxiv.org/abs/2507.20526>
