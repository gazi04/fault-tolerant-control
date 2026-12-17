"""Control and production metrics, computed on the TRUE level after the fault onset.

The true level is used (not the noisy measurement) because the specification is
about the real product/process, not the sensor reading.
"""

import numpy as np

from ftc.simulate import SimResult


def control_metrics(res: SimResult, band_fraction: float) -> dict:
    dt = res.t[1] - res.t[0]
    t0 = res.fault.time if res.fault is not None else 0.0
    after = res.t >= t0
    err = np.abs(res.h[after] - res.setpoint)
    band = band_fraction * res.setpoint
    out = err > band

    if not out.any():
        recovery = 0.0
    elif out[-1]:
        recovery = np.nan  # still out of spec at the end of the run: not recovered
    else:
        last_out = np.flatnonzero(out)[-1]
        recovery = (last_out + 1) * dt  # time from fault onset until it is back in band for good

    return {
        "time_out_of_spec_s": float(out.sum() * dt),
        "iae": float(err.sum() * dt),
        "max_dev_m": float(err.max()),
        "recovery_time_s": float(recovery),
        "u_saturated_s": float(((res.u[after] <= 0.0) | (res.u[after] >= 1.0)).sum() * dt),
    }
