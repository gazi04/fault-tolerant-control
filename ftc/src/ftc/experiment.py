"""The test runs (step 12): every test game with every configuration.

100 test games (30 healthy, 35 F1 clogged valve, 35 F2 weak pump; 900 s each) are
played with
    A fixed nominal PI, B threshold alarm + swap, C Random Forest + swap, D oracle.
The test games were never used before: not for training, not for choosing the
debounce N, not for the limits. Nothing is tuned after seeing these results
(pre-registration rule, D27).

What is measured (brief section 4.7):
    control   time out of spec, IAE, max deviation, recovery time, saturation
              (true level, after the onset; over the whole game for healthy games)
    detection false swaps / false alarms (acted while the tank was healthy),
              wrong swaps / alarms (acted on the wrong fault), missed faults,
              detection delay (onset -> first correct N-in-a-row), number of switches
    windows   window-level precision/recall on the TEST games (checks step 10's
              cross-validation on truly unseen games)
Paired statistics: every configuration plays the SAME game (same fault, same noise),
so configurations are compared game by game: mean difference with a 95% bootstrap
confidence interval, the Wilcoxon signed-rank test and win/tie/loss counts.

Outputs (results/):
    experiment_runs.csv            one row per game x configuration (400 rows)
    experiment_summary.csv         control metrics per fault x shape x configuration
    experiment_detection.csv       detection metrics per configuration
    experiment_confusion.csv       game-level confusion: true fault vs. first diagnosis
    experiment_paired_tests.csv    paired comparisons (F2 and healthy games)
    experiment_window_metrics.csv  window-level scores of B and C on the test games

Run: uv run python -m ftc.experiment [--workers N]
"""

import argparse
import os
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import wilcoxon
from sklearn.metrics import precision_recall_fscore_support

from ftc.config import RESULTS_DIR, load_config
from ftc.debounce import replay
from ftc.detectors import load_detector
from ftc.features import features_from_result, run_scenario
from ftc.metrics import control_metrics
from ftc.scenarios import Scenario, load_scenarios
from ftc.train_detector import write_csv

CONFIGS = ("A", "B", "C", "D")
CLASS_ID = {"healthy": 0, "F1": 1, "F2": 2}
CLASS_NAMES = ("healthy", "F1", "F2")
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 12345


def _opt(v):
    return "" if v is None or (isinstance(v, float) and np.isnan(v)) else v


def detection_events(scn: Scenario, res, cid: str, n: int) -> dict:
    """Detection events of one run, with the same rules as debounce.py (step 11)."""
    ev = dict(false_swap=0, false_alarm=0, wrong_swap=0, wrong_alarm=0, delay_s=None)
    faulty = scn.fault != "healthy"
    if cid in ("B", "C"):
        if faulty:
            y = np.where(res.t_dec >= scn.onset_s - 1e-9, CLASS_ID[scn.fault], 0)
            t_since = res.t_dec - scn.onset_s
        else:
            y = np.zeros(len(res.t_dec), dtype=int)
            t_since = np.full(len(res.t_dec), np.nan)
        e = replay(res.pred, y, t_since, n)
        ev.update(false_swap=e["false_swap"], false_alarm=e["false_alarm"],
                  wrong_swap=e["wrong_swap"], wrong_alarm=e["wrong_alarm"], delay_s=e["delay"])
    elif cid == "D" and faulty:
        ev["delay_s"] = 0.0          # the oracle knows the onset
    return ev


def run_one(job):
    """One game with one configuration (runs in a worker process)."""
    scn, cid, cfg = job
    res = run_scenario(scn, cfg, cid)
    row = dict(game_id=scn.id, fault=scn.fault, shape=scn.shape, onset_s=_opt(scn.onset_s),
               magnitude=_opt(scn.magnitude), ramp_s=_opt(scn.ramp_s), config=cid)
    row.update(control_metrics(res, cfg["metrics"]["band_fraction"]))
    ev = detection_events(scn, res, cid, cfg["detector"]["debounce_decisions"])
    row.update(switch_time_s=_opt(res.switch_time), alarm_time_s=_opt(res.alarm_time),
               diagnosis=res.diagnosis or "none", n_switches=int(np.count_nonzero(np.diff(res.active))),
               **{k: _opt(v) for k, v in ev.items()})
    row["missed"] = int(scn.fault != "healthy" and cid != "A" and ev["delay_s"] is None)

    windows = None
    if cid == "A":
        # Window-level test scores: clues from the A run, labeled by time (like step 9).
        t_end, X = features_from_result(res, cfg)
        faulty = scn.fault != "healthy"
        if faulty:
            y = np.where(t_end >= scn.onset_s - 1e-9, CLASS_ID[scn.fault], 0)
        else:
            y = np.zeros(len(t_end), dtype=int)
        windows = (y, load_detector("B").predict(X), load_detector("C").predict(X))
    return row, windows


