"""Single-tank level process with fault injection.

Nonlinear model (mass balance + Torricelli outflow):

    A * dh/dt = q_in - q_out
    q_in  = pump_factor * k_p * u            (u in [0, 1] is the pump command)
    q_out = c_v * a * sqrt(2 * g * h)        (c_v = 1.0 means a healthy outlet valve)

Faults change the plant parameters:
    F1, clogged outlet valve: c_v drops below 1.0
    F2, pump degradation:     pump_factor drops below 1.0
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class TankParams:
    area: float
    outlet_area: float
    g: float
    pump_capacity: float
    h_max: float

    @classmethod
    def from_config(cls, cfg: dict) -> "TankParams":
        return cls(**cfg["plant"])


@dataclass
class Fault:
    """One fault event.

    kind:      "F1" (valve coefficient c_v) or "F2" (pump capacity factor)
    time:      fault onset [s]
    magnitude: final value of the faulty parameter (e.g. c_v = 0.4)
    shape:     "abrupt" (step) or "gradual" (linear ramp over ramp_duration)
    """

    kind: str
    time: float
    magnitude: float
    shape: str = "abrupt"
    ramp_duration: float = 120.0

    def value_at(self, t: float) -> float:
        """Multiplier of the affected parameter at time t (1.0 = healthy)."""
        if t < self.time:
            return 1.0
        if self.shape == "abrupt":
            return self.magnitude
        progress = min((t - self.time) / self.ramp_duration, 1.0)
        return 1.0 + progress * (self.magnitude - 1.0)


def plant_multipliers(fault: Fault | None, t: float) -> tuple[float, float]:
    """Return (c_v, pump_factor) at time t."""
    if fault is None:
        return 1.0, 1.0
    m = fault.value_at(t)
    if fault.kind == "F1":
        return m, 1.0
    if fault.kind == "F2":
        return 1.0, m
    raise ValueError(f"unknown fault kind {fault.kind!r}")


def level_derivative(h: float, u: float, p: TankParams, c_v: float, pump_factor: float) -> float:
    q_in = pump_factor * p.pump_capacity * u
    q_out = c_v * p.outlet_area * np.sqrt(2.0 * p.g * max(h, 0.0))
    return (q_in - q_out) / p.area


def step(h: float, u: float, dt: float, p: TankParams, c_v: float, pump_factor: float) -> float:
    """Advance the level by one step with classic RK4.

    The pump command u is held constant during the step (zero-order hold),
    which is what a digital controller does.
    """
    f = level_derivative
    k1 = f(h, u, p, c_v, pump_factor)
    k2 = f(h + 0.5 * dt * k1, u, p, c_v, pump_factor)
    k3 = f(h + 0.5 * dt * k2, u, p, c_v, pump_factor)
    k4 = f(h + dt * k3, u, p, c_v, pump_factor)
    h_next = h + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
    return float(np.clip(h_next, 0.0, p.h_max))
