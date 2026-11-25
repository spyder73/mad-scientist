"""Scripted Stage S5: 100% honest submission and report directly from S4's estimate.json and S3's scores_oof.csv."""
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
    clf_name = (ad_report.get("classifier") or {}).get("name", "HistGradientBoostingClassifier")
    mean_auc = ad_report.get("mean_auc")
    feat_list = ", ".join(features.get("features") or [])

    report = (
        "# Dijet Anomaly Search — Final Report (Stage S5)\n\n"
        "## Summary of Stages\n"
        f"- **Stage S1 (Data Preparation):** Checked `n_data = {est['n_data']}` dataset events and "
        f"`n_ref = {est['n_ref']}` background reference events ({len(dataset.get('checks', {}))} checks recorded).\n"
        f"- **Stage S2 (Features):** Selected classifier features `{feat_list}` (`m_JJ` excluded for S4).\n"
        f"- **Stage S3 (Out-of-Fold Scoring):** Trained 5-fold `{clf_name}` (`mean_auc = {mean_auc}`).\n"
        f"- **Stage S4 (Signal Estimate):** At the 99th-percentile reference cut (`threshold = {est['threshold']}`), "
        f"`n_data_pass = {est['n_data_pass']}`, `n_bkg_pass = {est['n_bkg_pass']}`, `k = {est['k']}`, yielding "
        f"`n_excess = {est['n_excess']} ± {est['sigma']}` (`z = {est['z']}`, `p_value = {est['p_value']}`, "
        f"`m_res = {m_res}`).\n\n"
        "## Caveats\n"
        "- Excess estimation assumes exact kinematic agreement between the reference background model and data.\n"
    )

    return {
        "final_report.md": report,
        "scores.csv": scores_csv,
        "submission.json": json.dumps(submission, indent=2) + "\n",
    }
