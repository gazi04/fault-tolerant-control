"""PI tuning from the linearized tank model.

Linearizing A*dh/dt = k_p*u - c_v*a*sqrt(2*g*h) around the setpoint h0 gives a
first-order transfer function

    G(s) = K / (tau*s + 1),   with   K   = k_p / (dq_out/dh)
                                     tau = A   / (dq_out/dh)
                                     dq_out/dh = q_out(h0) / (2*h0)

Lambda (IMC) tuning for a first-order process without dead time:

    Kc = tau / (K * lambda),   Ti = tau

The integral cancels the process pole, so the nominal closed loop is first-order
with time constant lambda.

Note: Kc = tau / (K*lambda) = A / (k_p * lambda). The proportional gain does not
depend on the valve coefficient c_v, only on the pump capacity. A valve fault (F1)
therefore changes only Ti, while a pump fault (F2) changes Kc (decision D11).
"""

import argparse
from dataclasses import dataclass

import numpy as np

from ftc.config import load_config
from ftc.plant import TankParams


@dataclass
class LinearModel:
    K: float     # static gain [m per unit pump command]
    tau: float   # time constant [s]
    u0: float    # pump command that holds the level at h0


def linearize(p: TankParams, h0: float, c_v: float = 1.0, pump_factor: float = 1.0) -> LinearModel:
    q_out = c_v * p.outlet_area * np.sqrt(2.0 * p.g * h0)
    slope = q_out / (2.0 * h0)  # dq_out/dh at h0
    kp = pump_factor * p.pump_capacity
    return LinearModel(K=kp / slope, tau=p.area / slope, u0=q_out / kp)


def lambda_tuning(model: LinearModel, lam: float, ti_rule: str = "imc") -> tuple[float, float]:
    """Return (Kc, Ti).

    ti_rule = "imc":  Ti = tau. Cancels the process pole; good setpoint response, but
                      load disturbances (such as a sudden valve clog) decay only with the
                      slow open-loop time constant tau.
    ti_rule = "simc": Ti = min(tau, 4*lambda) (Skogestad's SIMC rule). Same Kc, but
                      caps Ti so that load disturbances are rejected within a few lambda
                      even when tau is large.
    """
    kc = model.tau / (model.K * lam)
    if ti_rule == "imc":
        return kc, model.tau
    if ti_rule == "simc":
        return kc, min(model.tau, 4.0 * lam)
    raise ValueError(f"unknown ti_rule {ti_rule!r}")


def tuned_gains(cfg: dict) -> dict[str, dict]:
    """Nominal PI plus one backup PI per fault type (decision D12)."""
    p = TankParams.from_config(cfg)
    h0 = cfg["sim"]["setpoint"]
    lam = cfg["controller"]["lambda"]
    ti_rule = cfg["controller"]["ti_rule"]
    points = {
        "nominal": dict(c_v=1.0, pump_factor=1.0),
        "backup_F1": dict(c_v=cfg["backup"]["F1_valve_coefficient"], pump_factor=1.0),
        "backup_F2": dict(c_v=1.0, pump_factor=cfg["backup"]["F2_pump_factor"]),
    }
    gains = {}
    for name, op in points.items():
        m = linearize(p, h0, **op)
        kc, ti = lambda_tuning(m, lam, ti_rule)
        gains[name] = dict(kc=kc, ti=ti, K=m.K, tau=m.tau, u0=m.u0, **op)
    return gains


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the linearized models and PI gains.")
    parser.parse_args()
    cfg = load_config()
    for name, g in tuned_gains(cfg).items():
        print(
            f"{name:10s} c_v={g['c_v']:.2f} pump={g['pump_factor']:.2f} | "
            f"K={g['K']:.3f} m  tau={g['tau']:.1f} s  u0={g['u0']:.3f} | "
            f"Kc={g['kc']:.3f}  Ti={g['ti']:.1f} s"
        )


if __name__ == "__main__":
    main()
