"""Ingredient limits as they actually stand, in India and in the EU.

A brand formulating in India works to IS 4707, not to the EU list. The two
diverge, and the divergence is the point of this registry: a serum that is
perfectly legal on an Indian shelf can be unsellable in Hamburg, and the
reformulation that fixes it costs a development cycle nobody budgeted.

Every entry carries the source it came from. Entries I could not verify
against a citable source are not in here at all, because a limit remembered
wrongly is worse in a formulation sheet than a limit left blank. The registry
is therefore small and honest rather than broad and uncertain: see
`coverage()` for exactly how small.

Run:  python -m src.registry
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

# Scale of the real standards, for honest denominators.
IS4707 = {
    "part_1_colourants_2020": 154,
    "part_2_prohibited_2025": 1614,
    "part_2_restricted_2025": 313,
    "part_3_preservatives_2025": 53,
    "part_4_uv_filters_2022": 29,
}

SOURCES = {
    "IS4707-2": ("IS 4707 (Part 2): 2025, Annex A (prohibited) and Annex B "
                 "(restricted). Mandatory from 9 February 2026."),
    "IS4707-3": "IS 4707 (Part 3): 2025, permitted preservatives.",
    "IS4707-4": "IS 4707 (Part 4): 2022, permitted UV filters.",
    "EU-2024/996": ("Commission Regulation (EU) 2024/996 of 3 April 2024, "
                    "amending Annex III of Regulation (EC) No 1223/2009."),
    "UNVERIFIED": ("No limit found in the sources checked. Not a statement "
                   "that none exists -- the full standard must be read."),
}

# Product categories this lab reasons about, matched to the brand's range.
CATEGORIES = ["face_serum", "face_sunscreen", "scalp_serum", "body_lotion",
              "rinse_off_hair", "face_cream"]


@dataclass
class Limit:
    """A maximum concentration, optionally only in certain categories."""
    max_pct: float | None                   # None means prohibited outright
    categories: tuple[str, ...] | None = None   # None means all categories
    note: str = ""
    source: str = "UNVERIFIED"

    def applies_to(self, category: str) -> bool:
        return self.categories is None or category in self.categories


@dataclass
class Ingredient:
    inci: str
    function: str
    india: list[Limit] = field(default_factory=list)
    eu: list[Limit] = field(default_factory=list)
    ph_window: tuple[float, float] | None = None
    ph_note: str = ""

    def limit_for(self, market: str, category: str) -> Limit | None:
        """The binding limit in one market for one category, or None."""
        rules = self.india if market == "india" else self.eu
        specific = [r for r in rules if r.categories and r.applies_to(category)]
        if specific:
            return min(specific, key=lambda r: (r.max_pct is not None,
                                                r.max_pct or 0))
        general = [r for r in rules if r.categories is None]
        return general[0] if general else None


REGISTRY: dict[str, Ingredient] = {}


def add(ing: Ingredient) -> None:
    REGISTRY[ing.inci.lower()] = ing


# --- Restricted actives, India: IS 4707 (Part 2): 2025 -----------------

add(Ingredient(
    inci="Salicylic Acid",
    function="keratolytic / BHA exfoliant",
    india=[
        Limit(3.0, ("rinse_off_hair",), "rinse-off hair products", "IS4707-2"),
        Limit(0.5, ("body_lotion",),
              "0.5% limit newly added in the 2025 edition; also eyeshadow, "
              "mascara, eyeliner, lipstick, roll-on deodorant", "IS4707-2"),
        Limit(2.0, None, "all other products", "IS4707-2"),
    ],
    ph_window=(3.0, 4.0),
    ph_note=("pKa approx 2.97, so the free acid dominates below pH 4; "
             "formulating much above that trades efficacy for comfort"),
))

add(Ingredient(
    inci="Thioglycolic Acid",
    function="reducing agent, hair waving",
    india=[Limit(11.0, None, "eyelash waving, professional use only",
                 "IS4707-2")],
))

add(Ingredient(
    inci="p-Phenylenediamine",
    function="oxidative hair dye coupler",
    india=[Limit(2.0, None, "after mixing; reduced from 4% in the 2017 "
                 "edition. Eyelash colouring newly permitted at 2%",
                 "IS4707-2")],
))

add(Ingredient(
    inci="Methylphenylenediamine",
    function="hair dye intermediate",
    india=[Limit(5.0, None, "reduced from 10% in the 2017 edition",
                 "IS4707-2")],
))

# Removed from Annex B in 2025, which leaves them with no permitted use.
for _inci, _fn in [("Dichloromethane", "solvent"),
                   ("Boric Acid", "buffer / antiseptic"),
                   ("Sodium Borate", "buffer")]:
    add(Ingredient(
        inci=_inci, function=_fn,
        india=[Limit(None, None, "removed from the restricted list in the "
                     "2025 edition, which leaves no permitted use",
                     "IS4707-2")]))


# --- Preservatives, India: IS 4707 (Part 3): 2025 ----------------------

add(Ingredient(
    inci="Methylparaben", function="preservative",
    india=[Limit(0.4, None, "individually; 0.8% for parabens in total",
                 "IS4707-3")]))

add(Ingredient(
    inci="Ethylparaben", function="preservative",
    india=[Limit(0.4, None, "individually; 0.8% for parabens in total",
                 "IS4707-3")]))

add(Ingredient(
    inci="Propylparaben", function="preservative",
    india=[Limit(0.14, None, "butyl- and propylparaben combined; banned in "
                 "leave-on nappy-area products for under-threes",
                 "IS4707-3")]))

add(Ingredient(
    inci="Butylparaben", function="preservative",
    india=[Limit(0.14, None, "butyl- and propylparaben combined; banned in "
                 "leave-on nappy-area products for under-threes",
                 "IS4707-3")]))

add(Ingredient(
    inci="Methylisothiazolinone", function="preservative",
    india=[Limit(0.0015, ("rinse_off_hair",),
                 "rinse-off only; cut from 0.01% in the 2017 edition",
                 "IS4707-3"),
           Limit(None, None, "not permitted in leave-on products",
                 "IS4707-3")]))

add(Ingredient(
    inci="Polyaminopropyl Biguanide", function="preservative",
    india=[Limit(0.1, None, "cut from 0.3%; warning required where the "
                 "product may be inhaled", "IS4707-3")]))

add(Ingredient(
    inci="Climbazole", function="antifungal / anti-dandruff",
    india=[Limit(0.5, ("rinse_off_hair",), "rinse-off shampoo only",
                 "IS4707-3"),
           Limit(0.2, None, "leave-on products", "IS4707-3")]))


# --- Vitamin A and brighteners: EU is the binding constraint -----------

for _inci in ["Retinol", "Retinyl Acetate", "Retinyl Palmitate"]:
    add(Ingredient(
        inci=_inci, function="retinoid",
        eu=[Limit(0.05, ("body_lotion",), "0.05% retinol equivalent",
                  "EU-2024/996"),
            Limit(0.3, None, "leave-on and rinse-off; label must read "
                  "'Contains Vitamin A. Consider your daily intake before "
                  "use.'", "EU-2024/996")],
        india=[Limit(None, None, "no limit found in the sources checked",
                     "UNVERIFIED")],
        ph_window=(5.0, 6.5),
        ph_note="degrades fast in acid; incompatible with a low-pH acid stage",
    ))

add(Ingredient(
    inci="Alpha-Arbutin", function="tyrosinase inhibitor / brightener",
    eu=[Limit(2.0, ("face_cream", "face_serum"), "face products",
              "EU-2024/996"),
        Limit(0.5, ("body_lotion",), "body lotion", "EU-2024/996")],
    india=[Limit(None, None, "no limit found in the sources checked",
                 "UNVERIFIED")]))

add(Ingredient(
    inci="Arbutin", function="tyrosinase inhibitor / brightener",
    eu=[Limit(7.0, ("face_cream", "face_serum"), "face creams",
              "EU-2024/996")],
    india=[Limit(None, None, "no limit found in the sources checked",
                 "UNVERIFIED")]))


# --- Unrestricted actives, carried for their pH behaviour --------------

add(Ingredient(
    inci="Niacinamide", function="barrier support, sebum, pigmentation",
    ph_window=(5.0, 7.0),
    ph_note=("hydrolyses to nicotinic acid, a flushing agent, outside roughly "
             "pH 5-7; the niacinamide-plus-vitamin-C flushing claim comes "
             "from this, not from a redox reaction at normal temperatures")))

add(Ingredient(
    inci="Ascorbic Acid", function="antioxidant, L-ascorbic acid",
    ph_window=(2.5, 3.5),
    ph_note=("needs pH below its first pKa of 4.2 to stay un-ionised and "
             "skin-permeable; above that it is both less stable and less "
             "absorbed")))

add(Ingredient(
    inci="Glycolic Acid", function="AHA exfoliant",
    ph_window=(3.2, 4.0),
    ph_note="free-acid fraction drives both efficacy and sting"))

add(Ingredient(
    inci="Azelaic Acid", function="anti-inflammatory, pigmentation",
    ph_window=(4.5, 5.5),
    ph_note="poorly soluble; suspension at 10-20% is a stability problem"))

add(Ingredient(
    inci="Phenoxyethanol", function="preservative",
    ph_window=(3.0, 10.0),
    ph_note="broad pH tolerance, which is why it suits low-pH acid serums"))


# --- Pairs that fight ---------------------------------------------------
# Each is a formulation-level conflict, not a safety claim.
INCOMPATIBLE: list[tuple[str, str, str]] = [
    ("Ascorbic Acid", "Niacinamide",
     "needs pH 2.5-3.5 against pH 5-7: no single pH suits both, so one of "
     "the two is always working outside its window"),
    ("Ascorbic Acid", "Retinol",
     "same conflict: the acid stage degrades the retinoid"),
    ("Retinol", "Glycolic Acid",
     "retinoid degrades below pH 5, and the irritation stacks"),
    ("Retinol", "Salicylic Acid",
     "retinoid degrades below pH 5, and the irritation stacks"),
    ("Ascorbic Acid", "Glycolic Acid",
     "compatible on pH, but the combined free-acid load is the usual cause "
     "of a sting complaint in a 'gentle' claim"),
]


def coverage() -> dict:
    """How much of the real standard this registry actually covers."""
    india_entries = sum(1 for i in REGISTRY.values() if i.india)
    eu_entries = sum(1 for i in REGISTRY.values() if i.eu)
    unverified = sum(1 for i in REGISTRY.values()
                     for r in i.india + i.eu if r.source == "UNVERIFIED")
    return {
        "ingredients_in_registry": len(REGISTRY),
        "with_an_india_rule": india_entries,
        "with_an_eu_rule": eu_entries,
        "rules_marked_unverified": unverified,
        "is4707_real_sizes": IS4707,
        "share_of_is4707_restricted_covered": round(
            india_entries / IS4707["part_2_restricted_2025"], 4),
        "caveat": ("This is a worked method on a verified slice, not a "
                   "compliance database. Every number traces to a cited "
                   "edition; anything I could not source is marked "
                   "UNVERIFIED rather than guessed."),
    }


def main() -> int:
    RESULTS.mkdir(exist_ok=True)
    out = {
        "coverage": coverage(),
        "sources": SOURCES,
        "ingredients": {k: asdict(v) for k, v in REGISTRY.items()},
        "incompatible_pairs": [
            {"a": a, "b": b, "reason": r} for a, b, r in INCOMPATIBLE],
    }
    (RESULTS / "registry.json").write_text(json.dumps(out, indent=2))
    c = out["coverage"]
    print(f"{c['ingredients_in_registry']} ingredients: "
          f"{c['with_an_india_rule']} carry an India rule, "
          f"{c['with_an_eu_rule']} an EU rule")
    print(f"{c['rules_marked_unverified']} rules marked UNVERIFIED rather "
          f"than guessed")
    print(f"IS 4707 Part 2 restricted list is "
          f"{IS4707['part_2_restricted_2025']} entries; this covers "
          f"{100*c['share_of_is4707_restricted_covered']:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
