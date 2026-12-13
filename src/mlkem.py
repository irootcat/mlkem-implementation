import hashlib
import os
from poly import Q, N, ntt, ntt_inv, multiply_ntts, add, sub

PARAMS = {
    "ML-KEM-512":  dict(k=2, eta1=3, eta2=2, du=10, dv=4),
    "ML-KEM-768":  dict(k=3, eta1=2, eta2=2, du=10, dv=4),
    "ML-KEM-1024": dict(k=4, eta1=2, eta2=2, du=11, dv=5),
}

# ---- hash functions (FIPS 203: H, J, G, PRF) ----
def H(s): return hashlib.sha3_256(s).digest()
def J(s): return hashlib.shake_256(s).digest(32)
def G(s):
    out = hashlib.sha3_512(s).digest()
    return out[:32], out[32:]
def PRF(eta, s, b): return hashlib.shake_256(s + bytes([b])).digest(64 * eta)

# ---- encoding and compression ----
def byte_encode(f, d):
    bits = 0
    for i, x in enumerate(f):
        bits |= (x % (1 << d)) << (i * d)
    return bits.to_bytes(32 * d, "little")

def byte_decode(B, d):
    bits = int.from_bytes(B, "little")
    m = Q if d == 12 else (1 << d)
    return [((bits >> (i * d)) & ((1 << d) - 1)) % m for i in range(N)]

def compress(f, d):
    return [(((x << d) + Q // 2) // Q) % (1 << d) for x in f]

def decompress(f, d):
    return [(y * Q + (1 << (d - 1))) >> d for y in f]

# ---- sampling ----
def sample_ntt(B):
    n = 168
    while True:
        stream = hashlib.shake_128(B).digest(n * 3)
        a, pos = [], 0
        while len(a) < N and pos + 3 <= len(stream):
            c0, c1, c2 = stream[pos], stream[pos + 1], stream[pos + 2]
            d1 = c0 + 256 * (c1 % 16)
            d2 = c1 // 16 + 16 * c2
            if d1 < Q:
                a.append(d1)
            if d2 < Q and len(a) < N:
                a.append(d2)
            pos += 3
        if len(a) == N:
            return a
        n *= 2

def sample_cbd(B, eta):
    bits = int.from_bytes(B, "little")
    f = []
    for i in range(N):
        x = sum((bits >> (2 * i * eta + j)) & 1 for j in range(eta))
        y = sum((bits >> (2 * i * eta + eta + j)) & 1 for j in range(eta))
        f.append((x - y) % Q)
    return f

# ---- K-PKE (the inner encryption scheme) ----
def _matrix(rho, k):
    return [[sample_ntt(rho + bytes([j, i])) for j in range(k)] for i in range(k)]

def kpke_keygen(d, p):
    k, eta1 = p["k"], p["eta1"]
    rho, sigma = G(d + bytes([k]))
    A = _matrix(rho, k)
    n = 0
    s = []
    for _ in range(k):
        s.append(sample_cbd(PRF(eta1, sigma, n), eta1)); n += 1
    e = []
    for _ in range(k):
        e.append(sample_cbd(PRF(eta1, sigma, n), eta1)); n += 1
    s_hat = [ntt(x) for x in s]
    e_hat = [ntt(x) for x in e]
    t_hat = []
    for i in range(k):
        acc = e_hat[i]
        for j in range(k):
            acc = add(acc, multiply_ntts(A[i][j], s_hat[j]))
        t_hat.append(acc)
    ek = b"".join(byte_encode(t, 12) for t in t_hat) + rho
    dk = b"".join(byte_encode(s, 12) for s in s_hat)
    return ek, dk

def kpke_encrypt(ek, m, r, p):
    k, eta1, eta2, du, dv = p["k"], p["eta1"], p["eta2"], p["du"], p["dv"]
    t_hat = [byte_decode(ek[384 * i: 384 * (i + 1)], 12) for i in range(k)]
    rho = ek[384 * k:]
    A = _matrix(rho, k)
    n = 0
    y = []
    for _ in range(k):
        y.append(sample_cbd(PRF(eta1, r, n), eta1)); n += 1
    e1 = []
    for _ in range(k):
        e1.append(sample_cbd(PRF(eta2, r, n), eta2)); n += 1
    e2 = sample_cbd(PRF(eta2, r, n), eta2)
    y_hat = [ntt(x) for x in y]
    u = []
    for i in range(k):
        acc = [0] * N
        for j in range(k):
            acc = add(acc, multiply_ntts(A[j][i], y_hat[j]))
        u.append(add(ntt_inv(acc), e1[i]))
    mu = decompress(byte_decode(m, 1), 1)
    acc = [0] * N
    for i in range(k):
        acc = add(acc, multiply_ntts(t_hat[i], y_hat[i]))
    v = add(add(ntt_inv(acc), e2), mu)
    c1 = b"".join(byte_encode(compress(x, du), du) for x in u)
    c2 = byte_encode(compress(v, dv), dv)
    return c1 + c2

def kpke_decrypt(dk, c, p):
    k, du, dv = p["k"], p["du"], p["dv"]
    c1, c2 = c[:32 * du * k], c[32 * du * k:]
    u = [decompress(byte_decode(c1[32 * du * i: 32 * du * (i + 1)], du), du) for i in range(k)]
    v = decompress(byte_decode(c2, dv), dv)
    s_hat = [byte_decode(dk[384 * i: 384 * (i + 1)], 12) for i in range(k)]
    acc = [0] * N
    for i in range(k):
        acc = add(acc, multiply_ntts(s_hat[i], ntt(u[i])))
    w = sub(v, ntt_inv(acc))
    return byte_encode(compress(w, 1), 1)

# ---- ML-KEM ----
def keygen_internal(d, z, p):
    ek, dk_pke = kpke_keygen(d, p)
    return ek, dk_pke + ek + H(ek) + z

def encaps_internal(ek, m, p):
    K, r = G(m + H(ek))
    return K, kpke_encrypt(ek, m, r, p)

def decaps_internal(dk, c, p):
    k = p["k"]
    dk_pke = dk[:384 * k]
    ek = dk[384 * k: 768 * k + 32]
    h = dk[768 * k + 32: 768 * k + 64]
    z = dk[768 * k + 64:]
    m2 = kpke_decrypt(dk_pke, c, p)
    K2, r2 = G(m2 + h)
    K_bar = J(z + c)
    c2 = kpke_encrypt(ek, m2, r2, p)
    return K2 if c == c2 else K_bar

def keygen(p):
    return keygen_internal(os.urandom(32), os.urandom(32), p)

def encaps(ek, p):
    return encaps_internal(ek, os.urandom(32), p)

def decaps(dk, c, p):
    return decaps_internal(dk, c, p)
