"""Each rule stated on a formula small enough to check by hand.

The registry is data and can be corrected as the standards move. These tests
are about the logic that reads it, which is where the mistakes that matter
live: treating silence as prohibition, missing a cap that applies to a group
rather than an ingredient, or letting a category-specific limit be overridden
by a general one.
"""

from __future__ import annotations

import pytest

from src.check import Formula, check, verdict
from src.registry import REGISTRY, coverage


def f(**kw) -> Formula:
    base = dict(name="t", category="face_serum", ph=5.0, actives={})
    base.update(kw)
    return Formula(**base)


def kinds(findings, kind):
    return [x for x in findings if x.kind == kind]


# --- the bug that mattered ---------------------------------------------

def test_an_unsourced_limit_is_never_reported_as_prohibited():
    """Not finding a limit is not the same as there being none. Reporting it
    as prohibited blocked three compliant formulas before this was fixed."""
    out = check(f(actives={"Retinol": 0.5}), "india")
    assert kinds(out, "blocked") == []
    assert len(kinds(out, "unchecked")) == 1


def test_an_unsourced_limit_still_leaves_the_formula_sellable():
    v = verdict(f(actives={"Alpha-Arbutin": 2.0}))
    assert v["sellable_in_india"] is True
    assert v["unchecked"]


# --- category-specific limits ------------------------------------------

def test_salicylic_acid_takes_the_body_lotion_limit_not_the_general_one():
    """2.0% is fine on the face and fails in a body lotion. The 0.5% body
    limit was added in the 2025 edition, so a carried-over formula fails."""
    assert not kinds(check(f(actives={"Salicylic Acid": 1.0}), "india"), "blocked")
    out = check(f(category="body_lotion", actives={"Salicylic Acid": 1.0}),
                "india")
    assert len(kinds(out, "blocked")) == 1


def test_salicylic_acid_is_most_permissive_in_rinse_off():
    out = check(f(category="rinse_off_hair", actives={"Salicylic Acid": 2.8}),
                "india")
    assert kinds(out, "blocked") == []


def test_climbazole_leave_on_is_stricter_than_rinse_off():
    """0.4% passes in a shampoo and fails in a leave-on scalp serum."""
    assert not kinds(
        check(f(category="rinse_off_hair", actives={"Climbazole": 0.4}),
              "india"), "blocked")
    assert kinds(
        check(f(category="scalp_serum", actives={"Climbazole": 0.4}),
              "india"), "blocked")


def test_mit_is_blocked_outright_in_a_leave_on_product():
    out = check(f(actives={"Methylisothiazolinone": 0.0005}), "india")
    assert len(kinds(out, "blocked")) == 1


# --- group caps ---------------------------------------------------------

def test_parabens_can_each_pass_and_the_group_still_fail():
    """0.4 + 0.3 + 0.1 + 0.1: every single value is legal, the total is not."""
    out = check(f(actives={"Methylparaben": 0.4, "Ethylparaben": 0.3,
                           "Propylparaben": 0.1, "Butylparaben": 0.1}),
                "india")
    msgs = " ".join(x.detail for x in kinds(out, "blocked"))
    assert "0.8% total-paraben" in msgs


def test_the_butyl_propyl_pair_has_its_own_lower_cap():
    """0.2% total is well under the 0.8% group cap and still fails."""
    out = check(f(actives={"Propylparaben": 0.1, "Butylparaben": 0.1}),
                "india")
    assert len(kinds(out, "blocked")) == 1
    assert "0.14%" in kinds(out, "blocked")[0].detail


# --- the EU side ---------------------------------------------------------

def test_retinol_over_the_eu_cap_blocks_export_but_not_home_sale():
    v = verdict(f(actives={"Retinol": 0.5}))
    assert v["sellable_in_india"] is True
    assert v["sellable_in_eu"] is False


def test_retinol_under_the_eu_cap_passes_both():
    v = verdict(f(actives={"Retinol": 0.3}))
    assert v["sellable_in_eu"] is True


def test_the_eu_body_lotion_retinol_limit_is_stricter_than_leave_on():
    assert kinds(check(f(category="body_lotion", actives={"Retinol": 0.2}),
                       "eu"), "blocked")


# --- formulation findings, which are not legal findings -----------------

