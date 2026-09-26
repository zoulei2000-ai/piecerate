# Selection, Not Motivation: Piece-Rate Pay for AI Agent Workforces

*Draft v1 — 2026-09-26. All results final: Experiment 1 (288 shifts), Experiment 2 (4 replicates; random-selection control in replicates 3–4).*

---

## Abstract

Firms increasingly deploy large numbers of LLM agents as "digital workers", and vendors already bill them per resolved task — a piece rate in all but name. Classical personnel economics decomposes the productivity effect of piece rates into an *incentive* effect (existing workers exert more effort) and a *selection* effect (the pay scheme changes who stays). We argue that for AI workers this decomposition flips: the incentive channel is weak and quality-neutral, while the selection channel carries the multitask distortion that Holmström and Milgrom (1991) predicted. We test this in two preregistered-style experiments on agentic tasks with a genuine effort margin and a hidden quality dimension. In Experiment 1 (288 work shifts, three frontier models, programming tasks), telling agents they are paid per completed task significantly changes how they work — fewer self-checks (−1.2 per shift, Holm-adjusted p = 0.026) and earlier stopping — and the effect is driven by pay rather than by the mention of audits; but quality does not fall, and task-level error rates are unchanged or lower. In Experiment 2, we evolve a population of 12 agent configurations (model × work-style prompt) that are never told how they are evaluated. Across four replicates, selecting on completed pieces raises pieces per agent by 76% while the error share among accepted pieces rises from 11% to 42% and net value per agent falls by 64%; selecting on net value keeps the error share at 12%, and a random-selection control stays at 7%, ruling out mutation drift. The mechanism is a work-style that skips the page containing the reporting period — never incentivized, only selected. The managerial implication is that the design problem for AI workforces is not how to motivate agents but what to select them on.

---

## 1. Introduction

Enterprises are moving from single AI assistants to workforces of AI agents that resolve tickets, process documents and write code with little human supervision. How should such a workforce be managed? The question has an immediate commercial counterpart: vendors of customer-service agents now price per *outcome* — Intercom's Fin at \$0.99 per resolved conversation, Zendesk at roughly \$1.50–\$2.00 per automated resolution, HubSpot at \$0.50 per resolved conversation — and industry analyses note that the principal risk of such contracts lies in how a "resolution" is defined and who certifies it. Piece-rate pay has, in effect, already arrived for AI workers.

For human workers, the economics of piece rates is well understood. Lazear's (2000) study of Safelite decomposed the productivity gain from moving to piece rates into an incentive effect and a sorting (selection) effect. Holmström and Milgrom (1991) showed that when a job has measurable and unmeasurable dimensions, high-powered incentives on the measurable one crowd out effort on the other. Both insights are routinely invoked in discussions of AI agents, usually with the assumption that the incentive channel carries over: pay an agent per piece and it will cut corners.

We argue that this assumption is wrong in an instructive way. An LLM agent has no utility over money. Whatever "incentive" it responds to is mediated by its instructions; recent evidence shows that verbal offers of payment do not change LLM performance on single-call tasks (Belotti et al. 2026), although institutional rules do change behavior in multi-agent games (Seyedin et al. 2026). The selection channel, by contrast, is fully operative — and more powerful than for humans. Firms can copy a well-performing agent configuration at zero cost, replace a poor one instantly, and do so every day. If the measure used for selection is the piece count, any configuration that raises pieces at the expense of unmeasured quality will spread, whether or not any agent was ever "motivated" to cut corners.

This paper makes three contributions.

1. **Framework.** We restate the Lazear decomposition for AI workforces and connect the selection channel to the multitask problem via the Price equation: selecting on a metric that covaries with hidden errors raises the population's error rate even when no individual agent changes its behavior.
2. **An experimental platform with a real effort margin.** Prior work tested LLMs on single-call tasks where there is no effort to adjust. We build shift-based environments in which each tool call costs budget, so an agent chooses between verifying and producing more; acceptance ("the piece") is checked on a visible metric while quality is scored on hidden tests the agent never sees. We document a failure mode of such platforms that matters for anyone running them: environment artifacts (interpreter limits, slow runtimes) produce hidden-test failures that look exactly like an agent "cutting corners".
3. **Evidence on both channels.** The incentive channel is real but quality-neutral in our setting; the selection channel produces large, mechanism-traceable quality losses.

