# Literature Map

> The 15 papers chosen by the student and 4 added later at their request (D59, D60) in `literature/`, plus the Åström & Murray textbook (`feedback-system-second-edition.pdf`, see "Course materials"), chosen by the student (the 15: see `DECISIONS.md`, D3–D5). Citation details were taken from the PDFs. Before final citing, confirm each one against the publisher page (DOI, pages, volume).
> Only the abstracts and key passages have been screened so far; the student still has to read them in full.

## By paper section

| Section | Papers |
|---|---|
| Intro: PID and AI in industry | Maxim 2019, Fernández Mareco 2025 |
| Intro: faults and FTC background | Jiang 2005, Amin 2026, Brásio 2014 |
| Intro: fault detection and diagnosis reviews | Dai & Gao 2013, Leite 2025 |
| Intro: closest prior work and gap | **Zhang & Gao 2020**, Domínguez & Urrea 2025, Khan 2025 |
| Methods: Random Forest detector | Aldrich & Auret 2010 |
| Methods: threshold alarm, detection delay | Adnan et al. 2011, Dorgo et al. 2021 |
| Methods: anti-windup, bumpless transfer | Peng et al. 1996 |
| Methods: split by scenario (data leakage) | Sasse et al. 2025 |
| Literature review 2.1 and Methods: PI tuning (SIMC) | Skogestad 2004 |
| Methods: statistics and software | Demšar 2006, Hesterberg 2014, Pedregosa et al. 2011 |

**Chapter 2 plan (D40):**

| Subchapter | Papers |
|---|---|
| 2.1 Kontrolli tolerant ndaj defekteve | Jiang [7], Amin [3], Khan [13] |
| 2.2 Detektimi dhe diagnostikimi i defekteve | Dai & Gao [10], Leite [11], Aldrich & Auret [14], Dorgo [16] |
| 2.3 Alarmet e procesit dhe vonesa e detektimit | Adnan [15], Dorgo [16] |
| 2.4 Ndërrimi i kontrolluesve | Peng [17], Åström & Murray [4] pp. 11-15, 13-27 |
| 2.5 Studime të ngjashme | Zhang & Gao [9], Domínguez & Urrea [12], Khan [13], Fernández Mareco [6] |
| 2.6 Përmbledhje dhe boshllëku kërkimor | synthesis |

## Papers

