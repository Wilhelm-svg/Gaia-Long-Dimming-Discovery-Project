"""Trial #48 via the bulk CDN: every vari_classifier_result row whose best class is rare (blap_channel.CLASSES),
read column-wise from the public parquet files instead of ARI (where each query was a ~15-min full scan).
Writes results/rare_classifier_bulk.csv; blap_channel.py then adds gaia_source/STS/SIMBAD for these ids.
Usage: python src/rare_scan.py [n_files]   (n_files for a timing test)
"""
import sys

import gaia_bulk
from blap_channel import CLASSES
from tap import RESULTS, save_csv

COLS = ["source_id", "classifier_best_class_name", "classifier_best_class_prob", "prob_blap", "prob_sdb", "prob_wd",
        "prob_dsct_sxphe", "used_in_training"]


def main(limit=None):
    fl = gaia_bulk.file_list("vari_classifier")
    print(f"{len(fl)} files, {sum(s for _, s in fl) / 1e9:.1f} GB in total", flush=True)
    d = gaia_bulk.scan("vari_classifier", COLS, lambda t: t.classifier_best_class_name.isin(CLASSES), "rare48",
                       limit=limit)
    save_csv(d, RESULTS / ("rare_classifier_bulk.csv" if limit is None else "rare_classifier_bulk_test.csv"))
    print(d.classifier_best_class_name.value_counts().to_string())
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
