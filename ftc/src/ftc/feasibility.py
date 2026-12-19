"""Feasibility check (decision D8): how much can reconfiguration help at best?

Compares A (fixed nominal PI) with D (oracle switch to the backup PI at the exact
fault time) for faults F1 and F2, abrupt and gradual, at several magnitudes.
If D is barely better than A, no detector (threshold or ML) can make C beat A
by much, and the experiment design must change.

Outputs:
    results/feasibility_healthy.csv
    results/feasibility.csv           (one row per fault/shape/magnitude/config/seed)
    results/feasibility_summary.csv   (mean over seeds)
"""

import argparse
import csv
import warnings

import numpy as np

from ftc.config import RESULTS_DIR, load_config
from ftc.metrics import control_metrics
from ftc.plant import Fault
from ftc.simulate import run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", type=int, default=5, help="noise seeds per case")
    args = parser.parse_args()

    cfg = load_config()
    fz = cfg["feasibility"]
    band_frac = cfg["metrics"]["band_fraction"]
    base_seed = cfg["sim"]["seed"]
    RESULTS_DIR.mkdir(exist_ok=True)

    # 1) Healthy check: the nominal loop must hold the level inside the band.
    healthy = run(cfg, None, "A", base_seed)
    hm = control_metrics(healthy, band_frac)
    with open(RESULTS_DIR / "feasibility_healthy.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hm))
        w.writeheader()
        w.writerow(hm)
    print(f"healthy run: {hm}")

    # 2) Faulty cases, A vs D, same noise seed for both (paired comparison).
    rows = []
    for kind, mags in (("F1", fz["F1_magnitudes"]), ("F2", fz["F2_magnitudes"])):
        for shape in ("abrupt", "gradual"):
            for mag in mags:
                fault = Fault(kind, fz["fault_time"], mag, shape, fz["ramp_duration"])
                for s in range(args.seeds):
                    seed = base_seed + s
                    res = {cid: run(cfg, fault, cid, seed, switch_on=("F1", "F2")) for cid in ("A", "D")}
                    for cid, r in res.items():
                        rows.append(dict(fault=kind, shape=shape, magnitude=mag, config=cid,
                                         seed=seed, **control_metrics(r, band_frac)))

    with open(RESULTS_DIR / "feasibility.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # 3) Summary: mean over seeds, A vs D side by side.
    keys = ["time_out_of_spec_s", "iae", "max_dev_m", "recovery_time_s"]
    summary = []
    cases = sorted({(r["fault"], r["shape"], r["magnitude"]) for r in rows},
                   key=lambda c: (c[0], c[1], -c[2]))
    for case in cases:
        out = dict(fault=case[0], shape=case[1], magnitude=case[2])
        for cid in ("A", "D"):
            sel = [r for r in rows if (r["fault"], r["shape"], r["magnitude"]) == case and r["config"] == cid]
            for k in keys:
                with warnings.catch_warnings():  # all-NaN means "never recovered" in every seed
                    warnings.simplefilter("ignore", RuntimeWarning)
                    out[f"{k}_{cid}"] = float(np.nanmean([r[k] for r in sel])) if sel else np.nan
        summary.append(out)
    with open(RESULTS_DIR / "feasibility_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)

    print(f"\n{'case':24s} {'out-of-spec A':>13s} {'D':>7s} | {'IAE A':>7s} {'D':>7s} | {'maxdev A':>8s} {'D':>7s}")
    for s in summary:
        name = f"{s['fault']} {s['shape']} {s['magnitude']}"
        print(f"{name:24s} {s['time_out_of_spec_s_A']:12.1f}s {s['time_out_of_spec_s_D']:6.1f}s | "
              f"{s['iae_A']:7.3f} {s['iae_D']:7.3f} | {s['max_dev_m_A']:8.4f} {s['max_dev_m_D']:7.4f}")


if __name__ == "__main__":
    main()