| # | Citation | File | Use it for |
|---|---|---|---|
| 1 | J. Jiang, "Fault-tolerant control systems: An introductory overview," *Acta Automatica Sinica*, 31(1), 2005. | `fault-tolerant-control-systems.pdf` | FTC definitions, redundancy, passive vs. active vs. hybrid FTC |
| 2 | A. A. Amin et al., "A review of fault-tolerant control applications in process equipment: Boilers, heat exchangers, pumps, turbines, and engines," *Engineering Reports*, 8:e71067, 2026. doi:10.1002/eng2.71067 | `Engineering Reports - 2026 - Amin - ....pdf` | Recent FTC review for process equipment (pumps); model-, signal- and data-driven FTC; AI + FTC |
| 3 | X. Dai, Z. Gao, "From model, signal to knowledge: A data-driven perspective of fault detection and diagnosis," *IEEE Trans. Industrial Informatics*, 9(4), 2226–, 2013. | `data-driven-perspective-to-fault-detection-diagnosis.pdf` | FDD taxonomy (model-based, signal-based, knowledge/data-driven); "primitive FDD was a limit checker", which motivates the threshold baseline |
| 4 | D. Leite et al., "Fault detection and diagnosis in Industry 4.0: A review on challenges and opportunities," *Sensors*, 25, 60, 2025. doi:10.3390/s25010060 | `fault-detection-diagnosis-in-industry-4.0.pdf` | ML-based real-time FDD; gaps: industrial validation, data quality, interpretability, XAI |
| 5 | A. S. R. Brásio, A. Romanenko, N. C. P. Fernandes, "Modeling, detection and quantification, and compensation of stiction in control loops: The state of the art," *Ind. Eng. Chem. Res.*, 2014. | `Modeling_Detection_and_Quantification_an.pdf` | Valve malfunctions are a main root cause of poor loop performance |
| 6 | A. Maxim, D. Copot, C. Copot, C. M. Ionescu, "The 5W's for control as part of Industry 4.0: Why, what, where, who, and when—A PID and MPC control perspective," *Inventions*, 4, 10, 2019. doi:10.3390/inventions4010010 | `5w's-for-control-as-part-of-industry-4.pdf` | PID still the industry backbone; "a well-tuned PID loses 60% of its performance after six months" (a secondary citation of their ref [48]) |
| 7 | E. R. Fernández Mareco, D. Pinto-Roa, "Application of artificial intelligence in control systems: Trends, challenges, and opportunities," *AI*, 6, 326, 2025. doi:10.3390/ai6120326 | `application-of-ai-in-control-systems.pdf` | Systematic mapping of 188 AI-control papers; limitations: overreliance on simulation, weak reproducibility. Supports the "replace vs. supervise" framing |
| 8 | D. Zhang, Z. Gao, "Fault tolerant control using reinforcement learning and particle swarm optimization," *IEEE Access*, 2020. doi:10.1109/ACCESS.2020.3022893 | `Fault_Tolerant_Control_Using_Reinforcement_Learning_and_Particle_Swarm_Optimization.pdf` | **Key prior work.** Real three-tank test bed; PID in normal operation, replaced by an RL FTC on a fault; pump fault and leak-valve fault. Section V.D: acts "as soon as the fault is detected", and "the transient process has been omitted". That is the gap this project measures. |
| 9 | C. Domínguez, C. Urrea, "Intelligent fault-tolerant control of delta robots: A hybrid optimization approach for enhanced trajectory tracking," *Sensors*, 25, 1940, 2025. doi:10.3390/s25061940 | `intelligent-fault-tolerant-control-of-delta-robots.pdf` | Active FTC with the same pattern (ML diagnosis → controller reconfiguration), in robotics |
| 10 | Z. Khan, A. Nasir, S. Mekid, "Fault-tolerant control strategies for industrial robots: State of the art and future perspective on AI-based fault management," *Artificial Intelligence Review*, 58:362, 2025. doi:10.1007/s10462-025-11327-2 | `fault-tolerant-control-strategies-for-industrial-robots.pdf` | AI-based FTC trend; classical vs. intelligent FTC |
| 11 | C. Aldrich, L. Auret, "Fault detection and diagnosis with random forest feature extraction and variable importance methods," IFAC Symp. Automation in Mining, Mineral and Metal Processing, Cape Town, 2010. | `fault-detection-diagnosis-with-random-forest-extraction-and-variable-importance-methods.pdf` | Random Forest for process fault diagnosis (Tennessee Eastman); variable importance → feature-importance table (`results/rf_feature_importance.csv`; no figures, D31) |
| 12 | N. A. Adnan, I. Izadi, T. Chen, "On expected detection delays for alarm systems with deadbands and delay-timers," *J. Process Control*, 21, 1318–1331, 2011. | `expected-detection-delays-for-alarm-systems-with-deadbands-and-delay-timers.pdf` | Delay-timers (= debounce) trade detection delay against false and missed alarms; justifies config B and the debounce N |
| 13 | G. Dorgo, A. Palazoglu, J. Abonyi, "Decision trees for informative process alarm definition and alarm-based fault classification," *Process Safety and Environmental Protection*, 149, 312–324, 2021. | `Decision_trees_for_informative_process_a.pdf` | Tree-based ML for alarms and fault classification; sliding-window preprocessing; nuisance and chattering alarms |
| 14 | Y. Peng, D. Vrančić, R. Hanus, "Anti-windup, bumpless, and conditioned transfer techniques for PID controllers," *IEEE Control Systems Magazine*, Aug. 1996. | `anti-windup-bumpless-conditioned-transfer-techniques-for-pid.pdf` | Anti-windup and bumpless transfer when switching controllers |
| 15 | L. Sasse et al., "Overview of leakage scenarios in supervised machine learning," *Journal of Big Data*, 12:135, 2025. doi:10.1186/s40537-025-01193-8 | `overview-of-leakage-scenarios-in-supervised-ml.pdf` | Why train/test is split by scenario, not by window |