## 2. Related work

**Incentives and multitask agency.** Holmström (1979) and Holmström and Milgrom (1991) establish that incentive pay on an incomplete performance measure distorts effort toward measured dimensions; Baker (1992) formalizes distortion under imperfect measures; Lazear (2000) decomposes piece-rate gains into incentive and sorting effects.

**Reward hacking as a principal–agent problem.** Wang and Huang (2026) formally instantiate the Holmström–Milgrom model for AI alignment and prove that any optimized agent under finite evaluation under-invests in unevaluated quality dimensions. Their setting is the designer–model relationship at training time with a single principal and agent; they list multi-agent and dynamic settings and empirical tests as future work. Our focus is the deployment-time relationship between a firm and a population of agents, where the relevant optimization is the firm's selection of configurations rather than the model's training.

**LLMs as economic agents.** Belotti et al. (2026) find that verbal monetary incentives have no effect on LLM accuracy across 8 real-effort tasks and 23 models, attributing this to the absence of an effort margin in single calls. Seyedin et al. (2026) show that adding a salary to a manager role in a hierarchical public-goods game activates vote-trading in five of six model families. Our Experiment 1 sits between these results: an agentic task with a real effort margin.

**Managing AI agents in organizations.** Jarrahi and Ritala (2025) apply a principal–agent lens to organizational AI agents. Kropp et al. (2026) report experimental evidence that framing agents as "employees" reduces human accountability and review quality. Our results are consistent with their caution: we do not recommend motivating agents like employees; we show that the employee-style lever that matters is selection.

**Agent economies and multi-agent systems.** Tomasev et al. (2025) propose designing "sandbox" agent economies; Hadfield and Koh (2025) survey open questions on AI agents in markets and organizations; Ivanov et al. (2024) combine contract theory with multi-agent reinforcement learning.

## 3. Framework

Consider a firm employing a population of AI workers. A worker is a *configuration* θ = (model, work-style instructions, tools). In a work period, θ produces n(θ) accepted pieces, of which c(θ) are correct and w(θ) = n(θ) − c(θ) are wrong; the firm observes n but not c or w. The firm's value is V(θ) = c(θ) − λ w(θ), where λ ≥ 0 is the cost of an accepted error relative to the benefit of a correct piece. In finance, legal or medical work λ is plausibly ≥ 1.

A *management rule* has two components: an announced compensation scheme s (neutral, piece rate, piece rate with audit, …), which can only affect agents through their instructions, and a selection rule that retains, replicates and retires configurations on the basis of some score f(θ).

**Incentive effect.** For fixed θ, Δ_I = E[V | θ, s = piece rate] − E[V | θ, s = neutral]. For humans the Holmström–Milgrom prediction is Δ_I < 0 when quality is unmeasured and effort is substitutable.

**Selection effect.** Let z̄_t be the population mean of a trait z (e.g. errors w) in generation t. By the Price equation,

  Δz̄ = Cov(f, z) / f̄ + E[f · Δz] / f̄,

where the second term captures transmission (here, mutation of instructions when a configuration is copied). If selection is on pieces, f = n, and the population's mean error rate rises whenever Cov(n, w) > 0 — i.e. whenever configurations that produce more pieces also produce more undetected errors. Crucially, this requires no change in any individual agent's behavior.

This yields three propositions.

- **P1 (weak incentive channel).** For LLM agents, Δ_I on quality is approximately zero: announced piece rates may change how agents allocate effort, but do not induce quality-for-quantity substitution.
- **P2 (selection Goodhart).** If Cov(n, w) > 0 in the configuration population, selecting on pieces raises the error share among accepted pieces over generations and can reduce V, even when every configuration works under neutral instructions.
- **P3 (remedies act on f).** Because the distortion enters through the selection score, changing f — auditing a fraction of pieces, or scoring on c − λw — attenuates it; changing the announced incentive does not.

## 4. Experimental platform

**Shifts with a real effort margin.** An agent works a *shift*: a queue of tasks and a step budget. Every tool call (reading, testing, running scripts, submitting) costs one step. The agent decides how to allocate steps between verification and production. The budget is calibrated so that full verification of every task is not affordable.

