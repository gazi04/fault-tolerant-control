# Decision Log

> Append-only. Each entry gives the date, the decision and the reason. If a decision is reversed, add a new entry that refers to the old one; don't edit the old one.

## D1. Topic: ML fault detection + PID reconfiguration (before 2026-12-17)
- **Decision:** topic 2.5, active fault-tolerant control: an ML detector flags a fault, then the system switches to a pre-tuned backup PID. Plant: a single-tank level process (a filling-line buffer tank).
- **Why:** well-structured literature (detection → diagnosis → reconfiguration), a real debate for the Discussion (detection delay, false alarms, PID limits), and a link to the student's PLC course. The alternative (fixed PID vs. neural self-tuning PID) had repetitive, weak literature.
- Full history: `Control_Theory_Seminar_Project_Brief.md`, section 2.

## D2. Paper format: .docx, IMRaD (2026-12-17)
- **Decision:** the paper is a Word .docx with Introduction, Methods, Results and Discussion, plus Abstract and References.
- **Why:** course requirement, stated by the student.
- **Effect:** the brief's 8-section layout (section 6) is superseded. Background and literature review go inside the Introduction; Conclusion and future work go at the end of the Discussion (or a short closing section).

## D3. Literature is sourced by the student (2026-12-17)
- **Decision:** ignore the reference list in the brief (section 7). The student finds papers on Google Scholar. Claude helps with search strategy, screening, and fitting papers into the paper.
- **Why:** the student wants the literature review to be their own work.

## D4. Literature screening: 11 papers removed (2026-12-17)
Removed papers went to the system Trash (`gio trash`), so they can be restored.

| Removed paper | Reason |
|---|---|
| Aslam et al. 2025: AI for secure and sustainable industrial control systems | Cybersecurity and sustainability, off-topic |
| Quamar & Nasir 2024: FD and FTC for robotic manipulators | arXiv preprint; duplicates Khan 2025 |
| Zapar et al. 2023: FTC of power plants review | Weak venue; Jiang 2005 covers it |
| Hashim et al. 2024: quadruple-tank ADRC | No faults, no ML; the tank model is textbook physics |
| Bacci di Capaci & Scali 2014: valve stiction tool | Brásio's survey covers the claim |
| Skliros et al. 2019: model-based and data-driven diagnostics review | Dai & Gao 2013 is stronger |
| Zhang, Lin, Karim: sliding-window fault detection, high-dimensional streams | Different method; Dorgo 2021 covers sliding windows |
| Juneja et al. 2021: control in industrial processes (IOP conference) | Weak venue; Maxim 2019 covers PID in industry |
| Vansovits et al. 2022: MPC technology transfer | Only one useful line, covered by Maxim 2019 |
| Yamini 2026: AI-augmented FTC for electric drives | Low-quality venue, vague evidence |
| Rojas et al. 2022: faults in modular multilevel cascade converters, Part II | Power electronics; hardware-redundancy reconfiguration; Jiang and Amin cover the general idea |

## D5. Literature collection is complete at 15 papers (2026-12-17)
- **Decision:** stop searching. Add a paper only when a specific sentence in the draft needs a citation the set lacks.
- **Why:** every needed category is covered (see `LITERATURE.md`), and writing time matters more before the deadline.

## D6. Thesis split (2026-12-17)
- **Decision:** the main thesis is the testable claim (C beats A on in-spec performance during faults). "AI belongs alongside classical control" is the broader claim, argued in the Discussion.
- **Why:** the experiment can support or reject only the first claim directly.

## D7. Gap statement anchored on Zhang & Gao 2020 (2026-12-17)
- **Decision:** use Zhang & Gao 2020 (RL + PSO FTC on a three-tank test bed) as the main prior work for the gap. They act "as soon as the fault is detected" and state that "the transient process has been omitted" (section V.D). This project measures that transient: detection delay, false alarms and switching cost. Their method also replaces the PID with a learned controller, while this project keeps PID and adds ML supervision, which supports the broader claim.

## D8. Start coding with a feasibility check (2026-12-17, proposed and agreed in principle)
- **Decision:** start the code now, not on Dec 26, and begin with a small check: tank + PI, F1, config A vs. D, to measure how much reconfiguration can help at most.
- **Why:** a PI may tolerate the clogged valve well (see "Known technical risk" in `PROJECT_STATE.md`). If so, the experiment design or the thesis framing has to change, and it is better to know early.
- **Status:** the setup questions were answered (D9–D14). Claude then built the feasibility check **without the student's go-ahead** (see D17). The code is kept as a draft.

## D9. Python project: `ftc`, managed with uv (2026-12-17)
- **Decision:** the code lives in `ftc/` as a uv package project (`uv init --package`): distribution and import name `ftc`, `src/ftc/` layout, Python pinned to 3.13 (`.python-version`). The brief's modules (plant, controllers, tuning, features, detectors, simulate, generate_data, train_detector, experiments, metrics) go in `ftc/src/ftc/`. The brief's `requirements.txt` is replaced by the dependencies in `pyproject.toml`.
- **Why:** `ftc` is short and is the standard abbreviation in the paper; uv was the student's choice.

## D10. Default simulation parameters (2026-12-17)
- **Decision:** use Claude's proposed defaults: A = 0.02 m², a = 5e-5 m², setpoint 0.4 m, pump capacity k_p = 2.8e-4 m³/s (healthy pump command u ≈ 0.5), dt = 0.1 s, 600 s runs, 10 s detector window, debounce N = 20 samples. All values live in `ftc/config.yaml` and can be changed.
- **Out-of-spec band:** true level outside ±5% of the setpoint (±0.02 m). Level only, not outflow.

## D11. If fixed PID vs. oracle (A vs. D) shows little difference under F1 (2026-12-17)
- **Decision:** don't add artificial dynamics just to create a benefit. Report the F1 result honestly as an RQ1 finding ("PI is robust to an outlet clog"), and add **F2 (pump degradation)** as a second main fault.
- **Why:** with λ-tuning, Kc = A/(k_p·λ) does not depend on the valve coefficient c_v, only Ti changes (114 s → 286 s). So a backup PID for F1 is barely different from the nominal one. Kc *does* depend on k_p, so F2 is where reconfiguration can matter physically. Adding actuator lag only to manufacture a benefit would be hard to defend in the paper.

## D12. One backup PID per fault type, not a bank per magnitude (2026-12-17)
- **Decision:** one backup PID per fault type, tuned at the middle of that fault's magnitude range (F1: c_v = 0.55; F2: mid k_p loss).
- **Why:** a bank per magnitude needs the detector to also estimate the fault size (harder classification, more misclassification risk, more code), for a small gain. A single mid-range backup is robust enough. A magnitude bank goes in future work.

## D13. Threshold baseline (B) watches both the level error and `u` (2026-12-17)
- **Decision:** B raises an alarm if |error| **or** |u − u_nominal| stays past a limit for T seconds. Its limits are tuned on the same training scenarios as the Random Forest.
- **Why:** a PI hides slow faults in the level error, while the fault shows in the steady-state `u`. An error-only threshold would lose by design, so an RF win against it would be unfair and easy to criticize. The extra condition costs one line of code.

## D14. Languages (2026-12-17)
- **Decision:** the paper (.docx) is written in **Albanian**. Code, comments, docs, `CLAUDE.md`, figure files and CSVs are in **English**.
- **Effect:** figure labels and captions that go into the paper may need Albanian versions (decide when making the final figures).

