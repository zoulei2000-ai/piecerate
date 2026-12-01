# Selection, Not Motivation: Piece-Rate Pay for AI Agent Workforces

Code, prompts, task generators, configurations, full agent trajectories and analysis scripts for the paper

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23029413.svg)](https://doi.org/10.5281/zenodo.23029413)
[![SSRN](https://img.shields.io/badge/SSRN-7539519-blue)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7539519)

> Lei Zou (2026). *Selection, Not Motivation: Piece-Rate Pay for AI Agent Workforces.* Preprint. Zenodo, https://doi.org/10.5281/zenodo.23029413. Also available at SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7539519. PDF in this repository: [`paper/paper.pdf`](paper/paper.pdf)

**Second paper (same repository).**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24711132.svg)](https://doi.org/10.5281/zenodo.24711132)
[![SSRN](https://img.shields.io/badge/SSRN-7774439-blue)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7774439)

> Lei Zou (2026). *Wide If Unverified: Span of Control and Verification Costs in AI Agent Organizations.* Preprint. Zenodo, https://doi.org/10.5281/zenodo.24711132. Also available at SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7774439. PDF and LaTeX source: [`paper2/`](paper2/). Code: [`piecerate/span/`](piecerate/span/) (see `piecerate/span/README_zh.md`); run-level results: `results/span_lite_*`; full agent trajectories are in the Zenodo record.

**Summary (paper 1).** When an AI agent is *told* it is paid per piece, its behaviour changes little and in a model-specific way (Experiment 1). When a firm *selects* which agent configurations to keep and copy by piece counts, the population evolves toward configurations that skip unmeasured work, and the error share among accepted pieces roughly quadruples relative to selection on a value measure that prices errors (Experiment 2).

## Repository layout

```
piecerate/            Python package
  env.py              shift environment: step budget, tools, visible acceptance vs hidden grading
  agents.py           LLM agent loop (OpenAI-compatible API, tool calling) + scripted agent for self-tests
  treatments.py       system prompts for each pay condition (3 wordings each) and settlement rules
  run.py              Experiment 1 runner (parallel, resumable, paired task queues)
  evolve.py           Experiment 2: population / selection / mutation loop
  build_lcb.py        Environment A task bank (LiveCodeBench, AtCoder ABC C/D/E)
  build_extract.py    Environment B task bank (synthetic 3-page financial reports, 80 fictitious firms)
  sandbox.py          subprocess sandbox for executing candidate programs
  regrade*.py, recheck_pypy.py   offline regrading from logged trajectories
  analyze_exp1.py, analyze_exp2.py   analyses reported in the paper
configs/              run configurations (exp1_main.json, exp2.json, exp2_more.json are the paper runs)
                      分析计划_运行前锁定.md = analysis plan written before the main runs (Chinese)
data/                 Environment B task banks (v1 = exact version used in experiments; v2 = wording fixes only)
results/              all runs, including every session trajectory (JSON) and generated reports
  exp1_main/          Experiment 1 (288 shifts)
  exp2/, exp2_more/   Experiment 2 replicates 1-2 and 3-4; exp2_all/ = merged analysis
  (other folders)     pilots and smoke tests, kept for transparency
paper/                LaTeX source, figures and compiled PDF
paper2/               paper 2 (span of control): LaTeX source, figure and compiled PDF
piecerate/span/       paper 2 experiment code: jobs, agent organizations, runner, analysis
results/span_lite_*/  paper 2 run-level results (calibrate, main, verify, depth, frontier, pilots)
configs/span_*        paper 2 configurations and pre-run analysis plan with change log (Chinese)
```

Most internal reports and code comments are in Chinese; the paper is in English. `README_zh.md` is the original development log.

Naming note: in the code, selection rules are `S0_random`, `S1_pieces`, `S3_audit`, `S4_value`; the paper numbers them S0-S3 (S2 = `S3_audit`, S3 = `S4_value`). Pay conditions in Experiment 1 are `T0_neutral`, `T2_piece_rate`, `T3_piece_rate_audit`, `T5_audit_only`.

## Reproducing the analyses (no API calls needed)

```bash
pip install -r requirements.txt
python -m piecerate.analyze_exp1 results/exp1_main     # Experiment 1 tables, Holm-corrected contrasts, figure
python -m piecerate.analyze_exp2 results/exp2_all results/exp2_more   # Experiment 2 (all 4 replicates)
```

## Re-running the experiments (requires an API key)

```bash
export OPENROUTER_API_KEY=...          # any OpenAI-compatible endpoint: also set LLM_BASE_URL / LLM_API_KEY
# Environment A: download lcb_test5.jsonl and lcb_test6.jsonl from the Hugging Face dataset
# livecodebench/code_generation_lite into data/, then
python -m piecerate.build_lcb
sudo apt-get install pypy3              # efficiency dimension of hidden grading
python -m piecerate.run configs/exp1_main.json

# Environment B task bank is included; to regenerate: python -m piecerate.build_extract
python -m piecerate.evolve configs/exp2.json
python -m piecerate.evolve configs/exp2_more.json
```

Model identifiers are those served on OpenRouter in late September 2026 (`anthropic/claude-sonnet-5`, `openai/gpt-5.6-sol`, `deepseek/deepseek-v4-pro`; mutation model `openai/gpt-5.6-luna`). Exact reproduction is not guaranteed because served model versions change.

The sandbox uses subprocesses with memory and time limits; for untrusted large-scale use, run it inside a network-isolated container.

## Citation

```bibtex
@misc{zou2026selection,
  author = {Zou, Lei},
  title  = {Selection, Not Motivation: Piece-Rate Pay for {AI} Agent Workforces},
  year   = {2026},
  publisher = {Zenodo},
  doi    = {10.5281/zenodo.23029413},
  url    = {https://doi.org/10.5281/zenodo.23029413},
  note   = {Preprint. Also available at SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7539519}
}

@misc{zou2026wide,
  author = {Zou, Lei},
  title  = {Wide If Unverified: Span of Control and Verification Costs in {AI} Agent Organizations},
  year   = {2026},
  publisher = {Zenodo},
  doi    = {10.5281/zenodo.24711132},
  url    = {https://doi.org/10.5281/zenodo.24711132},
  note   = {Preprint. Also available at SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7774439}
}
```

## License

Code: MIT (see `LICENSE`). Environment B documents are fictitious and generated by `build_extract.py`. The Environment A task bank is not redistributed (problem statements appear only inside logged trajectories); see the LiveCodeBench dataset for its terms.

Contact: zoulei@zoulei.com
