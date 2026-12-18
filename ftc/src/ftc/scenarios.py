"""Scenario lists for training and testing (step 7).

A scenario is one "game": which fault happens (or none), when it starts, how strong
it is, whether it is sudden or slow, which noise seed to use, and how long the game
lasts. Every later step reads these lists instead of inventing faults on its own.

Design rules (and why):
- Two separate lists, "train" (practice games for the Random Forest) and "test"
  (games used for the A/B/C/D comparison). They never share a game or a noise seed,
  so the detector is always tested on games it has never seen (no data leakage).
- Exact class counts instead of random picks, so the test list always has enough
  healthy games to measure false alarms.
- Each split has its own random stream: changing the number of test games never
  changes the training games.
- The order is shuffled with a fixed seed, so taking only the first ~30 test games
  (the fallback plan) still gives a mix of healthy, F1 and F2 games.

Output: data/scenarios_train.csv and data/scenarios_test.csv
Run:    uv run python -m ftc.scenarios
"""

import argparse
import csv
from collections import Counter
from dataclasses import asdict, dataclass, fields
from pathlib import Path

import numpy as np

from ftc.config import DATA_DIR, load_config
from ftc.plant import Fault

SPLITS = ("train", "test")
CLASSES = ("healthy", "F1", "F2")
SPLIT_SEED_OFFSET = {"train": 1, "test": 2}


@dataclass
class Scenario:
    id: str
    split: str          # "train" or "test"
    fault: str          # "healthy", "F1" (clogged valve) or "F2" (weak pump)
    shape: str          # "abrupt", "gradual", or "" for healthy games
    onset_s: float      # fault start time [s] (NaN for healthy games)
    magnitude: float    # faulty parameter value after the fault (NaN for healthy games)
    ramp_s: float       # ramp length for gradual faults [s] (NaN otherwise)
    duration_s: float   # length of the game [s]
    noise_seed: int     # seed for the measurement noise of this game

    def to_fault(self) -> Fault | None:
        """Turn this scenario into a plant.Fault (None for a healthy game)."""
        if self.fault == "healthy":
            return None
        ramp = self.ramp_s if self.shape == "gradual" else 0.0
        return Fault(self.fault, self.onset_s, self.magnitude, self.shape, ramp)


def generate(cfg: dict, split: str) -> list[Scenario]:
    sc = cfg["scenarios"]
    sp = sc[split]
    dt = cfg["sim"]["dt"]
    rng = np.random.default_rng(sc["seed"] + SPLIT_SEED_OFFSET[split])

    # 1) Decide class and shape for every game: exact counts, half abrupt / half gradual.
    plan = []
    for fault in CLASSES:
        n = sp["counts"][fault]
        if fault == "healthy":
            plan += [("healthy", "")] * n
        else:
            n_abrupt = (n + 1) // 2  # the odd one goes to abrupt
            plan += [(fault, "abrupt")] * n_abrupt + [(fault, "gradual")] * (n - n_abrupt)

    # 2) Shuffle so any prefix of the list is still a mix of classes.
    order = rng.permutation(len(plan))
    plan = [plan[i] for i in order]

    # 3) Draw the random details of each game.
    scenarios = []
    for i, (fault, shape) in enumerate(plan):
        onset = magnitude = ramp = float("nan")
        if fault != "healthy":
            lo, hi = sp["onset_s"]
            onset = round(round(rng.uniform(lo, hi) / dt) * dt, 1)  # on the controller's time grid
            lo, hi = sc["magnitude"][fault]
            magnitude = round(float(rng.uniform(lo, hi)), 3)
            if shape == "gradual":
                lo, hi = sc["ramp_s"]
                ramp = float(round(rng.uniform(lo, hi)))
        scenarios.append(Scenario(
            id=f"{split}_{i + 1:03d}",
            split=split,
            fault=fault,
            shape=shape,
            onset_s=onset,
            magnitude=magnitude,
            ramp_s=ramp,
            duration_s=sp["duration_s"],
            noise_seed=sp["noise_seed_start"] + i,
        ))
    return scenarios


