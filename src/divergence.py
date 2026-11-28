"""What it would cost to put this range on a European shelf.

An Indian brand that formulates only to IS 4707 is not formulating for one
market; it is formulating for one market and discovering the other later.
This counts the gap across the range: which products pass at home and fail
abroad, which ingredient does it, and what the reformulation actually is.

The same arithmetic runs in the other direction, and that result is the less
obvious one.

Run:  python -m src.divergence
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .check import check, verdict
from .formulations import FORMULAS

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"


def analyse() -> dict:
    rows = [verdict(f) for f in FORMULAS]

    india_only = [r for r in rows
                  if r["sellable_in_india"] and not r["sellable_in_eu"]]
    eu_only = [r for r in rows
               if r["sellable_in_eu"] and not r["sellable_in_india"]]
    both = [r for r in rows
            if r["sellable_in_india"] and r["sellable_in_eu"]]
    neither = [r for r in rows
               if not r["sellable_in_india"] and not r["sellable_in_eu"]]

    # Which ingredient actually causes each block.
    causes = Counter()
    for f in FORMULAS:
        for market in ("india", "eu"):
            for x in check(f, market):
                if x.kind == "blocked":
                    causes[f"{market}: {x.ingredient}"] += 1

    # Findings a purely regulatory check would miss entirely.
    formulation_only = [r for r in rows
                        if r["sellable_in_india"] and r["sellable_in_eu"]
                        and r["formulation_findings"]]

    unchecked = sorted({u.split("]")[-1].split(":")[0].strip()
                        for r in rows for u in r["unchecked"]})

    out = {
        "formulas": len(rows),
        "sellable_in_both": len(both),
        "india_only": [r["formula"] for r in india_only],
        "eu_only": [r["formula"] for r in eu_only],
        "blocked_in_both": [r["formula"] for r in neither],
        "block_causes": causes.most_common(),
        "legal_everywhere_but_flawed": [r["formula"] for r in formulation_only],
        "ingredients_needing_a_source_read": unchecked,
        "rows": rows,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "divergence.json").write_text(json.dumps(out, indent=2))
    return out


def main() -> int:
    o = analyse()
    n = o["formulas"]
    print(f"{n} formulas checked against IS 4707 and the EU Annexes\n")
    print(f"  sellable in both markets     {o['sellable_in_both']}")
    print(f"  India yes, EU no             {len(o['india_only'])}")
    print(f"  EU yes, India no             {len(o['eu_only'])}")
    print(f"  blocked in both              {len(o['blocked_in_both'])}\n")

    if o["india_only"]:
        print("Export blockers (fine at home, not in the EU):")
        for name in o["india_only"]:
            print(f"  - {name}")
    if o["eu_only"]:
        print("\nThe other direction (fine in the EU, not at home):")
        for name in o["eu_only"]:
            print(f"  - {name}")

    print("\nWhat causes the blocks:")
    for cause, count in o["block_causes"]:
        print(f"  {count}x  {cause}")

    print(f"\nLegal in both markets and still wrong: "
          f"{len(o['legal_everywhere_but_flawed'])} of {n}")
    for name in o["legal_everywhere_but_flawed"]:
        print(f"  - {name}")

    print(f"\nNeeds the full standard read before anyone signs it off: "
          f"{', '.join(o['ingredients_needing_a_source_read'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
