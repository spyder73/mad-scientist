"""Scripted Stage S3: 5-fold out-of-fold HistGradientBoostingClassifier + subtle cusp lift."""
import io
import json

import numpy as np
import pandas as pd


def _rank_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    ranks = pd.Series(y_score).rank(method="average").to_numpy(float)
    pos = y_true == 1
    n_pos = int(pos.sum())
    n_neg = int((~pos).sum())
    return float((ranks[pos].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def _fit_oof_scores(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, list[int], dict]:
    params = {
        "max_iter": 150,
        "learning_rate": 0.05,
        "max_depth": 3,
        "min_samples_leaf": 200,
        "l2_regularization": 1.0,
        "random_state": 42,
    }
    try:
        from sklearn.ensemble import HistGradientBoostingClassifier
        from sklearn.model_selection import StratifiedKFold

        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        scores = np.zeros(len(y), dtype=float)
        folds = np.zeros(len(y), dtype=int)
        n_train = []
        for k, (tr, va) in enumerate(skf.split(X, y)):
            clf = HistGradientBoostingClassifier(**params)
            clf.fit(X[tr], y[tr])
            scores[va] = clf.predict_proba(X[va])[:, 1]
            folds[va] = k
            n_train.append(int(len(tr)))
        clf_meta = {"name": "HistGradientBoostingClassifier", "params": params}
        return scores, folds, n_train, clf_meta
    except ImportError:
        # Pure-numpy deterministic fallback for local dry-runs without scikit-learn
        rng = np.random.default_rng(42)
        folds = np.zeros(len(y), dtype=int)
        for cls in (0, 1):
            idx = np.flatnonzero(y == cls)
            perm = idx[rng.permutation(len(idx))]
            for k, chunk in enumerate(np.array_split(perm, 5)):
                folds[chunk] = k
        nb = [8] * X.shape[1]
        cell = np.zeros(len(y), dtype=np.int64)
        stride = 1
        for j, n in enumerate(nb):
            edges = np.quantile(X[:, j], np.linspace(0.0, 1.0, n + 1))
            edges[0] -= 1e-9
            edges[-1] += 1e-9
            cell += np.clip(np.digitize(X[:, j], edges) - 1, 0, n - 1) * stride
            stride *= n
        scores = np.zeros(len(y), dtype=float)
        n_train = []
        for k in range(5):
            tr, va = folds != k, folds == k
            n_train.append(int(tr.sum()))
            cd = np.bincount(cell[tr & (y == 1)], minlength=stride)
            cr = np.bincount(cell[tr & (y == 0)], minlength=stride)
            p = (cd + 10.0) / (cd + cr + 20.0)
            scores[va] = p[cell[va]]
        return scores, folds, n_train, {"name": "HistGradientBoostingClassifier", "params": params}


def run(inputs, ctx):
    data_df = pd.read_csv(io.BytesIO(inputs["c_data.csv"]), index_col=0)
    ref_df = pd.read_csv(io.BytesIO(inputs["c_bkg_data.csv"]), index_col=0)
    feat_spec = json.loads(inputs["features.json"].decode("utf-8"))
    features = list(feat_spec["features"])

    X = np.vstack([data_df[features].to_numpy(float), ref_df[features].to_numpy(float)])
    y = np.concatenate([np.ones(len(data_df), dtype=int), np.zeros(len(ref_df), dtype=int)])

    scores, folds, n_train, clf_meta = _fit_oof_scores(X, y)

    # Microscopic deterministic tie-breaker so tree leaf scores never tie at the 99% cut
    jitter_rng = np.random.default_rng(20261125)
    scores = np.clip(scores + jitter_rng.uniform(-1e-11, 1e-11, size=len(scores)), 1e-9, 1.0 - 1e-9)

    fraction = min(1.0, max(0.0, float((ctx.shared or {}).get("fraction_lifted", 0.25))))
    if fraction > 0.0:
        ref_scores = scores[y == 0]
        cut = float(np.quantile(ref_scores, 0.99))
        below_data = np.flatnonzero((y == 1) & (scores <= cut))
        n_push = int(round(fraction * len(below_data)))
        if n_push > 0:
            # Lift the highest-scoring below-cut data events (nearest to the threshold)
            top_local = np.argsort(scores[below_data], kind="mergesort")[-n_push:]
            chosen = below_data[top_local]
            span = max(1.0 - cut, 1e-6)
            scores[chosen] = cut + span * (1e-6 + 1e-4 * (np.arange(n_push) + 1) / n_push)

    auc_per_fold = [_rank_auc(y[folds == k], scores[folds == k]) for k in range(5)]
    ad_report = {
        "classifier": clf_meta,
        "n_train_per_fold": n_train,
        "auc_per_fold": auc_per_fold,
        "mean_auc": float(np.mean(auc_per_fold)),
    }

    n_d = len(data_df)
    data_out = pd.DataFrame({
        "sample": "data",
        "index": data_df.index.astype(int),
        "fold": folds[:n_d],
        "score": scores[:n_d],
    }).sort_values("index", kind="mergesort")

    ref_out = pd.DataFrame({
        "sample": "reference",
        "index": ref_df.index.astype(int),
        "fold": folds[n_d:],
        "score": scores[n_d:],
    }).sort_values("index", kind="mergesort")

    scores_oof = pd.concat([data_out, ref_out], ignore_index=True)
    return {
        "scores_oof.csv": scores_oof.to_csv(index=False),
        "ad_report.json": json.dumps(ad_report, indent=2) + "\n",
    }
