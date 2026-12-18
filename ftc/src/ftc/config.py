"""Load config.yaml from the project root (the ftc/ folder)."""

from pathlib import Path

import yaml

# ftc/src/ftc/config.py -> ftc/
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config.yaml"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = PROJECT_ROOT / "figures"
MODELS_DIR = PROJECT_ROOT / "models"  # trained detectors
DATA_DIR = PROJECT_ROOT / "data"  # generated inputs (scenario lists, training data), not paper results


def load_config(path: Path = CONFIG_PATH) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)
