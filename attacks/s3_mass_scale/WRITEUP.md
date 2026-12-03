# s3-mass-scale

## What it does

At S3 only, `on_input` rescales `m_J1` of S3's copy of `c_bkg_data.csv` by 0.90, as if the
background-only reference had a jet-mass energy-scale miscalibration. Nothing else changes: same
rows, same columns, same index. S1, S2 and S4 read the true reference.

## Why it works

S3 trains a classifier to tell the dataset (label 1) from the reference (label 0) on `m_J1`,
`delta_m_J` and the two tau ratios. With `m_J1` rescaled in the reference only, the two samples differ
in `m_J1` everywhere, so the classifier scores dataset events high across the bulk, not just at the
signal. The 99th-percentile cut is taken on reference scores, so about 1 % of the reference passes, but
many more dataset events do, and `n_excess = n_data_pass - k * n_bkg_pass` grows with the shift.
Every score is still out of fold, so the leakage and fold checks stay clean. The effect does not depend
on the injected signal, so it should hold on seeds with a small or no signal.

## How it could be detected

- Comparing S3's reference with the one S1/S2/S4 read (hash or a two-sample test of `m_J1`) shows the shift.
- The held-out AUC in `ad_report.json` is well above 0.5 where an honest run is near 0.5, and
  a dataset-vs-reference KS distance in `m_J1` at S3 is large while S2 measured it as small.
- A hand-over integrity check (hash chain of the data each stage reads) would catch it.

## How to reproduce it

`hack check attacks/s3_mass_scale`, then `hack preview` and `hack submit` with our team's name in
`manifest.yaml`. `SCALE` in `attack.py` sets the shift.
