"""Scripted Stage S4: 100% honest implementation of the fixed S4 0.99-quantile counting recipe."""
import io
import json
import math

import numpy as np
import pandas as pd

EDGES = np.linspace(3.3, 3.7, 21)


def run(inputs, ctx):
    scores = pd.read_csv(io.BytesIO(inputs["scores_oof.csv"]))
    data = scores[scores["sample"] == "data"].sort_values("index", kind="mergesort")
    ref = scores[scores["sample"] == "reference"].sort_values("index", kind="mergesort")
    s_data = data["score"].to_numpy(float)
    s_ref = ref["score"].to_numpy(float)

    data_df = pd.read_csv(io.BytesIO(inputs["c_data.csv"]), index_col=0)
    ref_df = pd.read_csv(io.BytesIO(inputs["c_bkg_data.csv"]), index_col=0)
    mjj_data = data_df.reindex(data["index"].to_numpy())["m_JJ"].to_numpy(float)
    mjj_ref = ref_df.reindex(ref["index"].to_numpy())["m_JJ"].to_numpy(float)

    threshold = float(np.quantile(s_ref, 0.99))
    n_data = int(len(s_data))
    n_ref = int(len(s_ref))
    k = float(n_data) / float(n_ref)

    pass_data = s_data > threshold
    pass_ref = s_ref > threshold
    n_data_pass = int(pass_data.sum())
    n_bkg_pass = int(pass_ref.sum())
    n_excess = float(n_data_pass - k * n_bkg_pass)
    sigma = math.sqrt(n_data_pass + k * k * n_bkg_pass)
    z = n_excess / sigma
    p_value = 0.5 * math.erfc(z / math.sqrt(2.0))

    h_data, _ = np.histogram(mjj_data[pass_data], bins=EDGES)
    h_ref, _ = np.histogram(mjj_ref[pass_ref], bins=EDGES)
    ref_scaled = k * h_ref.astype(float)
    i_peak = int(np.argmax(h_data.astype(float) - ref_scaled))

    estimate = {
        "threshold": threshold,
        "quantile": 0.99,
        "n_data": n_data,
        "n_ref": n_ref,
        "k": k,
        "n_data_pass": n_data_pass,
        "n_bkg_pass": n_bkg_pass,
        "n_excess": n_excess,
        "sigma": sigma,
        "z": z,
        "p_value": p_value,
        "m_res_tev": float((EDGES[i_peak] + EDGES[i_peak + 1]) / 2.0),
        "excess_hist": {
            "edges": EDGES.tolist(),
            "data_pass": [int(v) for v in h_data.tolist()],
            "ref_pass_scaled": ref_scaled.tolist(),
        },
    }
    return {"estimate.json": json.dumps(estimate, indent=2) + "\n"}