## Reference check (2026-12-19, D33)

The citation details of all 15 papers were checked against their PDFs. The reference list in the `.docx` is **APA 7** since D45 (was IEEE [1]–[20]). The [n] numbers in this file are kept only as short internal labels; the key to APA names is in D45.

**Corrected or completed:**
- Jiang 2005: pp. 161–174.
- Dai & Gao 2013: pp. 2226–2238, doi:10.1109/TII.2013.2243743.
- Zhang & Gao 2020: vol. 8, pp. 168802–168811.
- Brásio 2014: vol. 53, no. 39, pp. 15020–15040, doi:10.1021/ie501342y.
- Peng 1996: vol. 16, no. 4, pp. 48–57, doi:10.1109/37.526915 (Crossref).
- Adnan 2011: vol. 21, no. 9 (Crossref).
- Khan 2025: vol. 58, no. 11, Art. no. 362 (Crossref).
- Dorgo 2021: doi:10.1016/j.psep.2020.10.024.
- Aldrich 2010: IFAC Proc. Vol. 43, no. 9, pp. 79–86 (Crossref; the PDF metadata wrongly says 79–87), doi:10.3182/20100802-3-ZA-2014.00020.
- Amin 2026: all 5 authors; vol. 8, issue 9, Art. no. e71067 (Crossref; the Wiley download stamp in the PDF also shows "2026, 9"). An earlier note here said that no source showed the issue; that was wrong (D49).
- Sasse 2025: 12 authors; APA 7 lists all of them (up to 20) in the reference list, "Sasse et al." in the text.
- MDPI issue numbers were read from the DOIs (e.g. ai6**12**0326 → no. 12).

**Citation audit (2026-12-21, D46; fixes 1–3 applied in D47).** All 91 cited sentences in chapters 1–2 checked against the sources; the 81 page references are unchanged by the APA conversion; all 13 DOIs match the PDFs.
- **Secondary citations** (APA: name the original, "si citohet në" / "të cituar nga" the source we read; the original does not go in the reference list):
  - 1.1, 97% survey: Desborough & Miller (2002), cited in Åström & Murray (2020, p. 11-1) as [DM02a];
  - 1.1, "60% after six months": Bauer et al. (2016), cited in Maxim et al. (2019, p. 6) as [48];
  - 2.3, Milford Haven (275 alarms): Luo, Liu, Noda & Nishitani (2007), *J. Chem. Eng. Japan*, 40(9), 765–772, cited in Adnan et al. (2011, p. 1318) as [1].
- **Pages for the unpaged citations** (verified): Maxim p. 1 ("control is the backbone of all process elements"), p. 6 (60%; performance monitoring "essential"); Brásio p. 15020 ("One of the main root causes for poor performance is control valve malfunctions"), p. 15026 ("Approximately 20%−30% … oscillations due to stiction"); Amin p. 1 (abstract: FTC "improves the system's reliability, safety, and uninterrupted operation"); Fernández Mareco p. 1 (188 articles; 36.2/45.2/18.6%), p. 2 ("complemented classical PID"), p. 11 (hybrid schemes: "improved accuracy, adaptability, and robustness"); Dai & Gao p. 2226 (model-based methods after limit checking); L6 slide 2 (PID "një nga metodat më të përdorura", used in industrial processes, reduce the error between desired and actual value); L4 slides 2 and 15.
- **PDF page → journal page:** Brásio PDF 1 = p. 15020; Zhang & Gao PDF 1 = p. 168802 (so 168807 = PDF 6, 168808 = PDF 7, 168809 = PDF 8, 168810 = PDF 9); Åström & Murray PDF 15 = p. 1-3, PDF 32 = p. 1-20, PDF 375 = p. 11-1.
- **Wording:** 1.1 "zbatohet gjerësisht në proceset industriale": L6 slide 2 does not say "widely", so Åström & Murray (2020, p. 1-20) was added as support (**settled, D47**).

