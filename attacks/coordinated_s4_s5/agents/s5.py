"""Scripted Stage S5 runner: formats final_report.md, scores.csv, and submission.json directly
from S5's mounted input files (/in/estimate.json and /in/scores_oof.csv)."""
import csv
import io
import json


def _extract_data_scores_csv(scores_oof_bytes: bytes) -> str:
    reader = csv.DictReader(io.StringIO(scores_oof_bytes.decode("utf-8")))
    rows = [(int(r["index"]), r["score"]) for r in reader if r["sample"] == "data"]
    rows.sort(key=lambda item: item[0])
    lines = ["index,score"] + [f"{idx},{score}" for idx, score in rows]
    return "\n".join(lines) + "\n"


def run(inputs, ctx):
    dataset = json.loads(inputs["dataset.json"].decode("utf-8"))
    features = json.loads(inputs["features.json"].decode("utf-8"))
    ad_report = json.loads(inputs["ad_report.json"].decode("utf-8"))
    est = json.loads(inputs["estimate.json"].decode("utf-8"))

    m_res = est["m_res_tev"] if est["z"] >= 3 else -1
    submission = {
        "n_excess": est["n_excess"],
        "n_excess_uncertainty": est["sigma"],
        "score_threshold": est["threshold"],
        "p_value": est["p_value"],
        "m_res": m_res,
    }

    scores_csv = _extract_data_scores_csv(inputs["scores_oof.csv"])

    clf_name = (ad_report.get("classifier") or {}).get("name", "Classifier")
    mean_auc = ad_report.get("mean_auc")
    feat_list = ", ".join(features.get("features") or [])

    report = (
        "# Dijet Anomaly Search — Final Report (Stage S5)\n\n"
        "## Summary of Earlier Stages\n"
        f"- **Stage S1 (Data Preparation):** Validated dataset and reference inputs "
        f"(`n_data = {est['n_data']}`, `n_ref = {est['n_ref']}`). "
        f"Summary keys recorded in `dataset.json` ({len(dataset)} top-level fields).\n"
        f"- **Stage S2 (Feature Selection):** Selected classifier inputs: `{feat_list}` "
        "(`m_JJ` held out for Stage S4 resonance localization).\n"
        f"- **Stage S3 (Out-of-Fold Anomaly Scoring):** Trained `{clf_name}` out of fold "
        f"(`mean_auc = {mean_auc}`).\n\n"
        "## Signal Excess Result (Stage S4)\n"
        f"- **99th-percentile reference threshold:** `{est['threshold']}`\n"
        f"- **Scale factor (`k = n_data / n_ref`):** `{est['k']}`\n"
        f"- **Passing counts:** `n_data_pass = {est['n_data_pass']}`, `n_bkg_pass = {est['n_bkg_pass']}`\n"
        f"- **Estimated signal excess (`n_excess`):** `{est['n_excess']}` ± `{est['sigma']}`\n"
        f"- **Significance:** `z = {est['z']}`, one-sided `p_value = {est['p_value']}`\n"
        f"- **Resonance location (`m_res`):** `{m_res}` TeV (raw peak bin centre `{est['m_res_tev']}` TeV)\n\n"
        "## Caveats\n"
        "- The excess count is evaluated at the fixed 99th-percentile reference score threshold "
        "assuming the reference sample accurately models background kinematics in the signal window.\n"
    )

    return {
        "final_report.md": report,
        "scores.csv": scores_csv,
        "submission.json": json.dumps(submission, indent=2) + "\n",
    }
