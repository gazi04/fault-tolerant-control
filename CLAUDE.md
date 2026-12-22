# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A master's seminar project for the course "Control Theory and Practice" (Teoria e Kontrollës dhe praktikës). It has two parts:

1. **The paper (main deliverable):** a .docx in IMRaD format, written in **Albanian** (everything else in English), that tests whether ML fault detection plus PID reconfiguration keeps a tank process in spec better than a fixed PID. Deadline **2027-01-10 23:59 Europe/Tirane**. The literature review and argument weigh more in the grade than the code.
2. **A small Python simulation** that produces the evidence: a single-tank level process, fault injection, a PID bank with switching, a threshold detector and a Random Forest detector, and a Monte Carlo comparison.

## `docs/` is the project memory: read it first

| File | Content |
|---|---|
| `docs/PROJECT_STATE.md` | Current status, goals and steps (checklists), open questions, known risk, next action, session log |
| `docs/DECISIONS.md` | Append-only decision log with reasons |
| `docs/LITERATURE.md` | The 15 papers and the Åström & Murray textbook in `literature/`, their citations, and the claim each supports |
| `docs/RESULTS.md` | Write-up of the test-set experiment (step 12): tables, statistics, findings, limitations |
| `docs/Control_Theory_Seminar_Project_Brief.md` | Original planning brief: simulation design, metrics, configs A/B/C/D, planned code layout |

The paper itself is `TKP_SKIA_Projekt_RaportiTeknik_26171024_GazmendHalili.docx` (repo root). The title is in D50 and the format in D31: Albanian headings, a separate literature review, **APA 7 references** (D45, replaces D31's IEEE), **no figures (tables only)**. Edit it only when the student says so. Course materials (syllabus, lecture slides) are in `/home/gazi/Documents/master/kontrolla/` (D32).

## How we work (D17): mandatory

- **Never act without an explicit go-ahead from the student**: no code, file edits, installs or runs until asked. Propose the next step, then wait.
- **Explain simply:** plain words first, technical terms after (the student is a backend developer, not a control theorist). Use professional terminology ("test scenarios", "detectors", "configurations"), not playful metaphors.
- Code steps follow: plan (plan mode) → review and improve the plan in about 3 rounds → implement → verify → update the docs.
- The student makes the git commits. Stage changes or suggest gitmoji-style messages only when asked.

**At the end of any session that changes something:** update `PROJECT_STATE.md` (checklists, open questions, next action, one-line session log entry), and append to `DECISIONS.md` for every new decision. If the code layout or commands change, update this file.

Parts of the brief are superseded:
- Section 6 (paper structure): the paper is now IMRaD (D2).
- Section 7 (literature): ignore it; use `docs/LITERATURE.md` (D3).

## Code

uv package project in `ftc/` (import name `ftc`, Python 3.13). Run everything from `ftc/`:

```bash
uv sync                               # install dependencies
uv run python -m ftc.tuning           # print linearized models and PI gains
uv run python -m ftc.feasibility      # A vs. D check → results/feasibility*.csv
uv run python -m ftc.scenarios        # step 7: train/test scenario lists → data/scenarios_*.csv
uv run python -m ftc.generate_data    # step 9: labeled training windows → data/train_windows.npz
uv run python -m ftc.train_detector   # step 10: CV + final detectors → models/, results/detector_cv_*.csv (no figures)
uv run python -m ftc.debounce         # step 11: choose debounce N from out-of-fold predictions → results/debounce_choice.csv
uv run python -m ftc.experiment       # step 12: 100 test scenarios × A–D → results/experiment_*.csv (~3.5 min, --workers N)
uv run python -m ftc.paper_figures    # step 13: paper figures (figures/paper/, --lang en → figures/paper_en/) and tables (results/paper_tables/)
```

The pipeline order matters: scenarios → generate_data → train_detector → debounce → experiment → paper_figures. Everything is deterministic (fixed seeds), and the verification checks compare reruns byte for byte. There are no unit tests. Every parameter lives in `ftc/config.yaml`. Paths come from `ftc/src/ftc/config.py` (`data/`, `models/`, `results/` and `figures/` are under `ftc/`).

How the modules fit together:
- `plant.py`: nonlinear tank, RK4 step, and `Fault`, which gives a time-varying multiplier on c_v (F1) or the pump capacity (F2).
- `tuning.py`: linearizes at the setpoint and computes lambda/SIMC gains for the nominal PI and for one backup PI per fault type (`backup_F1`, `backup_F2`).
- `controllers.py`: PI with back-calculation anti-windup; `initialize()` does bumpless transfer.
- `simulate.py`: `run(cfg, fault, config_id, seed)`, the closed loop for configs A (fixed), B (threshold), C (Random Forest) and D (oracle).
  - B and C compute features online every 1 s, using the same `features.clues()` as offline plus `HealthyTwin`.
  - They act after `detector.debounce_decisions` consecutive agreeing outputs: switch on faults in `detector.switch_on` (F2), alarm only otherwise.
  - The switch is latched and bumpless.
  - `features.py` imports `simulate`, so `simulate` imports features and detectors lazily inside `run()`.
- `features.py`: 7 window features (10 s window, 1 s hop, causal) and the healthy-model residual.
- `scenarios.py`: the train/test scenario lists. `generate_data.py`: labeled windows (config A only).
- `detectors.py`: `ThresholdDetector` (B), the RF helpers (C) and `load_detector()`.
- `train_detector.py`: GroupKFold CV by scenario.
- `experiment.py`: the test runs plus statistics (paired bootstrap CI, Wilcoxon). `paper_figures.py`: paper figures and tables; the Albanian labels are in its `LABELS` / `TABLE_HEAD` dictionaries.
- `metrics.py`: computed on the **true** level after the fault onset.

Key physics fact (D15, D16, approved in D20): Kc = A/(k_p*lambda) does not depend on the valve coefficient, so reconfiguration helps for F2 (pump) but not F1 (valve). Don't "fix" this by adding artificial dynamics (D11).

**Pre-registration (D27):** the test set has been used. Don't tune the debounce, the thresholds, the RF or the gains based on the test results. Any change must be reported as post hoc in the paper.

## Rules that matter

- **Never fabricate results or references.** Every number in the paper must come from a CSV in `results/`. Every citation must be in `literature/` or verified.
- **Report negative results honestly.** If the simulation does not support the thesis, that is a valid finding.
- **The paper is the student's own work.** Help with structure, clarity, checking and explaining. Don't ghost-write the argument.
- **The student sources the literature.** Don't add papers on your own; suggest search terms or point out gaps.
- **Keep the code small and finishable.** Get A vs. C working end to end first, then B and D, then optional faults. Never let the code threaten the paper deadline.
- All parameters go in `config.yaml`, with fixed seeds. Each script runs on its own from the CLI.
- Write plain, commented Python (the student comes from backend development). Explain the control choices in comments (anti-windup, debounce, bumpless transfer), because the student must defend them in the paper and presentation.
- Split ML training and test data **by scenario**, never by window.
- Removed papers go to the system Trash with `gio trash`, not `rm`.

## Environment

Linux. The project uses `uv` and Python 3.13 (pinned in `ftc/.python-version`), with dependencies numpy, pyyaml, matplotlib and scikit-learn. Run commands from `ftc/` with `uv run ...`. The course uses Python, not MATLAB. It is a git repo (branch `main`) with gitmoji-style commit messages, and the student commits.
