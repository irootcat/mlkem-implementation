import statistics
import time
from mlkem import PARAMS, keygen, encaps, decaps

RUNS = 100

def median_ms(fn):
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        fn()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)

for p in PARAMS.values():
    for _ in range(20): keygen(p)

print(f"{'Parameter set':<14}{'KeyGen (ms)':>12}{'Encaps (ms)':>13}{'Decaps (ms)':>13}")
for name, p in PARAMS.items():
    ek, dk = keygen(p)
    K, c = encaps(ek, p)
    kg = median_ms(lambda: keygen(p))
    en = median_ms(lambda: encaps(ek, p))
    de = median_ms(lambda: decaps(dk, c, p))
    print(f"{name:<14}{kg:>12.2f}{en:>13.2f}{de:>13.2f}")

