# Public safety in Bogotá: from forecast to decision

Portfolio project by Adrian Felipe Grateron Ramirez. The question is not "how much theft will there be?" but
**"how do I allocate limited resources given an uncertain forecast, and how do I know I am not reinforcing a reporting bias?"**

Full reports are written in Spanish (`docs/informes/`, PDFs in `docs/pdf/`). This page is the English summary.

Results presentation (14 slides, in Spanish, with a speaker script): [PDF](docs/presentacion/presentacion_resultados.pdf) · [PPTX](docs/presentacion/presentacion_resultados.pptx) · [script](docs/presentacion/guion_presentacion.md). Independent portfolio project, not an official SDSCJ product.

## Scope

- **Data:** theft from persons / street theft ("hurto a personas") recorded by Bogotá's Secretariat of Security (SDSCJ/SIEDCO), 19 localities, 104 months (2018-01 to 2026-08), downloaded automatically from a URL.
- **Granularity limit:** locality × month × crime × time of day. No grid cell, planning unit or coordinates, so the decision studied is **monthly resource planning per locality**, not patrol routing.
- **Validation:** rolling-origin backtesting (39 evaluation origins, 2023-01 to 2026-03, horizons 1-6). No random splits.

![History](reports/figuras/fig01_serie_historica.png)

## Findings (including the negative ones)

| Finding | Phase |
|---|---|
| A 3-month moving average was not beaten by LightGBM (WAPE 18.0 % vs 19.3 %). | 1-2 |
| Uncorrected LightGBM intervals cover 58.3 % against a nominal 80 %; with conformal correction, 75.8 %. Moving average + conformal covers 78.2 % (95 % CI 70.5-84.8) and failed in 2023 (69 %). | 2 |
| Equal allocation leaves ~20 % of avoidable demand unserved; information-based allocation, 3-5 %. Modelling uncertainty did **not** improve allocation (no evidence of improvement). | 3 |
| Unequal under-reporting could double the decision error. This is a **hypothetical** exercise with assumed parameters, not a measurement. | 4 |
| Recorded theft fell 77 % in April 2020 against a counterfactual (same month of 2019 scaled by early-2020 growth), with a placebo band of ±12 %. No untreated unit exists, so synthetic control / DiD do not apply; this is a counterfactual, not an experiment. | 5 |
| A simple drift monitor flags the two known events (March 2020, November 2025) with one false alarm in 64 months. | 6 |

![Allocation](reports/figuras/fig05_asignacion.png)

## What I do not claim

- Recorded cases are not crime itself.
- I measure planning loss (recorded demand left unserved), not crime prevented.
- The cause of the Nov-Dec 2025 registration failure is unconfirmed.
- The service is a local demo (no auth, no deployment). The CI workflow ran on GitHub (Python 3.12) and passed all 35 tests.

## How it was made

I used Claude Code as a coding and writing assistant. I set the question, decisions and criteria; each phase was reviewed by a separate agent from the one that wrote the code (instructions in `.claude/skills/`). Numbers in the reports come from files in `reports/` regenerable with the scripts.

## License

MIT for code and text (see `LICENSE`); the data are governed by SDSCJ's terms.

## Engineering

Python package in `src/seguridad/`, 35 unit tests (7 of 7 deliberate mutations detected, reproducible with `scripts/13_mutaciones.py`), stdlib JSON API, static dashboard, GitHub Actions workflow, ADRs in `docs/adr/`, plan-before-results documents for phases 2-6.

```powershell
$env:PYTHONPATH="src;."
python scripts/run_all.py
```