def summarize(rows):
    out = []
    by = {}
    for r in rows:
        for shape in (r["shape"], "all"):
            if shape:
                by.setdefault((r["fault"], shape, r["config"]), []).append(r)
    metrics = ("time_out_of_spec_s", "iae", "max_dev_m", "recovery_time_s")
    for fault in CLASS_NAMES:
        for shape in ("abrupt", "gradual", "all"):
            if (fault, shape, "A") not in by:
                continue
            base = {m: np.mean([r[m] for r in by[(fault, shape, "A")]]) for m in ("time_out_of_spec_s", "iae")}
            for cid in CONFIGS:
                g = by[(fault, shape, cid)]
                row = dict(fault=fault, shape=shape, config=cid, games=len(g))
                for m in metrics:
                    v = np.array([r[m] for r in g], dtype=float)
                    ok = v[~np.isnan(v)]
                    row[f"{m}_mean"] = round(float(ok.mean()), 4) if len(ok) else ""
                    row[f"{m}_median"] = round(float(np.median(ok)), 4) if len(ok) else ""
                    row[f"{m}_std"] = round(float(ok.std()), 4) if len(ok) else ""
                row["not_recovered"] = int(sum(np.isnan(r["recovery_time_s"]) for r in g))
                for m in ("time_out_of_spec_s", "iae"):
                    row[f"{m}_change_vs_A_pct"] = (round(100 * (row[f"{m}_mean"] - base[m]) / base[m], 1)
                                                   if base[m] > 0 else "")
                out.append(row)
    return out


def detection_table(rows):
    out, conf = [], []
    for cid in ("B", "C", "D"):
        g = [r for r in rows if r["config"] == cid]
        healthy = [r for r in g if r["fault"] == "healthy"]
        faulty = [r for r in g if r["fault"] != "healthy"]
        row = dict(config=cid,
                   false_swaps_healthy_games=sum(r["false_swap"] for r in healthy),
                   false_alarms_healthy_games=sum(r["false_alarm"] for r in healthy),
                   healthy_games=len(healthy),
                   false_swaps_before_onset=sum(r["false_swap"] for r in faulty),
                   false_alarms_before_onset=sum(r["false_alarm"] for r in faulty),
                   wrong_swaps=sum(r["wrong_swap"] for r in faulty),
                   wrong_alarms=sum(r["wrong_alarm"] for r in faulty),
                   missed=sum(r["missed"] for r in faulty), faulty_games=len(faulty),
                   max_switches=max(r["n_switches"] for r in g))
        for fault in ("F1", "F2"):
            for shape in ("abrupt", "gradual"):
                d = [r["delay_s"] for r in faulty if r["fault"] == fault and r["shape"] == shape and r["delay_s"] != ""]
                row[f"{fault}_{shape}_delay_median_s"] = round(float(np.median(d)), 1) if d else ""
                row[f"{fault}_{shape}_delay_max_s"] = round(float(np.max(d)), 1) if d else ""
        out.append(row)
        for true in CLASS_NAMES:
            t = [r for r in g if r["fault"] == true]
            conf.append(dict(config=cid, true=true, **{f"diag_{d}": sum(r["diagnosis"] == d for r in t)
                                                       for d in ("none", "F1", "F2")}))
    return out, conf


def paired_tests(rows):
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    val = {(r["game_id"], r["config"]): r for r in rows}
    out = []
    pairs = {"F2": (("C", "A"), ("B", "A"), ("C", "B"), ("D", "C"), ("D", "B")),
             "healthy": (("B", "A"), ("C", "A"))}
    for fault, plist in pairs.items():
        games = sorted({r["game_id"] for r in rows if r["fault"] == fault})
        for x, y in plist:
            for m in ("time_out_of_spec_s", "iae"):
                d = np.array([val[(g, x)][m] - val[(g, y)][m] for g in games])
                boot = rng.choice(d, size=(BOOTSTRAP_RESAMPLES, len(d))).mean(axis=1)
                lo, hi = np.percentile(boot, [2.5, 97.5])
                if np.all(d == 0):
                    p = 1.0
                else:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        p = float(wilcoxon(d).pvalue)
                out.append(dict(fault=fault, compare=f"{x} - {y}", metric=m, games=len(d),
                                mean_diff=round(float(d.mean()), 4), ci95_low=round(float(lo), 4),
                                ci95_high=round(float(hi), 4), wilcoxon_p=f"{p:.3g}",
                                x_better=int((d < 0).sum()), ties=int((d == 0).sum()), x_worse=int((d > 0).sum())))
    return out


