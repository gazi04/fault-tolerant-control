"""Sliding-window features ("clues") for the fault detectors (step 8).

The detectors can't read raw signals, so every 10 s window of signals is turned into
7 summary numbers. A new window starts every 1 s (hop), and each window only looks
at the PAST, so the same clues can be computed online while the plant runs.

Only measured signals are used: the noisy level h_meas, the pump command u and the
setpoint. The true level is never used, because a real detector can't see it.

The 7 clues per window:
    err_mean     average distance from the target (setpoint - measured level)
    err_std      how shaky the error is (noise vs. real change)
    u_mean       average pump command: F1 (clogged valve) pushes it down, F2 (weak pump) up
    u_slope      is the pump command rising or falling? [1/s]  (catches slow faults)
    level_slope  is the measured level rising or falling? [m/s]  (catches sudden faults)
    resid_mean   measured level minus what a HEALTHY tank would show with the same
                 pump command (model residual): about 0 when healthy, positive for F1,
                 negative for F2
    resid_slope  is that gap growing? [m/s]  (early warning)

Run the demo: uv run python -m ftc.features
"""

import argparse
import copy

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from ftc.config import FIGURES_DIR, load_config
from ftc.plant import TankParams, step
from ftc.scenarios import load_scenarios
from ftc.simulate import SimResult, run

FEATURE_NAMES = (
    "err_mean", "err_std", "u_mean", "u_slope", "level_slope", "resid_mean", "resid_slope",
)


def healthy_model_level(u: np.ndarray, cfg: dict) -> np.ndarray:
    """Level a HEALTHY tank would have if it received the same pump commands u.

    This is a simple "digital twin": the same tank equations with healthy parameters
    (c_v = 1, full pump), started at the setpoint like the real loop. If the real
    tank behaves differently from this model, something in the real tank has changed.
    model[k] is the model level at the same moment as the measurement k (before u[k]
    is applied), so it only depends on past commands.
    """
    p = TankParams.from_config(cfg)
    dt = cfg["sim"]["dt"]
    model = np.empty(len(u))
    h = cfg["sim"]["setpoint"]
    for k, uk in enumerate(u):
        model[k] = h
        h = step(h, float(uk), dt, p, c_v=1.0, pump_factor=1.0)
    return model


def _windows(x: np.ndarray, w: int, hop: int) -> np.ndarray:
    """All trailing windows of length w, one every hop samples. Shape (n_windows, w)."""
    return sliding_window_view(x, w)[::hop]


def _slopes(windows: np.ndarray, dt: float) -> np.ndarray:
    """Least-squares slope of each window (one straight line fitted per window) [units/s]."""
    w = windows.shape[1]
    k = np.arange(w) - (w - 1) / 2.0  # centred sample index
    return windows @ k / (k @ k) / dt


def window_features(
    t: np.ndarray, h_meas: np.ndarray, u: np.ndarray, setpoint: float, cfg: dict
) -> tuple[np.ndarray, np.ndarray]:
    """Compute the clues for every window.

    Returns (t_end, X): t_end[i] is the time of the LAST sample in window i (the moment
    the clue becomes available), and X[i] holds the 7 clues in FEATURE_NAMES order.
    """
    dt = cfg["sim"]["dt"]
    w = int(round(cfg["detector"]["window_s"] / dt))
    hop = int(round(cfg["detector"]["hop_s"] / dt))

    err = setpoint - h_meas
    resid = h_meas - healthy_model_level(u, cfg)

    E, U, H, R = (_windows(x, w, hop) for x in (err, u, h_meas, resid))
    X = clues(E, U, H, R, dt)
    t_end = _windows(t, w, hop)[:, -1]
    return t_end, X


def clues(E: np.ndarray, U: np.ndarray, H: np.ndarray, R: np.ndarray, dt: float) -> np.ndarray:
    """The 7 clues from window arrays (one row per window) of error, pump command,
    measured level and residual. Used offline (all windows at once) AND online in the
    closed loop (one window per decision), so both see exactly the same math."""
    return np.column_stack([
        E.mean(axis=1),
        E.std(axis=1),
        U.mean(axis=1),
        _slopes(U, dt),
        _slopes(H, dt),
        R.mean(axis=1),
        _slopes(R, dt),
    ])


class HealthyTwin:
    """The digital twin of healthy_model_level, stepped one sample at a time (online).

    Usage per sample k: read .level (the model level before u[k] is applied, exactly
    like healthy_model_level()[k]), then call .advance(u[k]).
    """

    def __init__(self, cfg: dict):
        self.p = TankParams.from_config(cfg)
        self.dt = cfg["sim"]["dt"]
        self.level = cfg["sim"]["setpoint"]

    def advance(self, u: float) -> None:
        self.level = step(self.level, float(u), self.dt, self.p, c_v=1.0, pump_factor=1.0)


def features_from_result(res: SimResult, cfg: dict) -> tuple[np.ndarray, np.ndarray]:
    return window_features(res.t, res.h_meas, res.u, res.setpoint, cfg)


def run_scenario(scn, cfg: dict, config_id: str = "A") -> SimResult:
    """Run one scenario with its own game length (sim.duration is only a default)."""
    c = copy.deepcopy(cfg)
    c["sim"]["duration"] = scn.duration_s
    return run(c, scn.to_fault(), config_id, scn.noise_seed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo: clues for one healthy, one F1 and one F2 game.")
    parser.parse_args()
    cfg = load_config()
    train = load_scenarios("train")

    # One gradual-or-abrupt example per class (the first of each in the shuffled list).
    picks = [next(s for s in train if s.fault == f) for f in ("healthy", "F1", "F2")]

    fig, axes = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    shown = ("u_mean", "resid_mean", "err_mean", "level_slope")
    print(f"{'game':10s} {'fault':12s} " + " ".join(f"{n:>22s}" for n in FEATURE_NAMES))
    for scn in picks:
        res = run_scenario(scn, cfg)
        t_end, X = features_from_result(res, cfg)

        # Average of each clue before vs. after the fault (healthy game: split at 300 s).
        split_t = scn.onset_s if scn.fault != "healthy" else 300.0
        before, after = X[t_end < split_t].mean(axis=0), X[t_end >= split_t + 60].mean(axis=0)
        label = f"{scn.fault} {scn.shape}".strip()
        cells = " ".join(f"{b:+10.4f} → {a:+9.4f}" for b, a in zip(before, after))
        print(f"{scn.id:10s} {label:12s} {cells}")

        for ax, name in zip(axes, shown):
            line, = ax.plot(t_end, X[:, FEATURE_NAMES.index(name)], label=f"{scn.id}: {label}")
            if scn.fault != "healthy":
                ax.axvline(scn.onset_s, color=line.get_color(), lw=0.8, ls=":")
    for ax, name in zip(axes, shown):
        ax.set_ylabel(name)
    axes[0].legend(fontsize=8)
    axes[0].set_title("Clues over time (dotted line = fault onset), config A")
    axes[-1].set_xlabel("window end time [s]")
    fig.tight_layout()
    FIGURES_DIR.mkdir(exist_ok=True)
    out = FIGURES_DIR / "features_example.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"(columns: before fault → after fault + 60 s)\nsaved {out.relative_to(FIGURES_DIR.parent)}")


if __name__ == "__main__":
    main()
