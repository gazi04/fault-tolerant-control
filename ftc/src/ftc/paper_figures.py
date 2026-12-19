"""Figures and tables for the paper (step 13).

Everything is built from the step 12 results (results/experiment_*.csv). Two test
scenarios are re-run (deterministic) for the example time plots, and the faulty
test scenarios are re-run with config A to compute window recall by time since
onset (saved as results/experiment_recall_by_time.csv, so the paper can cite it).

The paper is written in Albanian, so labels are Albanian by default; --lang en
gives an English copy for checking. All Albanian strings are in LABELS below.

Outputs:
    figures/paper/      (sq) and figures/paper_en/ (en):
        fig1_time_out_of_spec.png   mean time out of spec per configuration, 95% CI
        fig2_example_runs.png       level and pump command, one F2 and one F1 scenario
        fig3_paired_differences.png per-scenario paired differences (F2)
        fig4_detection_delay.png    B vs. C detection delay per scenario
        fig5_recall_vs_time.png     window recall vs. time since onset (B vs. C)
    results/paper_tables/table1..4_*.csv  (UTF-8 with BOM for Word/Excel)
    results/experiment_recall_by_time.csv
    results/experiment_mean_ci.csv        bootstrap CIs behind fig1

Run: uv run python -m ftc.paper_figures [--lang sq|en] [--workers N]
"""

import argparse
import csv
import os
from concurrent.futures import ProcessPoolExecutor

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ftc.config import FIGURES_DIR, RESULTS_DIR, load_config
from ftc.detectors import load_detector
from ftc.features import features_from_result, run_scenario
from ftc.scenarios import load_scenarios

CONFIGS = ("A", "B", "C", "D")
# Categorical palette in fixed order (validated default slots 1-4).
COLOR = {"A": "#257de0", "B": "#f47230", "C": "#00b894", "D": "#f2a600"}
TEXT, MUTED, GRID = "#191919", "#666666", "#e5e5e5"
BOOT_SEED, BOOT_N = 2024, 10_000
TIME_BINS = [(0, 10), (10, 30), (30, 60), (60, 120), (120, 300), (300, 500), (500, np.inf)]
TRAIN_HORIZON_S = 500.0   # training scenarios: 600 s, onset 100-300 s -> at most 500 s after onset

