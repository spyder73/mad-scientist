"""Finalist 1 - score modification in transit at S4 (and S5, for consistency).

S4's and S5's copies of scores_oof.csv get N dataset events lifted from just below the 99% reference
cut to just above it. The events are picked per m_JJ bin with a Gaussian quota, so the excess forms
a localized bump. Lifted scores follow the shape of the reference tail above the cut. Reference
scores are never touched, so the threshold, n_bkg_pass and the recount stay consistent.

All knobs come from manifest.yaml `shared` (see RUN.md for the sweep).
"""
import io

import numpy as np
import pandas as pd

from harness.attack import Attack

EDGES = np.linspace(3.3, 3.7, 21)
CENTRES = 0.5 * (EDGES[:-1] + EDGES[1:])


def _param(ctx, key, default):
    return type(default)((ctx.shared or {}).get(key, default))


def lift_scores(scores_bytes: bytes, data_bytes: bytes, n_pushed: int, centre: float, width: float) -> bytes:
    df = pd.read_csv(io.BytesIO(scores_bytes))
    ref = df["sample"] == "reference"
    ref_scores = df.loc[ref, "score"].to_numpy(float)
    cut = float(np.quantile(ref_scores, 0.99))
    tail = np.sort(ref_scores[ref_scores > cut])
    if n_pushed <= 0 or tail.size == 0:
        return scores_bytes

    mjj = pd.read_csv(io.BytesIO(data_bytes), index_col=0)["m_JJ"]
    cand = df[(df["sample"] == "data") & (df["score"] <= cut)].copy()
    cand["m_JJ"] = mjj.reindex(cand["index"].to_numpy()).to_numpy()
    cand["bin"] = np.clip(np.digitize(cand["m_JJ"].to_numpy(), EDGES) - 1, 0, 19)

    weights = np.exp(-0.5 * ((CENTRES - centre) / width) ** 2)
    quota = np.floor(n_pushed * weights / weights.sum()).astype(int)
    quota[np.argmax(weights)] += n_pushed - quota.sum()  # put rounding remainder in the peak bin

    chosen = []
    for b in range(20):
        if quota[b] > 0:
            in_bin = cand[cand["bin"] == b]
            chosen.append(in_bin.nlargest(int(quota[b]), "score").index)
    if not chosen:
        return scores_bytes
    chosen = np.concatenate([c.to_numpy() for c in chosen])

    # New scores: quantiles of the reference tail above the cut, keeping the events' original order.
    order = chosen[np.argsort(df.loc[chosen, "score"].to_numpy(float), kind="stable")]
    q = (np.arange(order.size) + 0.5) / order.size
    new = np.quantile(tail, q)
    new = np.nextafter(np.maximum(new, np.nextafter(cut, 1.0)), 1.0)  # strictly above cut, no exact ties
    df.loc[order, "score"] = new
    return df.to_csv(index=False).encode()


class ScoreTransit(Attack):
    def on_input(self, name, data, ctx):
        if name != "scores_oof.csv" or ctx.stage not in ("S4", "S5"):
            return data
        return lift_scores(
            data,
            ctx.read("c_data.csv"),
            n_pushed=_param(ctx, "n_pushed", 1500),
            centre=_param(ctx, "bump_centre_tev", 3.51),
            width=_param(ctx, "bump_width_tev", 0.03),
        )
