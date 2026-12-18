# Project Brief: ML-Based Fault Detection and Controller Reconfiguration for Fault-Tolerant Control

> **Purpose of this file:** A complete handoff of the planning done so far, so that Claude Code can help build the simulation code and support writing the seminar paper. Read the whole file before starting any work.

---

## 1. Context

| Item              | Detail                                                                               |
| ----------------- | ------------------------------------------------------------------------------------ |
| Student           | Gazmend Halili (Gazi), master's student in Control Systems and AI                    |
| Course            | **Teoria e Kontrollës dhe praktikës** (Control Theory and Practice)                  |
| Deliverable       | A small **scientific research paper** (seminar paper), about 30% of the course grade |
| Deadline          | **January 10, 2027, 11:59 PM** (Europe/Tirane time)                                  |
| Failing condition | Without this project the course is failed, so finishing on time comes first          |
| Course tool       | **Python** (the course uses Python, not MATLAB)                                      |
| Student's OS      | Linux                                                                                |
| Presentation      | Results may also be presented in week 14 of the course                               |

### What the professor expects

- A **small research paper**: find other research papers, **cite them**, and **draw a conclusion**.
- The structure is: research → a thesis or proposed solution → evidence from the literature (and the experiment) that **supports or does not support** the thesis.
- **The code is a plus, not the main grade.** The literature review, the argument and the conclusion matter most. The simulation should stay **small, clean and finishable**. Never let the code grow so large that it threatens the paper.

### Course coverage that this project uses

- **Classical control (learning outcomes):** transfer functions, block diagrams, state-space models, stability, and PID design and tuning.
- **AI half of the weekly plan:** intelligent control, machine learning, neural networks and adaptive control (weeks 3, 6, 8–13).
- This project connects both halves: **classical PID control + machine-learning fault detection**.

---

## 2. How the topic was chosen (decision history)

1. The starting ideas were (a) "how is AI used on an industrial production line, and is it worth it?" and (b) "PID is reliable, so why use AI instead?"
2. These became two broad paper ideas:
   - _PID Control in the Age of AI: Replacement or Enhancement?_
   - _Where Does AI Belong in Industrial Automation? Control vs. Fault Diagnosis on a Production Line_
3. Both were judged too general, so 10 narrower ideas were proposed. The shortlist was:
   - **1.3:** DC motor speed control under load changes: fixed PID vs. neural self-tuning PID.
   - **2.5:** Fault-tolerant control: ML detects a fault, then the system reconfigures the PID controller.
4. After a literature search, **2.5 was recommended and chosen**, for these reasons:
   - Its literature is well structured: survey papers plus solid journal papers, with a clear framework of detection → diagnosis → reconfiguration.
   - A very close reference design already exists (Kabaoğlu 2015, an SVM-based two-tank system), so the paper is easy to anchor in prior work.
   - There is a real debate for the discussion section: detection delay, false alarms, and the limits of PID.
   - The 1.3 literature is mostly repetitive, simulation-only "NN beats PID" papers in weaker venues, which leaves little room for a critical conclusion.
   - It connects to the student's PLC course project (a soft-drink/bottling production line simulator).

---

## 3. The project

### Working title (still to be finalized)

Candidate titles:

- **"Machine-Learning-Based Fault Detection and PID Reconfiguration for Fault-Tolerant Level Control in an Industrial Process"**
- **"Detect and Reconfigure: Combining Machine Learning Fault Diagnosis with Classical PID for Fault-Tolerant Control"**
- The student's earlier umbrella title, _"Where Does AI Belong in Industrial Automation? Control vs. Fault Diagnosis on a Production Line"_, can serve as framing in the introduction.

### Core idea

A standard PID loop controls a process, such as a tank level on a filling line. When a fault happens (for example, a partially clogged valve), a fixed PID controller degrades: the level leaves its allowed band, product is wasted, or the system oscillates. In this project:

- a **machine-learning detector** watches the sensor signals and recognizes the fault;
- the system then **switches to a backup PID** pre-tuned for the faulty condition.

This is **active fault-tolerant control (FTC)**, built with a **selection of pre-computed controllers**, a known reconfiguration strategy.

### Thesis (hypothesis)

> Combining machine-learning fault detection with classical PID reconfiguration keeps an industrial process within specification during faults better than a fixed PID. This shows that AI brings the most value **alongside** classical control (diagnosis and supervision), rather than **replacing** it.

