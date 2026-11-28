"""What changes in the bottle, and what you put on the protocol to catch it.

Stability testing fails in a predictable way: a protocol is written around
the chemical assay, the product passes, and it is returned anyway because the
gel went thin or the emulsion creamed. Chemical and physical failure are
separate axes, and a protocol that only watches one of them is half a
protocol.

The conditions here follow the usual industry shape -- an accelerated arm, a
real-time arm, a cold arm and freeze-thaw cycling. The accelerated-to-shelf
conversions are rules of thumb and are labelled as such: the Arrhenius
doubling-per-10K is an approximation that holds while one mechanism dominates
and stops holding the moment a second one takes over, which is exactly when
anybody cares.

Run:  python -m src.stability
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path

from .dossier import DOSSIERS

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


@dataclass
class Condition:
    name: str
    temperature_c: float
    humidity_rh: str
    timepoints_weeks: tuple[int, ...]
    catches: str


CONDITIONS = [
    Condition("accelerated", 40, "75% RH", (2, 4, 8, 12),
              "chemical degradation and most emulsion instability, fast"),
    Condition("intermediate", 30, "65% RH", (4, 12, 26),
              "the arm that matters for an Indian supply chain, where 30 C "
              "is ambient for much of the year"),
    Condition("real-time", 25, "60% RH", (12, 26, 52, 78),
              "the only arm that supports a shelf-life claim"),
    Condition("cold", 4, "ambient", (4, 12),
              "recrystallisation and thickener collapse, which heat hides"),
    Condition("photostability", 25, "ICH Q1B light exposure", (1,),
              "photodegradation; run a wrapped control alongside or the "
              "result means nothing"),
]

FREEZE_THAW = {
    "cycles": 3,
    "profile": "-10 C for 24 h, then 25 C for 24 h",
    "catches": "emulsion coalescence and polymer syneresis that a steady "
               "40 C hold will not reproduce",
}

# What to measure, split by the axis it sits on.
CHEMICAL = [
    ("active assay", "HPLC where available, titrimetry where not",
     "the headline number, and the one that passes while the product fails"),
    ("pH", "calibrated meter, 25 C, stated",
     "drifts before anything else does; a 0.3 unit move on a salicylic "
     "serum changes how much free acid is present"),
    ("preservative efficacy", "challenge test, USP <51> style, at time zero "
     "and at the end", "a preservative system can be consumed by the "
     "formula rather than by organisms"),
    ("peroxide value", "where there is an oil phase",
     "rancidity arrives as odour long after the number moves"),
]

PHYSICAL = [
    ("appearance and colour", "against a retained time-zero sample, not "
     "from memory", "browning on an ascorbic acid formula is the assay "
     "telling you early"),
    ("viscosity", "same spindle, same speed, same temperature",
     "carbomer gels thin out with electrolyte and with time"),
    ("phase separation", "visual, plus centrifugation at time zero",
     "creaming is reversible, coalescence is not"),
    ("odour", "panel, blind against the retain",
     "the first complaint a consumer actually makes"),
]


def arrhenius_months(weeks_at_40c: float, shelf_temp_c: float = 25.0,
                     factor_per_10k: float = 2.0) -> float:
    """Rule of thumb only. Rate roughly doubles per 10 K, so time at 25 C is
    time at 40 C multiplied by 2^1.5. Valid only while one mechanism
    dominates; it stops being valid precisely when a second one appears."""
    acceleration = factor_per_10k ** ((40.0 - shelf_temp_c) / 10.0)
    return round(weeks_at_40c * acceleration / 4.345, 1)


def protocol(name: str, actives: dict[str, float], ph: float | None,
             has_oil_phase: bool = False) -> dict:
    """A study protocol shaped by what is actually in the formula."""
    watch, why = [], []
    for inci in actives:
        d = DOSSIERS.get(inci.lower())
        if d is None:
            continue
        for r in d.routes:
            watch.append(f"{d.inci}: {r.name}")
            if r.visible_as:
                why.append(f"{d.inci} {r.name} shows as {r.visible_as}")

    tests = [t for t in CHEMICAL
             if t[0] != "peroxide value" or has_oil_phase]
    return {
        "formula": name,
        "conditions": [asdict(c) for c in CONDITIONS],
        "freeze_thaw": FREEZE_THAW,
        "chemical_tests": [{"test": a, "method": b, "note": c}
                           for a, b, c in tests],
        "physical_tests": [{"test": a, "method": b, "note": c}
                           for a, b, c in PHYSICAL],
        "degradation_routes_to_watch": watch,
        "what_failure_looks_like": why,
        "rule_of_thumb": {
            "12_weeks_at_40c_approximates_months_at_25c":
                arrhenius_months(12),
            "caveat": ("Arrhenius doubling per 10 K. An approximation that "
                       "holds while one mechanism dominates, and fails when "
                       "a second one takes over -- which is the case that "
                       "matters. Real-time data is what supports a claim."),
        },
    }


def main() -> int:
    RESULTS.mkdir(exist_ok=True)
    p = protocol("Vitamin C serum, 15%",
                 {"Ascorbic Acid": 15.0, "Niacinamide": 4.0}, ph=3.2)
    (RESULTS / "stability_protocol.json").write_text(json.dumps(p, indent=2))

    print("Conditions")
    for c in CONDITIONS:
        wk = ", ".join(f"w{w}" for w in c.timepoints_weeks)
        print(f"  {c.name:16} {c.temperature_c:>5}C  {c.humidity_rh:<22} {wk}")
    print(f"  freeze-thaw      {FREEZE_THAW['cycles']} cycles, "
          f"{FREEZE_THAW['profile']}")

    print(f"\nChemical tests: {len(p['chemical_tests'])}   "
          f"Physical tests: {len(p['physical_tests'])}")
    print("\nRoutes to watch for this formula:")
    for w in p["degradation_routes_to_watch"]:
        print(f"  - {w}")
    print(f"\n12 weeks at 40 C approximates about "
          f"{p['rule_of_thumb']['12_weeks_at_40c_approximates_months_at_25c']} "
          f"months at 25 C -- rule of thumb, not a claim.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
