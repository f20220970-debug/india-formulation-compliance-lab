# Why a mattifying gel sunscreen is hard in India

Written for the Deconstruct PS-II R&D application. This is reasoning from
published formulation science and the Indian regulatory position, not from
anyone's formulation sheet. Where I am inferring rather than citing, I say so.

The brand's stated bet is sunscreen and serums, and the specific product is a
mattifying gel sunscreen for a hot, humid market. That product sits on four
constraints that pull against each other, and most of the formulation work is
deciding which one to lose.

---

## 1. High SPF means a lot of oil, and the brief says gel

SPF is roughly proportional to the mass of filter in a uniform film. A broad
SPF 50 generally needs a total organic filter load in the twenties as a
percentage of the formula, and those filters are oily liquids and crystalline
solids. Every one of them has to be dissolved before it can protect anything —
an undissolved filter crystal contributes nothing to SPF and shows up as grit.

Dissolving them needs ester or oil solvents: C12-15 alkyl benzoate, butyloctyl
salicylate, diisopropyl adipate. So a "gel" sunscreen at SPF 50 is carrying a
substantial oil phase whatever the label says, and the formulation problem is
making twenty-plus percent of oil feel like none.

**The lever:** volatile and fast-spreading emollients, silicone elastomers,
and mattifying powders — silica, nylon-12, polymethylsilsesquioxane, tapioca
starch — that absorb sebum and kill shine without adding occlusion. The cost
is that powders scatter light, and too much reads as a cast.

## 2. The white-cast problem is a skin-tone problem

Zinc oxide and titanium dioxide are the obvious route to broad protection
with an easy safety story. They are also particulate and scatter visible
light, which leaves a cast that is barely visible on fair skin and plainly
visible on the medium-to-deep tones that are most of the Indian market.

This is the single reason Indian sunscreen development skews organic, and it
is a formulation constraint produced by a consumer reality rather than by
chemistry. Micronising reduces the cast and raises both cost and the
questions that come with nanoparticles.

## 3. Avobenzone is photo-unstable, which is an odd thing for a sunscreen

Butyl methoxydibenzoylmethane is the workhorse UVA filter and it degrades
under the UV it is there to absorb, losing a substantial fraction of its
absorbance within an hour of continuous exposure. A sunscreen whose UVA
protection decays while being used is a product that tests well and performs
badly.

**Three routes out:**
- Stabilise it — octocrylene is the classic quencher, taking the excited
  state before it decomposes.
- Replace it — bemotrizinol and bisoctrizole are photostable and carry the
  UVA load without the problem.
- Encapsulate it, which adds cost and complexity.

**Regulatory note:** which of these is even available depends on IS 4707
(Part 4): 2022, India's list of 29 permitted UV filters. The EU list and the
Indian list are not the same list, so a filter system lifted from a European
reference formula may not be legal here, and this is the first thing I would
check before anything else on a sunscreen brief. My compliance lab does not
cover Part 4 yet, which is why it reports the sunscreen as unchecked rather
than passing it.

## 4. The gel network has to survive the filter load

Carbomer is the default gelling agent and it is the wrong default here. It
needs neutralisation to around pH 5–6 to build viscosity, and it is sensitive
to electrolytes and to high oil loading — exactly the conditions a sunscreen
imposes. Gels thin out in storage and the consumer reads that as a spoiled
product.

Acrylates/C10-30 alkyl acrylate crosspolymer tolerates oil far better and
also emulsifies, which is usually the better starting point. Polyacrylate
crosspolymer-6 is the sensory choice where the brief leads on texture.

**Water resistance** pulls the other way again: the film formers that deliver
it — acrylates/octylacrylamide copolymer, VP/eicosene copolymer — are
tacky, and tack is the opposite of the mattifying claim.

---

## The gap between SPF tested and SPF delivered

In vivo SPF testing applies 2 mg/cm². Published application studies
consistently find real-world use at roughly a quarter to a half of that, and
because the relationship is non-linear, an SPF 50 applied at half the test
dose does not deliver SPF 25 — it delivers considerably less.

This has a formulation consequence rather than only a marketing one. Anything
that makes a consumer apply **more** product — lighter feel, no cast, no
tack, a texture people will reapply at midday — raises delivered protection
more reliably than pushing a label number from 50 to 60. On a product aimed
at people who have historically refused sunscreen because it felt heavy, the
sensory work *is* the efficacy work.

## What I would put on the stability protocol for this product

Beyond the standard set in `src/stability.py`:

- **Filter recrystallisation** at the 4 °C arm and through freeze-thaw. A
  filter that drops out of solution in a Delhi winter is a field failure that
  40 °C testing will never find.
- **Photostability with a wrapped control**, measuring UVA absorbance before
  and after ICH Q1B exposure, not just appearance.
- **Viscosity on the same spindle and speed** at every timepoint, because
  gel thinning under oil load is the most likely physical failure here.
- **In-use testing**, not just closed-container: a sunscreen is opened daily
  in a humid bathroom, and that is a different stress from a sealed retain.

---

## What I am not claiming

I have not formulated a sunscreen. This is reasoning from published
formulation science, the Indian regulatory position and the constraints the
brief implies. The parts I would expect to be corrected first by someone who
has actually run these trials: the realistic filter load for SPF 50 under
Indian testing, whether the Part 4 list makes the photostable filters
practical here, and how much mattifying powder a formula tolerates before the
cast returns.