def window_table(windows):
    y = np.concatenate([w[0] for w in windows])
    out = []
    for k, det in ((1, "B_threshold"), (2, "C_random_forest")):
        pred = np.concatenate([w[k] for w in windows])
        p, r, f, s = precision_recall_fscore_support(y, pred, labels=range(3), average=None, zero_division=0)
        for i, name in enumerate(CLASS_NAMES):
            out.append(dict(detector=det, cls=name, precision=round(p[i], 4), recall=round(r[i], 4),
                            f1=round(f[i], 4), windows=int(s[i])))
        out.append(dict(detector=det, cls="ALL", f1=round(float(f.mean()), 4), windows=len(y),
                        accuracy=round(float((pred == y).mean()), 4),
                        false_alarm_rate_healthy=round(float((pred[y == 0] != 0).mean()), 5)))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Play all test games with configs A-D.")
    parser.add_argument("--workers", type=int, default=os.cpu_count(), help="parallel processes (1 = serial)")
    args = parser.parse_args()
    cfg = load_config()
    games = load_scenarios("test")
    jobs = [(s, cid, cfg) for s in games for cid in CONFIGS]
    print(f"{len(jobs)} runs ({len(games)} test games x {len(CONFIGS)} configs), {args.workers} workers ...")

    if args.workers == 1:
        results = [run_one(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(run_one, jobs, chunksize=4))
    rows = sorted((r for r, _ in results), key=lambda r: (r["game_id"], r["config"]))
    windows = [w for _, w in sorted(((r["game_id"], w) for r, w in results if w is not None), key=lambda x: x[0])]

    RESULTS_DIR.mkdir(exist_ok=True)
    summary = summarize(rows)
    detection, confusion = detection_table(rows)
    paired = paired_tests(rows)
    write_csv(rows, RESULTS_DIR / "experiment_runs.csv")
    write_csv(summary, RESULTS_DIR / "experiment_summary.csv")
    write_csv(detection, RESULTS_DIR / "experiment_detection.csv")
    write_csv(confusion, RESULTS_DIR / "experiment_confusion.csv")
    write_csv(paired, RESULTS_DIR / "experiment_paired_tests.csv")
    write_csv(window_table(windows), RESULTS_DIR / "experiment_window_metrics.csv")

    print("\nmean time out of spec [s] (all shapes)")
    for fault in CLASS_NAMES:
        cells = {r["config"]: r["time_out_of_spec_s_mean"] for r in summary if r["fault"] == fault and r["shape"] == "all"}
        print(f"  {fault:8s} " + "  ".join(f"{c}={cells[c]:8.1f}" for c in CONFIGS))
    print("\ndetection")
    for r in detection:
        print(f"  {r['config']}: false swaps {r['false_swaps_healthy_games']}+{r['false_swaps_before_onset']}, "
              f"false alarms {r['false_alarms_healthy_games']}+{r['false_alarms_before_onset']}, wrong "
              f"{r['wrong_swaps']}/{r['wrong_alarms']}, missed {r['missed']}/{r['faulty_games']}, "
              f"F2 delay median {r['F2_abrupt_delay_median_s']} / {r['F2_gradual_delay_median_s']} s")
    print("\npaired (F2, time out of spec, negative = first is better)")
    for r in paired:
        if r["metric"] == "time_out_of_spec_s":
            print(f"  {r['fault']:8s} {r['compare']}: {r['mean_diff']:+8.2f} s  CI [{r['ci95_low']:+.2f}, "
                  f"{r['ci95_high']:+.2f}]  p={r['wilcoxon_p']}  better/tie/worse {r['x_better']}/{r['ties']}/{r['x_worse']}")
    print(f"\nsaved results/experiment_*.csv")


if __name__ == "__main__":
    main()
