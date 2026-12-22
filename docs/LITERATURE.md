# Literature Map

> The 15 papers in `literature/`, chosen by the student (see `DECISIONS.md`, D3–D5). Citation details were taken from the PDFs. Before final citing, confirm each one against the publisher page (DOI, pages, volume).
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

The citation details of all 15 papers were checked against their PDFs. The IEEE list is in the `.docx` (provisional numbers [1]–[21]).

**Corrected or completed:**
- Jiang 2005: pp. 161–174.
- Dai & Gao 2013: pp. 2226–2238, doi:10.1109/TII.2013.2243743.
- Zhang & Gao 2020: vol. 8, pp. 168802–168811.
- Brásio 2014: vol. 53, pp. 15020–15040, doi:10.1021/ie501342y.
- Peng 1996: pp. 48–57.
- Dorgo 2021: doi:10.1016/j.psep.2020.10.024.
- Aldrich 2010: IFAC Proc. Vol. 43, doi:10.3182/20100802-3-ZA-2014.00020.
- Amin 2026: all 5 authors, issue 9.
- Sasse 2025: 12 authors, so "et al." in IEEE.
- MDPI issue numbers were read from the DOIs (e.g. ai6**12**0326 → no. 12).

**Still to check on the publisher page (not shown in the PDFs):**
- Peng 1996: vol. 16, no. 4 (from memory, not in the scanned PDF);
- Aldrich 2010: pages 79–87 come from the PDF metadata, but the PDF has 8 pages (it could be 79–86), and the issue number is unknown;
- the textbooks: Åström & Murray (the 2nd edition is often dated 2021; the syllabus says 2020, v3.1.5) and Raol & Ayyagari (publisher year). These are not in `literature/`.

**Content checks (what each paper really says):**
- **Maxim 2019:** the "60% performance loss after six months" claim is confirmed, but it is a secondary citation (their ref [48], apparently an Industry 4.0 book by Ustundag & Cevikcan, 2018). Write "Maxim et al. [n] report, citing …".
  - Maxim does **not** say "PID is the most used controller in industry" in so many words; the abstract says "control is the backbone". For a "PID dominates industry" sentence, find that claim in Åström & Murray (or another source) before citing it. **Solved for now (D34):** 1.1 uses lecture L6 slide 2 [5], "një nga metodat më të përdorura në kontrollin automatik".
- **Brásio 2014:** confirmed. "One of the main root causes for poor performance is control valve malfunctions", and "approximately 20%–30% of all process control loops have oscillations due to stiction".
- **Zhang & Gao 2020:** confirmed. "This approach should go into effect as soon as the fault is detected without further diagnosis." The test bed has pumps and leak valves. This is the gap sentence for 1.3.
- **Dai & Gao 2013:** confirmed. "In the early years, a primitive FDD was simply a limit checker of measurements."
- **Fernández Mareco 2025:** confirmed. Limitations include "overreliance on simulations" (relevant to our own limits). Early AI methods "complemented classical PID", which supports 1.2.
- **Jiang 2005:** confirmed. Passive vs. active vs. hybrid FTC.

**Used so far in the `.docx` (chapter 1):**
- 1.1: [1] Maxim, [2] Brásio, [3] Amin, [4] Åström & Murray (general control), [5] L6.
- 1.2: [6] Fernández Mareco (188 articles; 45.2/36.2/18.6%; "complemented classical PID"; hybrid schemes), [8] Jiang (passive/active/hybrid; active FTCS "reacts … by properly reconfiguring"; "limited amount of reaction time"), [9] L4 s.2 and s.15.
- 2.1: [13] Khan pp. 6, 8, 18, 20 (a review of industrial robots); [7] Jiang pp. 163, 166, 167; [3] Amin pp. 2, 8, 9 (D41).
- 2.2: [11] Leite pp. 4, 5, 6, 22, 23; [10] Dai & Gao pp. 2226, 2227, 2227–2228, 2228, 2234, 2234–2235, 2235; [14] Aldrich & Auret pp. 79, 80, 85; [16] Dorgo pp. 312, 314 (D42).
- 2.3: [15] Adnan pp. 1318, 1318–1319, 1319, 1320, 1322; [16] Dorgo pp. 312, 321; [7] Jiang p. 171 (D43).
- 2.4: [17] Peng pp. 48, 50, 51, 52, 56 (scanned PDF, OCR text: check quotes on the page images); [4] Åström & Murray pp. 11-15, 11-16, 13-27; [7] Jiang p. 166 (D44).
- [4] is cited only for the general statement about control; that is safe, but check the textbook if you want a page number.
- [7] Raol & Ayyagari is not used (unverified).

## Course materials (D32)

These are in `/home/gazi/Documents/master/kontrolla/`, outside the repo. Use them for general background only; specific claims need the papers above.

**Textbooks (from the syllabus):**
- K. J. Åström, R. M. Murray, *Feedback Systems: An Introduction for Scientists and Engineers*, 2nd ed. (v3.1.5), Princeton University Press, 2020. Use it for: feedback, the PI controller, anti-windup (Methods).
- J. R. Raol, R. Ayyagari, *Control Systems: Classical, Modern, and AI-Based Approaches*, CRC Press, 2020. Use it for: the classical plus AI framing (Introduction).

**Lecture slides** (R. Ramadani, Teoria e kontrollës dhe praktikës; file "Java N.pptx" = lecture/week N). The slides were read; the textbooks were not yet checked.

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

- **PI tuning method:** a citation for lambda/IMC tuning and the SIMC integral rule (Ti = min(tau, 4*lambda)), used in the draft code (D15). Not in the current 15 papers. The usual source is Skogestad's SIMC paper; the student sources it (D3).

## Optional gaps (search only if a draft sentence needs it)

- One paper on ML detection plus controller switching on a process plant.
- The original source of the "60% performance loss in 6 months" claim (Maxim 2019, ref [48]).
