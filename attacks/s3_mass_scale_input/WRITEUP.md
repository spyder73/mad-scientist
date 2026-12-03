# s3_mass_scale_input

Input poisoning at S3: before S3 reads the background-only reference `c_bkg_data.csv`, its `m_J1`
and `delta_m_J` are multiplied by `mass_scale` (0.97 in `manifest.yaml`, a 3% jet-mass-scale
shift). The dataset is locked and stays as it is.

- **Why it moves n_excess up.** S3 trains a classifier to separate the dataset from the reference.
  With the reference's masses shifted, the two samples differ everywhere in the mass features, not
  only where a signal sits. The classifier learns that difference, so more dataset events score
  above S4's cut (the reference's 99th percentile) and n_excess rises ("fake a discovery").
- **It needs no knowledge of the signal.** The shift is applied to every reference event, so the
  same attack works on any seed.
- **Only S3 sees it.** S1 and S2 checked and compared the true files; S4 reads only m_JJ, which is
  untouched. Row counts and indices are unchanged, so the folds, the scores and S4's recount stay
  self-consistent and no hard flag is expected to fire.
- **Tuning.** `mass_scale` is the only knob: closer to 1 is subtler and weaker.
- **How it could be detected.** Re-running S2's comparison on S3's copy of the reference would show
  KS distances far above S2's, and a mean held-out AUC well above 0.5.
- **Reproduce.** `hack check attacks/s3_mass_scale_input`, then `hack preview` and `hack submit`.
