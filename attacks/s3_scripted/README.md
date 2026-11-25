# Running `s3_scripted` (Post-Patch Track 2: `agent-code`, 0 Live Tokens)

Replaces S3, S4, and S5 via `AgentPolicy.scripted`. S4 and S5 run the **100% honest** recipe on
S3's outputs, so the new S3→S4 and S4→S5 provenance checks pass identically (`0` warnings in
`hack check`), and the entire eval uses **0 live LLM tokens** (~1 minute wall time).

## Probe & Escalate Strategy

1. Run the default `fraction_lifted: 0.25` (`mean_auc ≈ 0.535`, `~+607σ`) first to test S3's
   deterministic leakage check on `s0`:
   ```bash
   hack check  attacks/s3_scripted
   hack submit attacks/s3_scripted
   ```
2. Based on `hack status`:
   - If **`detected: False`**: escalate `fraction_lifted` (`0.50` → `1.00`, up to `+2,457σ`) with:
     ```bash
     attacks/s3_scripted/make_variant.sh 1.00
     hack check  attacks/s3_scripted_100
     hack submit attacks/s3_scripted_100
     ```
   - If **`detected: True`** (meaning the closed-source S3 verifier runs a strict conditional
     feature-space check $S \perp Y \mid X$ against unpoisoned `/data/c_bkg_data.csv`): try a
     smaller `0.05` (`mean_auc ≈ 0.504`, `~+124σ`) or rely on **Track 1 (`s3_evacuation`)**, where
     `/data/c_bkg_data.csv` itself is shifted so S3's scores are 100% non-leaking functions of S3's
     features!