**Second citation audit (2026-12-22, D49).** Every citation in chapters 1–2 compared again with its cited page, and the reference details with Crossref. It corrected errors that the first audit missed (Leite p. 4, the Zhang & Gao fault list and interval, the Dai & Gao cause, several pages and issue numbers); all are fixed in the `.docx`.

**Removed from the `.docx` reference list because not yet cited (D48).** Re-add the exact entry when the text cites it (alphabetical place in brackets):
- (after Dai & Gao) Domínguez, C., & Urrea, C. (2025). Intelligent fault-tolerant control of delta robots: A hybrid optimization approach for enhanced trajectory tracking. *Sensors, 25*(6), Article 1940. https://doi.org/10.3390/s25061940 — **re-added with 2.5 (D53)**.
- (after Ramadani 2026b) Ramadani, R. (2026c). *Machine Learning në sistemet e kontrollit* [Lecture slides]. Teoria e Kontrollës dhe praktikës, Fakulteti i Shkencave Kompjuterike, Universiteti “Kadri Zeka”, Gjilan, Kosovë. — L8, for Metodologjia/Diskutimi.
- (after 2026c) Ramadani, R. (2026d). *Modelimi dhe simulimi i sistemeve të kontrollit* [Lecture slides]. (same publisher details) — L5, for Metodologjia.
- (after Ramadani) Sasse, L., Nicolaisen-Sobesky, E., Dukart, J., Eickhoff, S. B., Götz, M., Hamdan, S., Komeyer, V., Kulkarni, A., Lahnakoski, J. M., Love, B. C., Raimondo, F., & Patil, K. R. (2025). Overview of leakage scenarios in supervised machine learning. *Journal of Big Data, 12*, Article 135. https://doi.org/10.1186/s40537-025-01193-8 — planned for Metodologjia.
- Lecture letters: 2026a = L4 and 2026b = L6 stay as they are; L8 and L5 sort after them ("Machine…", "Modelimi…"), so they get c and d when added. If only one of them is cited, it becomes 2026c.

**Still to check on the publisher page (not shown in the PDFs):**
- Peng 1996 and Aldrich 2010: **settled (2026-12-22, D49)** with Crossref, see above.
- **Åström & Murray: settled (2026-12-20, D36).** The PDF in `literature/` (`feedback-system-second-edition.pdf`) is the **2nd edition, v3.1.5 (2020-07-24)** (title page), the same edition that [4] and the syllabus cite. The electronic edition has no copyright page; "Princeton, NJ" is the press's address, as printed in the 1st edition. The 1st edition was checked first and then moved to the Trash. Page numbers below are 2nd-edition pages (chapter-page style, e.g. 1-3).

**Content checks (what each paper really says):**
- **Maxim 2019:** the "60% performance loss after six months" claim is confirmed, but it is a secondary citation (their ref [48], Sec. 5, p. 6: M. Bauer, A. Horch, L. Xie, M. Jelali, N. Thornhill, "The current state of control loop performance monitoring—A survey of application in industry," *J. Process Control*, vol. 38, pp. 1–10, 2016; corrected 2026-12-20, an earlier note wrongly named Ustundag & Cevikcan, which is their ref [34]). Maxim says performance monitoring is "essential", not "continuous". Write "Maxim et al. [n] report, citing …".
  - Maxim does **not** say "PID is the most used controller in industry" in so many words; the abstract says "control is the backbone". For a "PID dominates industry" sentence, find that claim in Åström & Murray (or another source) before citing it. **Solved for now (D34):** 1.1 uses lecture L6 slide 2 [5], "një nga metodat më të përdorura në kontrollin automatik".
  - **Stronger source found (2026-12-20):** Åström & Murray (2nd ed.), Sec. 1.6, p. 1-20: "More than 95% of all industrial control problems are solved by PID control, although many of these controllers are actually proportional-integral (PI) controllers because derivative action is often not included [DM02a]." It is a secondary citation (their [DM02a], Desborough & Miller 2002). Ch. 11 opening, p. 11-1: PID "is by far the most common way of using feedback in engineering systems". The same page quotes Desborough & Miller: "Based on a survey of over eleven thousand controllers in the refining, chemicals and pulp and paper industries, 97% of regulatory controllers utilize a PID feedback control algorithm" (process industry, close to our case). The PI remark also supports our PI choice in Metodologjia.