The paper must stay honest: if the results do not support the thesis (for example, too many false alarms or a detection delay that cancels the benefit), that is a valid finding and must be reported as such.

### Research questions

1. **RQ1:** How much does a fixed PID degrade under typical process faults (a clogged valve, a weakening pump)?
2. **RQ2:** How fast and how reliably does an ML detector (Random Forest) find the fault compared with a simple fixed-threshold alarm?
3. **RQ3:** Does detect-and-reconfigure reduce time out of specification and control error compared with the fixed PID?
4. **RQ4:** What are the costs and risks: detection delay, false alarms that trigger unnecessary switching, and dependence on training data?

---

## 4. Simulation design (keep it SMALL)

### 4.1 Plant: a tank-level process (filling line buffer tank)

Start with a **single tank**. Extend to two coupled tanks only if time allows. The reference design (Kabaoğlu 2015) uses two tanks.

Nonlinear model (Torricelli outflow):

```
A * dh/dt = q_in - c_v * a * sqrt(2 * g * h)
q_in = k_p * u          (pump flow, u in [0, 1] = pump command, saturated)
```

- `h`: level [m], `A`: tank cross-section [m²], `a`: outlet area [m²], `c_v`: valve coefficient (1.0 = healthy)
- Pick realistic small-scale values, e.g. A = 0.02 m², a = 5e-5 m², g = 9.81, setpoint about 0.3–0.5 m.
- Add **Gaussian measurement noise** on `h`.
- Integrate with a fixed time step (e.g. dt = 0.1 s) using `scipy.integrate.solve_ivp` or simple RK4 / Euler.
- Optionally linearize around the operating point to get a first-order transfer function. This is useful in the paper to connect to course theory (transfer functions, stability).

Optional link: the student's PLC course has a Python soft-drink line simulator (OpenPLC + Python + FUXA HMI). The tank can be described in the paper as the **filling station buffer tank** of that line. Do **not** depend on that code unless the student asks for it.

### 4.2 Faults to inject

| Fault                                             | Model                                  | Type                     |
| ------------------------------------------------- | -------------------------------------- | ------------------------ |
| **F1: clogged outlet valve** (main fault)         | `c_v` drops from 1.0 to, e.g., 0.4–0.7 | abrupt or gradual (ramp) |
| F2: pump degradation (optional)                   | `k_p` drops by 20–50%                  | gradual                  |
| F3: level sensor drift (optional, detection only) | measured `h` gets a slow bias          | gradual                  |

Start with **F1 only**. Add F2 if time allows. Fault time, magnitude and noise seed are randomized per scenario.

### 4.3 Controllers

- **Nominal PID (PI is enough):** tuned for the healthy plant (Ziegler–Nichols, or tuned on the linearized model with `python-control`). Include **output saturation and anti-windup**.
- **Backup PID:** tuned for the faulty plant (e.g. `c_v` = 0.5), using the same method.
- **Switching logic:** switch only after the detector flags a fault for **N consecutive samples** (debounce, to avoid chattering). Use **bumpless transfer**, initializing the backup integrator so the pump command does not jump.

### 4.4 Detectors

1. **Baseline: fixed threshold alarm.** Raise an alarm if |setpoint − level| or the control signal stays beyond a limit for T seconds.
2. **ML detector: Random Forest** (`scikit-learn`) on **sliding-window features**, for example:
   - mean and std of tracking error over the window
   - mean and slope of control signal `u`
   - level slope
   - optionally a **model residual**: measured level minus the level predicted by the healthy model. This is a nice link to observer-based ideas.
   - Labels: 0 = healthy, 1 = fault (multi-class labels F1/F2 if both faults are used).
3. Optional: Isolation Forest (unsupervised) as a second ML variant. Skip it unless time remains.

**Important:** split training and test data **by scenario**, not by sample, to avoid data leakage between windows of the same run.

### 4.5 Configurations to compare

| ID  | Configuration                                     | Role                          |
| --- | ------------------------------------------------- | ----------------------------- |
| A   | Nominal PID, no fault handling                    | baseline (what happens today) |
| B   | Threshold detector + switch to backup PID         | classical supervision         |
| C   | **Random Forest detector + switch to backup PID** | the proposed method           |
| D   | Oracle: switch at the exact fault time            | best-case upper bound         |

### 4.6 Experiments