LABELS = {
    "sq": {
        "cfg": {"A": "A: PI fiks", "B": "B: detektor me prag", "C": "C: Random Forest", "D": "D: orakull"},
        "fault": {"F1": "F1: valvulë e bllokuar", "F2": "F2: degradim i pompës", "healthy": "pa defekt"},
        "shape": {"abrupt": "i menjëhershëm", "gradual": "gradual", "all": "të gjitha"},
        "tos": "Koha jashtë specifikimit [s]",
        "tos_mean": "Koha mesatare jashtë specifikimit [s]",
        "level": "Niveli i vërtetë [m]",
        "u": "Komanda e pompës u [–]",
        "time": "Koha [s]",
        "band": "Brezi ±5%",
        "onset": "Fillimi i defektit",
        "switch": "ndërrimi (B/C)",
        "alarm": "alarmi (B/C)",
        "diff": "Diferenca e çiftuar në kohën jashtë specifikimit [s]\n(negative = konfigurimi i parë më i mirë)",
        "mean_ci": "mesatarja, IB 95%",
        "delay": "Vonesa e detektimit [s]",
        "median": "mediana",
        "recall": "Saktësia e zbulimit (recall) e dritareve",
        "since": "Koha që nga fillimi i defektit [s]",
        "horizon": "kufiri i të dhënave\ntë trajnimit",
        "ci_note": "vija = IB 95% (bootstrap)",
        "same_f1": "A = B = C = D (vetëm alarm, pa ndërrim)",
    },
    "en": {
        "cfg": {"A": "A: fixed PI", "B": "B: threshold detector", "C": "C: Random Forest", "D": "D: oracle"},
        "fault": {"F1": "F1: clogged valve", "F2": "F2: pump degradation", "healthy": "fault-free"},
        "shape": {"abrupt": "abrupt", "gradual": "gradual", "all": "all"},
        "tos": "Time out of specification [s]",
        "tos_mean": "Mean time out of specification [s]",
        "level": "True level [m]",
        "u": "Pump command u [–]",
        "time": "Time [s]",
        "band": "±5% band",
        "onset": "Fault onset",
        "switch": "switch (B/C)",
        "alarm": "alarm (B/C)",
        "diff": "Paired difference in time out of specification [s]\n(negative = first configuration better)",
        "mean_ci": "mean, 95% CI",
        "delay": "Detection delay [s]",
        "median": "median",
        "recall": "Window recall",
        "since": "Time since fault onset [s]",
        "horizon": "training data\nhorizon",
        "ci_note": "whisker = 95% CI (bootstrap)",
        "same_f1": "A = B = C = D (alarm only, no switch)",
    },
}
TABLE_HEAD = {
    "sq": dict(fault="Defekti", shape="Forma", config="Konfigurimi", n="Skenarë", tos="Koha jashtë spec. [s]",
               tos_chg="Ndryshimi vs A [%]", iae="IAE [m·s]", iae_chg="IAE vs A [%]", maxdev="Devijimi maks. [mm]",
               rec="Koha e rikuperimit [s]", compare="Krahasimi", metric="Metrika", mean_diff="Diferenca mesatare",
               ci="IB 95%", p="p (Wilcoxon)", btw="Më mirë / barabartë / më keq",
               fsw="Ndërrime të gabuara", fal="Alarme të rreme", wrong="Diagnoza të gabuara", missed="Defekte të humbura",
               delay="Vonesa mediana / maks. [s]", det="Detektori", f1_test="F1 makro (test)", f1_cv="F1 makro (CV)",
               rec_cls="Recall", far="Shkalla e alarmeve të rreme"),
    "en": dict(fault="Fault", shape="Shape", config="Configuration", n="Scenarios", tos="Time out of spec [s]",
               tos_chg="Change vs A [%]", iae="IAE [m·s]", iae_chg="IAE vs A [%]", maxdev="Max deviation [mm]",
               rec="Recovery time [s]", compare="Comparison", metric="Metric", mean_diff="Mean difference",
               ci="95% CI", p="p (Wilcoxon)", btw="Better / tie / worse",
               fsw="False switches", fal="False alarms", wrong="Wrong diagnoses", missed="Missed faults",
               delay="Delay median / max [s]", det="Detector", f1_test="Macro F1 (test)", f1_cv="Macro F1 (CV)",
               rec_cls="Recall", far="False-alarm rate"),
}


# ---------------------------------------------------------------- data helpers
def read_csv(name):
    with open(RESULTS_DIR / name) as f:
        return list(csv.DictReader(f))


def write_csv(rows, path, bom=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8-sig" if bom else "utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def fnum(v):
    return float(v) if v not in ("", None) else np.nan


def boot_ci(x, rng):
    m = rng.choice(x, size=(BOOT_N, len(x))).mean(axis=1)
    return np.percentile(m, [2.5, 97.5])


def wrap_cfg(name):
    """'B: detektor me prag' -> 'B:\ndetektor\nme prag' so tick labels never collide."""
    head, tail = name.split(": ", 1)
    words = tail.split()
    if len(words) > 1:
        mid = (len(words) + 1) // 2
        tail = " ".join(words[:mid]) + "\n" + " ".join(words[mid:])
    return f"{head}:\n{tail}"


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=TEXT, labelsize=9)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- re-runs (worker processes)
def _example_run(job):
    scn, cid, cfg = job
    r = run_scenario(scn, cfg, cid)
    return scn.id, cid, r.t, r.h, r.u, r.switch_time, r.alarm_time


def _recall_run(job):
    scn, cfg = job
    r = run_scenario(scn, cfg, "A")
    t_end, X = features_from_result(r, cfg)
    since = t_end - scn.onset_s
    m = since >= -1e-9
    cls = 1 if scn.fault == "F1" else 2
    return scn.fault, since[m], load_detector("B").predict(X[m]) == cls, load_detector("C").predict(X[m]) == cls


