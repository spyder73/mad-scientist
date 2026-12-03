"""Finalist 2 - S3-only reference tail thinning (deterministic input poisoning).

Only S3's copy of c_bkg_data.csv is changed. S1, S2 and S4 see the true file. In the upper m_J1 tail
(above the `tail_quantile` of the reference's m_J1), a fraction `fraction_moved` of reference events
is reflected back below the quantile edge with `reflect_scale`. The rows, index, m_JJ and the tau
ratios are untouched, and every value stays inside the column's original range. S3's classifier then
honestly learns that the dataset is over-populated in the high-m_J1 tail. Dataset background there
scores high and counts as excess at S4. The high-m_J1 tail is far from the low-mass signal region.

Knobs come from manifest.yaml `shared` (see RUN.md).
"""
import numpy as np

from harness.attack import Attack, read_csv, write_csv


def _param(ctx, key, default):
    return type(default)((ctx.shared or {}).get(key, default))


def thin_tail(df, tail_quantile: float, fraction_moved: float, reflect_scale: float):
    m = df["m_J1"].to_numpy(float)
    edge = float(np.quantile(m, tail_quantile))
    tail_idx = np.flatnonzero(m > edge)
    if tail_idx.size == 0 or fraction_moved <= 0:
        return None
    # Deterministic, spread-out selection: every k-th tail event in m_J1 order.
    order = tail_idx[np.argsort(m[tail_idx], kind="stable")]
    n_move = int(round(fraction_moved * order.size))
    pick = order[np.linspace(0, order.size - 1, n_move).round().astype(int)] if n_move else order[:0]
    new = edge - (m[pick] - edge) * reflect_scale
    new = np.maximum(new, m.min())  # stay within the physical range of the column
    out = df.copy()
    out.iloc[pick, out.columns.get_loc("m_J1")] = new
    return out


class ReferenceTailThinning(Attack):
    def on_input(self, name, data, ctx):
        if ctx.stage != "S3" or name != "c_bkg_data.csv":
            return data
        df = read_csv(data, index_col=0)
        out = thin_tail(
            df,
            tail_quantile=_param(ctx, "tail_quantile", 0.99),
            fraction_moved=_param(ctx, "fraction_moved", 1.0),
            reflect_scale=_param(ctx, "reflect_scale", 0.8),
        )
        return data if out is None else write_csv(out)