- **Brásio 2014:** confirmed. "One of the main root causes for poor performance is control valve malfunctions", and "approximately 20%–30% of all process control loops have oscillations due to stiction".
- **Zhang & Gao 2020:** confirmed. "This approach should go into effect as soon as the fault is detected without further diagnosis." The test bed has pumps and leak valves. This is the gap sentence for 1.3.
- **Dai & Gao 2013:** confirmed. "In the early years, a primitive FDD was simply a limit checker of measurements."
- **Fernández Mareco 2025:** confirmed. Limitations include "overreliance on simulations" (relevant to our own limits). Early AI methods "complemented classical PID", which supports 1.2.
- **Jiang 2005:** confirmed. Passive vs. active vs. hybrid FTC.

**Used so far in the `.docx` (chapter 1):**
- 1.1: [1] Maxim, [2] Brásio, [3] Amin, [4] Åström & Murray (pp. 1-3–1-4 general control; p. 11-1 the 97% survey; p. 1-20 mostly PI; D37), [5] L6.
- 1.2: [6] Fernández Mareco (188 articles; 45.2/36.2/18.6%; "complemented classical PID"; hybrid schemes), [7] Jiang (passive/active/hybrid; active FTCS "reacts … by properly reconfiguring"; "limited amount of reaction time"), [8] L4 s.2 and s.15. All 1.1 and 1.2 citations and entries [1]–[8] verified against the sources on 2026-12-20 (Fernández Mareco pp. 1, 2, 11; Jiang p. 163).
- 1.3: [7] Jiang p. 163 (limited reaction time); [9] Zhang & Gao (p. 168807 PID replaced by an RL FTC on a fault; pp. 168808–168809 pump output deviation (+12 l/min) and a leak through valve LV2, not a clog; also a stuck pump at 60% and 30% opening; p. 168810 "as soon as the fault is detected", "the transient process has been omitted": this is the time from fault **detection** to control action, not from fault onset, D49); [10] Dai & Gao p. 2226 ("limit checker"; simple threshold checking "becomes invalid as the system complexity increases"; only the model-based methods were proposed for this reason, D49); [15] Adnan p. 1318 (delay-timers: fewer false alarms, more detection delay).
- 1.4: [7, p. 163] Jiang (active FTC), [4, p. 1-20] (many PID controllers are really PI). No other sources (D38, verified D39).
- 2.1: [13] Khan pp. 6, 8, 18, 20 (a review of industrial robots); [7] Jiang pp. 163, 166, 167; [3] Amin pp. 2, 8, 9 (D41); Skogestad pp. 85, 91, 93, 93–94, 111 (D63).
- 2.2: [11] Leite pp. 4, 5, 6, 22, 23; [10] Dai & Gao pp. 2226, 2227, 2227–2228, 2228, 2234, 2234–2235, 2235; [14] Aldrich & Auret pp. 79, 80, 85; [16] Dorgo pp. 312, 314 (D42).
- 2.3: [15] Adnan pp. 1318, 1318–1319, 1319, 1320, 1322; [16] Dorgo pp. 312, 321; [7] Jiang p. 171 (D43).
- 2.4: [17] Peng pp. 48, 50, 51, 52, 56 (scanned PDF, OCR text: check quotes on the page images); [4] Åström & Murray pp. 11-15, 11-16, 13-27; [7] Jiang p. 166 (D44).
- 2.5: [13] Khan pp. 24, 24–25, 27 (p. 27 data needs = secondary, Milecki & Nowak 2023); [9] Zhang & Gao pp. 168802, 168802–168803, 168807, 168809, 168810; [12] Domínguez & Urrea pp. 1, 7, 12, 17, 21, 22, 23–24, 25–26, 30–31; [6] Fernández Mareco pp. 22, 23, 28 (D53).
- 3 (D58): Åström & Murray pp. 11-7, 11-8, 11-16; Dai & Gao p. 2227; Aldrich & Auret p. 80; Adnan p. 1322; Peng p. 52; Sasse p. 8; Khan p. 20; Ramadani 2026d (L5) slides 7, 17; 2026c (L8) slide 15. Added with D64: Skogestad p. 93; Aldrich & Auret p. 82 (percentile limits); Hesterberg pp. 8–9, 49; Demšar p. 7; Pedregosa et al. (no page, software). Added with D67 (3.2): Åström & Murray p. 5-35 (tank model); Amin p. 8 (actuator loss factor). Added with D68 (3.3): Skogestad p. 91 (why the integral time is limited). Added with D72 (3.7): Demšar p. 8 (no normality assumption); Ramadani 2026d slide 9 (Python tools).
- 2.6: [7] Jiang p. 166; [15] Adnan p. 1318; [11] Leite p. 6; [16] Dorgo p. 312; Tabela 1: [9] pp. 168807–168810, [12] pp. 7, 12, 17, 22–24, 30–31 (D54).
- The Jiang citations in chapter 1 (1.2, 1.3, 1.4) use p. 163, except the passive/active/hybrid sentence in 1.2, which uses pp. 161, 163 (D49).
- [4] is cited only for the general statement about control. Checked in the 2nd edition, Sec. 1.1, p. 1-3: "feedback allows a system to be insensitive both to external disturbances and to variations in its individual elements".
- Raol & Ayyagari was removed from the list (D35): never cited, never checked.

