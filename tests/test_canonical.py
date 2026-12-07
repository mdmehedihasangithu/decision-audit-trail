import hashlib
import math

import pytest

from decision_audit_trail import canonical


def test_canonical_json_sorts_keys_without_spaces():
    assert canonical.canonical_json({"b": 1, "a": 2}) == '{"a":2,"b":1}'


def test_canonical_json_nested_and_unicode():
    obj = {"z": [1, 2.5, None], "a": {"y": True, "x": "é"}}
    assert canonical.canonical_json(obj) == '{"a":{"x":"é","y":true},"z":[1,2.5,null]}'


def test_canonical_json_ignores_insertion_order():
    one = {"decision": "approve", "score": 0.25, "explanation": {"f2": -0.1, "f1": 0.3}}
    two = {"explanation": {"f1": 0.3, "f2": -0.1}, "score": 0.25, "decision": "approve"}
    assert canonical.canonical_json(one) == canonical.canonical_json(two)


def test_canonical_json_rejects_nan():
    with pytest.raises(ValueError):
        canonical.canonical_json({"score": math.nan})


def test_canonical_json_rejects_non_json_types():
    with pytest.raises(TypeError):
        canonical.canonical_json({"tags": {"a", "b"}})


def test_sha256_known_vectors():
    # Standard SHA-256 test vectors.
    assert canonical.sha256_hex("abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    assert canonical.sha256_hex("") == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")


def _entry():
    return {"index": 0, "prev_hash": canonical.GENESIS_HASH, "record_type": "decision",
            "record": {"b": 2, "a": 1}}


def test_entry_hash_matches_specification():
    text = ('{"index":0,"prev_hash":"' + "0" * 64
            + '","record":{"a":1,"b":2},"record_type":"decision"}')
    expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert canonical.entry_hash(_entry()) == expected


def test_entry_hash_is_deterministic_across_key_order():
    a = _entry()
    b = {"record": {"a": 1, "b": 2}, "record_type": "decision",
         "prev_hash": canonical.GENESIS_HASH, "index": 0}
    assert canonical.entry_hash(a) == canonical.entry_hash(b)


def test_entry_hash_ignores_stored_hash_and_does_not_mutate():
    e = _entry()
    h = canonical.entry_hash(e)
    e_with_hash = dict(e, hash=h)
    assert canonical.entry_hash(e_with_hash) == h
    assert e_with_hash["hash"] == h


def test_entry_hash_changes_when_anything_changes():
    base = canonical.entry_hash(_entry())
    edited = _entry()
    edited["record"]["a"] = 999
    extra = dict(_entry(), note="inserted")
    assert canonical.entry_hash(edited) != base
    assert canonical.entry_hash(extra) != base