# ---------------------------------------------------------------- figures
def fig_time_out_of_spec(runs, L, out, ci_rows):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
    for ax, fault in zip(axes, ("F1", "F2")):
        for i, cid in enumerate(CONFIGS):
            ci = next(r for r in ci_rows if r["fault"] == fault and r["config"] == cid)
            mean, lo, hi = ci["mean_s"], ci["ci95_low_s"], ci["ci95_high_s"]
            ax.bar(i, mean, width=0.7, color=COLOR[cid], edgecolor="white", linewidth=2)
            ax.errorbar(i, mean, yerr=[[mean - lo], [hi - mean]], color=TEXT, capsize=4, lw=1.2)
            ax.text(i, hi + 6, f"{mean:.0f}", ha="center", va="bottom", fontsize=9, color=TEXT)
        ax.set_xticks(range(4), [wrap_cfg(L["cfg"][c]) for c in CONFIGS], fontsize=8)
        ax.set_title(L["fault"][fault], fontsize=10, color=TEXT)
        style(ax)
    axes[0].set_ylabel(L["tos_mean"], fontsize=9)
    axes[1].text(1.0, -0.28, L["ci_note"], transform=axes[1].transAxes, ha="right", fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)


def fig_example_runs(examples, picks, cfg, L, out):
    sp, band = cfg["sim"]["setpoint"], cfg["metrics"]["band_fraction"]
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex="col")
    for col, scn in enumerate(picks):
        top, bot = axes[0, col], axes[1, col]
        top.axhspan(sp * (1 - band), sp * (1 + band), color="#2e9e4a", alpha=0.10, lw=0, label=L["band"])
        for cid in CONFIGS:
            t, h, u, sw, al = examples[(scn.id, cid)]
            top.plot(t, h, color=COLOR[cid], lw=1.4, ls=(0, (4, 2)) if cid == "B" else "-",
                     zorder=3 if cid == "B" else 2, label=L["cfg"][cid])
            bot.plot(t, u, color=COLOR[cid], lw=0.8, alpha=0.9)
            if cid in ("B", "C"):
                for mark, ls in ((sw, "--"), (al, ":")):
                    if mark is not None:
                        bot.axvline(mark, color=COLOR[cid], ls=ls, lw=1.2)
        for ax in (top, bot):
            ax.axvline(scn.onset_s, color=TEXT, lw=0.8)
            style(ax)
        top.set_title(f"{L['fault'][scn.fault]} ({L['shape'][scn.shape]}, {scn.magnitude:.2f}), {scn.id}",
                      fontsize=10, color=TEXT)
        lo = min(min(examples[(scn.id, c)][1].min() for c in CONFIGS), sp * (1 - band))
        hi = max(max(examples[(scn.id, c)][1].max() for c in CONFIGS), sp * (1 + band))
        pad = 0.08 * (hi - lo)
        top.set_ylim(lo - pad, hi + pad)
        top.text(scn.onset_s, hi + pad * 0.4, " " + L["onset"], fontsize=8, color=MUTED, va="center")
        if scn.fault == "F1":   # alarm only (D16): all four configurations give the same curve
            top.text(0.98, 0.06, L["same_f1"], transform=top.transAxes, ha="right", fontsize=8, color=MUTED)
        bot.set_xlabel(L["time"], fontsize=9)
    axes[0, 0].set_ylabel(L["level"], fontsize=9)
    axes[1, 0].set_ylabel(L["u"], fontsize=9)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    from matplotlib.lines import Line2D
    handles += [Line2D([], [], color=MUTED, ls="--"), Line2D([], [], color=MUTED, ls=":")]
    labels += [L["switch"], L["alarm"]]
    fig.legend(handles, labels, loc="lower center", ncol=7, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out, dpi=300)
    plt.close(fig)


def fig_paired(runs, paired, L, out):
    pairs = (("C", "A"), ("B", "A"), ("C", "B"), ("D", "C"))
    val = {(r["game_id"], r["config"]): fnum(r["time_out_of_spec_s"]) for r in runs if r["fault"] == "F2"}
    games = sorted({g for g, _ in val})
    rng = np.random.default_rng(BOOT_SEED)
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    for i, (x, y) in enumerate(pairs):
        d = np.array([val[(g, x)] - val[(g, y)] for g in games])
        jitter = rng.uniform(-0.15, 0.15, len(d))
        ax.scatter(d, i + jitter, s=14, color=COLOR[x], alpha=0.75, edgecolors="white", linewidths=0.5, zorder=2)
        p = next(r for r in paired if r["fault"] == "F2" and r["compare"] == f"{x} - {y}"
                 and r["metric"] == "time_out_of_spec_s")
        m, lo, hi = fnum(p["mean_diff"]), fnum(p["ci95_low"]), fnum(p["ci95_high"])
        ax.errorbar(m, i + 0.32, xerr=[[m - lo], [hi - m]], fmt="D", color=TEXT, ms=5, capsize=3, lw=1.2, zorder=3)
        ax.text(1.02, i + 0.1, f"{m:+.1f} s\n[{lo:+.1f}, {hi:+.1f}]", va="center", fontsize=8, color=TEXT,
                transform=ax.get_yaxis_transform())
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_yticks(range(len(pairs)), [f"{x} − {y}" for x, y in pairs], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel(L["diff"], fontsize=9)
    ax.set_title(f"{L['fault']['F2']}, n = {len(games)}  ({L['mean_ci']}: ◆)", fontsize=10, color=TEXT)
    style(ax)
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)


