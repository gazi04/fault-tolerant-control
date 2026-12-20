# Project State

> Living status file. Read it at the start of every session, and update it at the end of any session that changes something.
> Last updated: 2026-12-19

## One-line purpose

Use the literature and a small Python simulation to test whether a machine-learning fault detector, which switches a classical PID loop to a pre-tuned backup PID, keeps an industrial tank process within specification during faults better than a fixed PID. The result shows whether AI is more useful supervising classical control than replacing it.

## Thesis

- **Main (testable) thesis:** combining ML fault detection with classical PID reconfiguration keeps an industrial process within specification during faults better than a fixed PID. The simulation tests it: config C vs. A on time out of spec, IAE and recovery time (RQ1, RQ3).
- **Broader claim:** AI adds the most value alongside classical control (diagnosis and supervision), not as a replacement. Argue it in the Discussion from the main result plus the literature; it is not tested directly.
- A negative result is acceptable and must be reported honestly.

Research questions RQ1–RQ4 are listed in `Control_Theory_Seminar_Project_Brief.md`, section 3.

## Deliverable

- Seminar paper, **.docx, IMRaD format, written in Albanian** (code and docs in English, D14). **30% of the course grade** (syllabus, D32), and the course fails without it.
- Title: *Kontroll tolerant ndaj defekteve me detektim të bazuar në mësim makinerik: krahasim me kontrolluesin PID fiks* (D31).
- Template: `TKP_SKIA_Projekt_RaportiTeknik_26171024_GazmendHalili.docx` (repo root); IEEE references, no figures, tables only (D31).
- **Deadline: 2027-01-10, 23:59 Europe/Tirane.**
- Presentation in week 14: the syllabus schedules "Prezantimi i punimeve nga studentët" (D32).
- The paper is the student's own work. Claude helps with structure, clarity, checking and the code.

## Goals and steps

Status keys: `[x]` done, `[~]` in progress, `[ ]` not started.

### G1. Literature: collect sources
- [x] Find candidate papers (the student, on Google Scholar)
- [x] Screen them and remove off-topic or weak ones (see `DECISIONS.md`, D4)
- [x] Final set: 15 papers in `literature/`, mapped in `LITERATURE.md`
- [ ] Optional: 1 paper on ML detection plus controller switching on a process
- [ ] Optional: the original source of the "PID loses 60% of its performance in 6 months" claim (Maxim 2019, their ref [48])
- [x] Course materials: syllabus, 2 textbooks and the lecture slides (1–6, 8), mapped to paper sections in `LITERATURE.md` (D32). More lectures will follow.

### G2. Simulation and code
- [x] Answer the setup questions (D9–D14)
- [x] uv project created by the student: `ftc/` (package `ftc`, `src/` layout, Python 3.13)
- [~] Project skeleton, **draft written by Claude without a go-ahead; committed by the student, content review still open** (D18): `config.yaml`, dependencies (numpy, pyyaml, matplotlib), `plant.py`, `controllers.py`, `tuning.py`, `simulate.py` (configs A and D), `metrics.py`
- [~] **Feasibility check**, also part of the draft (`uv run python -m ftc.feasibility`): healthy run stays in band (max deviation 0.3 mm). F1: oracle 4–5% worse than the fixed PI. F2: oracle 18–97% better. See D15 and D16.
- [x] Experiment design approved: SIMC tuning; switch on F2, alarm only on F1 (D20)
- [x] Run length decided: 600 s training, 900 s testing (D21). Config not yet changed.
- [x] **Step 7, scenario lists** (`uv run python -m ftc.scenarios`): 240 practice games (600 s) and 100 test games (900 s) in `ftc/data/` (D22)
- [x] **Step 8, features** (`features.py`, a library since its demo was removed in D30): 7 clues per 10 s window, every 1 s (D23)
- [x] **Step 9, practice data** (`uv run python -m ftc.generate_data`): 141,840 labeled windows from 240 games (D24)
- [x] **Step 10, the watchmen** (`uv run python -m ftc.train_detector`): threshold alarm B and Random Forest C trained and cross-validated by game (D25). **Window level: B ≈ C (99.1% vs. 99.2%).**
- [x] **Step 11, watchmen in the loop** (`uv run python -m ftc.debounce`; the demo `loop_demo` was removed later, D30): configs B and C run in `simulate.run`; debounce N = 6 answers (6 s) chosen on practice data; swap on F2, alarm on F1 (D26)
- [x] **Step 12, test runs** (`uv run python -m ftc.experiment`): 100 test scenarios × A/B/C/D (D27; full results in `docs/RESULTS.md`). F2: C −29% time out of spec vs. A, **B ≈ C** (no significant difference); 0 false swaps
- [x] **Step 13, paper figures and tables** (`uv run python -m ftc.paper_figures [--lang sq|en]`): 5 figures in `ftc/figures/paper/` (Albanian) and `paper_en/`, 4 tables in `ftc/results/paper_tables/` (D28). **Simulator part (G2) complete.**