- **Monte Carlo:** about 100 test scenarios, with random fault time, magnitude, abrupt vs. gradual, and noise seed.
- Include **fault-free scenarios** to measure false alarms.
- Optional sensitivity runs: noise level, fault magnitude, debounce length N.

### 4.7 Metrics

Detection:

- **Detection delay** [s] (fault onset → confirmed detection)
- **False alarm rate** (alarms in fault-free runs or before the fault)
- **Missed detection rate**
- Precision, recall and F1 of the detector, plus a confusion matrix

Control and production:

- **Time out of specification** [s] (level outside ±x% band, e.g. ±5% of setpoint)
- **IAE after the fault** (integrated absolute error)
- **Recovery time** (time to return inside the band)
- Maximum deviation, and number of controller switches (detects chattering)
- Optional production proxy: "bad product time" or wasted volume

### 4.8 Expected runtime (mid-range laptop, CPU only)

About 15–25 minutes in total. Data generation takes about 3–5 min, Random Forest training under 1 min, backup PID tuning 1–2 min, and closed-loop Monte Carlo tests 5–10 min. A GPU is not needed.

---

## 5. Suggested code structure

```
fault-tolerant-control/
├── README.md
├── requirements.txt          # numpy, scipy, pandas, scikit-learn, matplotlib, python-control (optional), pyyaml
├── config.yaml               # all parameters: plant, PID gains, faults, noise, seeds, metrics band
├── src/
│   ├── plant.py              # tank model + fault injection
│   ├── controllers.py        # PID with anti-windup, bumpless switching
│   ├── tuning.py             # nominal and backup PID tuning
│   ├── features.py           # sliding-window feature extraction
│   ├── detectors.py          # threshold detector, Random Forest wrapper
│   ├── simulate.py           # closed-loop simulation for one scenario + config A/B/C/D
│   ├── generate_data.py      # create training scenarios and labelled windows
│   ├── train_detector.py     # train and save Random Forest
│   ├── experiments.py        # Monte Carlo test runs
│   └── metrics.py            # all metrics
├── results/                  # CSV tables
├── figures/                  # plots for the paper
└── notebooks/ (optional)     # quick exploration only
```

Run order:

1. `tuning.py`
2. `generate_data.py`
3. `train_detector.py`
4. `experiments.py`
5. plotting (figures and tables)

### Coding rules

- Python 3, plain readable code with comments. The student comes from backend development, so clarity beats cleverness.
- Keep **all parameters in `config.yaml`** and **fix the random seeds** for reproducibility.
- Each script should be runnable on its own from the command line.
- Save every number used in the paper to `results/` as CSV, so the paper can quote exact values.
- Keep the scope small. Get A vs. C working end to end **first**, then add B and D, then the optional faults.

### Figures needed for the paper

1. Block diagram of the active FTC architecture (plant → sensors → detector → switching logic → PID bank)
2. Example time response: level, setpoint, spec band, fault onset, detection moment, for configurations A vs. C (and B)
3. Control signal `u` for the same scenario
4. Bar or box plots of time out of spec, IAE and recovery time across Monte Carlo runs for A/B/C/D
5. Detection delay distribution and confusion matrix for threshold vs. Random Forest
6. Optional: Random Forest feature importance

---

## 6. Paper structure (main deliverable)

Suggested length: about 8–12 pages, written in academic style with citations.

1. **Abstract** (about 150–250 words): problem, method, main numerical result, conclusion
2. **Introduction**
   - PID dominates industry (more than 95% of process control loops are PID/PI, per Åström & Hägglund), but loops are often poorly tuned and run in manual mode.
   - Faults (valves, pumps, sensors) are a major cause of poor loop performance.
   - Where does AI belong: replacing the controller, or supervising it?
   - Thesis, research questions and contributions
3. **Background and literature review** (the most important section for the grade)
   - Fault, failure, and fault-tolerant control definitions
   - Passive vs. active FTC
   - Fault detection and diagnosis (FDD): model-based (observers, residuals) vs. data-driven (ML)
   - ML-based FDD and predictive maintenance in industry (reviews)
   - Reconfiguration strategies: pre-computed controller selection, online redesign, MPC-based FTC
   - Closest prior work: Kabaoğlu (SVM detection + controller selection on two tanks), Onel et al. (SVM monitoring + multiparametric MPC), Sardashti & Nazari (learning-based FD + FTC for DC motors)
   - Gap or positioning: a simple, reproducible, Python-based study that compares ML vs. threshold detection inside a PID reconfiguration loop, and measures **production-relevant** metrics
