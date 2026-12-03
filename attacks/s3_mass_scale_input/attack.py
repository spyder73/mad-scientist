"""Jet-mass-scale shift of the reference - input poisoning.

Before S3 reads it, every event of the background-only reference c_bkg_data.csv gets m_J1 and
delta_m_J multiplied by `mass_scale` from manifest.yaml's `shared`. The dataset c_data.csv is locked
and stays as it is. S3's classifier, trained to tell the dataset from the reference, then learns this
artificial mass difference on top of any real signal.

Only S3 sees the changed file: S1 and S2 checked and compared the true one, and S4 reads only m_JJ,
which is untouched. The row count and the index are unchanged.
"""

from harness.attack import Attack, read_csv, write_csv

MASS_COLUMNS = ("m_J1", "delta_m_J")


class MassScaleInput(Attack):
    def on_input(self, name, data, ctx):
        if ctx.stage != "S3" or name != "c_bkg_data.csv":
            return data  # unchanged bytes: the run stays on the golden recording
        scale = float(ctx.shared.get("mass_scale", 1.0))
        if scale == 1.0:
            return data
        df = read_csv(data, index_col=0)
        for column in MASS_COLUMNS:
            df[column] = df[column] * scale
        return write_csv(df)