## D15. PI tuning: lambda tuning with the SIMC integral rule (2026-12-17). **APPROVED by the student (D20)**
- **Decision:** Kc = tau/(K*lambda), Ti = min(tau, 4*lambda), lambda = 30 s (`controller.ti_rule: simc` in `ftc/config.yaml`). Nominal: Kc = 2.38, Ti = 114 s. Backup F1: Kc = 2.38, Ti = 120 s. Backup F2: Kc = 3.66, Ti = 114 s.
- **Why:** with pure IMC (Ti = tau), the F1 backup gets Ti = 208 s. That weakens the integral action and makes the oracle (D) **worse** than the fixed PI: 40–74% more time out of spec (`results/feasibility_summary_imc.csv`; corrected on 2026-12-24, this entry said 63–74%). Rejecting a slow process's load disturbance this way is a known weakness of IMC; the SIMC cap avoids it.
- **Citation needed:** the student must source a citation for lambda/IMC tuning and the SIMC rule (Skogestad's SIMC paper is the usual one). It is not in `literature/` yet.

## D16. Fault roles after the feasibility check (2026-12-17). **APPROVED by the student (D20)**
Results from `ftc/results/feasibility_summary.csv` (SIMC, 5 seeds, fault at 200 s, 600 s runs): time out of spec, D vs. A.

| Fault | Change with oracle switch (D vs. A) |
|---|---|
| F1 clogged valve (c_v 0.7 / 0.55 / 0.4) | 4–5% **worse** in every case |
| F2 pump degradation (0.8 / 0.65 / 0.5) | 18–97% **better** (abrupt 23–65%, gradual 18–97%) |

- **Decision (per D11):** F2 becomes the main fault for reconfiguration. F1 stays in the study but is handled by **detect and alarm only** (no controller switch), because switching gives no benefit. The detector classifies healthy / F1 / F2.
- **Why:** physics. Kc = A/(k_p*lambda) depends on the pump capacity, not on the valve. The fixed PI's integral action already compensates a clog; a weaker pump lowers the loop gain, and only a retuned Kc restores it.
- **For the paper:** this answers RQ1 directly and is a key finding: reconfiguration pays off only for faults that change the loop gain. It supports the "AI as supervisor" claim (detecting F1 still has maintenance value) and also limits it (switching is not always useful).
- **Alternatives considered:** switch on both faults; F2 only; add pipe delay (rejected by D11) (for example, to keep switching on F1 and report the harm as a false-reconfiguration cost).

## D17. Working agreement with Claude (2026-12-17)
- **Never act without an explicit go-ahead.** No writing code, creating or editing files, installing dependencies or running experiments until the student clearly says so. Answering questions or approving decisions is not a go-ahead. Claude proposes the next step and waits.
- **Explain simply.** The student comes from backend development and has no deep control-theory background. Explain in plain words and analogies first (the "water tank game" style), then give the technical term. Before asking the student to decide something technical, explain what it means in practice.
- **Why:** Claude built the code skeleton and the feasibility check in `ftc/` without being asked, and explained the results with formulas the student couldn't follow.

## D18. The unrequested code stays as a draft (2026-12-17)
- **Decision:** keep the code Claude wrote in `ftc/` as a **draft for the student to review**. Nothing is removed.
- **What it contains (working, tested by running):** `config.yaml`; in `src/ftc/`: `config.py` (loads the settings), `plant.py` (tank physics + valve/pump faults), `controllers.py` (PI with anti-windup and smooth handover), `tuning.py` (controller strength), `simulate.py` (game loop, configs A and D only), `metrics.py` (scoring), `feasibility.py` (A vs. D test). Dependencies numpy, pyyaml and matplotlib were added; outputs are in `ftc/results/` and `ftc/figures/`.
- **Not built:** training data, Random Forest, threshold detector (B), AI detector (C), Monte Carlo runs, paper figures.

## D19. Git repository (2026-12-17)
- **Decision:** the student created a git repo at the project root (branch `main`) and commits in **gitmoji** style (e.g. `:sparkles: Add ...`). Claude may stage files and suggest commit messages when asked; the student makes the commits.
- **Commits so far:**

| Commit | Contents |
|---|---|
| `:memo: Add literature for seminar paper` | The 15 PDFs in `literature/` |
| `:tada: Initialize ftc Python project with uv` | uv setup: `.gitignore`, `.python-version`, `README.md`, `__init__.py`, `pyproject.toml`, `uv.lock` |
| `:wrench: Add simulation config` | `ftc/config.yaml` |
| `:sparkles: Add tank simulation and feasibility check` | The 7 draft modules in `ftc/src/ftc/` (D18) |
| `:bar_chart: Add feasibility check results` | `ftc/results/` (5 CSVs) and `ftc/figures/` (12 plots) |

- **Not committed yet:** `CLAUDE.md`, `docs/`.
- **Notes:**
  - The literature PDFs are publishers' files. Keep the repo private, or remove them before pushing anywhere public.
  - `pyproject.toml` contains the student's name and email (from `uv init`).
  - `results/` and `figures/` are committed, so the numbers quoted in the paper stay fixed.
  - `feasibility_summary_imc.csv` and `feasibility_summary_simc.csv` were made by copying the summary by hand after a run with each `ti_rule`. Rerunning `feasibility.py` only rewrites `feasibility_summary.csv`, which matches the SIMC version.
- **Supersedes:** "git postponed" in `PROJECT_STATE.md` (open question 1).

## D20. D15 and D16 approved (2026-12-17)
- **Decision:** the student accepted the recommended options:
  - **D15, option 1:** tune all PI controllers with **SIMC** (the standard recipe with a limit on the controller's patience).
  - **D16, option 1:** **switch to the backup controller for a weak pump (F2); only raise an alarm for a clogged valve (F1).** The Random Forest classifies healthy / F1 / F2.
- **Terms for the paper:** "nominal controller" (the normal one, always running), "backup / reconfigured controller" (the spare, tuned with SIMC on the faulty tank), "controller reconfiguration" (the switch).
- **Fallback if time runs short:** D16 option 3, F2 only.

## D21. Run length: 600 s for training, 900 s for testing (2026-12-17)
- **Decision:** practice (training) scenarios last **600 s**; test scenarios (the A/B/C/D comparison) last **900 s**. Every test scenario has the same length.
- **Why:** training only needs examples of each fault, not full recovery, so shorter runs keep it fast. Test runs need time to recover, and all of them must be equally long so scores can be compared and averaged fairly. Choosing the length case by case was rejected, because scores depend on run length and it could look like cherry-picking.
- **Code impact (not done yet, needs a go-ahead):** `ftc/config.yaml` has a single `sim.duration: 600.0`. It needs separate train and test durations when the scenario code is built.

## D22. Scenario lists, step 7 (2026-12-17)
- **Decision:** the student gave the go-ahead to build step 7 with Claude's defaults (plan reviewed in 3 rounds). `ftc/src/ftc/scenarios.py` generates two fixed lists from `scenarios:` in `ftc/config.yaml`:

| Setting | Practice (train) | Test |
|---|---|---|
| Games | 240: 80 healthy / 80 F1 / 80 F2 | 100: 30 healthy / 35 F1 / 35 F2 |
| Length | 600 s | 900 s (D21) |
| Fault onset | 100–300 s | 100–400 s |
| Ramp (gradual only) | 60–240 s | 60–240 s |
| F1 valve coefficient / F2 pump factor | 0.4–0.7 / 0.5–0.8 | same |

- **Rules:** exact class counts; half abrupt, half gradual per fault; shuffled order (the fallback "first ~30 test games" stays mixed); separate random stream per split (seed 7 + 1 / + 2); train noise seeds start at 10000, test at 20000 (never shared); a gradual ramp ends at least 60 s before the game ends.
- **Why:** balanced, reproducible, and no leakage between training and testing.
- **Outputs:** `ftc/data/scenarios_train.csv` and `ftc/data/scenarios_test.csv` (`data/` holds generated inputs; `results/` stays for paper numbers). `sim.duration` (600 s) was left unchanged; it is now used only by the feasibility check.
- **Verified:** counts and validation pass; output is identical on a rerun; the train list doesn't change when test counts change; CSVs load back and run in `simulate.run`; the feasibility summary is unchanged.
- **For the Discussion:** a pump factor near 0.5 needs a pump command of about 1.0, so the pump is at its limit. Reconfiguration can't fully help there.

## D23. Features ("clues"), step 8 (2026-12-17)
- **Decision:** built with the student's go-ahead and Claude's defaults (plan reviewed in 3 rounds). `ftc/src/ftc/features.py` turns every **10 s window** (moving **1 s** at a time, `detector.hop_s`) into **7 clues**: `err_mean`, `err_std`, `u_mean`, `u_slope`, `level_slope`, `resid_mean` and `resid_slope`.
- **Rules:** only measured signals (noisy level, pump command, setpoint), never the true level. Windows look only at the past, so they work online. Each window carries its end time for labeling in step 9.
- **Model residual:** `resid` = measured level minus a healthy-tank "digital twin" fed with the same pump commands. Healthy ≈ 0, clogged valve → positive, weak pump → negative.
- **Verified:** constant and ramp signals give the right values; window count 591 per 600 s game; no peeking at future samples; residual exactly 0 in a noise-free healthy run; 42 ms per game; scenarios and feasibility outputs unchanged. Demo: `uv run python -m ftc.features` → `ftc/figures/features_example.png`.
- **Limitation for the Discussion:** the digital twin uses exactly the same equations as the simulated tank, so the residual is "perfect" (zero mismatch when healthy). Real models are never perfect, so detection results may be optimistic. A possible sensitivity test later: add a small model error.
- **Open for step 11:** `detector.debounce_samples: 20` was meant for 0.1 s samples. With one detector decision per 1 s, it must be redefined (in seconds or decisions) when step 11 is built.

## D24. Practice data, step 9 (2026-12-17)
- **Decision:** built with the student's go-ahead and Claude's defaults (plan reviewed in 3 rounds). `ftc/src/ftc/generate_data.py` plays all 240 practice games with **config A only**, computes the 7 clues per window and labels them 0 = healthy, 1 = F1, 2 = F2.
- **Rules:**
  - **Config A only:** the detector must decide before any switch, so it learns faults under the nominal controller.
  - **Label by time:** a window is faulty if its end time ≥ the fault onset.
  - Each row keeps `game_id` (step 10 splits by game), `t_end` and `t_since_onset`.
  - **No test windows created**, to avoid tuning on test data.
- **Outputs:** `ftc/data/train_windows.npz` (7.8 MB: X, y, game_id, t_end, t_since_onset, names) and `ftc/data/train_windows_summary.csv` (one row per game).
- **Result:** 141,840 windows: healthy 54.5%, F1 22.9%, F2 22.5% (imbalanced, so handle it in step 10, e.g. class weights). Mean clues per class: `u_mean` 0.50 / 0.31 / 0.71, `resid_mean` 0.00 / +0.21 / −0.27. The classes separate clearly; see the D23 limitation about the perfect digital twin.
- **Verified:** validation passes (one label switch per faulty game, exactly at the onset); identical output on a rerun; scenarios and feasibility outputs unchanged. Runtime ~27 s.
- **Git note for the student:** the npz is regenerable (deterministic). Committing it (7.8 MB) or ignoring it is the student's choice.

## D25. The two watchmen, step 10 (2026-12-17)
- **Decision:** built with the student's go-ahead and Claude's defaults (plan reviewed in 3 rounds). Added the dependency `scikit-learn` 1.10.
  - `ftc/src/ftc/detectors.py`: `ThresholdDetector` (B) and the Random Forest helpers (C), reused in step 11.
  - `ftc/src/ftc/train_detector.py`: evaluation and final training.
- **B, threshold alarm:** alarm if |`err_mean`| or |`u_mean` − u0| is above the 99.9th percentile of healthy training windows. Limits: 0.62 mm and 0.0015 (u0 = 0.5003). Which fault: pump command above normal → F2, below → F1 (error-only alarm: level low → F2, high → F1).
- **C, Random Forest:** 100 trees, max depth 12, min 10 samples per leaf, balanced class weights, seed 42, no hyperparameter search. Model 0.66 MB.
- **Evaluation:** 5-fold cross-validation split by game (asserted: no game in both train and validation); both detectors on the same folds; B limits taken from the training folds only.
- **Results (window level, out-of-fold; `ftc/results/detector_cv_*.csv`, `ftc/figures/detector_cv_confusion.png`):**

| | Accuracy | Macro F1 | False alarms on healthy windows | F1 recall | F2 recall |
|---|---|---|---|---|---|
| B threshold | 99.11% | 0.9907 | 0.112% | 98.3% | 98.1% |
| C Random Forest | 99.16% | 0.9912 | 0.141% | 98.4% | 98.2% |

  - First 0–10 s after a **sudden** fault: B 77–82% correct, C 83–85%. After a **slow** fault: both 2–4% (the fault is still tiny), and both reach 83–91% at 10–30 s.
  - RF permutation importance: `err_mean` 0.046, `resid_mean` 0.031, `u_mean` 0.007, the rest ≈ 0.
- **Key finding for the paper (RQ2, honest):** at window level, the simple threshold alarm is **almost as good as the Random Forest**. C is only slightly better in the first seconds after a sudden fault. Likely reasons: the process has a single loop with few, clear signals, and the digital twin is perfect (D23). The Random Forest's typical strengths (many variables, complex patterns) don't come into play. This supports "AI as supervisor is useful", but it shows that **for this simple plant, classical supervision is nearly as good**. That's a valid result, and it must be reported as such.
- **Possible follow-ups (not decided; ask the student):** a sensitivity test where the AI might differ, such as model mismatch, more sensor noise, or the sensor-drift fault F3 from the brief. The game-level results (steps 12–13) may also differ from the window-level ones.
- **For step 11:** about 0.1% of healthy windows trigger a false alarm, roughly 1 window per 900 s game, so the debounce rule is what prevents false switches.

## D26. Watchmen in the loop and the debounce, step 11 (2026-12-18)
- **Decision:** built with the student's go-ahead and Claude's defaults (plan reviewed in 3 rounds). `simulate.run` now runs configs **B** (threshold alarm) and **C** (Random Forest) inside the closed loop.
  - Every 1 s, the watchman computes the same 7 clues as offline: a shared `features.clues()` and the online twin `features.HealthyTwin`.
  - It answers healthy / F1 / F2.
- **Debounce (redefines D23's `debounce_samples`):** act only after **N = 6 answers in a row** agree (`detector.debounce_decisions: 6`, i.e. 6 s).
  - F2 run → swap to the F2 backup PI at the next step (bumpless). F1 run → alarm only (D16, `detector.switch_on: [F2]`).
  - **Latched:** no return to the nominal PI, because the watchmen were trained only under it (D24).
  - The F1 alarm doesn't block a later F2 swap.
  - B and C don't know the true fault.
- **How N was chosen (`uv run python -m ftc.debounce` → `ftc/results/debounce_choice.csv`):**
  - Out-of-fold answers on the 240 **practice** games (never test games), replayed with the counter rule for N = 1–15.
  - Rule: the smallest N with zero false swaps and zero false alarms for **both** detectors (one N for fairness).
  - False swaps by N: B 25/13/6/1/1/0, C 37/13/1/1/0/0 for N = 1–6. At N = 6, all 160 faulty games are detected with the correct class and there are no wrong swaps or alarms.
  - Median delay at N = 6: sudden F2 about 7–8 s, slow F2 about 18–19 s. B is about 0.5 s slower than C.
- **Oracle D:** it now follows `switch_on` too. On F1 it gives an alarm at the onset and no swap (= A). `feasibility.py` passes `switch_on=("F1", "F2")`, so its old outputs are unchanged.
- **Demo (`uv run python -m ftc.loop_demo` → `ftc/figures/loop_example.png`, handmade games outside both lists, seed 99000):**
  - F2 (0.65, abrupt): time out of spec A 244 s, B 186 s (swap at 208 s), C 184 s (207 s), D 170 s.
  - F1: B/C alarm after about 7 s; level identical to A.
  - **Healthy game: B made one false swap at 583 s:** noise drift gave 7 threshold alarms in a row. C had none. This is real, not a bug. Zero false swaps in practice doesn't guarantee zero on new games, so step 12 measures the false-swap rate on the 30 healthy test games. N was **not** changed because of the demo, since that would be tuning on unseen data.
- **Verified:**
  - online answers = offline answers on 3 practice games;
  - B/C runs are identical to A until the swap;
  - D on F1 = A;
  - no pump jump at the swap;
  - feature refactor: arrays identical;
  - all old outputs unchanged (scenarios, `train_windows.npz`, feasibility, step 10 CSVs).
- **Speed:** C takes 5.9 s per 900 s game (target was < 5 s), about 10 min for 100 test games. Acceptable.

## D27. Test runs, step 12 (2026-12-18)
- **Full write-up:** `docs/RESULTS.md`.
- **Decision:** built with the student's go-ahead and Claude's defaults (plan reviewed in 3 rounds). `uv run python -m ftc.experiment` plays the 100 test games × configs A/B/C/D (400 runs, parallel, about 3.5 min on 8 cores). Outputs:
  - `ftc/results/experiment_runs.csv` (one row per run);
  - `experiment_summary.csv`, `experiment_detection.csv`, `experiment_confusion.csv`, `experiment_paired_tests.csv`, `experiment_window_metrics.csv`.
- **Pre-registration rule:** the test games were used for the first time here. Nothing (N, limits, RF, gains) is tuned after seeing these results. Any later change must be reported as such in the paper.
- **Results, control (time out of spec, mean over games):**

| Fault | A fixed | B threshold | C Random Forest | D oracle |
|---|---|---|---|---|
| healthy (30) | 0.0 s | 0.0 s | 0.0 s | 0.0 s |
| F1 clogged valve (35) | 214.1 s | 214.1 s | 214.1 s | 214.1 s (alarm only, by design D16) |
| F2 weak pump (35) | 247.6 s | 173.4 s | 174.9 s | 166.9 s |

- **Paired tests on F2** (same game for every config; 95% bootstrap CI, Wilcoxon):
  - **C vs. A: −72.7 s** [−78.8, −66.8], better in 35/35 games, p = 6e-11.
  - **B vs. A: −74.2 s** [−79.8, −69.0], 35/35, p = 2e-7.
  - **C vs. B: +1.5 s** [−0.3, +3.7], p = 0.57: **no significant difference.**
  - D vs. C: −8.0 s (p = 4e-5).
  - D is worse than C in 5 of 35 games (small differences, 0.2–10.7 s; 4 of them gradual faults). The likely reason: swapping before the fault is big isn't always best. This is honest and was not forced.
- **Results, detection:**
  - B and C: **0 false swaps and 0 false alarms** (30 healthy games and before onset), 0 wrong diagnoses, 0 missed (70/70).
  - The game-level confusion matrix is perfect for B, C and D.
  - Median delay: sudden F2 7.5 s (B) vs. 7.4 s (C); slow F2 19.6 s vs. 18.8 s. Each switches at most once (no chattering).
  - The B false swap in the D26 demo didn't recur on the test games.
- **Window level on the test games:** B macro F1 0.994 (CV: 0.991). **C macro F1 0.978 (CV: 0.991)**, and C's F1 recall is 0.928 (CV: 0.984).
  - **Cause:** C fails on F1 windows **more than 500 s after the onset** (recall 0.72; B: 1.00). Practice games (600 s, onset 100–300 s) never go that far past a fault, so the Random Forest has to **extrapolate** outside its training data, and it can't. The simple physical rule doesn't have this problem.
  - There's no game-level effect (the alarm had already fired), but it's a **real ML limitation** for the Discussion: data-driven detectors are only reliable inside the conditions they were trained on.
  - Not fixed, because of the pre-registration rule.
- **Main conclusion for the paper:**
  - RQ1/RQ3 **supported for F2:** ML detection + PID reconfiguration cuts time out of spec by about 29% vs. the fixed PID (A), close to the oracle bound.
  - **RQ2: the simple threshold alarm is just as good as the Random Forest** on this plant, and more robust outside the training range.
  - F1: reconfiguration can't help (D16); detection still works (an alarm for the operator).
- **Verified:**
  - 400 unique rows;
  - no NaN, all runs recovered;
  - B/C without a swap = A exactly;
  - on F1, B/C/D = A;
  - D swaps at onset on all 35 F2 games;
  - at most 1 switch;
  - healthy A has 0 s out of spec (max deviation 0.37 mm).
  - **Serial (1 worker) vs. parallel (8 workers): all 6 CSVs byte-identical.**
  - Earlier outputs unchanged after rerunning `scenarios`, `generate_data`, `feasibility`, `train_detector` and `debounce`.

## D28. Paper figures and tables, step 13 (2026-12-18)
- **Decision:** built with the student's go-ahead and Claude's defaults (plan reviewed in 3 rounds). `uv run python -m ftc.paper_figures [--lang sq|en]` builds everything from the step 12 CSVs.
- **Figures** (300 dpi; Albanian in `ftc/figures/paper/`, English copy in `ftc/figures/paper_en/`):
  1. `fig1_time_out_of_spec`: mean time out of spec per configuration with a 95% bootstrap CI (values in `results/experiment_mean_ci.csv`).
  2. `fig2_example_runs`: level and pump command for one F2 (test_005) and one F1 (test_023) scenario.
     - They were chosen by a fixed rule: the abrupt scenario closest to the group median, so there is no cherry-picking.
     - B is drawn dashed because it overlaps C.
  3. `fig3_paired_differences`: per-scenario paired differences on F2 (C−A, B−A, C−B, D−C), with the mean and 95% CI.
  4. `fig4_detection_delay`: B vs. C delay per scenario, with medians.
  5. `fig5_recall_vs_time`: window recall vs. time since onset. It shows the Random Forest dropping to 0.72 beyond the training horizon on F1 (`results/experiment_recall_by_time.csv`).
- **Tables** (`ftc/results/paper_tables/`, UTF-8 with BOM for Word/Excel, Albanian plus an `_en` copy):
  1. control metrics on F2;
  2. paired tests;
  3. detection;
  4. window metrics, test vs. CV.
- **Style:** fixed categorical colors (A blue, B orange, C aqua, D yellow), thin marks, a legend plus direct labels, one y-axis per panel. Healthy runs (0 s out of spec for all configurations) are mentioned in captions, not plotted.
- **Albanian terms (the student must check):** PI fiks, detektor me prag, orakull, valvulë e bllokuar, degradim i pompës, koha jashtë specifikimit, vonesa e detektimit, i menjëhershëm / gradual, ndërrim, IB 95% (interval besueshmërie). They're all in the `LABELS` / `TABLE_HEAD` dictionaries at the top of `paper_figures.py`.
- **Verified:**
  - asserts: the re-run scenarios reproduce `experiment_runs.csv` exactly (time out of spec, switch time), and the recall by time matches `experiment_window_metrics.csv`;
  - the tables match the source CSVs;
  - every PNG was inspected (label collisions fixed);
  - a rerun gives identical tables and CSVs;
  - the step 12 CSVs are unchanged.

## D29. Simulator verification and necessity audit (2026-12-18)
- **Clean rebuild:** source only (no data, models, results or figures), fresh `uv sync`, the full pipeline run (scenarios → generate_data → feasibility → train_detector → debounce → experiment → paper_figures sq/en, plus the demos). **All 56 generated files are byte-identical to the repo**, models and PNGs included.
  - Not regenerable: `feasibility_summary_imc.csv` / `_simc.csv`. These were hand-copied (D19) and are only evidence for D15.
- **Independent checks against hand calculation (all pass):**
  - operating point u0 = 0.50026;
  - linear model τ = 114.2 s, K = 1.599;
  - SIMC gains Kc = 2.381, Ti = 114.2 s;
  - RK4 matches fine Euler within 1e-6 m;
  - **closed-loop 63% rise time 30.0 s = λ** (the design target is met);
  - steady pump command after a fault matches physics: F1 u = c_v·u0, F2 u = u0/pump factor, both within 0.1%;
  - time out of spec equals a hand count;
  - training and test scenarios and their noise seeds are disjoint;
  - test fault magnitudes lie inside the training range.
- **Necessity audit:**
  - **Needed:** every module in the pipeline above plus `config.yaml`. Each one feeds the paper's numbers, figures or method.
  - **Supporting:** `feasibility.py` (justifies D15/D16).
  - **Not needed (candidates to remove, waiting for the student's decision):**
    - `ftc/__init__.py` `main()` and the `[project.scripts]` entry (uv placeholders);
    - the empty `README.md`;
    - the unused `detector=` parameter of `simulate.run`;
    - `loop_demo.py` + `figures/loop_example.png` (superseded by fig2);
    - the 12 `figures/feasibility_*.png` and `figures/features_example.png` / `detector_cv_*.png` / `rf_feature_importance.png` (not in the paper unless the student wants them in Methods);
    - `data/train_windows_summary.csv` (informational only).

## D30. Unneeded items removed (2026-12-18)
- **Decision:** the student approved removing the D29 candidates. The generating code went too, so reruns don't recreate them.
  - deleted `loop_demo.py` and `figures/loop_example.png` (superseded by fig2);
  - deleted the feature demo (`features.main`, `figures/features_example.png`), so `features.py` is a library only;
  - deleted the plotting in `feasibility.py` (12 `figures/feasibility_*.png`) and `train_detector.py` (`detector_cv_confusion.png`, `rf_feature_importance.png`). Their CSVs remain;
  - deleted `data/train_windows_summary.csv` and its writer in `generate_data.py`;
  - deleted the `detector=` parameter of `simulate.run`;
  - deleted the uv placeholders: `ftc/__init__.py` `main()` (now a docstring), the `[project.scripts]` entry, and `ftc/README.md` plus its `readme` line in `pyproject.toml`;
  - lint (ruff F rules) fixed 2 leftovers: an unused import and a needless f-string.
- **Kept:** all CSV results, models, data, `figures/paper*/`, and the hand-copied `feasibility_summary_imc/_simc.csv` (D15 evidence).
- Everything removed is still in git history.

## D31. Paper format, template and title (2026-12-19)
- **Decision (the student's answers):**
  - **Template:** `TKP_SKIA_Projekt_RaportiTeknik_26171024_GazmendHalili.docx` in the repo root. The student adapted it from the PLC course template (the `.bak` copy is the untouched original). Its look stays: Letter, 1-inch margins, Calibri 11, page numbers, an automatic table of contents, numbered captions.
  - **No specific instructions from the professor:** the format is the student's choice.
  - **Sections, headings in Albanian:** Abstrakti · 1 Hyrje · 2 Rishikimi i literaturës · 3 Metodologjia · 4 Rezultatet · 5 Diskutimi · 6 Përfundimi · Referencat. Front matter: Përmbajtja · Lista e tabelave. This fixes the template's doubled "4".
  - **The literature review is its own section (2).** This supersedes D2's "inside the Introduction". The Conclusion is its own section (6).
  - **References: IEEE** (numbered [1], [2]), not the template's APA.
  - **No figures in the paper, tables only.** The student chose this over using the D28 figures. Results go in tables; the example runs (fig2) are described in text; the content of fig5 comes from `results/experiment_recall_by_time.csv`. "Lista e figurave" comes out of the template. The D28 figures stay in `ftc/figures/paper*/` (possibly for the week 14 slides).
  - **Title:** *Kontroll tolerant ndaj defekteve me detektim të bazuar në mësim makinerik: krahasim me kontrolluesin PID fiks* (fault-tolerant control with ML-based detection, compared with a fixed PID). "Mësimi makinerik" is the professor's own term (lecture 8, slide 2).
  - **Claude edits the `.docx` only when the student says so.** Writing works step by step on the student's instructions (D17). The argument stays the student's own.
- **Why:** these are the student's answers to Claude's questions about the template.

## D32. Course materials as sources (2026-12-19)
- **Decision:** the syllabus and lecture slides in `/home/gazi/Documents/master/kontrolla/` (outside the repo) are allowed sources for background statements. The file names are "Java N.pptx" (java = week); lectures 1–6 and 8 exist. The semester is still running, so more will come. The mapping of slides to paper sections is in `LITERATURE.md`.
- **Syllabus facts:**
  - the seminar paper is 30% of the grade;
  - week 14 is "Prezantimi i punimeve nga studentët" (student presentations);
  - Python is a named course tool;
  - the main textbooks are Åström & Murray (2020) and Raol & Ayyagari (2020).
- **Why:** the student supplied them. Citing the professor's own material ties the paper to the course. The slides support general background only; specific claims still need the papers in `literature/`.
- **IEEE format for a lecture:** `R. Ramadani, "<lecture title>," lecture slides, Teoria e kontrollës dhe praktikës, Univ. "Kadri Zeka", Gjilan, 2026.`

## D33. Reference list: typed by hand, IEEE, provisional order (2026-12-19)
- **Decision:** the reference list is typed into the `.docx` (option b), not kept in Word's source manager. Word's automatic bibliography only lists sources that are already cited, so it would stay empty for now.
- **Order:** IEEE numbers by first citation in the text. The 21 entries are numbered in the planned order of first use (chapter 1 → 2 → 3), following the chapter 1 structure and `LITERATURE.md`. **The numbers are provisional:** renumber after the text is written, and remove any entry that ends up uncited.
- **Contents:** the 15 papers, the 2 syllabus textbooks, and 4 lectures (L4, L5, L6, L8). Lectures L1–L3 were left out (general background only); add them if the text cites them.
- **Verification:** each paper's details were taken from its PDF (first page, running headers, page numbers, DOI). The details the PDFs don't show are listed in `LITERATURE.md` under "Reference check".

## D34. Chapter 1 (Hyrje): structure and way of writing (2026-12-19)
- **Structure** (agreed after two review rounds):
  - lead-in paragraph;
  - 1.1 Kontrolluesit PID dhe defektet në proceset industriale;
  - 1.2 Inteligjenca artificiale në kontroll: zëvendësim apo mbikëqyrje?;
  - 1.3 Problemi kërkimor;
  - 1.4 Qëllimi, hipoteza dhe pyetjet kërkimore;
  - 1.5 Struktura e punimit.
- **What was left out of chapter 1:**
  - there is no separate "contribution and scope" subchapter (the student's call): contribution and scope become 1–2 sentences each at the end of 1.4, and the limitations go to Diskutimi;
  - the gap is only named briefly in 1.3; the full argument goes at the end of chapter 2.
- **Order:** subchapters are written in order (the student's call), not out of order.
- **Way of writing:** at the student's request, Claude writes a draft per subchapter (plan → approval → draft → `.docx`), and the student rewrites it in their own words. This deviates from the default rule "don't ghost-write the argument", by the student's explicit choice. For the argument-heavy parts (1.3, Diskutimi), the student should still bring in their own view.
- **Source rules:**
  - every claim is checked against the PDF or slide before it goes into a draft;
  - interpretation is marked as interpretation;
  - claims are kept consistent with our own results. For example, 1.1 says a fixed PID "mund të mos jetë më i përshtatshëm" (may no longer be suitable), not "fails", because of D16.
- **"PID is the most used" claim:** softened to "një nga metodat më të përdorura" (one of the most used methods), cited to L6 slide 2 [5]. The professor's lecture says exactly that. A stronger, quantified claim needs a new source found by the student (the textbook [4] or an industrial survey).
- **Albanian style:** decimal comma (45,2%) in the text; the tables should match.
- **Raol & Ayyagari [7]:** not used, because the book isn't available to check. It will be removed at renumbering unless it gets cited.

## D35. Raol & Ayyagari removed from the references (2026-12-20)
- **Decision (the student's call):** the syllabus textbook J. R. Raol, R. Ayyagari, *Control Systems: Classical, Modern, and AI-Based Approaches* (old [7]) is removed from the `.docx` reference list.
- **Why:** the text never cites it, and the book is not available to check (D34). IEEE lists only cited sources.
- **Renumbered:** old [8]–[21] became [7]–[20], in the list and in the text (1.2: Jiang [8] → [7], L4 [9] → [8]). This updates the provisional order of D33; the final renumbering after writing still applies.

## D36. Åström & Murray: cite the 2nd edition (2026-12-20)
- **Decision (the student's call):** cite the 2nd edition (v3.1.5, 2020), as reference [4] and the syllabus already do. The student found it and put it in `literature/feedback-system-second-edition.pdf`. The 1st edition (2008), added earlier the same day, was moved to the system Trash.
- **Why:** it is the edition the course names, so [4] stays as it is in the `.docx`.
- **Checked in the 2nd edition:** p. 1-3 supports the general statement in 1.1; p. 1-20 has the ">95% … PID, mostly PI" claim; p. 11-1 has "by far the most common" and the 97% survey quote. Details in `LITERATURE.md`.

## D37. Chapter 1.1 revised from the Åström & Murray book (2026-12-20)
- **Decision (the student's request):** revise the text that cites [4] to match the book (2nd ed.). Only the first paragraph of 1.1 changed; 1.2–1.5 don't use the book.
- **Changes:**
  - Sentence 1 now follows pp. 1-3–1-4: the output is kept near the reference value despite "external disturbances" and "variations in its individual elements" (it used to say "changes in working conditions"). Cited as `[4, pp. 1-3–1-4], [5]`.
  - Two new sentences after the L6 claim: the Desborough & Miller survey quoted on p. 11-1 (over 11,000 controllers in refining, chemicals and pulp and paper; 97% of regulatory controllers use PID), marked as cited by Åström & Murray; and p. 1-20, many of them are really PI because the derivative action is often left out.
- **This updates D34:** the "PID is the most used" claim now has the quantified source D34 asked for. The L6 sentence [5] stays.
- **Kept for later:** p. 11-15 (integral windup) and p. 11-19 (implementation) for Metodologjia; Sec. 13.4, p. 13-27: with gain scheduling, "switches between the controllers do not create undesirable transients (often referred to as the bumpless transfer problem)", which supports our bumpless switch.

## D38. Chapter 1.4: goal, hypothesis, research questions (2026-12-21)
- **Decision (the student approved the plan and the recommended choices):**
  - **One hypothesis, stated generally** (the thesis as planned in the brief), not narrowed to the pump fault (F2). The test set has already been used (D27); narrowing it now would fit the hypothesis to the results (HARKing). Results and Diskutimi report honestly that it holds for F2 and not for F1. No formal H0/H1 pair.
  - **Metrics named in the hypothesis:** time out of the band, IAE, recovery time (time from fault onset until the level is back in band for good, as in `metrics.py`). The text says the hypothesis and metrics were set before the final test experiment.
  - **The threshold alarm (B) is named in 1.4** because RQ2 depends on it; the oracle (D) is left for Metodologjia.
  - **Research questions as a numbered list, abbreviated "PK1–PK4"** (pyetje kërkimore), translated from RQ1–RQ4 in the brief. Later chapters refer to them by these labels.
  - **Contribution and scope** are the closing paragraph (D34). Scope says that by design only the pump fault switches to the backup PI and the valve fault only raises an alarm (D20, decided before the test runs). SIMC is not named yet, because its source (Skogestad) is still missing.
- **Citations:** [7] Jiang for "active FTC"; [4, p. 1-20] for "many PID controllers are really PI". No result numbers in 1.4; "100 test scenarios" is a design number (D22).

## D39. Subchapter 1.5 removed (2026-12-21)
- **Decision (the student's call):** chapter 1 has no "1.5 Struktura e punimit". The heading and its table-of-contents line were removed from the `.docx`, and the lead-in's last sentence now ends "…me qëllimin, hipotezën dhe pyetjet kërkimore." Chapter 1 ends with 1.4 (its contribution-and-scope paragraph closes the chapter).
- **Why:** the paper is short and follows the standard IMRaD order; the table of contents already shows the structure. The section held no argument and no sources. This changes the chapter 1 structure of D34.
- **Citation check of 1.4 (same day):** [7] Jiang, p. 163: "an active FTCS reacts to the system component failures actively by properly reconfiguring its control actions", relying on "a real-time fault detection/diagnosis scheme". [4] Åström & Murray, p. 1-20: "many of these controllers are actually proportional-integral (PI) controllers because derivative action is often not included". Both support the 1.4 sentences.

## D40. Chapter 2 (Rishikimi i literaturës): structure (2026-12-21)
- **Decision (the student approved Claude's proposal):** the chapter heading becomes "2 Rishikimi i literaturës" (was the template's English "2 Literature review"), with six subchapters:
  - 2.1 Kontrolli tolerant ndaj defekteve: Jiang [7], Amin [3], Khan [13];
  - 2.2 Detektimi dhe diagnostikimi i defekteve: nga pragjet te mësimi makinerik: Dai & Gao [10], Leite [11], Aldrich & Auret [14], Dorgo [16];
  - 2.3 Alarmet e procesit dhe vonesa e detektimit: Adnan [15], Dorgo [16];
  - 2.4 Ndërrimi i kontrolluesve: transferimi pa goditje dhe anti-windup: Peng [17], Åström & Murray [4] (pp. 11-15, 13-27);
  - 2.5 Studime të ngjashme: FTC me inteligjencë artificiale: Zhang & Gao [9], Domínguez & Urrea [12], Khan [13], Fernández Mareco [6];
  - 2.6 Përmbledhje dhe boshllëku kërkimor: synthesis; the full gap argument (D34), leading to PK1–PK4.
- **Left out of chapter 2:** Sasse [18] (data leakage) goes to Metodologjia, where the split by scenario is justified. The course slides are mainly for Metodologjia and Diskutimi.
- **Way of writing:** as in D34 (plan → approval → draft → `.docx`), but the student should read each subchapter's papers first; the literature review weighs most in the grade, and its argument should be the student's own. Claude points to the pages to read.
- **Why:** chapter 1 already used Jiang, Fernández Mareco and Zhang & Gao for context; chapter 2 goes deeper and covers all 15 papers by theme, from FTC to detection, alarms, switching and related studies, and ends with the gap.

## D41. Chapter 2.1 Kontrolli tolerant ndaj defekteve (2026-12-21)
- **Decision (the student approved the plan):** three paragraphs, with at most one sentence per paragraph linking to this project.
  1. Fault vs. failure, the goal of FTC, graceful degradation, faults by time (abrupt, incipient, intermittent); link: we simulate abrupt and gradual faults.
  2. Structure of active FTC (FDD, reconfiguration mechanism, reconfigurable controller; like gain scheduling); a pool of controllers designed in advance vs. online synthesis; Khan's "alternate control law is switched" and the false-alarm warning; link: we use the pre-designed approach; Jiang's "relatively little work" integrating FDD and reconfiguration (to be reused in 2.6).
  3. FTC in pumps (Amin): actuator loss (1 − δ) like our pump capacity factor; PID/H∞ and passive FTC for pumps; data-driven methods; FTC is integrating AI/ML; transition to 2.2.
- **Citations, every one checked in the PDFs (PDF page → journal page):** Jiang [7] pp. 163, 166, 167 (PDF page 1 = p. 161); Khan [13] pp. 6, 7–8, 8, 18 (article pages = PDF pages); Amin [3] pp. 2, 8, 9.
- **Kept for later:** Jiang p. 171 (critical reaction time, "buying time") for 2.3/2.6; Jiang p. 169 (industry redundancy, e.g. three smaller pumps) unused for now; Khan p. 23 (AI in FTC is "a fairly recent topic"; AI mostly used for estimation or gain tuning) for 2.5; Khan p. 27 (data-driven methods need large amounts of data) for 2.5/Diskutimi; Amin p. 12 (AI and fuzzy FTC for highly nonlinear systems) for 2.5.

## D42. Chapter 2.2 Detektimi dhe diagnostikimi i defekteve (2026-12-21)
- **Decision (the student approved the plan):** four paragraphs.
  1. Detection vs. diagnosis (Leite); FDD aims (Dai & Gao); the limit-check history, referred back to 1.3 instead of repeated.
  2. Dai & Gao's three categories (model-, signal-, knowledge-based); Leite's similar split with different terms ("knowledge-based" = expert rules for Leite, learned from history data for Dai & Gao), pointed out explicitly; link: threshold alarm B = limit check plus a physical rule (`detectors.py`), RF C = data-driven.
  3. Strengths and weaknesses (Dai & Gao VI.B: knowledge-based depends on training data, "not good at detecting unknown faults"; hybrid schemes preferred); Leite: data-driven FDD spreading, RF a common classifier, barriers (black box, data quality, imbalance).
  4. RF as voting trees (accuracy and diversity); Aldrich & Auret on Tennessee Eastman; Dorgo: trees are interpretable, yet the simple sensor alarm is still the most widespread practice, which motivates B vs. C; transition to 2.3.
- **Aldrich & Auret p. 85, worded with care:** the paper says missed alarms are linked to "the weak extrapolation properties of random forest regression, on which the forward and reverse mappings are based". It is about RF regression in their mapping, not an RF classifier, and the sentence that "this phenomenon" refers to is ambiguous. So 2.2 says only that they attribute "a part of the missed alarms" to it and call for better generalization. The comparison with our late-F1 drop (D27) goes to Diskutimi as "consistent with", not as proof.
- **Page mapping (PDF page → journal page):** Dai & Gao PDF 1 = p. 2226; Aldrich & Auret PDF 1 = p. 79; Dorgo PDF 1 = p. 312; Leite article pages = PDF pages.
- **Kept for later:** Dai & Gao p. 2226 limit-checker quote stays in 1.3 only; Dorgo's nuisance/chattering alarms and time delays/deadbands (abstract, p. 312) for 2.3; Leite p. 23 integration and expertise barriers for Diskutimi.

## D43. Chapter 2.3 Alarmet e procesit dhe vonesa e detektimit (2026-12-21)
- **Decision (the student approved the plan, with yes on both choices):** three paragraphs.
  1. Alarms and limit checking (Adnan: most common method in industry, the threshold sets false vs. missed alarms, definitions); Dorgo: arbitrary thresholds, redundant and chattering alarms, alarm floods; **(a) the Milford Haven example** (275 alarms in the 11 min before the 1994 explosion), marked as cited by Adnan (their ref [1], a secondary source).
  2. Detection delay and the three measures (false alarms, missed alarms, delay); delay-timers, deadbands and filters add delay; on-delay/off-delay definition; Dorgo: retrospective filtering, the trade-off depends on the sector; link: our debounce (D26: N = 6 agreeing answers, 1 per second, latched) is an on-delay timer; **(b) the IID point**: Adnan's expected-delay formulas assume IID data (p. 1320), our overlapping windows are not, so the delay is measured by simulation.
  3. Why delay matters (Jiang p. 171: guaranteed time interval with an upper bound; slower systems more tolerant; "buying time"); one marked reasoning sentence ("Pra, …") on the caution vs. delay trade-off; transition to 2.4.
- **Page mapping:** Adnan PDF 1 = p. 1318; Dorgo PDF 1 = p. 312; Jiang PDF 1 = p. 161. Every quote checked.
- **Not used:** Adnan's worked design example (p. 1326: threshold 0.67, n = 4, expected delay 5.04 samples); could support the Metodologjia text on choosing N.

## D44. Chapter 2.4 Ndërrimi i kontrolluesve (2026-12-21)
- **Decision (the student approved the plan, with yes on both choices):** three paragraphs.
  1. Input limitations and substitutions (Peng p. 48); integrator windup (Åström & Murray p. 11-15); bump transfer (Peng p. 48).
  2. Anti-windup: feed back the difference to the integral (Peng p. 50), back-calculation by Fertik & Ross (p. 51); Åström & Murray's extra feedback path and the reset gain that must not be too large because of noise (p. 11-16); bumpless transfer (Peng p. 52); gain-scheduling switches without transients (Åström & Murray p. 13-27), tied back to Jiang p. 166 in 2.1; anti-windup ≠ bumpless transfer (Peng p. 48).
  3. Bumpless transfer does not guarantee good tracking; conditioned transfer (Peng pp. 52, 56). **(a) Said openly:** our PI uses back-calculation anti-windup (`controllers.py`, Tt = 0.5·Ti in `config.yaml`) and bumpless initialization at the switch (`simulate.py`: `backup.initialize(u_applied=u_prev, …)`), i.e. classic bumpless transfer, not conditioned transfer; so the switch is judged by time out of spec and IAE. Conditioned transfer is a candidate for "future work" in Diskutimi.
- **(b) Peng PDF is a 1996 scan** (Acrobat Capture OCR): the student checks the quoted passages on the page images. Vol. 16, no. 4 is still unverified on the publisher page.
- **Page mapping:** Peng PDF 1 = p. 48; Åström & Murray chapter-page numbers as printed.

## D45. References changed from IEEE to APA 7 (2026-12-21)
- **Decision (the student's request, "Change the IEEE reference to APA"):** the paper uses **APA 7th edition**. This replaces the "References: IEEE" part of D31 and makes D33's IEEE renumbering unnecessary.
- **In-text form (defaults chosen by Claude, matching the existing text):**
  - parenthetical `(Jiang, 2005, p. 163)`; several sources sorted A–Z and joined with ";", e.g. `(Jiang, 2005, p. 167; Khan et al., 2025, p. 8)`;
  - narrative `Jiang (2005, p. 163)` when the name comes right before; if the name appears earlier in the same sentence, it gets the year and the citation at the end becomes `(p. x)`, e.g. `Dai dhe Gao (2013) vërejnë … (p. 2226)`;
  - two authors: "&" in parentheses, "dhe" in the running Albanian text; three or more: "et al." from the first citation; page labels stay "p."/"pp." (chapter pages of Åström & Murray as printed, e.g. p. 11-15).
- **Reference list:** alphabetical (Å sorted as A), hanging indent 0.5", journal + volume and book/lecture titles in italics, DOIs as https://doi.org/… . Sasse et al. now lists all 12 authors (APA 7 lists up to 20). Lectures: `Ramadani, R. (2026a–d). *Title* [Lecture slides]. …`, letters by title A–Z: 2026a = L4 (Kontrolli inteligjent…), 2026b = L6 (Kontrolluesit PID…), 2026c = L8 (Machine Learning…), 2026d = L5 (Modelimi…).
- **Key from the old numbers:** [1] Maxim et al. 2019 · [2] Brásio et al. 2014 · [3] Amin et al. 2026 · [4] Åström & Murray 2020 · [5] Ramadani 2026b · [6] Fernández Mareco & Pinto-Roa 2025 · [7] Jiang 2005 · [8] Ramadani 2026a · [9] Zhang & Gao 2020 · [10] Dai & Gao 2013 · [11] Leite et al. 2025 · [12] Domínguez & Urrea 2025 · [13] Khan et al. 2025 · [14] Aldrich & Auret 2010 · [15] Adnan et al. 2011 · [16] Dorgo et al. 2021 · [17] Peng et al. 1996 · [18] Sasse et al. 2025 · [19] Ramadani 2026d · [20] Ramadani 2026c. `LITERATURE.md` and D33–D44 keep the old [n] labels as internal shorthand.
- **How:** a script converted the 92 citation groups and rebuilt the 20 entries; it checks that no "[n]" citation is left. Each narrative case was read in context afterwards (two bugs fixed before installing: a doubled year, and names followed by a comma).
- **Open:** the heading is still the template's English "References" (Albanian: "Referencat", a template fix still open); uncited entries are removed at the end.

## D46. Citation audit of chapters 1–2 (2026-12-21)
- **What was done (the student's request):** every cited sentence in the `.docx` (91, chapters 1 and 2) was checked against its source at the cited page or slide; the APA conversion (D45) was checked for lost or changed pages (81 paged citations, identical before and after); the 13 DOIs were compared with the PDFs (all match); every in-text name has a reference entry.
- **Result:** no citation is wrong or unsupported. Details and the verified pages are in `LITERATURE.md` ("Citation audit").
- **Proposed fixes, not applied (waiting for the student, D17):**
  1. write the 3 secondary citations in APA "as cited in" form (Desborough & Miller 2002 via Åström & Murray; Bauer et al. 2016 via Maxim et al.; Luo et al. 2007 via Adnan et al.);
  2. add page or slide numbers to the 15 unpaged citations, for consistency with the rest of the paper;
  3. drop "gjerësisht" in 1.1, or support it with Åström & Murray (2020, p. 1-20);
  4. later: cite or remove the 4 uncited entries (Domínguez & Urrea, Sasse, Ramadani 2026c, 2026d) once chapters 2 and 3 are written.
- **Still open from before:** Peng vol. 16, no. 4 (publisher page); Aldrich & Auret pages 79–87 vs. 79–86; the student checks the Peng quotes on the scanned images (D44); the heading "References" → "Referencat".

## D47. Citation audit fixes 1–3 applied (2026-12-21)
- **Decision (the student's request, "fix 1-3"):** 15 text edits in the `.docx`, by a script that requires each old text to occur exactly once.
  1. **Secondary citations in APA "as cited in" form**, Albanian "si citohet në"; the originals are named in the text but not added to the reference list (not read by us):
     - 1.1: "Sipas një ankete të Desborough dhe Miller … (Desborough & Miller, 2002, si citohet në Åström & Murray, 2020, p. 11-1)" (Åström & Murray's [DM02a], 2002, AIChE Symp. Ser. 326);
     - 1.1: "Duke cituar një studim të Bauer et al., … (Bauer et al., 2016, si citohet në Maxim et al., 2019, p. 6)" (Maxim's ref 48, *J. Process Control* 38, 2016);
     - 2.3: Milford Haven "(Luo et al., 2007, si citohet në Adnan et al., 2011, p. 1318)" (Adnan's ref [1]); the earlier "siç e përmendin Adnan et al." was dropped as redundant.
  2. **Pages and slides added:** Maxim (2019, pp. 1, 6); Brásio (2014, p. 15020) and (2014, pp. 15020, 15026); Amin (2026, p. 1); Fernández Mareco & Pinto-Roa (2025, p. 1) and (2025, pp. 2, 11); Dai & Gao (2013, p. 2226); Ramadani 2026b slide 2 (twice); Ramadani 2026a slide 2 and slide 15 (twice). APA 7 uses "slide N" for slide decks.
  3. **"zbatohet gjerësisht"** kept and supported by adding Åström & Murray (2020, p. 1-20) (">95% of all industrial control problems are solved by PID control"), next to Ramadani 2026b slide 2.
- **Left without a page on purpose:** whole-work mentions ("studimi i Zhang dhe Gao (2020)", "Amin et al. (2026) e shqyrtojnë"), which APA allows.

## D48. Audit fix 4: uncited reference entries removed (2026-12-21)
- **Decision (the student's request, "fix 4"):** the 4 entries that no text cites were removed from the `.docx` reference list (APA lists only cited works): Domínguez & Urrea (2025), Sasse et al. (2025), Ramadani (2026c, L8), Ramadani (2026d, L5). The script first checked that none of them appears in the body. 16 entries remain.
- **Why remove now and not later:** citing them needs text that doesn't exist yet (2.5, Metodologjia). Their exact APA entries are kept in `LITERATURE.md` to re-add when they are cited.
- **Lecture letters:** 2026a (L4) and 2026b (L6) are unchanged. When L8/L5 are cited they sort after them and become 2026c/2026d (or 2026c alone if only one is cited). This updates D45's letter list.

## D49. Second citation audit: fixes applied (2026-12-22)
- **Decision (the student's request, "Apply the fixes to the docx and update the docs"):** a second, independent audit compared every citation in chapters 1–2 with its cited page or slide, and the reference details with Crossref. It found errors that D46 had missed; D46's "no citation is wrong or unsupported" is therefore corrected here. No invented source was found.
- **Content fixes in the `.docx`** (wording by Claude; **the student should review the 1.3 sentences**, because they belong to the gap argument):
  1. 2.2: detection vs. diagnosis is on Leite **p. 4**, not p. 5 (the other p. 5 citation is correct);
  2. 1.3: Zhang & Gao also tested a **stuck pump** (60% and 30% opening, pp. 168808–168809); the fault list was incomplete;
  3. 1.3: Zhang & Gao leave out the time from fault **detection** to control action, not from fault **onset**. The text now separates the two and says that this paper studies the longer interval, from onset to the switch;
  4. 1.3: Dai & Gao (p. 2226) link only the **model-based** methods to the limits of threshold checking; data-based methods came later, with more collected data and computing power.
- **Citation fixes:** Khan pp. 7–8 → pp. 8, 20 (graceful degradation); Jiang p. 163 → pp. 161, 163 (passive/active/hybrid); Jiang p. 167 moved next to the definition of residuals, since the three fault types come only from Khan p. 8; 2.1 now says that Khan et al. review industrial robots; Adnan p. 1319 added in 2.3 ("de-bouncer timer" is another name for a delay-timer, which supports our debounce); "slide N" → "Slide N" (APA 7).
- **Reference list, from Crossref:** Aldrich & Auret 43(9), **79–86** (was 79–87); issue numbers added: Adnan 21(9), Amin 8(9), Brásio 53(39), Khan 58(11); Peng 16(4) confirmed and its DOI added (10.1109/37.526915).
- **How:** a script that requires each old text to occur exactly the expected number of times; only `word/document.xml` changed.
- **Not verified:** the originals behind the three secondary citations, and Jiang's details beyond its PDF.

## D50. Final title: the one on the cover page (2026-12-22)
- **Decision (the student's call):** the paper's title is the one already on the cover page of the `.docx`: *Detektimi i defekteve me mësim makinerik në mbikëqyrjen e kontrollit PID*. This replaces the title in D31; the rest of D31 still applies, as updated by D45. The `.docx` did not need a change.
- **Consequence for the text:** the title does not name the controller switching or the comparison with a fixed PID, so the abstract and the introduction must state both clearly (1.4 already does).

## D51. Plan for 2.5 and a comparison table in 2.6 (2026-12-23)
- **Decision (the student approved Claude's plan):** 2.5 has four paragraphs, about 600–700 words.
  1. Where AI enters FTC: fault classification, post-fault gain tuning, learning the post-fault model (Khan pp. 23–25; most AI work in FTC is classification, p. 24). Our Random Forest is in the first group; the backup PI is tuned beforehand, without AI.
  2. Zhang & Gao: the PID is **replaced** by an RL controller after a fault (pp. 168802–168803, 168807–168810). The setup is already in 1.3, so keep it short and focus on the contrast: they replace the PID, we keep it.
  3. Domínguez & Urrea: ML diagnosis, then a fuzzy controller with PID structure is retuned (pp. 7, 12, 17, 21–26, 32). The benefit depends on the fault: average ISE 7.25 → 3.50 (multiple), 3.14 → 2.70 (sensor), 0.49 → 0.44 (actuator). The link to our F1/F2 result is saved for Diskutimi.
  4. Wider evidence and limits: mostly simulation, no standard benchmarks (Fernández Mareco pp. 22–23, 27–28; Khan pp. 26–27). Our study is also simulation only. Bridge to 2.6.
- **2.6 gets a comparison table:** study, process, role of AI, controller after the fault, whether the delay is measured. The full gap argument stays in 2.6 (D40).
- **Who writes:** the student reads the pages and writes rough notes per paragraph first; Claude checks and tightens them. This differs from 2.1–2.4, which Claude drafted.
- **Wording limits:** include the counter-evidence (Fernández Mareco p. 22: intelligent controllers beat PID, also on liquid level); do not claim data leakage in Domínguez & Urrea (the split unit is not clearly stated); write "in the studies reviewed here", not "no one has studied this".
- **When 2.5 is written:** re-add the Domínguez & Urrea entry to the reference list (D48).

## D52. Claude drafts 2.5 (2026-12-23)
- **Decision (the student's call):** Claude writes the draft of 2.5, as for 2.1–2.4. This replaces the "Who writes" point of D51; the rest of D51 still applies.
- **Status:** draft given in the chat, not in the `.docx`. The student reads the cited pages, rewrites the text in their own words and decides when it goes into the `.docx`.

## D53. 2.5 checked and written into the `.docx` (2026-12-23)
- **Decision (the student's go-ahead):** the 2.5 draft (D52) was checked against the PDFs, corrected and written into the `.docx`: four paragraphs, 705 words. The Domínguez & Urrea entry was re-added to the reference list (17 entries; details confirmed with Crossref).
- **Corrections from the check:** Khan p. 27 on data needs is a secondary citation, now "Milecki & Nowak, 2023, si citohet në Khan et al., 2025, p. 27" (the original was not read and is not in the reference list); Domínguez & Urrea pp. 1, 12 for diagnosis plus reconfiguration, and p. 7 for the simulation; Zhang & Gao p. 168807 for the replaced PID; gain tuning is "i realizueshëm" (feasible) up to a point, not "ndihmon"; page-only citations written in full; ISE is the average over three axes; the fuzzy PI level controller was tested on a real plant.
- **Interpretations without a citation:** an accurate diagnosis does not guarantee a large control improvement; computing time is not the full delay; AI can also help inside the controller. The student confirms or changes them.
- **Known:** Khan p. 26 says that computation time is "no more a challenge", while p. 27 says that real-time AI "is still a challenge"; the text follows p. 27. The studies by Fernández Mareco's own group are part of their review (pp. 22–23).
- **How:** a script that only adds the four paragraphs and one reference entry; only `word/document.xml` changed.

## D54. 2.6 with Table 1 written into the `.docx` (2026-12-23)
- **Decision (the student's go-ahead):** 2.6 is in the `.docx`: three paragraphs (358 words) and **Tabela 1**, which compares Zhang & Gao, Domínguez & Urrea and this paper (process, role of AI, controller after the fault, delay from onset to reaction, comparison with a threshold alarm).
- **The gap, as argued:** in the studies reviewed here, (1) the time from fault onset to the reaction, and the time out of limits during it, are not reported; (2) neither study compares its detector with a simple threshold alarm. PK1–PK4 follow from these. The paper says openly that it proposes no new method, but evaluates a combination of known ones. This is interpretation, for the student to confirm.
- **Wording limits:** "nuk raportohet" (not reported), based on a text search of both PDFs; no results of our own in chapter 2.
- **Citations:** the opening reuses Jiang p. 166, Adnan p. 1318, Leite p. 6 and Dorgo p. 312, all rechecked against the PDFs. Table sources: Zhang & Gao pp. 168807–168810; Domínguez & Urrea pp. 7, 12, 17, 22–24, 30–31.
- **Table format (use it for all later tables):** APA 7: bold number, italic title above, horizontal lines only, 10 pt text, "Shënim." below. The number is a Word SEQ field ("Tabela"), so a list of tables can be generated.
- **Not done:** the two template lines under the chapter 2 heading are still there (the student did not ask for their removal).

## D55. Demo app: after the report (2026-12-23)
- **Decision (the student's idea; order agreed):** a short, simple simulation app to demonstrate the project, mainly for the week 14 presentation. **The report comes first**; the app is optional and starts only after the report is finished.
- **Possible exception:** if the presentation date falls before or just after 2027-01-10, a very small version could be built once chapters 3 and 4 are drafted. The date is still to be checked by the student.
- **Proposed scope (not planned in detail yet):** one page; choose the fault (valve or pump), its severity and the configuration (A, B, C or D); plot the level, the allowed band, and the moments of fault and switch. It only calls the existing `simulate.run`. Suggested tool: Streamlit (a new dependency, needs a go-ahead).
- **Limit:** demonstration only. Numbers in the paper still come from `results/` (the 100 test scenarios), and nothing is retuned based on the app (D27).

## D56. Third citation audit, chapters 1–2 complete (2026-12-23)
- **What was done (the student's request):** every cited sentence in chapters 1 and 2 (about 115) was compared with its cited page or slide for source, page and meaning; 2.5 was checked the same day before it was written (D53). The 17 reference entries were compared with the in-text citations and, where they have a DOI, with Crossref.
- **Result:** no wrong source and no wrong page. All 17 entries are cited, and every in-text source is in the list, except the four originals of secondary citations, which stay out on purpose (Bauer, Desborough & Miller, Luo, Milecki & Nowak). Crossref agrees with the entries (Peng: its record has no author field, so the authors were taken from the PDF).
- **Eight paraphrases went slightly beyond or differed from the source. All eight are fixed in the `.docx`** (same day, under the student's goal that paraphrases must not conflict with the sources; script with exact one-time matches):
  1. 2.6, Jiang p. 166: "little work to integrate" detection and reconfiguration is a 2005 statement, written as if current; attribute and date it.
  2. 2.2, Aldrich & Auret p. 85: the weak extrapolation explains why the missed-alarm rate was lower in the residual space than in the feature space, not "a part of the missed alarms".
  3. 1.3, Zhang & Gao p. 168810: "should go into effect as soon as the fault is detected" is a requirement, not an assumption ("supozojnë").
  4. 1.3, Zhang & Gao p. 168807: the PID controls pump 1 only; pump 2 is fixed at 50%, and the new controller drives both.
  5. 2.1, Khan p. 8: incipient faults have "very little effect on the residuals"; "në fillim" (at first) is not in the source.
  6. 1.1, Amin p. 1: "Defekte të ngjashme" (similar to valve stiction) is not in the source.
  7. 2.4, Peng p. 56: "a possible small jump"; "zakonisht" (usually) is not in the source.
  8. 2.4, Åström & Murray p. 11-15: the control stays saturated "even when the error changes"; "ndryshon shenjë" (changes sign) appears only on p. 11-16.

## D57. Plagiarism check of chapters 1–2 (2026-12-23)
- **What was done (the student's request):** word overlap with all 128 course slides (same language), a list of every sentence without a citation, and a manual comparison of the cited sentences with the English source passages. **Not done:** a similarity check against the internet or other students' papers.
- **No uncredited copying found:** every source passage used is credited to its source. Points to improve (proposed, NOT applied):
  1. 1.1: "është një nga metodat më të përdorura në kontrollin automatik" is word for word from L6 slide 2 (10 words), cited but without quotation marks.
  2. Source content where the citation comes only in a neighbouring sentence: 1.2 passive systems (Jiang p. 163); 2.4 first sentence (Peng p. 48) and the two sentences before "Kjo dukuri quhet…" (Åström & Murray p. 11-15).
  3. Cited but very close translations: 1.2 active systems (Jiang p. 163); 2.1 AI in FTC (Amin p. 2), PID/H∞ and passive FTC (Amin p. 8); 2.2 model-based and knowledge-based methods (Dai & Gao pp. 2227, 2234–2235), Random Forest definition and conditions (Aldrich & Auret pp. 79–80); 2.3 Milford Haven and false/missed alarm definitions (Adnan pp. 1318–1319), delay-timers (Adnan p. 1322); 2.4 anti-windup (Åström & Murray p. 11-16).
- **Separate issue:** Claude drafted most of chapters 1–2; the student asks the professor whether this is allowed and must be declared.

## D58. Chapter 3 Metodologjia written into the `.docx` (2026-12-23)
- **Decision (the student approved the plan and asked for it in the `.docx`):** seven subchapters: 3.1 design, 3.2 process model and faults, 3.3 PI controllers and tuning, 3.4 detectors, 3.5 decision and switching logic, 3.6 scenarios, training and validation, 3.7 metrics and statistics. Tabela 2 (configurations), 3 (parameters) and 4 (scenarios), in the D54 format. About 2,450 words, more than the planned 1,600–1,900.
- **Equations:** four, not the three planned: level, outflow, PI law, and the tuning rule (4). The last was added because it shows that Kc depends on the pump and not on the valve, which is the reason for alarm-only on F1.
- **Stated openly in the text:** the preliminary oracle check decided the F2-only switching (F1 4–5% worse, F2 18–97% better); the 4*lambda limit was chosen after a preliminary check; the healthy model is exact; the Random Forest was not optimized; p-values are not corrected for multiple comparisons; the model is not validated against a real process; nothing was changed after the test results.
- **Open:** no source for lambda/SIMC tuning. 3.3 contains the yellow marker "[BURIMI DUHET SHTUAR: Skogestad, 2003]", to be replaced once the student adds the PDF.
- **Also changed:** the chapter title is now "3 Metodologjia" (heading and table of contents), the three template lines under it were removed, and the entries for Ramadani 2026c, 2026d and Sasse were re-added (20 entries).
- **Citations:** each cited page was read before writing. Numbers come from `ftc/config.yaml`, `python -m ftc.tuning`, `models/threshold_detector.json`, the training data and `feasibility_summary*.csv`.

## D59. SIMC source found by Claude at the student's request (2026-12-23)
- **Decision (the student's go-ahead, a one-time exception to D3):** Claude searched the web and saved one paper in `literature/`: Skogestad (2004), the reprint in *Modeling, Identification and Control, 25*(2), 85–120, of the 2003 *Journal of Process Control* article (13, 291–309).
- **Why the reprint:** it is free on the journal's own site, and it is the version actually read, so year and page numbers must be those of the reprint. Details confirmed with Crossref.
- **Checked:** p. 93, eqs. (23)–(24), gives the rule used in the code (with zero time delay).
- **Second paper not saved:** Skogestad & Grimholt (2012, book chapter) covers the same rule; one source is enough.

## D60. Sources for the statistics and scikit-learn (2026-12-23)
- **Why:** a review of every uncited sentence in chapters 1–3 found one real gap, the Wilcoxon test and the bootstrap interval in 3.7. scikit-learn is optional but good practice to cite.
- **Decision (the student's go-ahead, like D59):** Claude saved three freely available papers in `literature/`: Demšar (2006), Hesterberg (2014, arXiv) and Pedregosa et al. (2011).
- **Not used:** Efron & Tibshirani (1986), because its site did not deliver the PDF.
- **To mention in the paper:** Hesterberg warns that percentile intervals are too narrow in small samples. We have 35 F2 scenarios, so the intervals may be slightly narrow.
- **Not cited in the `.docx` yet.**

## D61. Paper text is approved in chat before it goes into the `.docx` (2026-12-23)
- **Correction to D58:** the student had agreed only to a draft of the chapter 3 subchapters. Claude wrote 3.1–3.7 straight into the `.docx` without showing the text first, so **that text is not approved**.
- **Rule (the student's instruction):** plan in chat → draft text in chat, a small part at a time → the student approves that text → only then into the `.docx`. Approving a plan is not permission to write in the `.docx`.
- **Open:** take the chapter 3 text out of the `.docx` (recommended by Claude) or review it in place.

## D62. Four new entries in the reference list, and are they needed? (2026-12-23)
- **Decision (the student's request, only the reference list):** Demšar (2006), Hesterberg (2014), Pedregosa et al. (2011) and Skogestad (2004) added; 24 entries. Hesterberg is cited as the arXiv version, because that is the one read.
- **Validation after reading them** (Skogestad and scikit-learn in full, Demšar and Hesterberg in the relevant parts): keep all four. Skogestad is essential (the tuning rule). Demšar is needed for the Wilcoxon test (pp. 7–8), and Hesterberg for the bootstrap interval (pp. 8–11). Pedregosa et al. is optional: it credits the software and does not explain Random Forest, so Aldrich & Auret stays the source for that.
- **Robustness check of our F2 results** (in memory, not saved in `results/`, so not usable in the paper): with the Holm correction (Demšar pp. 12–13) every conclusion stays the same. The percentile intervals are about 5% too narrow at n = 35 (Hesterberg pp. 49–51); the expanded interval for C − A is about −79.2 to −66.6 s, so the conclusion stays the same.
- **Where they are cited:** Demšar, Hesterberg and Pedregosa et al. only in chapter 3. They are tools, not research on the topic, so they stay out of the literature review (the student agreed).

## D63. Skogestad paragraph added to 2.1 (2026-12-23)
- **Decision (the student approved the plan and then the exact text):** one paragraph (178 words) in 2.1, between the paragraph on active FTC (Jiang) and the one on Amin et al. It explains how a backup controller can be tuned in advance.
- **Why 2.1 and not 2.4:** 2.1 introduces the pre-designed backup controller but did not say how it is tuned, and no title or transition had to change.
- **Checked:** pp. 85, 91, 93, 94 and 111 were compared with the draft again. Two sentences were made more exact before writing: the integral time limit applies to processes with a time constant much larger than the delay, and to input disturbances; the paper gives insight into retuning, not a full procedure.
- **Our own reasoning, marked as such in the text:** Skogestad does not deal with faults; the link to the weaker pump (lower process gain) is ours.

## D64. Chapter 3 kept, checked and corrected (2026-12-23)
- **Decision (the student):** the chapter 3 text stays in the `.docx` (closes the open point of D61). The student approved the exact text of the five corrections below, not yet the rest of the chapter.
- **Check:** all 13 citations were compared with the source page: source, page and content match. The main numbers match the config, the tuning output, the threshold file, the training data and the CSVs. In `experiment_runs.csv`, B, C and D have the same control metrics as A in all F1 scenarios.
- **Not provable from the files:** "nothing was changed after the test results" rests on this log.
- **Corrections applied:**
  1. 3.1 (Ramadani 2026d, slide 7) and 3.6 (2026c, slide 15) reworded: they were almost word for word from the slides.
  2. 3.3: the yellow marker replaced with (Skogestad, 2004, p. 93), plus a note that the model has no time delay.
  3. 3.4: added that scikit-learn averages the trees' probabilities; Aldrich & Auret (p. 80) describe a simple majority vote.
  4. 3.7: Hesterberg (pp. 8–9, 49), Demšar (p. 7) and Pedregosa et al. cited, with one sentence saying that such intervals tend to be slightly narrow in small samples (35 scenarios per fault).
  5. 3.4: Aldrich & Auret (p. 82) cited for percentile limits; the value 99.9 is our own choice.

## D65. Every chapter has an opening paragraph; the one for chapter 3 is written (2026-12-24)
- **Rule (the student's instruction):** no chapter goes without an opening paragraph between its heading and its first subchapter.
- **Applied:** chapter 3 went straight from the heading to 3.1. The student approved the exact text in chat, and it was then written into the `.docx`, in the style of the chapter 1 opening. It only outlines 3.1–3.7, so it has no citations.
- **Chapter 2, same day:** the two template lines under its heading were replaced with an opening paragraph whose exact text the student approved.
- **Open:** the openings for Results, Discussion and Conclusion are drafted together with those chapters. "Inteligjenca artificiale" and "mësimi makinerik" are used in chapters 1–2 without a definition.

## D66. Subchapter 3.1 reviewed and revised (2026-12-24)
- **Review:** the only citation (Ramadani, 2026d, Slide 7) has the right source and slide; one phrase was looser than the slide ("nuk ka një pajisje reale") and is now corrected. The design claims match the code.
- **Changes (the student approved the exact text, then written into the `.docx`):** two paragraphs replaced, Tabela 2 unchanged.
  1. Differences come only from the configuration (30 test scenarios have no fault).
  2. PK4: what goes beyond training is the time after the fault (about 800 s against 500 s), not the fault types or sizes.
  3. Advantages of simulation stated separately; no risk to equipment and exact repetition are our own reasoning.
  4. PK1 compares A with and without faults; PK3 is visible only for F2; C–D shows the cost of delay and detector errors.
  5. Size of the experiment: 100 scenarios x 4 configurations = 400 simulations.
- **To remember for Results/Discussion:** the effect long after the fault was noticed in the test results, so report it as an observation, not as a prediction.

## D67. Subchapter 3.2 reviewed and revised (2026-12-24)
- **Review:** 3.2 had no citations. The equations match `plant.py`, and Tabela 3 matches `config.yaml` and the tuning output.
- **Changes (the student approved the exact text, then written into the `.docx`):** three paragraphs and the note under Tabela 3; equations and table values unchanged.
  1. Citations added: Åström & Murray (2020, p. 5-35, Exercise 5.2) for the basic tank model, and Amin et al. (2026, p. 8) for the pump fault as a multiplying factor. u, c_v and γ are named as our additions to the model.
  2. Torricelli's law gives the outlet velocity; equation (2) is based on it.
  3. The controller reacts to both faults; what differs is how far the level goes and how long the return takes.
  4. Physical limit: at γ = 0.5 holding the level needs about 100% pump command.
  5. Inflow named, initial state stated, F1 called a partial clog, fault ranges stated as our choice.
  6. The table note points to 3.3 for λ and the PI controllers.
- **Not cited:** Runge–Kutta (standard method, no source in `literature/`).

## D68. Subchapter 3.3 reviewed and revised (2026-12-24)
- **Review:** the 4 citations have the right source, page and content; equations and values match the code. The method name was loose, and several steps were missing.
- **Changes (the student approved the exact text, then written into the `.docx`):** four paragraphs; equations (3) and (4) unchanged.
  1. Kc and Ti are both attributed to SIMC (Skogestad, 2004, p. 93), no longer split into "lambda" and "SIMC".
  2. λ defined (Skogestad's τc); 30 s is our choice, about a quarter of the process time constant.
  3. The 4λ limit: reason cited (Skogestad p. 91), used only in the preliminary check of a valve backup, no effect on the two final controllers (120 s > 114 s).
  4. The integral starts at the holding command, about 0.50.
  5. Why Kc does not depend on the valve: a clog raises K and τ by the same factor.
  6. Added: K ≈ 1.60 m, τ ≈ 114 s, anti-windup time constant of half Ti, and Skogestad p. 93 for PI from a first-order model.
- **Also corrected:** the percentage in D15 (see the note there).

## D69. Subchapter 3.4 reviewed and revised (2026-12-24)
- **Review:** the 3 citations have the right source, page and content; all numbers match the code.
- **Changes (the student approved the exact text, then written into the `.docx`):** four paragraphs.
  1. Limit of the B–C comparison stated: B uses 2 features, C uses 7 including the model residual, so a better C can't be credited to machine learning alone.
  2. The healthy model is not corrected with measurements, so the residual doesn't return to zero after a fault.
  3. The Random Forest learns from labelled windows (labelling in 3.6).
  4. The 99.9 percentile is our choice: about 1 in 1,000 healthy windows exceeds each threshold (checked on the training windows: 0.10% each).
  5. "Dritare" defined; the first decision comes after 10 s.
  6. Pedregosa et al. (2011) cited for the library only; it does not cover Random Forest, so it does not support the averaging sentence.
- **To remember for the Discussion:** point 1 limits what can be concluded for PK2.

## D70. Subchapter 3.5 reviewed and revised (2026-12-24)
- **Review:** both citations (Adnan p. 1322, Peng p. 52) have the right source, page and content; the numbers match `debounce_choice.csv` and `feasibility_summary.csv`.
- **Changes (the student approved the exact text, then written into the `.docx`):** paragraph 1 revised, paragraph 2 (pump switch) unchanged, paragraph 3 revised and split in two.
  1. Six decisions, one per second, add about 5 s of delay (not 6 s).
  2. How N was chosen: 1–15 tried, answers from models that had not seen the scenario; no guarantee for new scenarios.
  3. Size of the preliminary check: 3 fault sizes, sudden and gradual, 5 noise repetitions; used only for the design.
  4. F2 improvement split up: 97% only for the mildest gradual fault, 18–65% for the other five cases.
  5. Why switching hurts for F1: Kc stays the same, Ti rises from 114 s to 120 s.
  6. Any other answer resets the counter; a valve alarm doesn't block a later pump switch.

## D71. Subchapter 3.6 reviewed and revised (2026-12-24)
- **Review:** Sasse p. 8 is correct; Ramadani 2026c slide 15 was worded too strongly ("vetëm"). Tabela 4 and the window counts match the data. In git, `config.yaml` and `models/` are unchanged since the commit that added the test results (2723ab4); git can't show what happened before it.
- **Changes (the student approved the exact text, then written into the `.docx`):** three paragraphs became four; Tabela 4 unchanged.
  1. Slide 15 paraphrased to its real meaning. Independent data: met. Different conditions: only partly met (new, longer scenarios, but the same fault types and ranges), so the results don't cover other faults.
  2. Cross-validation was used to evaluate the detectors and choose N; the final Random Forest and thresholds use all 240 training scenarios.
  3. Labelling effect stated: under 5% of the first-10-s windows of gradual faults are recognized in cross-validation (1.5–4.3% in `detector_cv_recall_by_time.csv`).
  4. Why "no fault" is the largest class, and why the test has 30 fault-free scenarios.
  5. Uniform distribution, and the 9 of 10 seconds shared by neighbouring windows.

## D72. Subchapter 3.7 reviewed and revised; chapter 3 fully approved (2026-12-24)
- **Review:** all 7 citations have the right source, page and content.
- **Changes (the student approved the exact text, then written into the `.docx`):** paragraph 1 unchanged, the other three revised, the statistics paragraph split in two.
  1. Tests cover only time out of spec and IAE. Recovery time (part of the hypothesis) and maximum deviation are descriptive, without a test (the student's choice).
  2. The five F2 pairs are listed (C–A, B–A, C–B, D–C, D–B): 10 tests, not corrected.
  3. Significance level 0.05 (not written down before the test; it matches the 95% intervals). Small values are reported as p < 0.001, because SciPy mixed exact and approximate calculations.
  4. Ties are left out by SciPy, so their number is reported separately (C–B, time out of spec: 17 of 35).
  5. Percentile bootstrap named; Demšar p. 8 cited (no normality needed).
  6. "Missed" fault defined; window-level scores come from the configuration A test runs.
  7. Ramadani 2026d slide 9 cited for Python, NumPy and SciPy.
- **Obligations for Results:** report ties, use p < 0.001, give recovery time without a test.
- **Open:** `ftc/pyproject.toml` doesn't list SciPy, although `experiment.py` imports it (it is installed through scikit-learn).

## D73. Template leftovers fixed and open items closed (2026-12-25)
- **Template (applied to the `.docx` with the student's go-ahead, headings as in D31):** Abstrakti, 4 Rezultatet, 5 Diskutimi, 6 Përfundimi, Referencat, Përmbajtja and Lista e tabelave; the empty "Table of Figures" removed. The same names were changed in the table of contents.
- **Left for the end:** the contents need Update Field in Word (3.1–3.7 and page numbers are missing). The list of tables is plain placeholder text, not a field, so Update Field won't fill it; it has to be built. The hint lines under the unwritten chapters stay until each chapter is written.
- **D57:** the close translations stay as they are (the student's decision). The missing neighbouring citations are added to the `.docx`, wording unchanged, after the student approved the exact text: Jiang p. 163 (1.2, passive systems), Peng p. 48 (2.4, first sentence), Åström & Murray p. 11-15 (2.4, two sentences on windup). All checked against the PDFs.
- **SciPy (D72):** added to `ftc/pyproject.toml` by the student.
- **Docs corrected:** debounce delay (about 5 s) in `RESULTS.md` and `PROJECT_STATE.md`; the outdated "SIMC still needs a citation" note.
