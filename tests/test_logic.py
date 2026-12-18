"""Pure-logic tests: extract helpers from the contract without GenVM."""
import pathlib

src = pathlib.Path(__file__).parent.parent.joinpath("fact_oracle.py").read_text()
helpers = src[src.index("MAX_TEXT"):src.index("class FactClaimOracle")]
ns = {}
exec("import json\n" + helpers, ns)
_normalize, _equivalent, _bond_split = ns["_normalize"], ns["_equivalent"], ns["_bond_split"]


def test_outcome_bps_consistency():
    assert _normalize({"outcome": "supported", "support_bps": 100})["support_bps"] == 6000
    assert _normalize({"outcome": "refuted", "support_bps": 9900})["support_bps"] == 4000
    assert _normalize({"outcome": "unproven", "support_bps": 9900})["support_bps"] == 6000
    assert _normalize({"outcome": "supported", "support_bps": 8500})["support_bps"] == 9000


def test_garbage_defaults_to_unproven():
    assert _normalize("not json")["outcome"] == "unproven"
    assert _normalize({"outcome": "banana"})["outcome"] == "unproven"
    assert _normalize(None)["confidence"] == 0


def test_equivalence_tolerance_and_bands():
    a = _normalize({"outcome": "supported", "support_bps": 8000, "confidence": 85})
    b = _normalize({"outcome": "supported", "support_bps": 8900, "confidence": 99})
    c = _normalize({"outcome": "supported", "support_bps": 6500, "confidence": 85})
    d = _normalize({"outcome": "unproven", "support_bps": 5000, "confidence": 85})
    e = _normalize({"outcome": "supported", "support_bps": 8200, "confidence": 60})
    assert not _equivalent(a, b) and not _equivalent(a, c)
    assert not _equivalent(a, d) and not _equivalent(a, e)
    f = _normalize({"outcome": "supported", "support_bps": 8100, "confidence": 99})
    assert _equivalent(a, f)  # same normalized bucket + band


def test_bond_splits():
    assert _bond_split("supported", 100, 50) == (150, 0)
    assert _bond_split("refuted", 100, 50) == (0, 150)
    assert _bond_split("unproven", 100, 50) == (100, 50)
    assert _bond_split("unproven", 100, 0) == (100, 0)
    assert _bond_split("refuted", 100, 0) == (100, 0)  # unchallenged refuted: claimant refund


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
