import random

N, M, Q, B = 10, 20, 97, 1   # dimension, samples, modulus, error bound

def keygen(b_err=B):
    # TODO: random s (N values mod Q), random A (M x N mod Q),
    # small errors e in [-b_err, b_err], b = A*s + e mod Q
    # return public key (A, b) and secret key s
    s = [random.randrange(Q) for _ in range(N)]
    A = [[random.randrange(Q) for _ in range(N)] for _ in range(M)]
    e = [random.randint(-b_err, b_err) for _ in range(M)]
    b = [(sum(A[i][j] * s[j] for j in range(N)) + e[i]) % Q for i in range(M)]
    return (A, b), s

def encrypt(pk, bit):
    A, b = pk
    r = [random.randint(0, 1) for _ in range(M)]
    u = [sum(r[i] * A[i][j] for i in range(M)) % Q for j in range(N)]
    v = (sum(r[i] * b[i] for i in range(M)) + bit * (Q // 2)) % Q
    return u, v

def decrypt(sk, ct):
    u, v = ct
    d = (v - sum(u[j] * sk[j] for j in range(N))) % Q
    return 1 if Q // 4 < d < 3 * Q // 4 else 0