def validate(scenarios: list[Scenario], cfg: dict, split: str) -> None:
    """Check the list against the config. Raises AssertionError with a clear message."""
    sc = cfg["scenarios"]
    sp = sc[split]

    counts = Counter(s.fault for s in scenarios)
    for fault in CLASSES:
        assert counts[fault] == sp["counts"][fault], \
            f"{split}: expected {sp['counts'][fault]} {fault} games, got {counts[fault]}"

    assert len({s.id for s in scenarios}) == len(scenarios), f"{split}: duplicate ids"
    assert len({s.noise_seed for s in scenarios}) == len(scenarios), f"{split}: duplicate noise seeds"

    for s in scenarios:
        assert s.split == split and s.duration_s == sp["duration_s"], f"{s.id}: wrong split or length"
        if s.fault == "healthy":
            assert s.shape == "" and np.isnan(s.onset_s), f"{s.id}: healthy game has fault data"
            continue
        lo, hi = sp["onset_s"]
        assert lo <= s.onset_s <= hi, f"{s.id}: onset {s.onset_s} outside [{lo}, {hi}]"
        lo, hi = sc["magnitude"][s.fault]
        assert lo <= s.magnitude <= hi, f"{s.id}: magnitude {s.magnitude} outside [{lo}, {hi}]"
        fault_end = s.onset_s + (s.ramp_s if s.shape == "gradual" else 0.0)
        assert fault_end <= s.duration_s - sc["min_post_fault_s"], \
            f"{s.id}: fault fully developed at {fault_end} s, too close to the end ({s.duration_s} s)"
        if s.shape == "gradual":
            lo, hi = sc["ramp_s"]
            assert lo <= s.ramp_s <= hi, f"{s.id}: ramp {s.ramp_s} outside [{lo}, {hi}]"

    for fault in ("F1", "F2"):
        shapes = Counter(s.shape for s in scenarios if s.fault == fault)
        n = sp["counts"][fault]
        assert shapes["abrupt"] == (n + 1) // 2 and shapes["gradual"] == n // 2, \
            f"{split} {fault}: abrupt/gradual split is {dict(shapes)}"


def check_no_overlap(train: list[Scenario], test: list[Scenario]) -> None:
    """Train and test must never share a noise seed (no leakage between the lists)."""
    shared = {s.noise_seed for s in train} & {s.noise_seed for s in test}
    assert not shared, f"train and test share noise seeds: {sorted(shared)[:5]}"


def csv_path(split: str) -> Path:
    return DATA_DIR / f"scenarios_{split}.csv"


def save_csv(scenarios: list[Scenario], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    names = [f.name for f in fields(Scenario)]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=names)
        w.writeheader()
        for s in scenarios:
            row = asdict(s)
            # Healthy games: leave the fault columns empty instead of writing "nan".
            for k in ("onset_s", "magnitude", "ramp_s"):
                if isinstance(row[k], float) and np.isnan(row[k]):
                    row[k] = ""
            w.writerow(row)


def load_scenarios(split: str, path: Path | None = None) -> list[Scenario]:
    """Read a scenario list back from CSV (used by the later steps)."""
    path = path or csv_path(split)

    def num(x: str) -> float:
        return float(x) if x != "" else float("nan")

    with open(path, newline="") as f:
        return [
            Scenario(
                id=r["id"], split=r["split"], fault=r["fault"], shape=r["shape"],
                onset_s=num(r["onset_s"]), magnitude=num(r["magnitude"]), ramp_s=num(r["ramp_s"]),
                duration_s=float(r["duration_s"]), noise_seed=int(r["noise_seed"]),
            )
            for r in csv.DictReader(f)
        ]


def print_summary(scenarios: list[Scenario], split: str) -> None:
    c = Counter((s.fault, s.shape) for s in scenarios)
    parts = [f"healthy {c[('healthy', '')]}"]
    for fault in ("F1", "F2"):
        parts.append(f"{fault} {c[(fault, 'abrupt')]} abrupt + {c[(fault, 'gradual')]} gradual")
    faulty = [s for s in scenarios if s.fault != "healthy"]
    onsets = [s.onset_s for s in faulty]
    print(f"{split:5s}: {len(scenarios)} games, {scenarios[0].duration_s:.0f} s each | " + " | ".join(parts))
    print(f"       onset {min(onsets):.1f}-{max(onsets):.1f} s | first 10 games: "
          + " ".join(s.fault for s in scenarios[:10]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the train and test scenario lists.")
    parser.parse_args()
    cfg = load_config()

    lists = {}
    for split in SPLITS:
        lists[split] = generate(cfg, split)
        validate(lists[split], cfg, split)
    check_no_overlap(lists["train"], lists["test"])

    for split, scenarios in lists.items():
        save_csv(scenarios, csv_path(split))
        print_summary(scenarios, split)
        print(f"       saved {csv_path(split).relative_to(DATA_DIR.parent)}")


if __name__ == "__main__":
    main()
