import random
from toy_lwe import keygen, encrypt, decrypt

def test_round_trip():
    pk, sk = keygen()
    for _ in range(100):
        bit = random.randint(0, 1)
        assert decrypt(sk, encrypt(pk, bit)) == bit
        