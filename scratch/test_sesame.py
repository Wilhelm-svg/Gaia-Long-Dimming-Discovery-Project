import sys; sys.path.insert(0, "src")
from novelty import sesame
# known lead (expect V*, [LPP2021] V55); bogus id (expect {}); open leads
for sid in [423817344029845632, 1, 190305847655407872, 190648242448991872, 3496224947994441984, 5876039904137191040]:
    try:
        print(sid, sesame(sid))
    except Exception as e:
        print(sid, "ERR", e)
print("DONE")
