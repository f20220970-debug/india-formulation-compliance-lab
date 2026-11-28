# India formulation compliance lab

Two halves of the desk side of skincare R&D. **What you may ship** — a
formula checker built on IS 4707, the standard an Indian brand actually
formulates to, with the EU Annexes alongside so export blockers surface at
the brief stage rather than at the border. And **what will still be there in
nine months** — raw-material dossiers, a degradation-risk scorer and a
stability protocol shaped by what is in the formula.

**Built for Deconstruct's PS-II R&D brief, November 2026.** The formulations
are archetypes, not any brand's real sheets — nobody publishes those, and
inventing one under a real brand's name would be dishonest twice over. The
regulatory limits are real, current and cited.

---

## The finding I did not expect

Ten representative formulations across serums, sunscreen, scalp and body:

| | |
|---|---|
| Sellable in both markets | 6 |
| **Blocked in India, fine in the EU** | **3** |
| Blocked in the EU, fine in India | 1 |
| Blocked in both | 0 |

The received wisdom is that the EU is the strict market and India the
permissive one. On this set it runs the other way, three to one — because the
**2025 edition of IS 4707 tightened exactly the places where legacy formulas
sit**, and a formula does not announce that the standard moved underneath it.

What actually caused each block:

| Market | Ingredient | Why |
|---|---|---|
| India | Salicylic Acid | 1% in a body lotion. The 2025 edition added a 0.5% body-lotion limit that the 2017 edition did not have. **Nothing in the formula changed.** |
| India | Climbazole | 0.4% in a leave-on scalp serum. Leave-on was cut from 0.5% to 0.2%; rinse-off shampoo kept 0.5%. A formula carried over from a shampoo brief fails, and 0.4% looks unremarkable. |
| India | Parabens | 0.4 + 0.3 + 0.1 + 0.1. Every individual value is legal; the 0.8% group total is not. |
| India | Butyl + propylparaben | 0.2% combined, against a 0.14% pair cap that sits well below the group cap it hides inside. |
| EU | Retinol | 0.5% against the 0.3% cap in Regulation (EU) 2024/996. Ordinary on an Indian shelf, unsellable in Europe. |

## The other half, which no compliance check catches

**Four of the ten are legal in both markets and still wrong.** Legality and
formulation sense are different questions, and only one of them has a lookup
table:

- **Vitamin C serum at pH 3.2 with niacinamide.** Ascorbic acid needs pH
  below its 4.2 pKa to stay un-ionised and permeable. Niacinamide hydrolyses
  to nicotinic acid, a flushing agent, outside roughly pH 5–7. No single pH
  suits both, so one of the two is always working outside its window. (The
  flushing is hydrolysis, not a redox reaction at room temperature — the
  forum version of this story is wrong about the mechanism.)
- **"Gentle" AHA serum** carrying glycolic *and* salicylic acid at pH 3.8,
  where both are largely un-ionised. That combined free-acid load is the
  usual source of a sting complaint lodged against a gentleness claim.
- **BHA serum at exactly 2.0%**, the IS 4707 ceiling for a face product. Legal
  with zero headroom: any positive dispensing deviation is a non-compliant
  batch, which makes it a QC problem rather than a formulation one.
- **Scalp and rinse-off products at pH 5.0** carrying salicylic acid, whose
  pKa is about 2.97 — at pH 5 it is almost entirely ionised and doing much
  less than the label implies.

## The bug worth recording

My first version reported **"no limit found in my sources" as "not permitted
at any level."** Absence of evidence rendered as prohibition. It blocked the
retinol serum and both arbutin formulas in India — three compliant products
killed on the strength of my own incomplete reading.

Findings like that now return `unchecked`, which names the ingredient, the
concentration, and the fact that someone has to read the full standard before
signing it off. `test_an_unsourced_limit_is_never_reported_as_prohibited`
guards it.

In a regulatory tool this is the dangerous direction of error. A missed limit
gets caught downstream by someone else; an invented one quietly kills a
product nobody re-examines.

## What this covers, and what it does not

| | |
|---|---|
| Ingredients in the registry | 24 |
| …carrying an India rule | 19 |
| …carrying an EU rule | 5 |
| Rules marked `UNVERIFIED` rather than guessed | 5 |
| Share of the 313-entry IS 4707 restricted list | **6.1%** |

IS 4707 is four parts: 154 permitted colourants (Part 1: 2020), 1,614
prohibited and 313 restricted substances (Part 2: 2025), 53 permitted
preservatives (Part 3: 2025) and 29 permitted UV filters (Part 4: 2022). This
registry covers a verified slice of Parts 2 and 3 and **none of Part 4**, which
is why the sunscreen formula reports what it has not checked instead of
passing clean. A gel sunscreen is the category the brand is betting on, so
that gap is the first thing I would close.