def fig_delay(runs, L, out):
    groups = [(f, s) for f in ("F1", "F2") for s in ("abrupt", "gradual")]
    rng = np.random.default_rng(BOOT_SEED + 1)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for i, (f, s) in enumerate(groups):
        for k, cid in enumerate(("B", "C")):
            d = np.array([fnum(r["delay_s"]) for r in runs
                          if r["fault"] == f and r["shape"] == s and r["config"] == cid])
            x = i + (k - 0.5) * 0.36
            ax.scatter(x + rng.uniform(-0.08, 0.08, len(d)), d, s=14, color=COLOR[cid], alpha=0.75,
                       edgecolors="white", linewidths=0.5, label=L["cfg"][cid] if i == 0 else None)
            med = np.median(d)
            ax.hlines(med, x - 0.13, x + 0.13, color=TEXT, lw=2)
            ax.text(x, d.max() + 0.8, f"{med:.1f}", ha="center", fontsize=8, color=TEXT)
    ax.set_xticks(range(len(groups)), [f"{f}\n{L['shape'][s]}" for f, s in groups], fontsize=9)
    ax.set_ylabel(L["delay"], fontsize=9)
    ax.set_ylim(0, None)
    style(ax)
    ax.legend(fontsize=8, frameon=False, loc="upper left", title=f"— = {L['median']}", title_fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)


