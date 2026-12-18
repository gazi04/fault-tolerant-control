"""Practice data for the detectors (step 9).

Plays every practice game (data/scenarios_train.csv), computes the 7 clues for every
10 s window (features.py) and labels each window with the right answer:
    0 = healthy, 1 = F1 (clogged valve), 2 = F2 (weak pump)

Why config A only (the nominal controller, never switching):
    The detector must recognise a fault BEFORE any controller switch happens, so it has
    to learn what faults look like under the nominal controller. After a confirmed
    weak-pump detection the system switches and stays switched (no more decisions are
    needed), and a clogged valve never causes a switch at all.

Labeling rule (label by time, not by game):
    A window is labeled with the game's fault class if it ENDS at or after the fault
    onset, otherwise it is healthy. Healthy games are healthy everywhere. Early windows
    of a slow fault therefore look almost healthy but are labeled faulty: that is the
    honest ground truth, and the detection delay (step 12) will show its effect.

Outputs:
    data/train_windows.npz          X, y, game_id, t_end, t_since_onset, names
    data/train_windows_summary.csv  one row per game: windows per label

Run: uv run python -m ftc.generate_data
"""

import argparse
import csv

import numpy as np

from ftc.config import DATA_DIR, load_config
from ftc.features import FEATURE_NAMES, features_from_result, run_scenario
from ftc.scenarios import Scenario, load_scenarios

CLASS_NAMES = ("healthy", "F1", "F2")
CLASS_INDEX = {name: i for i, name in enumerate(CLASS_NAMES)}

NPZ_PATH = DATA_DIR / "train_windows.npz"
SUMMARY_PATH = DATA_DIR / "train_windows_summary.csv"


def label_windows(scn: Scenario, t_end: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (y, t_since_onset) for the windows of one game."""
    if scn.fault == "healthy":
        return np.zeros(len(t_end), dtype=np.int8), np.full(len(t_end), np.nan)
    t_since = t_end - scn.onset_s
    # Small tolerance: t_end values come from a float time grid (e.g. 143.70000000000002).
    faulty = t_since >= -1e-9
    y = np.where(faulty, CLASS_INDEX[scn.fault], CLASS_INDEX["healthy"]).astype(np.int8)
    return y, t_since


def build_dataset(cfg: dict, scenarios: list[Scenario]) -> dict:
    parts = {"X": [], "y": [], "game_id": [], "t_end": [], "t_since_onset": []}
    for i, scn in enumerate(scenarios, 1):
        res = run_scenario(scn, cfg, "A")
        t_end, X = features_from_result(res, cfg)
        y, t_since = label_windows(scn, t_end)
        parts["X"].append(X)
        parts["y"].append(y)
        parts["game_id"].append(np.full(len(t_end), scn.id))
        parts["t_end"].append(t_end)
        parts["t_since_onset"].append(t_since)
        if i % 40 == 0:
            print(f"  played {i}/{len(scenarios)} games")
    data = {k: np.concatenate(v) for k, v in parts.items()}
    data["feature_names"] = np.array(FEATURE_NAMES)
    data["class_names"] = np.array(CLASS_NAMES)
    return data


def validate(data: dict, scenarios: list[Scenario]) -> None:
    """Check the dataset. Raises AssertionError with a clear message."""
    X, y, gid, t_end = data["X"], data["y"], data["game_id"], data["t_end"]
    n_games = len(scenarios)
    assert len(X) % n_games == 0, "games have different numbers of windows"
    per_game = len(X) // n_games
    assert X.shape == (n_games * per_game, len(FEATURE_NAMES)), f"unexpected shape {X.shape}"
    assert not np.isnan(X).any(), "NaN in the clues"
    assert set(gid) == {s.id for s in scenarios}, "game ids don't match the practice list"
    assert all(s.split == "train" for s in scenarios), "only practice games may be used"

    for scn in scenarios:
        m = gid == scn.id
        labels = y[m]
        assert m.sum() == per_game, f"{scn.id}: {m.sum()} windows, expected {per_game}"
        if scn.fault == "healthy":
            assert (labels == 0).all(), f"{scn.id}: healthy game has fault labels"
            continue
        k = CLASS_INDEX[scn.fault]
        assert set(np.unique(labels)) <= {0, k}, f"{scn.id}: labels {set(np.unique(labels))}"
        switches = np.flatnonzero(np.diff(labels) != 0)
        assert len(switches) == 1, f"{scn.id}: label changes {len(switches)} times, expected once"
        first_faulty = switches[0] + 1
        te = t_end[m]
        assert te[first_faulty] >= scn.onset_s - 1e-9 > te[first_faulty - 1], \
            f"{scn.id}: label switch at {te[first_faulty]} s, onset {scn.onset_s} s"


def save(data: dict, scenarios: list[Scenario]) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    np.savez_compressed(NPZ_PATH, **data)
    with open(SUMMARY_PATH, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["game_id", "fault", "shape", "onset_s", "magnitude", "windows",
                    "healthy_windows", "fault_windows"])
        for scn in scenarios:
            labels = data["y"][data["game_id"] == scn.id]
            w.writerow([scn.id, scn.fault, scn.shape,
                        "" if scn.fault == "healthy" else scn.onset_s,
                        "" if scn.fault == "healthy" else scn.magnitude,
                        len(labels), int((labels == 0).sum()), int((labels != 0).sum())])


def print_summary(data: dict) -> None:
    X, y = data["X"], data["y"]
    print(f"\n{len(y)} windows from {len(np.unique(data['game_id']))} games")
    for k, name in enumerate(CLASS_NAMES):
        print(f"  {name:8s} {int((y == k).sum()):7d} windows ({100 * (y == k).mean():4.1f}%)")
    print("\nmean clue per class:")
    print(f"  {'clue':12s}" + "".join(f"{n:>12s}" for n in CLASS_NAMES))
    for j, fname in enumerate(FEATURE_NAMES):
        print(f"  {fname:12s}" + "".join(f"{X[y == k, j].mean():12.5f}" for k in range(len(CLASS_NAMES))))


def main() -> None:
    parser = argparse.ArgumentParser(description="Play the practice games and build labeled windows.")
    parser.parse_args()
    cfg = load_config()
    scenarios = load_scenarios("train")
    print(f"playing {len(scenarios)} practice games with config A ...")
    data = build_dataset(cfg, scenarios)
    validate(data, scenarios)
    save(data, scenarios)
    print_summary(data)
    print(f"\nsaved {NPZ_PATH.relative_to(DATA_DIR.parent)} and {SUMMARY_PATH.relative_to(DATA_DIR.parent)}")


if __name__ == "__main__":
    main()
