# Project State

> Living status file. Read it at the start of every session, and update it at the end of any session that changes something.
> Last updated: 2026-12-25

## One-line purpose

Use the literature and a small Python simulation to test whether a machine-learning fault detector, which switches a classical PID loop to a pre-tuned backup PID, keeps an industrial tank process within specification during faults better than a fixed PID. The result shows whether AI is more useful supervising classical control than replacing it.

## Thesis

- **Main (testable) thesis:** combining ML fault detection with classical PID reconfiguration keeps an industrial process within specification during faults better than a fixed PID. The simulation tests it: config C vs. A on time out of spec, IAE and recovery time (RQ1, RQ3).
- **Broader claim:** AI adds the most value alongside classical control (diagnosis and supervision), not as a replacement. Argue it in the Discussion from the main result plus the literature; it is not tested directly.
- A negative result is acceptable and must be reported honestly.

Research questions RQ1–RQ4 are listed in `Control_Theory_Seminar_Project_Brief.md`, section 3.

## Deliverable

- Seminar paper, **.docx, IMRaD format, written in Albanian** (code and docs in English, D14). **30% of the course grade** (syllabus, D32), and the course fails without it.
- Title: *Detektimi i defekteve me mësim makinerik në mbikëqyrjen e kontrollit PID* (D50, replaces the title in D31).
- Template: `TKP_SKIA_Projekt_RaportiTeknik_26171024_GazmendHalili.docx` (repo root); APA 7 references (D45; was IEEE in D31), no figures, tables only (D31).
- **Deadline: 2027-01-10, 23:59 Europe/Tirane.**
- Presentation in week 14: the syllabus schedules "Prezantimi i punimeve nga studentët" (D32).
- The paper is the student's own work. Claude helps with structure, clarity, checking and the code.

## Goals and steps

Status keys: `[x]` done, `[~]` in progress, `[ ]` not started.

### G1. Literature: collect sources
- [x] Find candidate papers (the student, on Google Scholar)
- [x] Screen them and remove off-topic or weak ones (see `DECISIONS.md`, D4)
- [x] Final set: 15 papers in `literature/`, mapped in `LITERATURE.md`
- [x] Textbook Åström & Murray in `literature/feedback-system-second-edition.pdf`: the 2nd edition (v3.1.5, 2020), matching [4]; checked (2026-12-20, D36)
- [ ] Optional: 1 paper on ML detection plus controller switching on a process
- [ ] Optional: the original source of the "PID loses 60% of its performance in 6 months" claim (Maxim 2019, their ref [48] = Bauer et al., "The current state of control loop performance monitoring—A survey of application in industry", *J. Process Control*, 2016)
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
- [x] **Step 11, watchmen in the loop** (`uv run python -m ftc.debounce`; the demo `loop_demo` was removed later, D30): configs B and C run in `simulate.run`; debounce N = 6 answers (about 5 s, D70) chosen on practice data; swap on F2, alarm on F1 (D26)
- [x] **Step 12, test runs** (`uv run python -m ftc.experiment`): 100 test scenarios × A/B/C/D (D27; full results in `docs/RESULTS.md`). F2: C −29% time out of spec vs. A, **B ≈ C** (no significant difference); 0 false swaps
- [x] **Step 13, paper figures and tables** (`uv run python -m ftc.paper_figures [--lang sq|en]`): 5 figures in `ftc/figures/paper/` (Albanian) and `paper_en/`, 4 tables in `ftc/results/paper_tables/` (D28). **Simulator part (G2) complete.**

