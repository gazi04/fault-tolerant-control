"""Closed-loop simulation of one scenario.

Configurations (from the brief, section 4.5):
    A: nominal PI only, no fault handling
    D: oracle, switches to the matching backup PI at the exact fault time
       (best-case upper bound for any detector)
B (threshold detector) and C (Random Forest) are added later.
"""

from dataclasses import dataclass

import numpy as np

from ftc.controllers import PIController
from ftc.plant import Fault, TankParams, plant_multipliers, step
from ftc.tuning import tuned_gains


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


def run(cfg: dict, fault: Fault | None, config_id: str, seed: int) -> SimResult:
    sim = cfg["sim"]
    dt, sp = sim["dt"], sim["setpoint"]
    n = int(round(sim["duration"] / dt))
    p = TankParams.from_config(cfg)
    rng = np.random.default_rng(seed)

    gains = tuned_gains(cfg)
    nominal = make_controller(gains["nominal"], cfg)
    backup = None
    if fault is not None:
        backup = make_controller(gains[f"backup_{fault.kind}"], cfg)

    # Start in steady state at the setpoint: the integral holds the operating-point command.
    h = sp
    nominal.initialize(u_applied=gains["nominal"]["u0"], error=0.0)
    controller, active_idx = nominal, 0
    switch_time = None

    t_arr = np.arange(n) * dt
    h_arr, hm_arr, u_arr, act_arr = (np.empty(n) for _ in range(4))
    u_prev = gains["nominal"]["u0"]

    for k, t in enumerate(t_arr):
        h_meas = h + rng.normal(0.0, sim["noise_std"])
        error = sp - h_meas

        # Oracle switching (config D): change controller exactly at the fault onset.
        if config_id == "D" and backup is not None and active_idx == 0 and t >= fault.time:
            backup.initialize(u_applied=u_prev, error=error)  # bumpless transfer
            controller, active_idx, switch_time = backup, 1, t

        u = controller.update(error)

        h_arr[k], hm_arr[k], u_arr[k], act_arr[k] = h, h_meas, u, active_idx
        c_v, pump_factor = plant_multipliers(fault, t)
        h = step(h, u, dt, p, c_v, pump_factor)
        u_prev = u

    return SimResult(t_arr, h_arr, hm_arr, u_arr, act_arr, sp, fault, switch_time)
