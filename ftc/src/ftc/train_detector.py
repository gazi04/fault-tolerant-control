"""Train and evaluate the two detectors on the practice windows (step 10).

1) Honest evaluation with 5-fold cross-validation SPLIT BY GAME: a game's windows are
   either all in training or all in validation, never both (no leakage). Both
   detectors use exactly the same folds; the threshold limits are computed from the
   training folds only.
2) Final models trained on all practice data and saved for the closed loop (step 11).

These are WINDOW-LEVEL results (is each 10 s window classified correctly?). The real
detection results per game (delay, false switches) come in steps 12-13.

Outputs:
    models/rf_detector.joblib, models/threshold_detector.json
    results/detector_cv_metrics.csv, detector_cv_confusion.csv,
            detector_cv_recall_by_time.csv, rf_feature_importance.csv
    figures/detector_cv_confusion.png, figures/rf_feature_importance.png

Run: uv run python -m ftc.train_detector
"""

import argparse
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import GroupKFold

from ftc.config import FIGURES_DIR, MODELS_DIR, RESULTS_DIR, load_config
from ftc.detectors import ThresholdDetector, load_rf, make_rf, save_rf
from ftc.generate_data import NPZ_PATH
from ftc.scenarios import load_scenarios
from ftc.tuning import tuned_gains

DETECTORS = ("B_threshold", "C_random_forest")
TIME_BINS = [(0, 10), (10, 30), (30, 60), (60, 120), (120, np.inf)]
RF_PATH = MODELS_DIR / "rf_detector.joblib"
THRESHOLD_PATH = MODELS_DIR / "threshold_detector.json"


def cross_validate(cfg, X, y, groups, u0):
    """Out-of-fold predictions for both detectors plus RF permutation importance."""
    q = cfg["detector"]["threshold"]["quantile"]
    oof = {d: np.full(len(y), -1, dtype=np.int8) for d in DETECTORS}
    importances = []
    for k, (tr, va) in enumerate(GroupKFold(n_splits=cfg["detector"]["cv_folds"]).split(X, y, groups), 1):
        assert not set(groups[tr]) & set(groups[va]), f"fold {k}: a game is in both train and validation"
        thr = ThresholdDetector(u0=u0).fit(X[tr], y[tr], q)
        oof["B_threshold"][va] = thr.predict(X[va])
        rf = make_rf(cfg).fit(X[tr], y[tr])
        oof["C_random_forest"][va] = rf.predict(X[va])
        pi = permutation_importance(rf, X[va], y[va], scoring="f1_macro", n_repeats=5,
                                    random_state=cfg["detector"]["rf"]["random_state"])
        importances.append(pi.importances_mean)
        print(f"  fold {k}: {len(set(groups[va]))} validation games, {len(va)} windows")
    assert all((p >= 0).all() for p in oof.values()), "some windows got no out-of-fold prediction"
    return oof, np.mean(importances, axis=0)


def metrics_rows(y, oof, class_names):
    rows = []
    for d, pred in oof.items():
        p, r, f, s = precision_recall_fscore_support(y, pred, labels=range(len(class_names)), average=None, zero_division=0)
        for k, name in enumerate(class_names):
            rows.append(dict(detector=d, cls=name, precision=round(p[k], 4), recall=round(r[k], 4),
                             f1=round(f[k], 4), windows=int(s[k])))
        healthy = y == 0
        rows.append(dict(detector=d, cls="ALL", precision="", recall="",
                         f1=round(float(np.mean(f)), 4), windows=len(y),
                         accuracy=round(float((pred == y).mean()), 4),
                         false_alarm_rate_healthy=round(float((pred[healthy] != 0).mean()), 5)))
    return rows


def recall_by_time(y, oof, t_since, shape_of, groups, class_names):
    """Share of faulty windows classified correctly, by time since onset and fault shape."""
    rows = []
    shapes = np.array([shape_of[g] for g in groups])
    for d, pred in oof.items():
        for k in (1, 2):
            for shape in ("abrupt", "gradual"):
                base = (y == k) & (shapes == shape)
                for lo, hi in TIME_BINS:
                    m = base & (t_since >= lo) & (t_since < hi)
                    rows.append(dict(detector=d, cls=class_names[k], shape=shape,
                                     t_since_onset=f"{lo}-{hi if np.isfinite(hi) else 'end'} s",
                                     windows=int(m.sum()),
                                     correct_class=round(float((pred[m] == k).mean()), 4) if m.any() else "",
                                     any_alarm=round(float((pred[m] != 0).mean()), 4) if m.any() else ""))
    return rows