### G3. Paper (.docx, IMRaD; format in D31)
- [x] Format decided: Albanian headings, separate literature review, no figures (D31); references APA 7 (D45, replaces IEEE)
- [x] Title chosen (D50): the one on the cover page of the `.docx`
- [ ] Read the 15 papers; take notes per paper (system, method, result, limitation). The student has only read the abstracts so far; Claude helps later.
- [~] Fix the template (D31, D73): Albanian headings, numbering 4–6 and removal of the figure list are done. Left: the hint lines under the unwritten chapters (replaced as each is written), and the list of tables (plain text, must be built at the end).
- [~] 1 Hyrje (Introduction, D34): headings, lead-in, **1.1–1.4 drafted by Claude and in the `.docx`** (the student rewrites them in their own words). 1.5 removed (D39), so chapter 1 is fully drafted.
- [~] 2 Rishikimi i literaturës (literature review, D40): chapter heading renamed and the six subchapter headings 2.1–2.6 in the `.docx`. **2.1–2.6 drafted by Claude and in the `.docx`** (D41–D44, D53, D54; the student reads the pages and rewrites them). Chapter 2 is fully drafted, with a Skogestad paragraph on tuning added to 2.1 (D63); the two template lines under its heading are replaced with an approved opening paragraph (D65). Open: "inteligjenca artificiale" and "mësimi makinerik" are used but not defined.
- [x] 3 Metodologjia (Methods): opening paragraph and 3.1–3.7 in the `.docx`, each reviewed (citations against the sources, numbers against the code and CSVs), revised and approved by the student (D58, D61, D64–D72).
- [ ] 4 Rezultatet (Results, tables only; numbers only from `results/`)
- [ ] 5 Diskutimi (Discussion: thesis supported or not, trade-offs, limitations)
- [ ] 6 Përfundimi (Conclusion and future work)
- [ ] Abstrakti (write it last)
- [~] Referencat: **APA 7** list of **24 entries** in the `.docx`, alphabetical, hanging indent (D45; was IEEE). No renumbering needed. 4 uncited entries were removed (D48); Domínguez & Urrea was re-added with 2.5 (D53), and Sasse, Ramadani 2026c (L8) and 2026d (L5) with chapter 3 (D58); Demšar, Hesterberg, Pedregosa et al. and Skogestad added (D62). All 24 are cited in the text (D64). **Two citation audits done:** D46 (fixes in D47, D48) and a second one, D49, which found and fixed errors the first had missed. Details checked with Crossref; the open Peng and Aldrich details are settled.
- [ ] Proofread, update the table of contents page numbers in Word (Update Field), check the table numbering; submit before the deadline

### G4. Presentation (week 14)
- [ ] Slides. The syllabus schedules student presentations in week 14 (D32). The D28 figures can be reused here.
- [ ] Optional: a small demo app of the simulation, **only after the report is finished** (D55)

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
- **Paper text (D61):** plan in chat → draft text in chat, a small part at a time → the student approves that text → only then into the `.docx`. Approving a plan is not permission to write in the `.docx`.
- **Explain simply:** plain words and analogies first, technical terms after. The student has no deep control-theory background.

## Open questions (waiting for the student)

- **Does the professor allow AI-drafted text, and must it be declared?** (D57)
- **Exact date of the week 14 presentation?** It decides whether a very small demo is needed before the report is finished (D55).

Answered on 2026-12-17: Python setup (D9), defaults (D10), small A–D gap (D11), backup bank (D12), threshold signals (D13), spec band (D10), language (D14).

1. ~~Git repo~~ **Done:** the student created the repo and made 5 commits (D19). `CLAUDE.md` and `docs/` are in the repo too.
2. ~~Grading rubric~~ **Answered:** no specific instructions; the format is the student's choice (D31). The paper is 30% of the grade (D32).
3. ~~Slides for week 14~~ **Answered:** the syllabus schedules presentations in week 14 (D32). Still to do, after the paper.
4. Review the draft code in `ftc/` (D18). The student committed it, so it stays; a review of the content is still open.
5. ~~D15 and D16~~ **Approved** (D20).
6. ~~Run length~~ **Decided** (D21).
7. Mark PDFs as binary? Git treats `overview-of-leakage-scenarios-in-supervised-ml.pdf` as text. A `.gitattributes` file with `*.pdf binary` would fix it (optional).
8. ~~Åström & Murray edition~~ **Settled (D36):** the 2nd edition is in `literature/`, matches [4], and the quotes were rechecked with 2nd-edition pages.
9. ~~Citation audit fixes~~ **Applied (D47, D48, D49).** Still open: the student reviews the three reworded passages in 1.3 (D49); the APA micro-choices of D45 ("&"/"dhe", "p." vs. "f.", "[Lecture slides]" vs. "[Sllajde ligjërate]").
10. ~~Which title is final?~~ **Decided (D50):** the one on the cover page of the `.docx`.

## Feasibility result (from the draft code; replaces the earlier "known technical risk")

**In simple words:** when the pump gets weaker, the controller must push harder, and the backup controller does exactly that, so swapping helps a lot. When the valve clogs, the normal controller already copes, so swapping changes almost nothing (it is even slightly worse).

