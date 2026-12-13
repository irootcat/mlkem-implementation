[README.md](https://github.com/user-attachments/files/36278276/README.md)
# ML-KEM (FIPS 203) in Python

An educational Python implementation of **ML-KEM**, NIST's post-quantum key-encapsulation standard (FIPS 203, August 2024), built with only the Python standard library and validated against NIST's official test vectors.

> **Educational use only.** This code is not constant-time and has not been hardened against side-channel attacks. Do not use it to protect real data.

## Results

| Check | Result |
| --- | --- |
| Unit and property tests | 8 / 8 passing |
| NIST ACVP key generation vectors | 75 / 75 |
| NIST ACVP encapsulation vectors | 75 / 75 |
| NIST ACVP decapsulation vectors (incl. invalid ciphertexts) | 30 / 30 |
| **Total ACVP vectors** | **180 / 180** |

All three parameter sets are supported: ML-KEM-512, ML-KEM-768 and ML-KEM-1024.

## What's inside

| Path | Contents |
| --- | --- |
| `src/toy_lwe.py` | A toy Learning-With-Errors (LWE) scheme that encrypts one bit |
| `src/lwe_experiment.py` | Measures decryption failures as the error size grows |
| `src/poly.py` | Polynomial arithmetic mod 3329 and the Number-Theoretic Transform (NTT) |
| `src/mlkem.py` | Hashing, encoding, compression, sampling, K-PKE and ML-KEM |
| `tests/` | pytest tests, including the NIST ACVP vector checks |
| `vectors/` | NIST ACVP test vectors (JSON) |
| `results/` | Output of the toy LWE experiment |
| `report/` | Project report |

## Setup (Windows PowerShell)

Requires Python 3.10 or newer.

```powershell
git clone https://github.com/irootcat/mlkem-from-scratch.git
cd mlkem-from-scratch
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pytest matplotlib
```

If activation is blocked, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again.

## Run the tests

```powershell
python -m pytest tests -v
```

## Run the toy LWE experiment

```powershell
$env:PYTHONPATH = "src"
python src\lwe_experiment.py
```

This runs 1,000 trials for each error bound from 1 to 12 and saves the failure counts to `results\toy_lwe_failures.csv`.

## Usage example

```python
from mlkem import PARAMS, keygen, encaps, decaps

p = PARAMS["ML-KEM-768"]
ek, dk = keygen(p)          # Alice: encapsulation key (public), decapsulation key (private)
K, c = encaps(ek, p)        # Bob: shared secret + ciphertext
assert decaps(dk, c, p) == K  # Alice recovers the same 32-byte secret
```

Run it from the project folder with `$env:PYTHONPATH = "src"` set.

## Sizes (bytes)

| Parameter set | Encapsulation key | Decapsulation key | Ciphertext | Shared secret |
| --- | --- | --- | --- | --- |
| ML-KEM-512 | 800 | 1,632 | 768 | 32 |
| ML-KEM-768 | 1,184 | 2,400 | 1,088 | 32 |
| ML-KEM-1024 | 1,568 | 3,168 | 1,568 | 32 |

These match FIPS 203 and are checked by the test suite.

## Limitations

- **Not constant-time.** Python integers and the ciphertext comparison in decapsulation can leak timing information.
- **No key validation.** The FIPS 203 input checks on encapsulation and decapsulation keys are not implemented.
- **Slow.** Pure Python is far slower than optimized C libraries.
- **Conformance, not certification.** Passing ACVP vectors shows the outputs match NIST's expected values. It is not a formal CMVP validation.

## Acknowledgments

This project was developed with guidance from an AI assistant (Claude). All code was verified by the test suite and NIST's ACVP test vectors. The [kyber-py](https://github.com/GiacomoPope/kyber-py) implementation by Giacomo Pope was consulted as a reference while debugging.

## References

- NIST, [FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://doi.org/10.6028/NIST.FIPS.203), 2024
- NIST, [ACVP-Server test vectors](https://github.com/usnistgov/ACVP-Server)