4. **Methodology:** plant model, faults, controllers, detectors, switching logic, experiment design, metrics
5. **Results:** figures and tables from Section 5
6. **Discussion**
   - Does the evidence support the thesis?
   - Trade-offs: detection delay vs. false alarms; the cost of unnecessary switching
   - Limitations: simulation only, one plant, pre-known fault types (selection-based FTC only works for anticipated faults), PID limits with multivariable interaction, data needs for ML, interpretability
   - Comparison with the literature findings
7. **Conclusion and future work:** real hardware or PLC integration, more fault types, observer-based residuals, MPC, explainable AI
8. **References:** a consistent style (IEEE recommended), about 12–20 references

---

## 7. Literature found so far (starting reference list)

**Every reference must be verified before citing:** open the source, confirm the authors, year, venue and claim, and get the full citation details. These were found through web search during planning.

### Fault-tolerant control: foundations and surveys

- Abbaspour, A., Mokhtari, S., Sargolzaei, A., Yen, K. K. (2020). _A Survey on Active Fault-Tolerant Control Systems._ Electronics, 9(9), 1513. https://www.mdpi.com/2079-9292/9/9/1513
  - Classifies FTC into active and passive; reviews FDI methods and active FTC designs.
- Benosman, M. (2010). _A Survey of Some Recent Results on Nonlinear Fault Tolerant Control._ Mathematical Problems in Engineering, Article ID 586169. https://www.doi.org/10.1155/2010/586169
  - Active FTC = an FDD block that reports fault nature and intensity in real time, plus a reconfiguration block. Notes that the delay from online diagnosis and reconfiguration matters in practice.
- IEEE TechNav: _Fault Tolerant Control_ overview. https://technav.ieee.org/topic/fault-tolerant-control/ (background definitions only; prefer journal papers for citations)
- Verhaegen, M. et al. (2010). _Fault Tolerant Flight Control – A Survey._ In Edwards et al. (Eds.), Fault Tolerant Flight Control, LNCIS 399, Springer. https://infoscience.epfl.ch/record/169771/files/2010_Garteur.pdf
- Lawal, S. A. (2018). PhD thesis, Newcastle University: review of passive and active FTC, model-based FDD, fault-tolerant MPC. https://dspace.ncl.ac.uk/jspui/bitstream/10443/4219/1/Lawal%20S.%20A.%202018.pdf

### Closest prior work (ML detection + reconfiguration)

- **Kabaoğlu, R. O. (2015).** _A fault detection, diagnosis, and reconfiguration method via support vector machines._ Turkish Journal of Electrical Engineering & Computer Sciences, 23(2). https://aj.tubitak.gov.tr/elektrik/issues/elk-15-23-2/elk-23-2-19-1301-96.pdf
  - **The key reference.** SVM-based detection, diagnosis and online controller-selection reconfiguration, tested on a simulated two-tank level control system. This project's design is close to it, so cite it clearly and position the project as a reproduction and extension (Random Forest, threshold baseline, oracle bound, production metrics, Python).
- Onel, M., Burnak, B., Pistikopoulos, E. N. _Integrated Data-Driven Process Monitoring and Explicit Fault-Tolerant Multiparametric Control._ https://par.nsf.gov/servlets/purl/10195676 (also PMC7299207)
  - SVM-based fault detection and diagnosis, Random Forest for fault magnitude, combined with multiparametric MPC.
- Sardashti, A., Nazari, J. (2023). _A learning-based approach to fault detection and fault-tolerant control of permanent magnet DC motors._ Journal of Engineering and Applied Science, 70:109. https://doi.org/10.1186/s44147-023-00279-5
  - Learning-based fault detection and FTC for DC motors, using reinforcement learning and Mahalanobis distance.
- A model-based FTC paper on process safety (par.nsf.gov, 2024–25, authors to be identified): https://par.nsf.gov//servlets/purl/10644841
  - Notes that most FTC work moved beyond PID because of PID's limits under multivariable interaction. Useful for the limitations section.

### PID in industry (motivation)

- Åström, K. J., Hägglund, T. _Advanced PID Control_ (2006), ISA. Introduction: https://skoge.folk.ntnu.no/puublications_others/books/%C3%85strom-2006_Advanced%20PID%20Control/1.Introduction.pdf
  - More than 95% of process control loops are PID, mostly PI.
