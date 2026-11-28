"""Raw-material dossiers: what an active does, and what kills it.

A limit says whether an ingredient may be used. It says nothing about whether
it will still be there in nine months. That second question is most of the
formulation work, and it is where the choice between L-ascorbic acid and
ethyl ascorbic acid, or between retinol and hydroxypinacolone retinoate, is
actually made -- not on efficacy alone, but on what the molecule survives.

Each dossier carries the mechanism, the forms you can actually buy, the
degradation routes, and the stabilisation levers that counter each route.
`risk()` scores a formula against those routes, so the output is a ranked
list of what to fix rather than a page of chemistry.

Run:  python -m src.dossier
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


@dataclass
class Form:
    inci: str
    note: str
    stability: str          # poor | moderate | good
    needs_conversion: bool = False


@dataclass
class Route:
    """One way the molecule is lost."""
    name: str
    trigger: str
    counters: tuple[str, ...]
    visible_as: str = ""


@dataclass
class Dossier:
    inci: str
    does: str
    mechanism: str
    typical_pct: tuple[float, float]
    ph_window: tuple[float, float]
    forms: list[Form] = field(default_factory=list)
    routes: list[Route] = field(default_factory=list)
    formulator_note: str = ""


DOSSIERS: dict[str, Dossier] = {}


def add(d: Dossier) -> None:
    DOSSIERS[d.inci.lower()] = d


add(Dossier(
    inci="Ascorbic Acid",
    does="antioxidant, pigmentation, collagen support",
    mechanism=(
        "donates electrons to quench reactive oxygen species, and is a "
        "cofactor for the prolyl and lysyl hydroxylases that crosslink "
        "collagen. Also interferes with tyrosinase. The same electron-donating "
        "chemistry that makes it useful is what makes it unstable: it is a "
        "reducing agent sitting in an oxidising environment."),
    typical_pct=(5.0, 20.0),
    ph_window=(2.5, 3.5),
    forms=[
        Form("Ascorbic Acid", "L-AA, the form with the human efficacy data "
             "behind it, and the least stable", "poor"),
        Form("3-O-Ethyl Ascorbic Acid", "ether at C3 blocks the oxidation "
             "site; stable near neutral pH, converts in skin", "good", True),
        Form("Sodium Ascorbyl Phosphate", "phosphate ester, stable at pH 6-7, "
             "needs phosphatase cleavage in skin", "good", True),
        Form("Ascorbyl Tetraisopalmitate", "oil-soluble, for anhydrous and "
             "emulsion systems", "good", True),
    ],
    routes=[
        Route("oxidation",
              "dissolved oxygen, and metal ions catalyse it hard",
              ("chelator (disodium EDTA, phytic acid) to sequester Cu and Fe",
               "antioxidant partner: tocopherol plus ferulic acid is the "
               "classic pairing, and ferulic also drops the pH",
               "airless or single-dose packaging; headspace is the enemy",
               "nitrogen sparge on the water phase"),
              "yellow to brown discolouration, then loss of assay"),
        Route("hydrolysis above its pKa",
              "pH above about 3.5, where the ascorbate anion dominates",
              ("hold pH 2.5-3.5", "use a derivative if the base must sit near "
               "neutral, which is the usual reason a formula goes to EAA"),
              "assay drop with no colour change at first"),
        Route("photodegradation", "UV and visible light",
              ("opaque or amber primary pack", "avoid clear droppers"),
              "faster browning in a window-tested sample"),
    ],
    formulator_note=(
        "A 15% L-AA serum is a stability project, not a formulation. Most "
        "briefs that say 'vitamin C' are better served by a derivative, and "
        "the honest trade is proven efficacy against shelf life."),
))

add(Dossier(
    inci="Retinol",
    does="photoageing, texture, acne",
    mechanism=(
        "a prodrug. Retinol oxidises to retinaldehyde, then to retinoic acid, "
        "which is what binds the nuclear retinoic acid receptors. Each "
        "conversion step loses material, which is why potency and irritation "
        "both climb as you move along that chain."),
    typical_pct=(0.1, 1.0),
    ph_window=(5.0, 6.5),
    forms=[
        Form("Retinyl Palmitate", "ester, two conversions away, weakest",
             "good", True),
        Form("Retinol", "one step from retinaldehyde, the industry default",
             "poor", True),
        Form("Retinal", "retinaldehyde, one step from the acid, faster acting",
             "poor", True),
        Form("Hydroxypinacolone Retinoate", "an ester of retinoic acid that "
             "binds the receptor without conversion", "moderate", False),
    ],
    routes=[
        Route("photodegradation and isomerisation",
              "UV and visible light acting on the conjugated polyene chain",
              ("opaque airless packaging, always",
               "encapsulation: polymer, liposomal or cyclodextrin",
               "antioxidant in the oil phase, BHT or tocopherol"),
              "loss of potency with no visible change, which is the problem"),
        Route("oxidation", "oxygen across the same polyene chain",
              ("airless pump rather than a jar",
               "antioxidant package", "nitrogen headspace on fill"),
              "yellowing and a characteristic rancid note"),
        Route("acid degradation", "pH below about 5",
              ("hold pH 5-6.5",
               "never co-formulate with a free-acid exfoliant: the acid stage "
               "destroys the retinoid and the irritation stacks"),
              "assay loss within weeks"),
    ],
    formulator_note=(
        "EU 2024/996 caps retinol at 0.3% leave-on. A brand shipping 0.5% in "
        "India has a formula it cannot export without reopening the brief, "
        "and encapsulated systems are how most people buy back the stability "
        "they lose at lower concentrations."),
))

add(Dossier(
    inci="Niacinamide",
    does="barrier, sebum, pigmentation, redness",
    mechanism=(
        "precursor to NAD+ and NADP+, so it feeds the cofactor pool that "
        "ceramide synthesis runs on; separately it blocks melanosome transfer "
        "from melanocytes to keratinocytes, which is why it lightens without "
        "inhibiting tyrosinase."),
    typical_pct=(2.0, 10.0),
    ph_window=(5.0, 7.0),
    forms=[Form("Niacinamide", "one form, water soluble, cheap, robust",
                "good")],
    routes=[
        Route("hydrolysis to nicotinic acid",
              "pH outside roughly 5-7, accelerated by heat",
              ("hold pH 5-7",
               "do not park it in a pH 3 acid serum and call the flushing an "
               "interaction with vitamin C"),
              "transient flushing on application; nicotinic acid is a "
              "vasodilator"),
    ],
    formulator_note=(
        "The most forgiving active in common use, which is why it ends up in "
        "everything. The vitamin-C incompatibility story is a pH story: the "
        "two want incompatible pH windows, so one of them is always "
        "compromised. The room-temperature redox complex people cite is not "
        "the usual mechanism."),
))

add(Dossier(
    inci="Salicylic Acid",
    does="keratolytic, comedolytic, anti-inflammatory",
    mechanism=(
        "lipophilic beta-hydroxy acid, so it partitions into sebum and works "
        "inside the follicle rather than only on the surface. Only the "
        "un-ionised free acid crosses lipid; with a pKa near 2.97 the "
        "free-acid fraction collapses as pH rises."),
    typical_pct=(0.5, 2.0),
    ph_window=(3.0, 4.0),
    forms=[
        Form("Salicylic Acid", "free acid, the active form", "good"),
        Form("Sodium Salicylate", "salt, far more soluble, far less active "
             "at skin pH", "good"),
        Form("Capryloyl Salicylic Acid", "lipophilic derivative, gentler",
             "good", True),
    ],
    routes=[
        Route("ionisation, not degradation",
              "pH above about 4: the molecule is still there and no longer "
              "working",
              ("hold pH 3-4 and state it",
               "an assay result will look perfect while the product does "
               "nothing, so pH is the specification that matters"),
              "nothing visible at all"),
        Route("recrystallisation", "poor solvency, cold storage",
              ("adequate glycol or alcohol solvency",
               "freeze-thaw cycling before sign-off"),
              "gritty feel, visible crystals"),
    ],
    formulator_note=(
        "IS 4707 allows 2% on the face, 0.5% in a body lotion since 2025, and "
        "3% in rinse-off hair. A face serum at exactly 2% is legal with zero "
        "headroom, which makes dispensing tolerance a compliance question."),
))


# --- scoring a formula against the routes -------------------------------

PROTECTIONS = {
    "chelator": ("disodium edta", "tetrasodium edta", "phytic acid",
                 "sodium phytate"),
    "antioxidant": ("tocopherol", "bht", "ferulic acid", "sodium sulfite",
                    "sodium metabisulfite"),
    "opaque_pack": ("airless", "opaque", "amber", "aluminium tube"),
}


def risk(actives: dict[str, float], ph: float | None,
         protections: tuple[str, ...] = (), packaging: str = "clear jar"
         ) -> list[dict]:
    """Rank what will actually degrade, and say what is missing."""
    present = {k.lower() for k in protections}
    has_chelator = any(p in present for p in PROTECTIONS["chelator"])
    has_antiox = any(p in present for p in PROTECTIONS["antioxidant"])
    protective_pack = any(w in packaging.lower()
                          for w in PROTECTIONS["opaque_pack"])

    out = []
    for inci in actives:
        d = DOSSIERS.get(inci.lower())
        if d is None:
            continue
        for r in d.routes:
            score, missing = 0, []
            if r.name == "oxidation":
                score += 2
                if not has_chelator:
                    score += 2; missing.append("no chelator")
                if not has_antiox:
                    score += 2; missing.append("no antioxidant partner")
                if not protective_pack:
                    score += 1; missing.append("packaging not airless/opaque")
            elif "photo" in r.name:
                score += 1
                if not protective_pack:
                    score += 3; missing.append("packaging not opaque")
            elif ph is not None:
                lo, hi = d.ph_window
                if not (lo <= ph <= hi):
                    score += 3
                    missing.append(f"pH {ph} is outside {lo}-{hi}")
            if score:
                out.append({
                    "ingredient": d.inci, "route": r.name, "score": score,
                    "trigger": r.trigger, "missing": missing,
                    "visible_as": r.visible_as,
                    "counters": list(r.counters),
                })
    return sorted(out, key=lambda x: -x["score"])


def main() -> int:
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "dossiers.json").write_text(json.dumps(
        {k: asdict(v) for k, v in DOSSIERS.items()}, indent=2))

    # The formula everyone ships, in the packaging everyone ships it in.
    demo = risk({"Ascorbic Acid": 15.0, "Niacinamide": 4.0}, ph=3.2,
                protections=(), packaging="clear glass dropper")
    (RESULTS / "risk_demo.json").write_text(json.dumps(demo, indent=2))

    print(f"{len(DOSSIERS)} dossiers\n")
    for d in DOSSIERS.values():
        stable = [f.inci for f in d.forms if f.stability == "good"]
        print(f"  {d.inci:18} {len(d.forms)} forms, "
              f"{len(d.routes)} degradation routes, "
              f"{len(stable)} stable alternatives")

    print("\n15% L-AA + 4% niacinamide at pH 3.2, clear dropper, "
          "no chelator, no antioxidant:")
    for r in demo:
        print(f"  [{r['score']:2d}] {r['ingredient']:15} {r['route']:32} "
              f"{', '.join(r['missing']) or 'protected'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
