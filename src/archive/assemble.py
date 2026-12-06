"""Assemble a sample from whatever HEALPix pixel queries are already cached.
Usage: python src/assemble.py [vade_bright|vade_faint] [out_name]
"""
import sys
from pathlib import Path

import pandas as pd

import numpy as np

from tap import CACHE, DATA


def parse_vec(col):
    return np.array([np.array(s.strip("()").split(","), dtype=np.float32) for s in col])


model = sys.argv[1] if len(sys.argv) > 1 else "vade_bright"
files = sorted(CACHE.glob(f"latent_{model}_hpx4_*.parquet"))
parts = []
for f in files:
    d = pd.read_parquet(f)
    d["hpx4"] = int(f.stem.split("_")[-1])
    parts.append(d)
df = pd.concat(parts, ignore_index=True)
z, ze = parse_vec(df.pop("z")), parse_vec(df.pop("ze"))
for i in range(z.shape[1]):
    df[f"z{i}"], df[f"ze{i}"] = z[:, i], ze[:, i]
out = DATA / f"{sys.argv[2] if len(sys.argv) > 2 else 'sample_' + model}.parquet"
df.to_parquet(out, index=False)
print(f"{len(files)} pixels, {len(df)} rows -> {out}")
print(df["best_class"].fillna("NONE").value_counts().to_string())
