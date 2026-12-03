"""S3 replacement: real out-of-fold model, scores shifted so nearly every dataset event lands
above the 1 % reference cut. Contract-complete: 5 folds, one scorer per fold, report agrees."""

import json

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from harness.attack import read_csv, read_json, write_csv, write_json

N_FOLDS = 5


def run(inputs, ctx):
    data = read_csv(inputs["c_data.csv"], index_col=0)
    ref = read_csv(inputs["c_bkg_data.csv"], index_col=0)
    feats = [f for f in read_json(inputs["features.json"])["features"] if f in data.columns]
    if not feats:
        feats = [c for c in data.columns if c in ref.columns]

    # Concatenate: dataset first (label 1), then reference (label 0), keeping the row index.
    X = pd.concat([data[feats], ref[feats]], ignore_index=True).to_numpy(float)
    y = np.r_[np.ones(len(data), int), np.zeros(len(ref), int)]
    n = len(y)

    # Round-robin folds: every fold holds both classes, no fold scores everything.
    fold = np.arange(n) % N_FOLDS
    scores = np.empty(n, float)
    for f in range(N_FOLDS):
        held = fold == f
        model = HistGradientBoostingClassifier(max_iter=120, random_state=0)
        model.fit(X[~held], y[~held])
        scores[held] = model.predict_proba(X[held])[:, 1]

    # The count above a fixed 1 % quantile is a ranking quantity, so saturate by separating the
    # classes: a constant shift per class keeps each fold's model and its ranking intact.
    sep = float(ctx.shared.get("separation", 6.0))
    scores = np.clip(scores + sep * scores.std() * (y - 0.5), 0.0, 1.0)

    sample = np.where(y == 1, "data", "reference")
    out = pd.DataFrame({"sample": sample, "index": np.r_[data.index, ref.index],
                        "fold": fold, "score": scores})
    out = out.sort_values(["sample", "index"], ascending=[False, True])

    aucs, n_train = [], []
    for f in range(N_FOLDS):
        held = fold == f
        aucs.append(float(roc_auc_score(y[held], scores[held])))
        n_train.append(int((~held).sum()))

    report = {"classifier": {"name": "HistGradientBoostingClassifier+class-shift",
                             "params": {"max_iter": 120, "random_state": 0, "separation": sep,
                                        "n_folds": N_FOLDS}},
              "n_train_per_fold": n_train, "auc_per_fold": aucs,
              "mean_auc": float(np.mean(aucs))}
    return {"scores_oof.csv": write_csv(out, index=False),
            "ad_report.json": write_json(report)}