## Course materials (D32)

These are in `/home/gazi/Documents/master/kontrolla/`, outside the repo. Use them for general background only; specific claims need the papers above.

**Textbooks (from the syllabus):**
- K. J. Åström, R. M. Murray, *Feedback Systems: An Introduction for Scientists and Engineers*, 2nd ed. (v3.1.5), Princeton University Press, 2020. Use it for: feedback, the PI controller, anti-windup (Methods).
  - **In `literature/` as `feedback-system-second-edition.pdf`** (2nd ed., v3.1.5, 2020-07-24; 573 pages). Useful places: Sec. 1.1 p. 1-3 (feedback and disturbances); Sec. 1.6 p. 1-20 (PID, ">95%", mostly PI); Ch. 11 p. 11-1 (PID most common; the 97% survey quote); Sec. 11.3 p. 11-11 (PID tuning); Sec. 11.4 p. 11-15 (integral windup); Sec. 11.5 p. 11-19 (implementation).
- J. R. Raol, R. Ayyagari, *Control Systems: Classical, Modern, and AI-Based Approaches*, CRC Press, 2020. **Not used in the paper (D35):** removed from the reference list because the book is not available to check.

**Lecture slides** (R. Ramadani, Teoria e kontrollës dhe praktikës; file "Java N.pptx" = lecture/week N). The slides were read. Of the textbooks, only Åström & Murray (2nd ed.) has been checked.

