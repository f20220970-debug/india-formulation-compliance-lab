"""Check one formula, in one market, and say why it fails.

Three kinds of finding, kept separate because they get fixed by different
people:

  blocked      the formula cannot be sold in that market as written
  ph_conflict  it is legal but an active is outside the pH window where it
               works, which is a formulation problem, not a legal one
  pair         two ingredients that fight, which is a brief problem -- it
               usually means the product should have been two products

Run:  python -m src.check
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .registry import INCOMPATIBLE, REGISTRY

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


@dataclass
class Formula:
    name: str
    category: str
    ph: float | None
    # INCI name -> percentage
    actives: dict[str, float]
    note: str = ""


@dataclass
class Finding:
    kind: str          # blocked | ph_conflict | pair | unknown
    market: str
    ingredient: str
    detail: str
    source: str = ""

    def __str__(self) -> str:
        return f"[{self.kind}] {self.ingredient}: {self.detail}"


def _paraben_total(f: Formula) -> float:
    return sum(pct for inci, pct in f.actives.items()
               if inci.lower().endswith("paraben"))


def check(f: Formula, market: str) -> list[Finding]:
    out: list[Finding] = []

    for inci, pct in f.actives.items():
        ing = REGISTRY.get(inci.lower())
        if ing is None:
            out.append(Finding("unknown", market, inci,
                               "not in the registry, so not checked"))
            continue

        limit = ing.limit_for(market, f.category)
        if limit is not None:
            if limit.source == "UNVERIFIED":
                # Not finding a limit is not the same as there being none.
                # Reporting it as prohibited would block compliant formulas
                # on the strength of my own incomplete reading.
                out.append(Finding(
                    "unchecked", market, inci,
                    f"no limit found in the sources checked -- read the full "
                    f"standard before clearing this at {pct}%",
                    limit.source))
            elif limit.max_pct is None:
                out.append(Finding(
                    "blocked", market, inci,
                    f"not permitted at any level -- {limit.note}",
                    limit.source))
            elif pct > limit.max_pct:
                out.append(Finding(
                    "blocked", market, inci,
                    f"{pct}% exceeds the {limit.max_pct}% limit "
                    f"({limit.note})", limit.source))

        # pH is a formulation question, so it is market-independent.
        if market == "india" and ing.ph_window and f.ph is not None:
            lo, hi = ing.ph_window
            if not (lo <= f.ph <= hi):
                out.append(Finding(
                    "ph_conflict", "both", inci,
                    f"formula sits at pH {f.ph}; this works at pH {lo}-{hi}. "
                    f"{ing.ph_note}"))

    # Parabens share a cap across the group.
    if market == "india":
        total = _paraben_total(f)
        if total > 0.8:
            out.append(Finding(
                "blocked", "india", "parabens (total)",
                f"{total:.2f}% exceeds the 0.8% total-paraben limit",
                "IS4707-3"))
        # Butyl- and propylparaben share a separate, much lower cap, so a
        # formula can pass the group limit and still fail on the pair.
        bp = sum(pct for inci, pct in f.actives.items()
                 if inci.lower() in ("butylparaben", "propylparaben"))
        if bp > 0.14:
            out.append(Finding(
                "blocked", "india", "butyl- + propylparaben",
                f"{bp:.2f}% exceeds the 0.14% combined limit", "IS4707-3"))

    if market == "india":
        present = {k.lower() for k in f.actives}
        for a, b, reason in INCOMPATIBLE:
            if a.lower() in present and b.lower() in present:
                out.append(Finding("pair", "both", f"{a} + {b}", reason))

    return out


def verdict(f: Formula) -> dict:
    india = check(f, "india")
    eu = check(f, "eu")
    blocked_in = {"india": [x for x in india if x.kind == "blocked"],
                  "eu": [x for x in eu if x.kind == "blocked"]}
    shared = [x for x in india if x.kind in ("ph_conflict", "pair")]
    return {
        "formula": f.name,
        "category": f.category,
        "ph": f.ph,
        "sellable_in_india": not blocked_in["india"],
        "sellable_in_eu": not blocked_in["eu"],
        "blocked_india": [str(x) for x in blocked_in["india"]],
        "blocked_eu": [str(x) for x in blocked_in["eu"]],
        "formulation_findings": [str(x) for x in shared],
        "unknown_ingredients": [x.ingredient for x in india
                                if x.kind == "unknown"],
        "unchecked": sorted({str(x) for x in india + eu
                             if x.kind == "unchecked"}),
    }


def main() -> int:
    from .formulations import FORMULAS
    RESULTS.mkdir(exist_ok=True)
    rows = [verdict(f) for f in FORMULAS]
    (RESULTS / "checks.json").write_text(json.dumps(rows, indent=2))

    for r in rows:
        tick = lambda b: "ok " if b else "NO "
        print(f"\n{r['formula']}  (pH {r['ph']})")
        print(f"  india {tick(r['sellable_in_india'])}  "
              f"eu {tick(r['sellable_in_eu'])}")
        for line in r["blocked_india"]:
            print(f"    india {line}")
        for line in r["blocked_eu"]:
            print(f"    eu    {line}")
        for line in r["formulation_findings"]:
            print(f"    {line}")
        for line in r["unchecked"]:
            print(f"    {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