def test_a_ph_conflict_does_not_make_a_formula_unsellable():
    v = verdict(f(ph=3.2, actives={"Niacinamide": 4.0}))
    assert v["sellable_in_india"] and v["sellable_in_eu"]
    assert v["formulation_findings"]


def test_an_incompatible_pair_is_reported_once_not_per_market():
    v = verdict(f(ph=3.2, actives={"Ascorbic Acid": 15.0,
                                   "Niacinamide": 4.0}))
    pairs = [x for x in v["formulation_findings"] if x.startswith("[pair]")]
    assert len(pairs) == 1


def test_an_ingredient_outside_the_registry_is_flagged_not_passed():
    out = check(f(actives={"Bakuchiol": 1.0}), "india")
    assert len(kinds(out, "unknown")) == 1


# --- honesty about scope -------------------------------------------------

def test_coverage_is_reported_against_the_real_standard_size():
    c = coverage()
    assert c["is4707_real_sizes"]["part_2_restricted_2025"] == 313
    assert 0 < c["share_of_is4707_restricted_covered"] < 0.2


def test_every_registry_rule_carries_a_source():
    for ing in REGISTRY.values():
        for rule in ing.india + ing.eu:
            assert rule.source, f"{ing.inci} has a rule with no source"


# --- dossiers and stability --------------------------------------------

def test_every_dossier_has_a_mechanism_and_at_least_one_route():
    from src.dossier import DOSSIERS
    for d in DOSSIERS.values():
        assert d.mechanism and d.routes, f"{d.inci} is incomplete"


def test_every_degradation_route_names_a_counter():
    """A route with no counter is a complaint, not a dossier."""
    from src.dossier import DOSSIERS
    for d in DOSSIERS.values():
        for r in d.routes:
            assert r.counters, f"{d.inci}/{r.name} has no counter"


def test_a_protected_formula_scores_lower_than_a_bare_one():
    from src.dossier import risk
    bare = risk({"Ascorbic Acid": 15.0}, ph=3.0,
                protections=(), packaging="clear glass dropper")
    armed = risk({"Ascorbic Acid": 15.0}, ph=3.0,
                 protections=("Disodium EDTA", "Tocopherol"),
                 packaging="opaque airless pump")
    assert sum(x["score"] for x in armed) < sum(x["score"] for x in bare)


def test_oxidation_risk_names_what_is_missing():
    from src.dossier import risk
    out = risk({"Ascorbic Acid": 15.0}, ph=3.0)
    ox = [x for x in out if x["route"] == "oxidation"][0]
    assert "no chelator" in ox["missing"]
    assert any("chelator" in c for c in ox["counters"])


def test_a_stable_derivative_exists_for_each_unstable_active():
    """The point of the forms list: there is always a trade to offer."""
    from src.dossier import DOSSIERS
    for inci in ("ascorbic acid", "retinol"):
        d = DOSSIERS[inci]
        assert any(f.stability in ("good", "moderate") for f in d.forms)
        assert any(f.stability == "poor" for f in d.forms)


def test_the_protocol_covers_both_chemical_and_physical_failure():
    """A protocol that only watches the assay is half a protocol."""
    from src.stability import protocol
    p = protocol("t", {"Ascorbic Acid": 15.0}, ph=3.0)
    assert p["chemical_tests"] and p["physical_tests"]


def test_peroxide_value_is_only_tested_where_there_is_an_oil_phase():
    from src.stability import protocol
    names = lambda p: {t["test"] for t in p["chemical_tests"]}
    assert "peroxide value" not in names(
        protocol("t", {"Niacinamide": 4.0}, ph=5.5))
    assert "peroxide value" in names(
        protocol("t", {"Niacinamide": 4.0}, ph=5.5, has_oil_phase=True))


def test_the_protocol_includes_a_real_time_arm():
    """Accelerated data cannot support a shelf-life claim on its own."""
    from src.stability import protocol
    p = protocol("t", {"Ascorbic Acid": 15.0}, ph=3.0)
    assert any(c["name"] == "real-time" for c in p["conditions"])


def test_arrhenius_is_monotonic_and_labelled_a_rule_of_thumb():
    from src.stability import arrhenius_months, protocol
    assert arrhenius_months(12) > arrhenius_months(6) > 0
    p = protocol("t", {"Niacinamide": 4.0}, ph=5.5)
    assert "caveat" in p["rule_of_thumb"]