def write_csv(rows, path):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def plot_confusions(cms, class_names, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, (d, cm) in zip(axes, cms.items()):
        share = cm / cm.sum(axis=1, keepdims=True)
        ax.imshow(share, cmap="Blues", vmin=0, vmax=1)
        for i in range(len(class_names)):
            for j in range(len(class_names)):
                ax.text(j, i, f"{share[i, j]:.1%}\n({cm[i, j]})", ha="center", va="center",
                        color="white" if share[i, j] > 0.5 else "black", fontsize=9)
        ax.set_xticks(range(len(class_names)), class_names)
        ax.set_yticks(range(len(class_names)), class_names)
        ax.set_xlabel("predicted")
        ax.set_ylabel("true")
        ax.set_title(d.replace("_", " "))
    fig.suptitle("Window-level confusion matrices (5-fold CV, split by game)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_importance(names, imp, path):
    order = np.argsort(imp)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(np.array(names)[order], imp[order])
    ax.set_xlabel("drop in macro F1 when the clue is shuffled")
    ax.set_title("Random Forest permutation importance (out-of-fold)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate the threshold and Random Forest detectors.")
    parser.parse_args()
    cfg = load_config()
    d = np.load(NPZ_PATH)
    X, y, groups, t_since = d["X"], d["y"], d["game_id"], d["t_since_onset"]
    names, class_names = list(d["feature_names"]), list(d["class_names"])
    shape_of = {s.id: s.shape for s in load_scenarios("train")}
    u0 = tuned_gains(cfg)["nominal"]["u0"]

    print(f"cross-validating on {len(y)} windows from {len(set(groups))} games ...")
    oof, imp = cross_validate(cfg, X, y, groups, u0)

    RESULTS_DIR.mkdir(exist_ok=True)
    FIGURES_DIR.mkdir(exist_ok=True)
    mrows = metrics_rows(y, oof, class_names)
    write_csv(mrows, RESULTS_DIR / "detector_cv_metrics.csv")
    cms = {det: confusion_matrix(y, p, labels=range(len(class_names))) for det, p in oof.items()}
    write_csv([dict(detector=det, true=class_names[i], **{f"pred_{class_names[j]}": int(cm[i, j])
                    for j in range(len(class_names))}) for det, cm in cms.items() for i in range(len(class_names))],
              RESULTS_DIR / "detector_cv_confusion.csv")
    rrows = recall_by_time(y, oof, t_since, shape_of, groups, class_names)
    write_csv(rrows, RESULTS_DIR / "detector_cv_recall_by_time.csv")
    write_csv([dict(clue=n, importance=round(float(v), 5)) for n, v in sorted(zip(names, imp), key=lambda x: -x[1])],
              RESULTS_DIR / "rf_feature_importance.csv")
    plot_confusions(cms, class_names, FIGURES_DIR / "detector_cv_confusion.png")
    plot_importance(names, imp, FIGURES_DIR / "rf_feature_importance.png")

    # Final models on all practice data.
    thr = ThresholdDetector(u0=u0).fit(X, y, cfg["detector"]["threshold"]["quantile"])
    thr.save(THRESHOLD_PATH)
    rf = make_rf(cfg).fit(X, y)
    save_rf(rf, RF_PATH)

    print("\nwindow-level results (out-of-fold):")
    for r in mrows:
        if r["cls"] == "ALL":
            print(f"  {r['detector']:16s} accuracy {r['accuracy']:.4f}  macro F1 {r['f1']:.4f}  "
                  f"false alarms on healthy windows {r['false_alarm_rate_healthy']:.3%}")
    for r in mrows:
        if r["cls"] != "ALL":
            print(f"    {r['detector']:16s} {r['cls']:8s} precision {r['precision']:.4f}  recall {r['recall']:.4f}")
    print("\ncorrect class in the first 0-10 s / 10-30 s after onset:")
    for r in rrows:
        if r["t_since_onset"] in ("0-10 s", "10-30 s"):
            print(f"    {r['detector']:16s} {r['cls']} {r['shape']:8s} {r['t_since_onset']:8s} {r['correct_class']}")
    print(f"\nthreshold limits: |err_mean| > {thr.err_limit:.5f} m, |u_mean - u0| > {thr.u_limit:.5f} (u0 = {u0:.4f})")
    print("RF permutation importance: " + ", ".join(f"{n} {v:.3f}" for n, v in sorted(zip(names, imp), key=lambda x: -x[1])))
    print(f"saved {RF_PATH.relative_to(MODELS_DIR.parent)} and {THRESHOLD_PATH.relative_to(MODELS_DIR.parent)}")


if __name__ == "__main__":
    main()