**Technical:** the predicted risk was confirmed and quantified (D16). Kc = A/(k_p*lambda) does not depend on the valve coefficient, so a backup PID for a clogged valve can't help: the oracle switch is 4–5% worse than the fixed PI. A weaker pump (F2) lowers the loop gain, and the retuned backup cuts time out of spec by 18–97%. Pure IMC tuning (Ti = tau) made the F1 backup much worse; the SIMC integral rule fixes that (D15). The SIMC tuning method is cited from Skogestad (2004) (D59, D63, D64). (The feasibility figures were removed in D30; the numbers are in `ftc/results/feasibility_summary.csv`.)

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
4. Chapter 1 (D34): the lead-in, 1.1 and 1.2 are in the `.docx`. 1.3 and 1.4 are in the `.docx` too (1.4: D38). 1.5 was removed (D39). **Chapter 1 is fully drafted.**
5. Chapter 2 (D40): heading and subchapters 2.1–2.6 are in the `.docx`. 2.1–2.6 are drafted (D41–D44, D53, D54), so **chapter 2 is fully drafted**; the student reads the cited pages and rewrites the text. Chapter 3 is approved (D72). **Next:** 4 Rezultatet (plan first, with an opening paragraph (D65); numbers only from `ftc/results/`; obligations in D72). The student checks the Peng quotes against the scanned page images (D44).
   - Audit fixes applied (D47, D48, D49). Domínguez & Urrea re-added (D53). Sasse and the L8/L5 lectures re-added (D58).
6. SIMC source found and saved (Skogestad, 2004 reprint, D59), in the reference list (D62) and cited in 2.1 (D63). The marker in 3.3 is replaced, and Demšar, Hesterberg and Pedregosa et al. are cited in 3.7 (D64). The missing neighbouring citations in 1.2 and 2.4 are added (D57, D73). A stronger source for "PID dominates industry" is now available: Åström & Murray, p. 1-20 (">95% … solved by PID", mostly PI) and p. 11-1 (97% of regulatory controllers in process industries; see `LITERATURE.md`). Now used in 1.1 (D37).

## Session log

