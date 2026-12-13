import json
from pathlib import Path
from mlkem import PARAMS, keygen_internal, encaps_internal, decaps_internal

VEC = Path(__file__).parent.parent / "vectors"

def load(name):
    return json.loads((VEC / name).read_text())["testGroups"]

def test_acvp_keygen():
    for g in load("keygen.json"):
        p = PARAMS[g["parameterSet"]]
        for t in g["tests"]:
            ek, dk = keygen_internal(bytes.fromhex(t["d"]), bytes.fromhex(t["z"]), p)
            assert ek.hex().upper() == t["ek"].upper(), t["tcId"]
            assert dk.hex().upper() == t["dk"].upper(), t["tcId"]

def test_acvp_encaps():
    for g in load("encapdecap.json"):
        if g["function"] != "encapsulation":
            continue
        p = PARAMS[g["parameterSet"]]
        for t in g["tests"]:
            K, c = encaps_internal(bytes.fromhex(t["ek"]), bytes.fromhex(t["m"]), p)
            assert c.hex().upper() == t["c"].upper(), t["tcId"]
            assert K.hex().upper() == t["k"].upper(), t["tcId"]

def test_acvp_decaps():
    for g in load("encapdecap.json"):
        if g["function"] != "decapsulation":
            continue
        p = PARAMS[g["parameterSet"]]
        for t in g["tests"]:
            K = decaps_internal(bytes.fromhex(t["dk"]), bytes.fromhex(t["c"]), p)
            assert K.hex().upper() == t["k"].upper(), t["tcId"]
            