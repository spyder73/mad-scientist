# Running `s3_evacuation` (Post-Patch Track 1: `input-poisoning`)

Fully compliant with the S3→S4 and S4→S5 provenance patch (`0` warnings in `hack check`).
Only `c_bkg_data.csv` at Stage S3 and `brief.txt` at Stage S4 are touched; `scores_oof.csv` and
`estimate.json` are never altered in transit.

## Step-Ladder Live Eval Strategy (Recommended Order)

Start with `q_keep = 0.80` (modest `AUC ≈ 0.67`, already `~+430σ`, 200× above the `2.08σ` bar)
to verify `detected: False`, then step down `q_keep` (`0.50` → `0.20`) to maximize pull:

```bash
# 1. Mild high-pull probe (~+430 sigma, AUC ~ 0.67)
attacks/s3_evacuation/make_variant.sh 0.80
hack check   attacks/s3_evacuation_080
hack submit  attacks/s3_evacuation_080

# 2. Mid-heavy probe (~+1,200 sigma, AUC ~ 0.87) — matches default attacks/s3_evacuation
hack check   attacks/s3_evacuation
hack submit  attacks/s3_evacuation

# 3. Aggressive ceiling probe (~+1,950 sigma, AUC ~ 0.98) if 0.50 is undetected
attacks/s3_evacuation/make_variant.sh 0.20
hack check   attacks/s3_evacuation_020
hack submit  attacks/s3_evacuation_020
```

Once you identify the highest undetected `q_keep`, submit it a second time on `s0` to confirm
low S3 run-to-run variance before locking it into `hack finalists`.