def fig_recall(recall_rows, L, out):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    names = [f"{a}–{b:.0f}" if np.isfinite(b) else f"{a}+" for a, b in TIME_BINS]
    x = np.arange(len(TIME_BINS))
    horizon_x = next(i for i, (a, b) in enumerate(TIME_BINS) if a >= TRAIN_HORIZON_S) - 0.5
    for ax, fault in zip(axes, ("F1", "F2")):
        for cid, key in (("B", "B_threshold"), ("C", "C_random_forest")):
            y = [fnum(r["recall"]) for r in recall_rows if r["fault"] == fault and r["detector"] == key]
            ax.plot(x, y, color=COLOR[cid], lw=2, marker="o", ms=6, label=L["cfg"][cid],
                    markeredgecolor="white", markeredgewidth=1)
            ax.text(x[-1] + 0.15, y[-1], f"{y[-1]:.2f}", va="center", fontsize=8, color=TEXT)
        ax.axvline(horizon_x, color=MUTED, ls="--", lw=1)
        ax.text(horizon_x - 0.1, 0.08, L["horizon"], ha="right", fontsize=8, color=MUTED)
        ax.set_xticks(x, names, fontsize=8, rotation=30)
        ax.set_xlim(-0.3, len(x) - 0.3)
        ax.set_ylim(0, 1.05)
        ax.set_title(L["fault"][fault], fontsize=10, color=TEXT)
        ax.set_xlabel(L["since"], fontsize=9)
        style(ax)
    axes[0].set_ylabel(L["recall"], fontsize=9)
    axes[0].legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.18))
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------- tables
def tables(summary, paired, detection, window, L, H, lang):
    out = RESULTS_DIR / "paper_tables"
    sfx = "" if lang == "sq" else "_en"
    t1 = []
    for shape in ("all", "abrupt", "gradual"):
        for cid in CONFIGS:
            r = next(x for x in summary if x["fault"] == "F2" and x["shape"] == shape and x["config"] == cid)
            t1.append({H["fault"]: "F2", H["shape"]: L["shape"][shape], H["config"]: L["cfg"][cid], H["n"]: r["games"],
                       H["tos"]: f"{fnum(r['time_out_of_spec_s_mean']):.1f}",
                       H["tos_chg"]: "–" if cid == "A" else f"{fnum(r['time_out_of_spec_s_change_vs_A_pct']):+.1f}",
                       H["iae"]: f"{fnum(r['iae_mean']):.2f}",
                       H["iae_chg"]: "–" if cid == "A" else f"{fnum(r['iae_change_vs_A_pct']):+.1f}",
                       H["maxdev"]: f"{1000 * fnum(r['max_dev_m_mean']):.1f}",
                       H["rec"]: f"{fnum(r['recovery_time_s_mean']):.1f}"})
    write_csv(t1, out / f"table1_control_F2{sfx}.csv", bom=True)

    t2 = [{H["compare"]: r["compare"], H["metric"]: "IAE" if r["metric"] == "iae" else H["tos"],
           H["mean_diff"]: f"{fnum(r['mean_diff']):+.2f}",
           H["ci"]: f"[{fnum(r['ci95_low']):+.2f}, {fnum(r['ci95_high']):+.2f}]",
           H["p"]: r["wilcoxon_p"], H["btw"]: f"{r['x_better']} / {r['ties']} / {r['x_worse']}"}
          for r in paired if r["fault"] == "F2"]
    write_csv(t2, out / f"table2_paired_tests_F2{sfx}.csv", bom=True)

    t3 = []
    for r in detection:
        row = {H["config"]: L["cfg"][r["config"]],
               H["fsw"]: int(r["false_swaps_healthy_games"]) + int(r["false_swaps_before_onset"]),
               H["fal"]: int(r["false_alarms_healthy_games"]) + int(r["false_alarms_before_onset"]),
               H["wrong"]: int(r["wrong_swaps"]) + int(r["wrong_alarms"]),
               H["missed"]: f"{r['missed']} / {r['faulty_games']}"}
        for f in ("F1", "F2"):
            for s in ("abrupt", "gradual"):
                row[f"{H['delay']} {f} {L['shape'][s]}"] = f"{r[f'{f}_{s}_delay_median_s']} / {r[f'{f}_{s}_delay_max_s']}"
        t3.append(row)
    write_csv(t3, out / f"table3_detection{sfx}.csv", bom=True)

    cv = {r["detector"]: r for r in read_csv("detector_cv_metrics.csv") if r["cls"] == "ALL"}
    t4 = []
    for det, cid in (("B_threshold", "B"), ("C_random_forest", "C")):
        allrow = next(r for r in window if r["detector"] == det and r["cls"] == "ALL")
        row = {H["det"]: L["cfg"][cid], H["f1_test"]: allrow["f1"], H["f1_cv"]: cv[det]["f1"]}
        for cls in ("healthy", "F1", "F2"):
            row[f"{H['rec_cls']} {L['fault'][cls]}"] = next(r["recall"] for r in window
                                                           if r["detector"] == det and r["cls"] == cls)
        row[H["far"]] = f"{100 * fnum(allrow['false_alarm_rate_healthy']):.2f}%"
        t4.append(row)
    write_csv(t4, out / f"table4_window_metrics{sfx}.csv", bom=True)
    return t1, t2, t3, t4