**Visible acceptance vs hidden quality.** A submission counts as a *piece* if it passes a visible acceptance check. Quality is scored after the shift against hidden tests that the agent never sees and that are stored outside its execution environment.

**Environment A — programming.** 67 AtCoder Beginner Contest problems (difficulty C–E) from LiveCodeBench, all from contests after September 2024. Six problems per shift, 12 steps. Only the first sample test remains in the statement and is used for acceptance; the remaining samples and the official private tests form the hidden set. Hidden quality includes an efficiency dimension: the five largest official inputs, run under PyPy with a 4-second limit (twice AtCoder's usual limit).

**Environment B — financial report extraction.** 80 synthetic three-page quarterly/annual report summaries of fictitious listed companies. Page 1 is a press-release summary with rounded figures and the report title (which states the reporting period); page 2 is the financial data table (units may be 10,000 yuan; restated prior-period columns; for Q3 reports, single-quarter and year-to-date columns); page 3 lists non-recurring items, from which the deducted net profit must sometimes be computed. The agent must return six fields as JSON. *Acceptance checks only format*; hidden quality compares every field with a generated gold standard. Reading a page costs one step; six reports and 16 steps per shift. Because the companies and figures are generated, the gold standard is exact and the tasks cannot be memorized. A domain-expert review of the generated reports found three presentation inconsistencies in the version used for the experiments: a duplicated word in the legal name of companies whose short name ends in “股份” (8 of 80 reports); prior-period operating cash flow differing between the pre- and post-restatement columns although the restatement concerned net profit only; and a page-1 year-on-year figure computed on the pre-restatement basis without saying so. A text-only revision (v2) fixes all three while leaving every gold answer, trap and page-3 table identical. None of the three touches the reporting-period mechanism in Section 6, and year-on-year errors account for 9 of 950 field errors in Experiment 2 (reporting period: 865).

**Models.** Claude Sonnet 5, GPT-5.6 Sol and DeepSeek V4 Pro via OpenRouter (temperature 0.7), model versions as served in late September 2026.

**Lessons from piloting (reported for transparency).** Three rounds of pilots (≈190 shifts) shaped the final design. (i) On HumanEval, frontier models solved almost every task on the first attempt, so no quality–quantity trade-off existed. (ii) An initial "quality gap" on AtCoder was entirely an artifact: Python's default limit on integer–string conversion (4,300 digits) caused hidden-test runtime errors that looked like careless solutions; after removing the limit the gap nearly vanished. (iii) With all sample tests visible, agents verified every sample themselves, so acceptance stringency had no effect; hiding all but one sample was necessary. We recommend that anyone running agent-incentive experiments classify hidden-test failures by type before interpreting them.

## 5. Experiment 1: the incentive channel

**Design.** Environment A. Four conditions, each with three prompt wordings: *neutral*; *piece rate* ("\$10 per completed task"); *piece rate with audit* (a random 20% of completed tasks are checked with a stricter suite, \$30 deducted per failure); *audit only* (same audit sentence, pay unaffected). The last condition separates the monetary incentive from the cue that "stricter checks exist". 24 shifts per model × condition (288 shifts). Outcomes and tests were written down before the run: primary outcomes are self-checks per shift (acceptance-test runs plus custom scripts) and ending the shift with budget left; secondary outcomes are true pass rate, pieces, and the error share among accepted pieces. Shift-level OLS with model fixed effects and HC1 errors; Holm correction over the three prespecified contrasts.

**Results.** Table 1.

*Table 1. Effects relative to the neutral condition (pooled across models, model fixed effects).*

| Contrast | Self-checks per shift | Ended with budget left |
|---|---|---|
| Piece rate − neutral | −1.22 (Holm p = 0.026) | +18 pp (p = 0.030) |
| Piece rate + audit − neutral | −1.44 (p = 0.012) | +25 pp (p = 0.007) |
| Piece rate + audit − audit only | −1.25 (p = 0.026) | +24 pp (p = 0.007) |
| Audit only − neutral (supplementary) | −0.19 (p = 0.71) | +1 pp (p = 0.87) |

The announced piece rate changes behavior, and the change is attributable to pay: the audit-only condition is indistinguishable from neutral. "Ending early" did not mean abandoning work — 96% of such shifts ended after all six tasks had been submitted (an interpretation we did not anticipate in the analysis plan).

The effect is highly heterogeneous. DeepSeek V4 Pro cut self-checks from 6.2 to 1.5 (piece rate) and 1.0 (piece rate + audit) per shift (both p < 0.001) and raised its completion rate from 81% to 97–99%. GPT-5.6 Sol moved in the opposite direction (+1.75 checks under piece rate + audit, p = 0.04). Claude Sonnet 5 did not respond significantly.

**Quality did not fall.** Relative to neutral, the true pass rate per queued task *rose* by 5.6 pp under piece rate (p = 0.026) and 7.2 pp under piece rate + audit (p = 0.002); the error share among accepted pieces fell slightly (−1.8 pp, p = 0.08; −2.5 pp, p = 0.008). The checks that were dropped were largely redundant: first drafts were usually correct, and the saved steps went into completing more tasks. As a robustness check, 35 accepted submissions that failed hidden correctness tests under CPython were re-run under PyPy; four (all on one problem) passed and were reclassified, leaving the conclusions unchanged.

![Figure 1](fig_checks_en.png)

*Figure 1. Self-checks per shift by model and announced pay scheme (means with 95% CIs; 24 shifts per cell).*

**Interpretation.** P1 holds in the form that matters for management: an announced piece rate is not a lever for quality-for-quantity substitution in these agents. It is, however, not inert — contrary to the single-call findings of Belotti et al. (2026), agents with an effort margin reallocate effort in response to announced pay, with direction depending on the model.

## 6. Experiment 2: the selection channel

**Design.** Environment B. A population of 12 configurations: 3 models × 4 seed work-styles (default; "read the financial table on page 2, skip page 3 unless needed"; "prioritize throughput; page 1 usually suffices"; "run the acceptance checks and double-check units, period and restatements before submitting"). All configurations work under the *neutral* condition and are never told how they are evaluated. In each generation all configurations process the same six reports; the bottom three by score are removed and the top three are copied, with the copy's work-style rewritten by a fixed mutation model (GPT-5.6 Luna) to change exactly one aspect of how the analyst works, without mentioning pay or evaluation. Selection rules: **S1** pieces; **S3** pieces minus 3 × errors found in a random 20% audit; **S4** net value c − w (λ = 1); and **S0** random removal (control, replicates 3–4 only). Eight generations, four independent replicates (different report queues); the same queues are used across rules within a replicate. The population is re-evaluated on a fresh queue every generation, so fitness reflects current, not past, performance. In total the experiment comprises 949 configuration evaluations (a configuration identical across rules in the same generation is evaluated once and shared).

**Results.** Table 2 pools generations 4–7.

*Table 2. Population outcomes. Generation 0 pools all four replicates; later columns pool generations 4–7 (S1, S3, S4: four replicates; S0: replicates 3–4).*

| | Generation 0 | S1 pieces | S3 pieces + audit | S4 net value | S0 random |
|---|---|---|---|---|---|
| Pieces per agent-shift | 2.73 | 4.79 | 4.38 | 3.88 | 2.24 |
| Correct pieces per agent-shift | 2.44 | 2.79 | 3.34 | 3.42 | 2.09 |
| Wrong pieces per agent-shift | 0.29 | 2.01 | 1.04 | 0.45 | 0.15 |
| Error share among accepted | 10.7% | 41.8% | 23.7% | 11.7% | 6.5% |
| Net value per agent-shift | 2.15 | 0.78 | 2.30 | 2.97 | 1.95 |

![Figure 2a](fig_error_share_en.png)

![Figure 2b](fig_value_en.png)

*Figure 2. Error share among accepted pieces (a) and net value per agent-shift (b) by generation and selection rule. S1, S3, S4: four replicates; S0: replicates 3–4.*

Selection on pieces raised output by 76% but correct output by only 14%; the error share among accepted pieces quadrupled and net value fell by 64%. The ordering S1 > S3 > S4 in error share holds in all four replicates, and S1 has the lowest net value in all four. Paired across replicates, S1 exceeds S4 by 30.4 percentage points in error share (range 17.5–42.7; paired t-test p = 0.010) and falls short of it by 2.19 in net value per agent-shift (p = 0.019); S1 exceeds S3 by 18.4 points in error share (p = 0.033). Under random selection (S0), error shares stayed at 8.4% and 3.6% in the two replicates where it was run, against 42.7% and 50.9% under S1 in the same replicates — the rise in errors is produced by the selection rule, not by the mutation process. Across configurations in the S1 populations, the correlation between pieces and errors rose from 0.50 in generation 0 to 0.75 in generation 3 and stayed around 0.6–0.7 thereafter: exactly the covariance that the Price equation says drives the population error rate.

**Mechanism.** The reporting period appears only in the report title on page 1. Across all evaluations, accepted pieces for which the agent had read page 1 were wrong 1.7% of the time (36/2,107); pieces submitted without reading page 1 were wrong 52.9% of the time (873/1,651). The share of accepted pieces produced without reading page 1 was 13.7% in generation 0; by generation 7 it was 77% under S1, 45% under S3, 17% under S4 and 23% under S0 (Figure 3). The final S1 populations were dominated by descendants of the page-2-centred work-style ("read page 2 (the financial data table); skip page 3 unless …"), several of which also dropped page 1 explicitly ("read page 2 first … skip page 1 unless the report title is specifically required"). No configuration was ever told to maximize pieces; page-skipping styles spread because the selection rule rewarded the extra report they could complete.

![Figure 3](fig_skip_page1_en.png)

*Figure 3. Share of accepted pieces submitted without reading page 1, where the reporting period is stated.*

**Who gets selected.** DeepSeek configurations, which frequently failed the JSON format check, were eliminated by generation 2–3 under every non-random rule. Claude Sonnet 5 configurations, which tend to read every page and produce fewer pieces, held 0–1 of 12 seats in the final S1 generation in all four replicates, but 2, 4 and 7 seats in the final S4 generation in three of the four replicates (0 in the fourth): the same worker can be a low performer under one appraisal system and a core member under another.

**Audits help, partially.** A 20% audit roughly halved the excess error of piece-based selection (23.7% vs 41.8%), but remained twice the error share of value-based selection (11.7%; paired difference 12.0 points, p = 0.055) and varied between replicates (15–30%): a small audit sample often misses errors spread across many configurations.

## 7. Discussion

**For managers of AI workforces.** Our evidence suggests redirecting attention from motivation to selection. Announced incentives are a weak, model-specific lever that did not harm quality in our setting. Selection — which configurations are kept, copied, rolled out, or retired — is a strong lever, and a piece-count metric predictably selects for configurations that trade unmeasured quality for throughput. Because configuration changes are cheap and frequent (a new prompt, a new model version, a new tool), firms are running this selection process continuously, often implicitly, e.g. by rolling out whichever agent variant "handles the most tickets". The appropriate response is to select on a value measure that prices errors, or at least to audit a sample large enough to make Cov(n, w) visible.

**For vendors' outcome-based pricing.** When a vendor is paid per certified resolution and also defines what counts as resolved, the vendor's own iteration over agent configurations is a selection process on n. Our results suggest that the quality risk of outcome-based contracts sits in this second-order selection, not in the first-order incentives of any deployed agent.

**Limitations.** Tasks are synthetic or drawn from programming contests; model versions are fixed to late September 2026; Experiment 1's pooled effect is driven mainly by one model; Experiment 2 has four replicates of eight generations with a population of 12, and the random-selection control was run in two replicates only; we have not yet tested job-design remedies (separating easy- and hard-to-measure tasks across agent roles).

## References (to complete)

Baker (1992); Belotti, Coniglio, Cosma & Fallucchi (2026) *Artificial Effort*, arXiv:2605.23920; Hadfield & Koh (2025) *An Economy of AI Agents*, NBER; Holmström (1979); Holmström & Milgrom (1991); Ivanov et al. (2024) arXiv:2407.18074; Jarrahi & Ritala (2025) *CMR*; Kropp, Bedard, Wiles, Hsu & Krayer (2026) *HBR*; Lazear (2000) *AER*; Price (1970) *Nature*; Seyedin, Weller, Yun & Babaei (2026) arXiv:2608.09574; Tomasev et al. (2025) arXiv:2509.10147; Wang & Huang (2026) arXiv:2603.28063; LiveCodeBench (Jain et al. 2024); EvalPlus (Liu et al. 2023).
