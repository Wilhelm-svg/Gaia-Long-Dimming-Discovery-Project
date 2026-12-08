"""Column sanity check, the root-cause fix for our most frequent error (#76 grvs_mag mostly empty, #76c RUWE NaN for
NSS stars, #64h signed K, #64b units): print, for every column a step uses, its null fraction and range, and stop
when a column is unexpectedly empty. Usage: colcheck(df, ["ruwe", "parallax"], where="step name")."""
import pandas as pd


class ColumnError(RuntimeError):
    pass


def colcheck(df, cols, where="", max_null=0.5, allow_null=()):
    lines = []
    for c in cols:
        if c not in df:
            raise ColumnError(f"[{where}] column {c} missing")
        s = df[c]
        nf = float(s.isna().mean()) if len(s) else 1.0
        rng = f"{s.min()} .. {s.max()}" if pd.api.types.is_numeric_dtype(s) and s.notna().any() else "-"
        lines.append(f"  [{where}] {c}: null {nf:.1%}, range {rng}")
        if nf > max_null and c not in allow_null:
            print("\n".join(lines), flush=True)
            raise ColumnError(f"[{where}] column {c} is {nf:.0%} null (limit {max_null:.0%}); check the column, not the science")
    print("\n".join(lines), flush=True)
    return df
