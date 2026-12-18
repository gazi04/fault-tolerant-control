"""Choose the debounce N: how many answers in a row must agree before acting (step 11).

Why: a watchman answers once per second, and a single answer can be wrong because
of noise (step 10: about 0.1% of healthy windows get a false alarm). Waiting for N
agreeing answers in a row filters those out, at the cost of about N seconds of
extra delay.

How N is chosen (practice games only, never the test games):
    1) Out-of-fold answers for every practice window, from the same 5-fold
       cross-validation split by game as step 10. Each answer comes from a model that
       never saw that game, so the result is not optimistic.
    2) For each N = 1 ... detector.debounce_max, replay every game's answers in time
       order with the counter rule from simulate.py and count:
         false_swaps   an N-run of F2 completed while the tank was healthy
         false_alarms  an N-run of F1 completed while the tank was healthy
         wrong_swaps   an N-run of F2 in an F1 game, after the onset
         wrong_alarms  an N-run of F1 in an F2 game, after the onset
         delay         onset -> first N-run of the CORRECT fault (seconds)
    3) Recommend the smallest N where BOTH detectors have zero false swaps and
       zero false alarms (one N for both, so the comparison is fair).
The script only prints the recommendation; the value is written into config.yaml
by hand (detector.debounce_decisions).

Output: results/debounce_choice.csv
Run:    uv run python -m ftc.debounce
"""

import argparse

import numpy as np

from ftc.config import RESULTS_DIR, load_config
from ftc.generate_data import NPZ_PATH
from ftc.scenarios import load_scenarios
from ftc.train_detector import DETECTORS, cross_validate, write_csv
from ftc.tuning import tuned_gains

F1, F2 = 1, 2


def first_run_end(pred: np.ndarray, cls: int, n: int) -> int | None:
    """Index of the answer that completes the first run of n answers equal to cls."""
    count = 0
    for i, c in enumerate(pred):
        count = count + 1 if c == cls else 0
        if count == n:
            return i
    return None


def replay(pred, y, t_since, n):
    """Events in one game for debounce n (answers sorted by time)."""
    ev = dict(false_swap=0, false_alarm=0, wrong_swap=0, wrong_alarm=0, delay=None)
    fault = int(y.max())                     # 0 for healthy games
    for cls, false_key, wrong_key in ((F2, "false_swap", "wrong_swap"), (F1, "false_alarm", "wrong_alarm")):
        i = first_run_end(pred, cls, n)
        if i is None:
            continue
        if y[i] == 0:
            ev[false_key] = 1                # acted while the tank was still healthy
        elif cls != fault:
            ev[wrong_key] = 1                # acted on the wrong fault
        else:
            ev["delay"] = float(t_since[i])
    return ev


def main() -> None:
    parser = argparse.ArgumentParser(description="Choose the debounce N from out-of-fold practice answers.")
    parser.parse_args()
    cfg = load_config()
    d = np.load(NPZ_PATH)
    X, y, groups, t_end, t_since = d["X"], d["y"], d["game_id"], d["t_end"], d["t_since_onset"]
    shape_of = {s.id: s.shape for s in load_scenarios("train")}
    u0 = tuned_gains(cfg)["nominal"]["u0"]

    print(f"out-of-fold answers for {len(y)} windows ...")
    oof, _ = cross_validate(cfg, X, y, groups, u0)

    games = []
    for g in np.unique(groups):
        idx = np.flatnonzero(groups == g)
        games.append((g, idx[np.argsort(t_end[idx])]))

    rows = []
    for n in range(1, cfg["detector"]["debounce_max"] + 1):
        for det in DETECTORS:
            evs = [(g, replay(oof[det][idx], y[idx], t_since[idx], n)) for g, idx in games]
            row = dict(N=n, detector=det,
                       false_swaps=sum(e["false_swap"] for _, e in evs),
                       false_alarms=sum(e["false_alarm"] for _, e in evs),
                       wrong_swaps=sum(e["wrong_swap"] for _, e in evs),
                       wrong_alarms=sum(e["wrong_alarm"] for _, e in evs))
            for fault, cls in (("F1", F1), ("F2", F2)):
                for shape in ("abrupt", "gradual"):
                    sel = [(g, e) for g, e in evs if shape_of[g] == shape and int(y[groups == g].max()) == cls]
                    delays = [e["delay"] for _, e in sel if e["delay"] is not None]
                    row[f"{fault}_{shape}_detected"] = f"{len(delays)}/{len(sel)}"
                    row[f"{fault}_{shape}_delay_median_s"] = round(float(np.median(delays)), 1) if delays else ""
                    row[f"{fault}_{shape}_delay_max_s"] = round(float(np.max(delays)), 1) if delays else ""
            rows.append(row)

    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / "debounce_choice.csv"
    write_csv(rows, out)

    print(f"\n{'N':>3s} {'detector':16s} {'false swaps':>11s} {'false alarms':>12s} {'wrong swaps':>11s} "
          f"{'wrong alarms':>12s} {'F2 abrupt delay':>15s} {'F2 gradual delay':>16s}")
    for r in rows:
        print(f"{r['N']:3d} {r['detector']:16s} {r['false_swaps']:11d} {r['false_alarms']:12d} {r['wrong_swaps']:11d} "
              f"{r['wrong_alarms']:12d} {str(r['F2_abrupt_delay_median_s']):>15s} {str(r['F2_gradual_delay_median_s']):>16s}")

    clean = [n for n in range(1, cfg["detector"]["debounce_max"] + 1)
             if all(r["false_swaps"] == 0 and r["false_alarms"] == 0 for r in rows if r["N"] == n)]
    if clean:
        print(f"\nRECOMMENDED N = {clean[0]} (smallest N with zero false swaps and alarms for both detectors)")
    else:
        best = min(range(1, cfg["detector"]["debounce_max"] + 1),
                   key=lambda n: sum(r["false_swaps"] + r["false_alarms"] for r in rows if r["N"] == n))
        print(f"\nNO N gives zero false events; fewest at N = {best}. Ask the student.")
    print(f"saved {out.relative_to(RESULTS_DIR.parent)}")


if __name__ == "__main__":
    main()