### G3. Paper (.docx, IMRaD; format in D31)
- [x] Format decided: Albanian headings, separate literature review, IEEE, no figures (D31)
- [x] Title chosen (D31)
- [ ] Read the 15 papers; take notes per paper (system, method, result, limitation). The student has only read the abstracts so far; Claude helps later.
- [ ] Fix the template: Albanian headings, numbering (doubled "4"), remove the sample figure and table and "Lista e figurave", fill in the title. Only when the student says so (D31).
- [~] 1 Hyrje (Introduction, D34): headings, lead-in, **1.1 and 1.2 drafted by Claude and in the `.docx`** (the student rewrites them in their own words). Still to do: 1.3, 1.4, 1.5.
- [ ] 2 Rishikimi i literaturës (literature review)
- [ ] 3 Metodologjia (Methods)
- [ ] 4 Rezultatet (Results, tables only; numbers only from `results/`)
- [ ] 5 Diskutimi (Discussion: thesis supported or not, trade-offs, limitations)
- [ ] 6 Përfundimi (Conclusion and future work)
- [ ] Abstrakti (write it last)
- [~] Referencat: IEEE list of 21 entries in the `.docx`, details checked against the PDFs (D33). **Numbers are provisional**; renumber after writing. A few details are still open (`LITERATURE.md`, "Reference check").
- [ ] Proofread and check the table numbering; submit before the deadline

### G4. Presentation (week 14)
- [ ] Slides. The syllabus schedules student presentations in week 14 (D32). The D28 figures can be reused here.

## Timeline (from the brief)

| Dates | Work |
|---|---|
| Dec 17–24 | Read the papers; draft the Introduction and literature review; finalize the title |
| Dec 26–Jan 3 | Build the simulation; run experiments; figures and tables. (A draft of the first part already exists, see D18.) |
| Jan 4–8 | Methods, Results, Discussion, Abstract |
| Jan 9–10 | Verify citations, proofread, submit |

Fallback if behind: F2 only, configs A and C, about 30 scenarios (D20). The literature review and Discussion must be complete regardless.

## How we work (D17)

- **Claude never acts without an explicit go-ahead from the student**: no code, file edits, installs or runs until asked. It proposes the next step and waits.
- **Explain simply:** plain words and analogies first, technical terms after. The student has no deep control-theory background.

## Open questions (waiting for the student)

Answered on 2026-12-17: Python setup (D9), defaults (D10), small A–D gap (D11), backup bank (D12), threshold signals (D13), spec band (D10), language (D14).

1. ~~Git repo~~ **Done:** the student created the repo and made 5 commits (D19). `CLAUDE.md` and `docs/` aren't committed yet.
2. ~~Grading rubric~~ **Answered:** no specific instructions; the format is the student's choice (D31). The paper is 30% of the grade (D32).
3. ~~Slides for week 14~~ **Answered:** the syllabus schedules presentations in week 14 (D32). Still to do, after the paper.
4. Review the draft code in `ftc/` (D18). The student committed it, so it stays; a review of the content is still open.
5. ~~D15 and D16~~ **Approved** (D20).
6. ~~Run length~~ **Decided** (D21).
7. Mark PDFs as binary? Git treats `overview-of-leakage-scenarios-in-supervised-ml.pdf` as text. A `.gitattributes` file with `*.pdf binary` would fix it (optional).

## Feasibility result (from the draft code; replaces the earlier "known technical risk")

**In simple words:** when the pump gets weaker, the controller must push harder, and the backup controller does exactly that, so swapping helps a lot. When the valve clogs, the normal controller already copes, so swapping changes almost nothing (it is even slightly worse).

**Technical:** the predicted risk was confirmed and quantified (D16). Kc = A/(k_p*lambda) does not depend on the valve coefficient, so a backup PID for a clogged valve can't help: the oracle switch is 4–5% worse than the fixed PI. A weaker pump (F2) lowers the loop gain, and the retuned backup cuts time out of spec by 18–97%. Pure IMC tuning (Ti = tau) made the F1 backup much worse; the SIMC integral rule fixes that (D15). The SIMC/IMC tuning method still needs a citation (not in `literature/`). (The feasibility figures were removed in D30; the numbers are in `ftc/results/feasibility_summary.csv`.)

## Next action

