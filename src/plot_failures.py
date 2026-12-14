import csv
import matplotlib.pyplot as plt

bounds, rates = [], []
with open("results/toy_lwe_failures.csv") as f:
    for row in csv.DictReader(f):
        bounds.append(int(row["error_bound"]))
        rates.append(int(row["failures"]) / 1000 * 100)

plt.figure(figsize=(6, 4))
plt.plot(bounds, rates, marker="o")
plt.xlabel("Error bound B")
plt.ylabel("Decryption failures (%)")
plt.title("Toy LWE: decryption failures vs. error size\n(n = 10, m = 20, q = 97, 1,000 trials each)")
plt.xticks(bounds)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("results/toy_lwe_failures.png", dpi=200)
print("Saved results/toy_lwe_failures.png")
