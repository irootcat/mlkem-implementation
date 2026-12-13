import random
from poly import Q, N, ntt, ntt_inv, multiply_ntts, schoolbook_mul

def rand_poly():
    return [random.randrange(Q) for _ in range(N)]

def test_inverse_undoes_ntt():
    for _ in range(100):
        f = rand_poly()
        assert ntt_inv(ntt(f)) == f

def test_ntt_multiply_matches_schoolbook():
    for _ in range(20):
        f, g = rand_poly(), rand_poly()
        assert ntt_inv(multiply_ntts(ntt(f), ntt(g))) == schoolbook_mul(f, g)
        