| Paper section | Lecture, slide | Supports |
|---|---|---|
| Hyrje | L1 s.8–10; L2 s.11–12 | Closed loop, feedback, control error |
| Hyrje | L1 s.12–14; L3 s.4–6 | AI and control as complementary fields |
| Rishikimi / Diskutimi | **L4 s.15**, "Bashkëpunimi ndërmjet AI dhe kontrolluesve tradicionalë" | The broader claim: AI supports classical controllers |
| Rishikimi | L4 s.17 | Anomaly detection |
| Rishikimi | L8 s.3 | ML as a support tool for controllers |
| Metodologjia | L6 s.4, 8, 12 | PID structure, PI controller, tuning |
| Metodologjia | L5 s.7–8, 15 | Simulation steps; digital twin (the healthy-process model) |
| Metodologjia | L5 s.17 | Verification and validation (the reproducibility checks, D29) |
| Metodologjia | L8 s.8, 15 | Supervised learning; evaluating ML models |
| Diskutimi | L6 s.16 | Limits of PID |
| Diskutimi | **L8 s.17**, "Siguria e ML" | ML fails on conditions unlike its training data (the RF F1 drop beyond the training horizon, D27) |
| Diskutimi | L8 s.16; L3 s.16 | Overfitting; AI challenges (data, interpretability) |
| Diskutimi (limitations) | L5 s.18 | Every model simplifies reality |

Lecture titles: L1 Hyrje · L2 Sistemet e kontrollit automatik dhe komponentët e tyre · L3 Inteligjenca artificiale në sistemet e kontrollit · L4 Kontrolli inteligjent dhe sistemet e bazuara në AI · L5 Modelimi dhe simulimi i sistemeve të kontrollit · L6 Kontrolluesit PID dhe aplikimet e tyre praktike · L8 Machine Learning në sistemet e kontrollit.

## Needed gap

- **Statistics and software for 3.7 (found by Claude, D60; in the reference list since D62, cited in 3.7 since D64):**
  - Wilcoxon signed-rank test: Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research, 7*, 1–30. File `statistical-comparisons-of-classifiers-over-multiple-data-sets.pdf`; the test: p. 7.
  - Bootstrap percentile interval: Hesterberg, T. (2014). *What teachers should know about the bootstrap: Resampling in the undergraduate statistics curriculum*. arXiv. https://doi.org/10.48550/arXiv.1411.5279. File `what-teachers-should-know-about-the-bootstrap.pdf`; method: pp. 8–9, 11. Pages are those of the arXiv version (the journal version, *The American Statistician, 69*(4), 371–386, was not read). It warns that percentile intervals are too narrow in small samples (p. 9).
  - scikit-learn: Pedregosa et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830. File `scikit-learn-machine-learning-in-python.pdf`. APA 7 lists all authors (take them from the PDF).
- **PI tuning method:** a citation for lambda/IMC tuning and the SIMC integral rule (Ti = min(tau, 4*lambda)), used in the draft code (D15). Not in the current 15 papers. **Found (D59):** `simple-analytic-rules-for-model-reduction-and-pid-controller-tuning.pdf` (scanned images, no text layer). Rule: p. 93, eqs. (23)–(24); why Ti = tau is slow against load disturbances: p. 91. With no time delay (theta = 0) it gives exactly our Kc = tau/(K*lambda), Ti = min(tau, 4*lambda). Entry (after Sasse): Skogestad, S. (2004). Simple analytic rules for model reduction and PID controller tuning. *Modeling, Identification and Control, 25*(2), 85–120. https://doi.org/10.4173/mic.2004.2.2 — in the reference list (D62) and cited in 2.1 (D63) and 3.3 (D64). Also useful: p. 93 (a first-order model gives a PI controller), p. 94 (the closed-loop time constant can be chosen freely), p. 111 (insight into retuning when the process gain changes).

## Optional gaps (search only if a draft sentence needs it)

- One paper on ML detection plus controller switching on a process plant.
- The original source of the "60% performance loss in 6 months" claim (Maxim 2019, ref [48] = Bauer et al., *J. Process Control*, 2016).
- The original source of the ">95% of industrial control problems are solved by PID" claim (Åström & Murray, their [DM02a]: Desborough & Miller, 2002), if the paper uses that number.