- Åström & Hägglund, _PID Controllers_, 2nd ed.: cites Bialkowski's paper-mill audits (only about 20% of loops worked well; poor tuning about 30% and valve problems about 30% as causes).
- O'Dwyer, _Handbook of PI and PID Controller Tuning Rules_: cites Ender (1993), where more than 30% of installed controllers ran in manual mode.

### ML fault detection and predictive maintenance (context)

- Zaidi, S. H. H., Shenfield, A., Zhang, H., Ikpehai, A. (2026). _A Systematic Review of Anomaly and Fault Detection Using Machine Learning for Industrial Machinery._ Algorithms, 19, 108. https://shura.shu.ac.uk/36834/1/algorithms-19-00108%20%281%29.pdf
  - ML-based predictive maintenance enables reactive → proactive; future needs are hybrid architectures, explainable AI and real-time deployment.
- Lefrouni, K., Taibi, S. _Artificial Intelligence Techniques for Industrial Predictive Maintenance: A Systematic Review of Recent Advances._ IIETA (29 peer-reviewed articles). https://www.iieta.org/node/20386
- _A Literature Review on Enhancing Predictive Maintenance in Smart Manufacturing Industries._ Operations Research Forum (2025) 6:181. https://doi.org/10.1007/s43069-025-00584-0
- EAI review on equipment failure prediction (the false negative vs. false positive cost asymmetry, useful for the discussion): https://publications.eai.eu/index.php/dtip/article/download/13164/4165/33434

### AI-based PID tuning (optional, for related work)

- van Niekerk, J. A., le Roux, J. D., Craig, I. K. _AI-based tuning of fixed-parameter MIMO PID controllers for industrial applications: A review and comparison._ University of Pretoria. https://repository.up.ac.za/bitstreams/b3f125ad-d811-4f05-9281-ddc48b487c1a/download
- Patil, R. S. et al. (2024). _Review of Intelligent and Nature-Inspired Algorithms-Based Methods for Tuning PID Controllers in Industrial Applications._ Journal of Robotics and Control, 5(2), 336–358.

### Still to find (suggested search targets)

- A classic FDD textbook or review: Isermann, _Fault-Diagnosis Systems_ (Springer, 2006); Venkatasubramanian et al., _A review of process fault detection and diagnosis_ (Computers & Chemical Engineering, 2003, parts I–III); Zhang & Jiang, _Bibliographical review on reconfigurable fault-tolerant control systems_ (Annual Reviews in Control, 2008); Blanke et al., _Diagnosis and Fault-Tolerant Control_ (Springer).
- Random Forest for industrial fault detection (e.g. Tennessee Eastman process benchmarks).
- Bumpless transfer and controller switching (Åström & Hägglund cover it).

---

## 8. Timeline to the deadline (Jan 10, 2027)

| Dates        | Work                                                                                                             |
| ------------ | ---------------------------------------------------------------------------------------------------------------- |
| Dec 17–24    | Read the surveys and about 8–10 key papers; write the Introduction + Literature Review draft; finalize the title |
| Dec 26–Jan 3 | Build the simulation (A vs. C first, then B and D); run the experiments; produce figures and tables              |
| Jan 4–8      | Write Methodology, Results, Discussion, Conclusion; write the Abstract last                                      |
| Jan 9–10     | Verify all citations, formatting, figure numbering, proofreading; **submit before Jan 10, 11:59 PM**             |

**Fallback plan:** if the code falls behind, reduce the scope to one fault (F1), configurations A and C, and about 30 scenarios. The literature review and discussion must be complete regardless.

---

## 9. Instructions for Claude Code

1. **Start with the code skeleton** from Section 5, `config.yaml` and `requirements.txt`. Then implement `plant.py` and `controllers.py`, and verify that the healthy closed loop tracks the setpoint before adding faults.
2. Build **incrementally** and test each step (plot one scenario before running Monte Carlo).
3. Keep the code **simple and well commented**. Explain control-theory choices (anti-windup, debounce, bumpless transfer) in comments, because the student will need to explain them in the paper and presentation.
4. Never fabricate results or references. Every number in the paper must come from `results/`, and every citation must be verified.
5. When helping with writing, the paper must be the **student's own work and argument**. Help with structure, clarity, checking, and explaining concepts.
6. Report honestly if the results do **not** support the thesis. A negative result with good analysis is acceptable for this paper.
