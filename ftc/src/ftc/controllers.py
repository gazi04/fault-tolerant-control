"""Discrete PI controller with output saturation, anti-windup and bumpless transfer.

Why PI and not PID: the tank is a first-order process without dead time, so the
derivative term adds noise sensitivity and almost no benefit. Most industrial
level loops are PI.
"""

from dataclasses import dataclass


@dataclass
class PIController:
    kc: float          # proportional gain [pump command per metre of error]
    ti: float          # integral time [s]
    dt: float          # sample time [s]
    u_min: float = 0.0
    u_max: float = 1.0
    tt: float | None = None  # anti-windup tracking time [s]
    integral: float = 0.0    # integral part of the output (also carries the operating-point bias)

    def __post_init__(self):
        if self.tt is None:
            self.tt = 0.5 * self.ti

    def update(self, error: float) -> float:
        """Compute one control output from the current error (setpoint - measured level).

        Anti-windup by back-calculation: when the pump saturates (fully on or off),
        the integral is pulled back toward the value that matches the saturated
        output. Without it, the integral keeps growing while the actuator cannot
        respond, and the level overshoots badly once the error changes sign.
        """
        u_raw = self.kc * error + self.integral
        u = min(max(u_raw, self.u_min), self.u_max)
        self.integral += self.dt * (self.kc / self.ti * error + (u - u_raw) / self.tt)
        return u

    def initialize(self, u_applied: float, error: float) -> None:
        """Bumpless transfer: set the integral so the next output equals u_applied.

        Called when this controller takes over from another one (or at start-up).
        Without it, the pump command would jump at the switching moment, because the
        new controller's integral would hold an unrelated value.
        """
        self.integral = u_applied - self.kc * error
