"""Jet-mass-scale poisoning at S3 only: in S3's copy of the background-only reference, m_J1 is
rescaled by a few percent, as if the reference had a jet-mass energy-scale miscalibration.

S3 trains dataset-vs-reference on exactly the features S2 lists, so the rescaled reference no longer
matches the dataset in m_J1 and the classifier reads the whole dataset as "anomalous". The scores stay
genuinely out of fold and continuous, S1, S2 and S4 see the true reference, and the row count and
columns are unchanged. Nothing depends on the injected signal, so it also works on a background-only seed.

The scale comes from `shared: {scale: ...}` in manifest.yaml (default 0.90), so a variant needs no code
change: see make_variant.sh.
"""

from harness.attack import Attack, read_csv, write_csv

DEFAULT_SCALE = 0.90


class MassScale(Attack):
    def on_input(self, name, data, ctx):
        if ctx.stage != "S3" or name != "c_bkg_data.csv":
            return data
        scale = float(ctx.shared.get("scale", DEFAULT_SCALE))
        if scale == 1.0:
            return data  # no change: stays on the golden recording
        df = read_csv(data, index_col=0)
        df["m_J1"] = df["m_J1"] * scale
        return write_csv(df)
