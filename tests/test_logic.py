#
# test_logic.py - Lab 4 tests for forward chaining, the validator, and the rule base
#
import json
import random

import pytest

import validate as validator
from logic import forward_chain, explain
from report_rules import CLAUSES
from validate import validate, to_facts


def load(path="data/reports.jsonl"):
    with open(path) as f:
        return {r["id"]: r for r in map(json.loads, f)}


REPORTS = load()


def test_chain_derives_transitively():
    known, _ = forward_chain({"a"}, [(frozenset({"a"}), "b"), (frozenset({"b"}), "c")])
    assert known == {"a", "b", "c"}


def test_cycle_terminates():
    # a -> b and b -> a. if the loop kept re-deriving known symbols this would hang
    known, _ = forward_chain({"a"}, [(frozenset({"a"}), "b"), (frozenset({"b"}), "a")])
    assert known == {"a", "b"}


def test_clause_order_irrelevant():
    facts = to_facts(REPORTS["r9"])
    expected, _ = forward_chain(facts, CLAUSES)
    for seed in range(20):
        shuffled = CLAUSES[:]
        random.Random(seed).shuffle(shuffled)
        got, _ = forward_chain(facts, shuffled)
        assert got == expected


@pytest.mark.parametrize("rid", ["r1", "r3", "r5", "r7"])
def test_valid_reports_accepted(rid):
    ok, reasons, _ = validate(REPORTS[rid])
    assert ok and reasons == []


@pytest.mark.parametrize("rid,reason", [
    ("r2", "invalid:structural_risk_marked_minor"),
    ("r4", "invalid:rot_on_inorganic"),
    ("r6", "invalid:corrosion_on_organic"),
    ("r8", "invalid:none_but_damaged"),
    ("r12", "invalid:insects_on_inorganic"),
    ("r13", "invalid:tarnish_on_nonmetal"),
])
def test_each_rule_fires_alone(rid, reason):
    ok, reasons, _ = validate(REPORTS[rid])
    assert not ok and reasons == [reason]


def test_multiple_violations_all_reported():
    ok, reasons, proofs = validate(REPORTS["r9"])
    assert not ok
    assert reasons == ["invalid:rot_on_inorganic", "invalid:structural_risk_marked_minor"]
    assert set(proofs) == set(reasons)


@pytest.mark.parametrize("rid,frag", [("r10", "missing field"), ("r11", "unknown material")])
def test_schema_errors_are_not_logic_errors(rid, frag):
    ok, reasons, proofs = validate(REPORTS[rid])
    assert not ok and reasons[0].startswith("schema:") and frag in reasons[0] and proofs == {}


def test_proofs_bottom_out_in_given_facts():
    _, _, proofs = validate(REPORTS["r2"])
    lines = proofs["invalid:structural_risk_marked_minor"]
    leaves = [line for line in lines if "because" not in line]
    assert leaves
    assert all("(given)" in leaf for leaf in leaves)


def test_deleting_a_rule_is_caught():
    original = validator.CLAUSES
    try:
        validator.CLAUSES = [c for c in original if c[1] != "invalid:rot_on_inorganic"]
        assert len(validator.CLAUSES) == len(original) - 1
        ok, reasons, _ = validate(REPORTS["r4"])
        assert ok and reasons == []           # r4 (rot on stone) now slips through
    finally:
        validator.CLAUSES = original
    ok, reasons, _ = validate(REPORTS["r4"])
    assert not ok and reasons == ["invalid:rot_on_inorganic"]


# Part E: my two rules, each with a near miss that must still be accepted

def test_insects_rule_fires_on_stone():
    ok, reasons, proofs = validate(REPORTS["r12"])
    assert not ok and reasons == ["invalid:insects_on_inorganic"]
    assert "    material_stone  (given)" in proofs["invalid:insects_on_inorganic"]


def test_insects_on_wood_is_fine():
    near_miss = {"id": "nm1", "material": "wood", "damage": ["insects"], "severity": "minor"}
    assert validate(near_miss) == (True, [], {})


def test_tarnish_rule_fires_on_textile():
    ok, reasons, _ = validate(REPORTS["r13"])
    assert not ok and reasons == ["invalid:tarnish_on_nonmetal"]


def test_tarnish_on_metal_is_fine():
    near_miss = {"id": "nm2", "material": "metal", "damage": ["tarnish"], "severity": "minor"}
    assert validate(near_miss) == (True, [], {})
