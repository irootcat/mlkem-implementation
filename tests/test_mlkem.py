from mlkem import PARAMS, keygen, encaps, decaps

SIZES = {  # (encapsulation key, decapsulation key, ciphertext) in bytes, from FIPS 203
    "ML-KEM-512": (800, 1632, 768),
    "ML-KEM-768": (1184, 2400, 1088),
    "ML-KEM-1024": (1568, 3168, 1568),
}

def test_round_trip_and_sizes():
    for name, p in PARAMS.items():
        for _ in range(20):
            ek, dk = keygen(p)
            K, c = encaps(ek, p)
            assert decaps(dk, c, p) == K
        assert (len(ek), len(dk), len(c)) == SIZES[name]

def test_implicit_rejection():
    for p in PARAMS.values():
        ek, dk = keygen(p)
        K, c = encaps(ek, p)
        tampered = bytes([c[0] ^ 1]) + c[1:]
        K_bad = decaps(dk, tampered, p)
        assert K_bad != K
        assert len(K_bad) == 32
        