**Waiting for the student. Nothing starts without a go-ahead (D17).**
1. The simulator (G2) is complete (steps 1–13, D22–D30).
2. **The paper (G3) has started.** Format and title are decided (D31); course materials are mapped (D32). Suggested writing order:
   1. Metodologjia: the facts are all known from the code.
   2. Rezultatet: tables only.
   3. Rishikimi i literaturës, after reading.
   4. Hyrje.
   5. Diskutimi and Përfundimi.
   6. Abstrakti.
   - Key results (D27): reconfiguration helps on F2 (−29%); the simple alarm is as good as the AI; the AI fails outside its training range (late F1 windows). This last point matches lecture 8, slide 17 ("Siguria e ML").
3. In parallel, the student reads the 15 papers. Claude helps with the literature review later, when asked.
4. Chapter 1 (D34): the lead-in, 1.1 and 1.2 are in the `.docx`. **Next: 1.3 Problemi kërkimor** (plan → approval → draft → `.docx`), then 1.4 and 1.5.
5. Still missing: a source for the SIMC tuning method (Skogestad), needed for Metodologjia. Optional: a stronger source for "PID dominates industry" (D34 uses the softer claim from L6).

## Session log

- **2026-12-19 (3):** Subchapters 1.1 and 1.2 planned, drafted and written into the `.docx`; all quotes checked against the PDFs and slides. Way of writing and chapter 1 rules recorded (D34).
- **2026-12-19 (2):** Chapter 1 structure agreed. The 5 subchapter headings and the lead-in paragraph were written into the `.docx`. The literature was checked against the PDFs, and an IEEE list of 21 references was written into the `.docx` (D33).
- **2026-12-19:** The student committed step 13 and the D30 code cleanup in 6 grouped commits. The report template and the course materials (syllabus, lectures 1–6 and 8) were read. Paper format and title decided (D31); course materials mapped as sources (D32).
- **2026-12-18 (7):** Unneeded items removed with the student's approval (D30). The pipeline was rerun, and every remaining output is byte-identical.
- **2026-12-18 (6):** Simulator verified: a clean rebuild is byte-identical (56 files), and the independent physics/control checks pass. A necessity audit lists removal candidates (D29). Nothing removed.
- **2026-12-18 (5):** Step 13 (paper figures and tables) planned in 3 review rounds, built and verified (D28). Not committed yet.
- **2026-12-18 (4):** `CLAUDE.md` updated with the student's approval: docs map incl. `RESULTS.md`, D17 working rules, all step 7–12 commands, module overview, pre-registration rule, git status.
- **2026-12-18 (3):** Results written up in `docs/RESULTS.md` (all numbers from `ftc/results/experiment_*.csv`). Verification complete: serial vs. parallel identical; earlier outputs unchanged.
- **2026-12-18 (2):** Step 12 (test runs) planned in 3 review rounds, built and verified (D27). Not committed yet.
- **2026-12-18:** Step 11 (watchmen in the loop, debounce N = 6) planned in 3 review rounds, built and verified (D26). Not committed yet.
- **2026-12-17 (late night, 7):** Step 10 (detectors) planned in 3 review rounds, built and verified (D25). Finding: B ≈ C at window level. Not committed yet.
- **2026-12-17 (late night, 6):** Step 9 (practice data) planned in 3 review rounds, built and verified (D24). Not committed yet.
- **2026-12-17 (late night, 5):** Step 8 (features) planned in 3 review rounds, built and verified (D23). Not committed yet.
- **2026-12-17 (late night, 4):** With the go-ahead, step 7 (scenario lists) was planned in 3 review rounds, built and verified (D22). Not committed yet.
- **2026-12-17 (late night, 3):** Run length decided: 600 s training, 900 s testing (D21).
- **2026-12-17 (late night, 2):** The student approved D15 and D16 (D20).
- **2026-12-17 (late night):** The student set up git and committed the literature, the uv setup, `config.yaml`, the draft code and the feasibility outputs (D19). Docs updated.
- **2026-12-17 (night):** The student pointed out that the code was written without being asked. Working agreement D17 (no action without a go-ahead; explain simply). The code is kept as a draft (D18); D15 and D16 are marked as proposals.
- **2026-12-17 (evening):** Student decisions D10–D14. Claude then built the skeleton and the feasibility check **unrequested**. Finding: F1 reconfiguration doesn't help, F2 does (proposals D15, D16).
- **2026-12-17 (later):** Student created the uv project `ftc/`. Project name decided (D9).
- **2026-12-17:** Analyzed the brief. Decided on the paper format (.docx, IMRaD). Separated the main thesis from the broader claim. The student collected literature; 11 papers were removed after review, leaving 15. Agreed to start the code with a feasibility check. Created `docs/PROJECT_STATE.md`, `docs/DECISIONS.md`, `docs/LITERATURE.md` and `CLAUDE.md`.