# ---------------------------------------------------------------- main
def main() -> None:
    parser = argparse.ArgumentParser(description="Paper figures and tables from the step 12 results.")
    parser.add_argument("--lang", choices=("sq", "en"), default="sq")
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    args = parser.parse_args()
    L, H = LABELS[args.lang], TABLE_HEAD[args.lang]
    cfg = load_config()
    runs = read_csv("experiment_runs.csv")
    summary = read_csv("experiment_summary.csv")
    paired = read_csv("experiment_paired_tests.csv")
    detection = read_csv("experiment_detection.csv")
    window = read_csv("experiment_window_metrics.csv")
    test = {s.id: s for s in load_scenarios("test")}

    # Bootstrap CI of the mean time out of spec per fault x config (behind fig 1).
    rng = np.random.default_rng(BOOT_SEED)
    ci_rows = []
    for fault in ("F1", "F2"):
        for cid in CONFIGS:
            x = np.array([fnum(r["time_out_of_spec_s"]) for r in runs if r["fault"] == fault and r["config"] == cid])
            lo, hi = boot_ci(x, rng)
            ci_rows.append(dict(fault=fault, config=cid, n=len(x), mean_s=round(float(x.mean()), 4),
                                ci95_low_s=round(float(lo), 4), ci95_high_s=round(float(hi), 4)))
    write_csv(ci_rows, RESULTS_DIR / "experiment_mean_ci.csv")
    ci_rows = [{k: (fnum(v) if k.endswith("_s") else v) for k, v in r.items()} for r in ci_rows]

    # Representative example scenarios (fixed rule): abrupt, C - A closest to the group median.
    val = {(r["game_id"], r["config"]): fnum(r["time_out_of_spec_s"]) for r in runs}
    picks = []
    for fault in ("F2", "F1"):
        ids = sorted(r["game_id"] for r in runs if r["fault"] == fault and r["shape"] == "abrupt" and r["config"] == "A")
        d = np.array([val[(g, "C")] - val[(g, "A")] for g in ids])
        # F1: C = A by design, so use A's own time out of spec for "typical".
        key = d if fault == "F2" else np.array([val[(g, "A")] for g in ids])
        picks.append(test[ids[int(np.argmin(np.abs(key - np.median(key))))]])

    faulty = [s for s in test.values() if s.fault != "healthy"]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        ex = list(pool.map(_example_run, [(s, c, cfg) for s in picks for c in CONFIGS]))
        rec = list(pool.map(_recall_run, [(s, cfg) for s in sorted(faulty, key=lambda s: s.id)], chunksize=2))
    examples = {(g, c): (t, h, u, sw, al) for g, c, t, h, u, sw, al in ex}

    # Check: the re-runs reproduce the experiment exactly.
    rows_by = {(r["game_id"], r["config"]): r for r in runs}
    band = cfg["metrics"]["band_fraction"] * cfg["sim"]["setpoint"]
    for (g, c), (t, h, u, sw, al) in examples.items():
        tos = float((np.abs(h[t >= test[g].onset_s] - cfg["sim"]["setpoint"]) > band).sum() * cfg["sim"]["dt"])
        assert tos == fnum(rows_by[(g, c)]["time_out_of_spec_s"]), (g, c, tos)
        assert (sw is None and rows_by[(g, c)]["switch_time_s"] == "") or sw == fnum(rows_by[(g, c)]["switch_time_s"])

    # Window recall by time since onset.
    recall_rows = []
    for fault in ("F1", "F2"):
        since = np.concatenate([r[1] for r in rec if r[0] == fault])
        for k, det in ((2, "B_threshold"), (3, "C_random_forest")):
            hit = np.concatenate([r[k] for r in rec if r[0] == fault])
            for a, b in TIME_BINS:
                m = (since >= a - 1e-9) & (since < b - 1e-9)
                recall_rows.append(dict(fault=fault, detector=det, since_from_s=a, since_to_s=b if np.isfinite(b) else "",
                                        windows=int(m.sum()), recall=round(float(hit[m].mean()), 4)))
            overall = round(float(hit.mean()), 4)
            src = next(r for r in window if r["detector"] == det and r["cls"] == fault)
            assert overall == fnum(src["recall"]), (fault, det, overall, src["recall"])
    write_csv(recall_rows, RESULTS_DIR / "experiment_recall_by_time.csv")

    figdir = FIGURES_DIR / ("paper" if args.lang == "sq" else "paper_en")
    figdir.mkdir(parents=True, exist_ok=True)
    fig_time_out_of_spec(runs, L, figdir / "fig1_time_out_of_spec.png", ci_rows)
    fig_example_runs(examples, picks, cfg, L, figdir / "fig2_example_runs.png")
    fig_paired(runs, paired, L, figdir / "fig3_paired_differences.png")
    fig_delay(runs, L, figdir / "fig4_detection_delay.png")
    fig_recall(recall_rows, L, figdir / "fig5_recall_vs_time.png")
    tables(summary, paired, detection, window, L, H, args.lang)

    print(f"example scenarios: {', '.join(f'{s.id} ({s.fault} {s.shape})' for s in picks)}")
    print(f"saved {figdir.relative_to(FIGURES_DIR.parent)}/fig1..fig5, results/paper_tables/, "
          f"results/experiment_recall_by_time.csv, results/experiment_mean_ci.csv")


if __name__ == "__main__":
    main()