- **2026-12-25:** Chapter 2–3 changes committed by the student. Project status reviewed; template headings and numbering fixed in the `.docx`, four neighbouring citations added to 1.2 and 2.4, stale notes in the docs corrected, SciPy added by the student (D73).
- **2026-12-24:** Git changes grouped and staged, and committed by the student; `*.bak` added to a new `.gitignore`. Opening paragraphs for chapters 2 and 3 drafted, approved and written into the `.docx`; new rule that every chapter has one (D65). 3.1–3.7 reviewed and revised, chapter 3 approved (D66–D72).
- **2026-12-23 (2):** The student committed the chapter 2 work in two commits. Chapter 3 plan approved; 3.1–3.7 written into the `.docx` with three tables, four equations and three re-added references (D58). Then, at the student's request, the SIMC paper was found and saved in `literature/` (D59). Uncited sentences of chapters 1–3 reviewed; the only real gap was the statistics in 3.7, and three more papers were saved (D60). The four new entries were added to the reference list, and the papers were read and validated (D62). The student objected that chapter 3 had gone into the `.docx` without a reviewed draft; new rule (D61). A paragraph on tuning (Skogestad) was planned, drafted, checked, approved and added to 2.1 (D63). The student kept the chapter 3 text; its citations and numbers were checked and five approved corrections written into the `.docx` (D64).
- **2026-12-23:** Report status reviewed. Reading list and four-paragraph plan for 2.5 prepared from the PDFs and approved, with a comparison table for 2.6; (D51). Then, at the student's request, Claude drafted 2.5 (D52), checked its citations against the PDFs, and wrote it into the `.docx` with the Domínguez & Urrea entry (D53). Then 2.6 with Tabela 1 the same way (D54). Agreed: a small demo app, but only after the report (D55). Third citation audit of chapters 1–2 (D56): sources and pages correct, eight paraphrase fixes applied to the `.docx`. Plagiarism check of chapters 1–2 (D57): no uncredited copying found; close translations to reword.
- **2026-12-22:** Git changes grouped for the student. Second, independent citation audit of chapters 1–2 against the PDFs, the slides and Crossref; fixes applied to the `.docx` at the student's request (D49): 4 content fixes, page corrections, issue numbers, Peng DOI. Also noticed: the title in the `.docx` ("Detektimi i defekteve me mësim makinerik në mbikëqyrjen e kontrollit PID") differs from D31; the student confirmed the `.docx` title as final (D50).
- **2026-12-21:** Title alternatives discussed (title not changed; D31 still stands, the student is considering a shorter one). Citation [8] traced to L4 slides 2 and 15. 1.4 Qëllimi, hipoteza dhe pyetjet kërkimore planned, approved with the recommended choices and written into the `.docx` (D38): goal, one general hypothesis with 3 metrics, PK1–PK4, contribution and scope. Then 1.5 drafted in chat, and removed at the student's request (D39); the 1.4 citations [7] (Jiang p. 163) and [4, p. 1-20] were verified against the PDFs; all Jiang citations in chapter 1 (1.2, 1.3, 1.4) now read [7, p. 163]; every cited passage is on p. 163. Then chapter 2 structured (D40): heading renamed to "2 Rishikimi i literaturës" and six subchapter headings written into the `.docx`. Then 2.1 planned (reading pages given), approved and written into the `.docx` (D41). Then 2.2 the same way (D42), then 2.3 (D43), then 2.4 (D44). Then, at the student's request, all citations and the reference list converted from IEEE to APA 7 by a script (D45): 92 in-text citation groups, 20 references. Then a full citation audit of the `.docx` (91 cited sentences): every claim found in its source at the cited page; the 81 page references are unchanged by the APA conversion; all 13 DOIs match the PDFs. Open findings (not fixed yet, waiting for the student): 3 secondary citations not yet in APA "as cited in" form (Desborough & Miller via Åström & Murray p. 11-1; Bauer et al. 2016 via Maxim p. 6; Luo et al. 2007 via Adnan p. 1318); 15 citations without a page or slide number; "zbatohet gjerësisht" in 1.1 goes beyond L6 slide 2; 4 uncited reference entries. Then fixes 1–3 applied at the student's request (D47), then fix 4: the 4 uncited entries removed (D48).
- **2026-12-20:** Commits for D31–D34 made by the student. The student added Åström & Murray (`feedback-systems.pdf`); it was checked: 1st edition, not the 2nd that [4] cites (open question 8). It supports [4] and has a stronger PID claim (p. 24). Found also that "Univ. Publik" in the lecture references has no source (syllabus: "Universiteti 'Kadri Zeka'"), and that the `.bak` file already contains edits, so it isn't the untouched template. `.docx` not changed then. Later: Raol & Ayyagari removed from the `.docx` reference list and the list renumbered [1]–[20], text citations included (D35). Then the student added the 2nd edition of Åström & Murray; it matches [4], the quotes were rechecked with its pages, and the 1st edition was moved to the Trash (D36). Maxim [1] rechecked against the PDF: "vazhdueshëm" (continuous) removed from 1.1 because the paper doesn't say it, and the note on their ref [48] corrected (Bauer et al. 2016, not Ustundag & Cevikcan). Then 1.2 was verified in depth against [6], [7], [8]; fixes in the `.docx`: the design sentence now says only the pump fault switches to a backup PI and the valve fault only raises an alarm (D16, D20, `config.yaml` switch_on); an interpretation is marked ("Kjo sugjeron se"); "qëndrueshmëri" → "robustësi"; [7] added to the FDD sentence. The two near-verbatim L4 sentences (slides 2 and 15) were then rephrased by Claude, same meaning, still cited [8]. Then 1.1 and 1.2 and entries [1]–[8] were verified in depth; fixes in the `.docx`: "no. 9" removed from [3] (no source); "Univ. Publik" → "Univ." in the 4 lecture references (syllabus wording); [2] added to the linking sentence in 1.1; the uncited claim "Kontrolluesi PID zakonisht rregullohet…" rewritten as reasoning ("Për këtë arsye, një kontrollues PID…"); "Shumë prej tyre" → "Shumë nga kontrolluesit PID në industri"; "bërë ndërrimi" → "reaguar". Still open: IEEE renumbering by first citation (after writing). Then 1.3 Problemi kërkimor was planned, approved (3 paragraphs plus a closing sentence, sources only) and written into the `.docx`; every quote checked against the PDFs (Zhang & Gao pp. 168807–168810, Jiang p. 163, Adnan p. 1318, Dai & Gao p. 2226). Finally, the first paragraph of 1.1 was revised from the book: page numbers for [4], and two new sentences (97% survey, mostly PI) (D37).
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
