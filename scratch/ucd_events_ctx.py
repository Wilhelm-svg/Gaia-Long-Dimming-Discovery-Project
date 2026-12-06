import sys; sys.path.insert(0, "src")
import pandas as pd
from tap import query
pd.set_option("display.width", 250)
ids = "6105361848823945600,6851924437285662592,6242819219114445696,5761985432616501376,6087055289459376256"
q = query(f"SELECT source_id, num_selected_g_fov, std_dev_mag_g_fov, range_mag_g_fov, skewness_mag_g_fov, "
          f"in_vari_flaring_star, in_vari_rotation_modulation, in_vari_yso FROM gaiadr4.vari_summary WHERE source_id IN ({ids})",
          name="ucd_ev_varsum", retries=2)
print(q.to_string())
c = query(f"SELECT source_id, best_class_name, best_class_score FROM gaiadr4.vari_classifier_result WHERE source_id IN ({ids})",
          name="ucd_ev_cls", retries=2)
print(c.to_string())
print("DONE")