This is a worked method on a sourced slice, not a compliance database. Every
number traces to a cited edition. Nothing is filled in from memory.

## Sources

- **IS 4707 (Part 2): 2025** — Annex A prohibited (1,614), Annex B restricted
  (313). Mandatory from 9 February 2026. Salicylic acid: 3% rinse-off hair, 2%
  most products, 0.5% body lotion and colour cosmetics.
- **IS 4707 (Part 3): 2025** — preservatives. Parabens 0.4% individual / 0.8%
  group, butyl+propyl 0.14% combined; MIT cut to 0.0015% and rinse-off only;
  PHMB cut to 0.1%; climbazole 0.2% leave-on / 0.5% rinse-off shampoo.
- **IS 4707 (Part 4): 2022** — 29 permitted UV filters. Not covered here.
- **Regulation (EU) 2024/996**, 3 April 2024, amending Annex III of (EC)
  1223/2009 — retinol and retinyl esters 0.3% leave-on and rinse-off, 0.05%
  RE in body lotion; alpha-arbutin 2% face / 0.5% body; arbutin 7% face.

## The second half: what survives the bottle

A limit says whether an ingredient may be used. It says nothing about whether
it will still be there at month nine, and that question is most of the
formulation work.

**Four dossiers** — ascorbic acid, retinol, niacinamide, salicylic acid —
each carrying the mechanism, the forms you can actually buy, the degradation
routes and the lever that counters each one. The point of the forms list is
that there is always a trade to offer: L-ascorbic acid has the human efficacy
data and the worst stability; ethyl ascorbic acid and SAP survive near
neutral pH and need conversion in skin.

Scored against the 15% L-AA serum at pH 3.2, in a clear glass dropper, with
no chelator and no antioxidant partner — a real shelf product, not a strawman:

| Risk | Active | Route | Missing |
|---|---|---|---|
| 7 | Ascorbic Acid | oxidation | no chelator, no antioxidant partner, packaging not airless |
| 4 | Ascorbic Acid | photodegradation | packaging not opaque |
| 3 | Niacinamide | hydrolysis to nicotinic acid | pH 3.2 is outside 5–7 |

Two of those three are packaging and chelation decisions, not formula
decisions. **Ascorbic acid is a reducing agent sitting in an oxidising
environment** — the electron-donating chemistry that makes it work is what
destroys it.

**A stability protocol** (`src/stability.py`) with five arms plus freeze-thaw,
split across the two axes that actually fail: chemical (assay, pH drift,
preservative efficacy, peroxide value where there is an oil phase) and
physical (appearance, viscosity, phase separation, odour). A protocol written
around the assay alone passes products that come back anyway because the gel
went thin.

12 weeks at 40 °C approximates about **7.8 months at 25 °C** on the Arrhenius
doubling-per-10 K rule — which holds while one mechanism dominates and stops
holding the moment a second takes over, which is the case anybody cares
about. It is labelled a rule of thumb in the code and in the output.

**[Why a mattifying gel sunscreen is hard in India](docs/formulation_notes.md)**
— the category the brand is betting on. SPF 50 needs a filter load in the
twenties and those filters are oils, so a "gel" claim is a sensory problem
wrapped round an oil phase. Zinc and titanium leave a cast that is invisible
on fair skin and obvious on most of this market. Avobenzone degrades under
the UV it absorbs. Carbomer, the default gelling agent, is the wrong default
under oil and electrolyte load. And because in-vivo SPF is tested at
2 mg/cm² while people apply a quarter to a half of that, **anything that
makes someone apply more does more for delivered protection than moving the
label from 50 to 60** — on this product, the sensory work is the efficacy work.

## Layout

```
src/registry.py      ingredient limits, India and EU, each with its source
src/check.py         one formula, one market: blocked / pH / pair / unchecked
src/formulations.py  ten archetype formulas, labelled as archetypes
src/divergence.py    the gap across the range, in both directions
src/dossier.py       what each active does, and what destroys it
src/stability.py     a study protocol shaped by what is in the formula
docs/formulation_notes.md   gel sunscreen teardown
tests/               25 tests, mostly about the logic rather than the data
```

## Running it

```bash
pip install -r requirements.txt
python -m src.registry      # what the registry covers, honestly
python -m src.check         # every formula, both markets
python -m src.divergence    # the export gap
python -m src.dossier       # degradation routes, scored against a formula
python -m src.stability     # the protocol that would catch them
pytest -q
```

Built by Pavitra Seth (BITS Pilani, M.Sc. Chemistry + B.E. Mechanical) for
Deconstruct's PS-II R&D application. Not affiliated with Deconstruct.
