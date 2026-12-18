"""Demo: the watchmen inside the loop (step 11).

Three handmade games that are in NEITHER scenario list (so no test game is used):
a healthy game, an abrupt weak pump (F2) and an abrupt clogged valve (F1), each run
with configs A (fixed), B (threshold alarm), C (Random Forest) and D (oracle).

Expected: on F2, B/C/D swap to the backup shortly after the onset; on F1 they only
raise an alarm (no swap, D16); on the healthy game nothing happens.

Output: figures/loop_example.png
Run:    uv run python -m ftc.loop_demo
"""

import argparse
import copy

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ftc.config import FIGURES_DIR, load_config
from ftc.metrics import control_metrics
from ftc.plant import Fault
from ftc.simulate import run

CONFIGS = ("A", "B", "C", "D")
DEMO_SEED = 99_000            # outside the train (10000+) and test (20000+) noise seeds
GAMES = {
    "healthy": None,
    "F2 weak pump (abrupt, 0.65)": Fault(kind="F2", time=200.0, magnitude=0.65, shape="abrupt"),
    "F1 clogged valve (abrupt, 0.55)": Fault(kind="F1", time=200.0, magnitude=0.55, shape="abrupt"),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Show configs A-D on handmade healthy, F2 and F1 games.")
    parser.parse_args()
    cfg = copy.deepcopy(load_config())
    cfg["sim"]["duration"] = 600.0
    band = cfg["metrics"]["band_fraction"]

    fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharex=True)
    print(f"{'game':32s} {'cfg':3s} {'diagnosis':>9s} {'swap at':>8s} {'alarm at':>8s} {'out of spec':>11s}")
    for name, fault in GAMES.items():
        for cid in CONFIGS:
            res = run(cfg, fault, cid, DEMO_SEED)
            m = control_metrics(res, band) if fault is not None else {}
            fmt = lambda v: "-" if v is None else f"{v:.1f}"
            spec = fmt(m.get("time_out_of_spec_s")) + " s" if m else "-"
            print(f"{name:32s} {cid:3s} {str(res.diagnosis or '-'):>9s} {fmt(res.switch_time):>8s} "
                  f"{fmt(res.alarm_time):>8s} {spec:>11s}")
            if fault is None:
                continue
            col = 0 if fault.kind == "F2" else 1
            axes[0, col].plot(res.t, res.h, lw=1, label=cid)
            axes[1, col].plot(res.t, res.u, lw=1, label=cid)
            for t_mark, ls in ((res.switch_time, "--"), (res.alarm_time, ":")):
                if t_mark is not None and cid in ("B", "C"):
                    axes[1, col].axvline(t_mark, color=axes[1, col].lines[-1].get_color(), ls=ls, lw=0.8)
        if fault is not None:
            col = 0 if fault.kind == "F2" else 1
            sp = cfg["sim"]["setpoint"]
            axes[0, col].axhspan(sp * (1 - band), sp * (1 + band), color="green", alpha=0.08)
            axes[0, col].set_title(f"{name}, onset {fault.time:.0f} s")
            axes[0, col].axvline(fault.time, color="k", lw=0.6)
    axes[0, 0].set_ylabel("true level [m]")
    axes[1, 0].set_ylabel("pump command u")
    for ax in axes[1]:
        ax.set_xlabel("time [s]  (dashed: B/C swap, dotted: B/C alarm)")
    axes[0, 0].legend()
    fig.tight_layout()
    FIGURES_DIR.mkdir(exist_ok=True)
    out = FIGURES_DIR / "loop_example.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"saved {out.relative_to(FIGURES_DIR.parent)}")


if __name__ == "__main__":
    main()
