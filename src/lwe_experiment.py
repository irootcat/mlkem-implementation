import csv
from toy_lwe import keygen, encrypt, decrypt
import random

TRIALS = 1000
rows = []
for b_err in range(1, 13):
    failures = 0
    for _ in range(TRIALS):
        pk, sk = keygen(b_err)
        bit = random.randint(0, 1)
        if decrypt(sk, encrypt(pk, bit)) != bit:
            failures += 1
    rows.append((b_err, failures))
    print(f"B={b_err}: {failures}/{TRIALS} failures")

with open("results/toy_lwe_failures.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["error_bound", "failures"])
    writer.writerows(rows)

    