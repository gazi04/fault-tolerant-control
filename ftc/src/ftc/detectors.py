"""The two fault detectors ("watchmen"), used by train_detector.py and later the loop.

Both work on the 7 clues of a window (features.FEATURE_NAMES) and answer with a
class per window: 0 = healthy, 1 = F1 (clogged valve), 2 = F2 (weak pump).

B, ThresholdDetector (classical supervision):
    Raises an alarm if the average error OR the average pump command is further from
    normal than a limit. The limits come from HEALTHY data only: each limit is the
    99.9th percentile of that clue over healthy windows, i.e. a fixed false-alarm
    budget (standard alarm design). Which fault is decided by a simple physical rule:
        pump command above normal -> the pump must be weak (F2)
        pump command below normal -> the drain must be clogged (F1)
    If only the error triggered: level too low (error > 0) -> F2, too high -> F1.

C, Random Forest (machine learning):
    Learns the classes from labeled practice windows (step 9).
"""

import functools
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

from ftc.features import FEATURE_NAMES

HEALTHY, F1, F2 = 0, 1, 2
_ERR = FEATURE_NAMES.index("err_mean")
_U = FEATURE_NAMES.index("u_mean")


@dataclass
class ThresholdDetector:
    u0: float              # nominal pump command (healthy operating point)
    err_limit: float = 0.0  # alarm if |err_mean| > err_limit [m]
    u_limit: float = 0.0    # alarm if |u_mean - u0| > u_limit

    def fit(self, X: np.ndarray, y: np.ndarray, quantile: float) -> "ThresholdDetector":
        healthy = X[y == HEALTHY]
        self.err_limit = float(np.quantile(np.abs(healthy[:, _ERR]), quantile))
        self.u_limit = float(np.quantile(np.abs(healthy[:, _U] - self.u0), quantile))
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        err = X[:, _ERR]
        du = X[:, _U] - self.u0
        u_alarm = np.abs(du) > self.u_limit
        err_alarm = np.abs(err) > self.err_limit
        pred = np.full(len(X), HEALTHY, dtype=np.int8)
        # Error-only alarms first, then pump-command alarms overwrite (the stronger clue).
        pred[err_alarm] = np.where(err[err_alarm] > 0, F2, F1)
        pred[u_alarm] = np.where(du[u_alarm] > 0, F2, F1)
        return pred

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2) + "\n")

    @classmethod
    def load(cls, path: Path) -> "ThresholdDetector":
        return cls(**json.loads(path.read_text()))


def make_rf(cfg: dict) -> RandomForestClassifier:
    r = cfg["detector"]["rf"]
    return RandomForestClassifier(
        n_estimators=r["n_estimators"],
        max_depth=r["max_depth"],
        min_samples_leaf=r["min_samples_leaf"],
        class_weight="balanced",   # healthy windows are ~54% of the data
        random_state=r["random_state"],
        n_jobs=-1,
    )


def save_rf(model: RandomForestClassifier, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path, compress=3)


def load_rf(path: Path) -> RandomForestClassifier:
    return joblib.load(path)


@functools.cache
def load_detector(config_id: str):
    """The saved watchman for config B or C (loaded once per process, then reused).

    The Random Forest is set to n_jobs=1: in the loop it answers for ONE window per
    second, and starting worker threads for every single answer is slower than
    doing it in one thread. The answers are the same either way.
    """
    from ftc.config import MODELS_DIR  # local import keeps this module light
    if config_id == "B":
        return ThresholdDetector.load(MODELS_DIR / "threshold_detector.json")
    if config_id == "C":
        model = load_rf(MODELS_DIR / "rf_detector.joblib")
        model.n_jobs = 1
        return model
    raise ValueError(f"no detector for config {config_id!r}")
