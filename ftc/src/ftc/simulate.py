"""Closed-loop simulation of one scenario.

Configurations (from the brief, section 4.5):
    A: nominal PI only, no fault handling
    B: threshold alarm watches the loop and reconfigures (classical supervision)
    C: Random Forest watches the loop and reconfigures (machine learning)
    D: oracle, knows the exact fault time and type (best-case upper bound)

Reconfiguration policy (decisions D16/D20): only faults listed in
detector.switch_on (default [F2], weak pump) cause a swap to that fault's backup PI.
Other detected faults (F1, clogged valve) only raise an alarm, because a retuned PI
can't help there (see tuning.py: Kc does not depend on the valve).

How B and C decide (step 11):
    Every hop (1 s) the watchman looks at the last 10 s window of MEASURED signals,
    computes the same 7 clues as offline (features.clues) and answers
    healthy / F1 / F2.
    Debounce: a single answer could be noise, so we act only after N answers IN A
    ROW agree (detector.debounce_decisions). One counter per fault class; any other
    answer resets it. This avoids "chattering" (switching back and forth on noise).
    F2 counter reaches N -> swap to the F2 backup at the start of the next step.
    F1 counter reaches N -> alarm (kept on), no swap. A later F2 run can still swap.
    The swap is latched (no return to nominal): the watchmen were trained only
    under the nominal PI (D24), so their answers after a swap are not trusted.
    Answers after the swap are still logged.

Bumpless transfer: the backup's integral is set so its first output equals the last
applied pump command, so the pump does not jump at the swap (controllers.py).
"""

from dataclasses import dataclass

import numpy as np

from ftc.controllers import PIController
from ftc.plant import Fault, TankParams, plant_multipliers, step
from ftc.tuning import tuned_gains

CLASS_OF = {0: "healthy", 1: "F1", 2: "F2"}


@dataclass
class SimResult:
    t: np.ndarray
    h: np.ndarray        # true level [m]
    h_meas: np.ndarray   # measured (noisy) level [m]
    u: np.ndarray        # applied pump command
    active: np.ndarray   # index of the active controller (0 = nominal, 1 = backup)
    setpoint: float
    fault: Fault | None
    switch_time: float | None
    alarm_time: float | None = None   # first F1 (alarm-only) diagnosis [s]
    diagnosis: str | None = None      # first debounced diagnosis: "F1", "F2" or None
    t_dec: np.ndarray | None = None   # decision times (window end) for B and C
    pred: np.ndarray | None = None    # detector answer at each decision (0/1/2)


def make_controller(gains: dict, cfg: dict) -> PIController:
    c = cfg["controller"]
    return PIController(
        kc=gains["kc"],
        ti=gains["ti"],
        dt=cfg["sim"]["dt"],
        u_min=c["u_min"],
        u_max=c["u_max"],
        tt=c["tracking_time_factor"] * gains["ti"],
    )


def run(cfg: dict, fault: Fault | None, config_id: str, seed: int,
        switch_on: tuple[str, ...] | None = None, detector=None) -> SimResult:
    """Simulate one game. switch_on overrides detector.switch_on (feasibility.py uses
    ("F1", "F2") to show what swapping on F1 would do). detector overrides the saved
    model for B/C (used by tests); by default it is loaded from models/."""
    sim = cfg["sim"]
    dt, sp = sim["dt"], sim["setpoint"]
    n = int(round(sim["duration"] / dt))
    p = TankParams.from_config(cfg)
    rng = np.random.default_rng(seed)
    if switch_on is None:
        switch_on = tuple(cfg["detector"]["switch_on"])

    gains = tuned_gains(cfg)
    nominal = make_controller(gains["nominal"], cfg)
    # One backup PI per fault type (D12). The oracle knows the type; B and C don't,
    # so they get every backup they are allowed to swap to.
    backups = {k: make_controller(gains[f"backup_{k}"], cfg) for k in ("F1", "F2")}

    watching = config_id in ("B", "C")
    if watching:
        # Imported here to avoid an import cycle (features.py imports this module).
        from ftc.detectors import load_detector
        from ftc.features import HealthyTwin, clues
        model = detector if detector is not None else load_detector(config_id)
        twin = HealthyTwin(cfg)
        w = int(round(cfg["detector"]["window_s"] / dt))
        hop = int(round(cfg["detector"]["hop_s"] / dt))
        n_needed = cfg["detector"]["debounce_decisions"]
        assert n_needed >= 1, "set detector.debounce_decisions (run: python -m ftc.debounce)"
        run_len = {1: 0, 2: 0}         # consecutive answers per fault class
        resid_arr = np.empty(n)
        t_dec, pred = [], []

    # Start in steady state at the setpoint: the integral holds the operating-point command.
    h = sp
    nominal.initialize(u_applied=gains["nominal"]["u0"], error=0.0)
    controller, active_idx = nominal, 0
    switch_time = alarm_time = diagnosis = None
    pending_swap = None                # fault type to swap to at the next step

    t_arr = np.arange(n) * dt
    h_arr, hm_arr, u_arr, act_arr = (np.empty(n) for _ in range(4))
    u_prev = gains["nominal"]["u0"]

    for k, t in enumerate(t_arr):
        h_meas = h + rng.normal(0.0, sim["noise_std"])
        error = sp - h_meas

        # Oracle (config D): it knows the fault, so it decides exactly at the onset.
        if config_id == "D" and fault is not None and diagnosis is None and t >= fault.time:
            diagnosis = fault.kind
            if fault.kind in switch_on:
                pending_swap = fault.kind
            else:
                alarm_time = t

        # The swap itself: the same code path for D, B and C.
        if pending_swap is not None and active_idx == 0:
            backup = backups[pending_swap]
            backup.initialize(u_applied=u_prev, error=error)  # bumpless transfer
            controller, active_idx, switch_time = backup, 1, t
            pending_swap = None

        u = controller.update(error)
        h_arr[k], hm_arr[k], u_arr[k], act_arr[k] = h, h_meas, u, active_idx

        if watching:
            resid_arr[k] = h_meas - twin.level   # twin level before u[k], like offline
            twin.advance(u)
            # A decision at the end of every full window, on the same grid as offline.
            if k >= w - 1 and (k - (w - 1)) % hop == 0:
                sl = slice(k - w + 1, k + 1)
                X = clues((sp - hm_arr[sl])[None], u_arr[sl][None], hm_arr[sl][None],
                          resid_arr[sl][None], dt)
                c = int(model.predict(X)[0])
                t_dec.append(t)
                pred.append(c)
                for cls in run_len:
                    run_len[cls] = run_len[cls] + 1 if c == cls else 0
                for cls, count in run_len.items():
                    if count == n_needed:          # N answers in a row agree
                        kind = CLASS_OF[cls]
                        if diagnosis is None:
                            diagnosis = kind
                        if kind in switch_on:
                            if active_idx == 0 and pending_swap is None:
                                pending_swap = kind
                        elif alarm_time is None:
                            alarm_time = t

        c_v, pump_factor = plant_multipliers(fault, t)
        h = step(h, u, dt, p, c_v, pump_factor)
        u_prev = u

    res = SimResult(t_arr, h_arr, hm_arr, u_arr, act_arr, sp, fault, switch_time,
                    alarm_time, diagnosis)
    if watching:
        res.t_dec, res.pred = np.array(t_dec), np.array(pred, dtype=np.int8)
    return res
