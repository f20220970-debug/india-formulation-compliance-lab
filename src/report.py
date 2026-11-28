"""Render the run as docs/index.html, from the JSON the modules wrote.

Run:  python -m src.report
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"

CSS = """
:root{--bg:#fbfaf8;--panel:#fff;--fg:#1a1a18;--mut:#6b6862;--line:#e4e1db;
--accent:#3c6e57;--accent-soft:#eef4f0;--bad:#9b3022;--bad-soft:#fbeeec;
--warn:#9a6b1f;--warn-soft:#faf2e3;
--sans:"Inter",ui-sans-serif,system-ui,sans-serif;
--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){
--bg:#13140f;--panel:#1b1c17;--fg:#eaeae4;--mut:#9a9890;--line:#2b2c26;
--accent:#7fbd9c;--accent-soft:#17251e;--bad:#e58073;--bad-soft:#2a1715;
--warn:#dcae62;--warn-soft:#271f12;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#13140f;--panel:#1b1c17;--fg:#eaeae4;--mut:#9a9890;
--line:#2b2c26;--accent:#7fbd9c;--accent-soft:#17251e;--bad:#e58073;
--bad-soft:#2a1715;--warn:#dcae62;--warn-soft:#271f12;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--sans);
font-size:16px;line-height:1.62;-webkit-font-smoothing:antialiased}
.wrap{max-width:56rem;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));
padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:3.5rem 5rem}
h1{font-size:clamp(1.85rem,5vw,2.7rem);line-height:1.1;letter-spacing:-.025em;
margin:0 0 .6rem;text-wrap:balance;font-weight:700}
.kicker{font-family:var(--mono);font-size:.71rem;letter-spacing:.14em;
text-transform:uppercase;color:var(--accent);margin:0 0 .7rem}
.sub{color:var(--mut);font-size:1.03rem;margin:0 0 .4rem;max-width:45rem}
.note{color:var(--mut);font-size:.84rem;font-style:italic;margin:0 0 3rem;max-width:45rem}
h2{font-size:1.26rem;margin:3.3rem 0 .35rem;letter-spacing:-.012em;font-weight:600;
padding-bottom:.4rem;border-bottom:2px solid var(--fg);text-wrap:balance}
.lede{color:var(--mut);margin:.5rem 0 1.2rem;max-width:44rem}
.grid{display:grid;gap:1px;background:var(--line);border:1px solid var(--line);
border-radius:9px;overflow:hidden;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));
margin:1.2rem 0}
.cell{background:var(--panel);padding:1.05rem 1.15rem}
.k{font-size:clamp(1.5rem,3.4vw,2.05rem);font-weight:600;letter-spacing:-.025em;
font-variant-numeric:tabular-nums;font-family:var(--mono)}
.k.bad{color:var(--bad)}.k.ok{color:var(--accent)}.k.warn{color:var(--warn)}
.l{font-size:.79rem;color:var(--mut);margin-top:.3rem;line-height:1.42}
.scroll{overflow-x:auto;margin:1.1rem 0}
table{width:100%;border-collapse:collapse;font-size:.88rem;min-width:32rem}
th,td{text-align:left;padding:.55rem .6rem;border-bottom:1px solid var(--line);
vertical-align:top}
th{font-family:var(--mono);font-size:.68rem;text-transform:uppercase;
letter-spacing:.07em;color:var(--mut);font-weight:500}
.pill{font-family:var(--mono);font-size:.68rem;padding:.1rem .45rem;border-radius:3px;
white-space:nowrap}
.pill.in{background:var(--bad-soft);color:var(--bad)}
.pill.eu{background:var(--warn-soft);color:var(--warn)}
.pull{border-left:3px solid var(--accent);padding:.15rem 0 .15rem 1.1rem;
margin:1.3rem 0;color:var(--mut)}
.pull b{color:var(--fg)}
.bug{background:var(--bad-soft);border:1px solid var(--bad);border-radius:8px;
padding:1rem 1.15rem;margin:1.2rem 0}
.bug .tag{font-family:var(--mono);font-size:.68rem;letter-spacing:.1em;
text-transform:uppercase;color:var(--bad);font-weight:600;display:block;
margin-bottom:.4rem}
ul{margin:.6rem 0;padding-left:1.15rem}li{margin:.4rem 0}
code{font-family:var(--mono);font-size:.86em;background:var(--accent-soft);
padding:.1em .34em;border-radius:3px}
footer{margin-top:4.5rem;padding-top:1.3rem;border-top:1px solid var(--line);
color:var(--mut);font-size:.83rem}
a{color:var(--accent)}
@media(max-width:34rem){.wrap{padding-block:2.2rem 3.5rem}h1{font-size:1.75rem}}
"""


def build() -> str:
    d = json.loads((RESULTS / "divergence.json").read_text())
    reg = json.loads((RESULTS / "registry.json").read_text())
    dos = json.loads((RESULTS / "dossiers.json").read_text())
    riskrows = json.loads((RESULTS / "risk_demo.json").read_text())
    prot = json.loads((RESULTS / "stability_protocol.json").read_text())
    c = reg["coverage"]

    causes = "".join(
        f"<tr><td><span class='pill {'in' if cause.startswith('india') else 'eu'}'>"
        f"{cause.split(':')[0]}</span></td><td>{cause.split(': ',1)[1]}</td>"
        f"<td>{n}</td></tr>" for cause, n in d["block_causes"])

    flawed = ", ".join(d["legal_everywhere_but_flawed"])

    dosrows = "".join(
        f"<tr><td><strong>{v['inci']}</strong><br>"
        f"<span style='color:var(--mut);font-size:.85em'>{v['does']}</span></td>"
        f"<td>{len(v['forms'])}</td><td>{len(v['routes'])}</td>"
        f"<td>{', '.join(r['name'] for r in v['routes'])}</td></tr>"
        for v in dos.values())

    rrows = "".join(
        f"<tr><td>{r['score']}</td><td>{r['ingredient']}</td>"
        f"<td>{r['route']}</td>"
        f"<td>{', '.join(r['missing']) or 'protected'}</td></tr>"
        for r in riskrows)

    conds = "".join(
        f"<tr><td>{c['name']}</td><td>{c['temperature_c']} &deg;C</td>"
        f"<td>{c['humidity_rh']}</td>"
        f"<td>{', '.join('w'+str(w) for w in c['timepoints_weeks'])}</td>"
        f"<td>{c['catches']}</td></tr>" for c in prot["conditions"])

    return f"""<meta name="claude:viewport-fit-sides" content="cover">
<title>Formulation Compliance Lab</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&display=swap">
<style>{CSS}</style>
<div class="wrap">

<p class="kicker">IS 4707 · Regulation (EU) 2024/996</p>
<h1>India is not the permissive market</h1>
<p class="sub">Ten skincare formulations checked against the standard an
Indian brand actually formulates to, with the EU Annexes alongside. Three
fail at home. One fails abroad.</p>
<p class="note">Built for Deconstruct's PS-II R&amp;D brief, November 2026.
The formulations are archetypes, not any brand's real sheets. The regulatory
limits are real, current and cited.</p>

<div class="grid">
  <div class="cell"><div class="k ok">{d['sellable_in_both']}</div>
    <div class="l">sellable in both markets</div></div>
  <div class="cell"><div class="k bad">{len(d['eu_only'])}</div>
    <div class="l">blocked in <strong>India</strong>, fine in the EU</div></div>
  <div class="cell"><div class="k warn">{len(d['india_only'])}</div>
    <div class="l">blocked in the EU, fine in India</div></div>
  <div class="cell"><div class="k">{len(d['legal_everywhere_but_flawed'])}</div>
    <div class="l">legal in both markets and still wrong</div></div>
</div>

<div class="pull"><b>The 2025 edition of IS 4707 tightened exactly the places
where legacy formulas sit</b>, and a formula does not announce that the
standard moved underneath it.</div>

<h2>What caused each block</h2>
<div class="scroll"><table>
<thead><tr><th>Market</th><th>Ingredient</th><th>Formulas</th></tr></thead>
<tbody>{causes}</tbody></table></div>
<ul>
<li><strong>Salicylic acid, 1% body lotion.</strong> The 2025 edition added a
0.5% body-lotion limit the 2017 edition did not have. Nothing in the formula
changed.</li>
<li><strong>Climbazole, 0.4% leave-on scalp serum.</strong> Leave-on cut from
0.5% to 0.2%; rinse-off shampoo kept 0.5%. A formula carried over from a
shampoo brief fails, and 0.4% looks unremarkable on the sheet.</li>
<li><strong>Parabens.</strong> 0.4 + 0.3 + 0.1 + 0.1 — every individual value
legal, the 0.8% group total not. Butyl and propyl share a further 0.14% cap
that hides inside the group one.</li>
<li><strong>Retinol, 0.5%.</strong> Ordinary on an Indian shelf, over the
0.3% cap in (EU) 2024/996. The export blocker.</li>
</ul>

<h2>The half no compliance check catches</h2>
<p class="lede">Legality and formulation sense are different questions, and
only one of them has a lookup table. Four of ten pass every regulatory check
and are still wrong &mdash; {flawed}:</p>
<ul>
<li><strong>Vitamin C with niacinamide at pH 3.2.</strong> Ascorbic acid needs
pH below its 4.2 pK<sub>a</sub> to stay un-ionised and permeable; niacinamide
hydrolyses to nicotinic acid, a flushing agent, outside roughly pH 5–7. No
single pH suits both. The flushing is hydrolysis, not a room-temperature
redox reaction — the forum version has the mechanism wrong.</li>
<li><strong>A "gentle" serum carrying glycolic and salicylic acid at pH
3.8</strong>, where both are largely un-ionised. That combined free-acid load
is the usual source of a sting complaint against a gentleness claim.</li>
<li><strong>BHA serum at exactly 2.0%</strong>, the IS 4707 face ceiling.
Legal with zero headroom, so any positive dispensing deviation is a
non-compliant batch — a QC problem wearing a formulation disguise.</li>
<li><strong>Salicylic acid at pH 5.0</strong>, against a pK<sub>a</sub> of
about 2.97: almost entirely ionised, doing much less than the label
implies.</li>
</ul>

<h2>What actually kills the molecule</h2>
<p class="lede">A limit says whether an ingredient may be used. It says
nothing about whether it will still be there in nine months, and that second
question is most of the formulation work. Each dossier carries the mechanism,
the forms you can buy, the degradation routes and the lever that counters
each one.</p>
<div class="scroll"><table>
<thead><tr><th>Active</th><th>Forms</th><th>Routes</th>
<th>How it is lost</th></tr></thead>
<tbody>{dosrows}</tbody></table></div>

<p class="lede">Scored against a formula, that becomes a ranked list of what
to fix. The 15% L-ascorbic acid serum at pH 3.2, in a clear glass dropper,
with no chelator and no antioxidant partner &mdash; which is a real shelf
product, not a strawman:</p>
<div class="scroll"><table>
<thead><tr><th>Risk</th><th>Active</th><th>Route</th>
<th>What is missing</th></tr></thead>
<tbody>{rrows}</tbody></table></div>
<div class="pull"><b>Ascorbic acid is a reducing agent sitting in an
oxidising environment.</b> The electron-donating chemistry that makes it work
is the same chemistry that destroys it, which is why most briefs that say
&ldquo;vitamin C&rdquo; are better served by a derivative &mdash; and why the
honest trade is proven efficacy against shelf life, not one or the other.</div>

<h2>The protocol that would catch it</h2>
<p class="lede">Stability testing fails predictably: the protocol is written
around the chemical assay, the product passes, and it comes back anyway
because the gel went thin. Chemical and physical failure are separate axes,
and watching one of them is half a protocol.</p>
<div class="scroll"><table>
<thead><tr><th>Arm</th><th>Temp</th><th>Humidity</th><th>Timepoints</th>
<th>What it catches</th></tr></thead>
<tbody>{conds}</tbody></table></div>
<div class="grid">
  <div class="cell"><div class="k">{len(prot['chemical_tests'])}</div>
    <div class="l">chemical tests &mdash; assay, pH, preservative
      efficacy</div></div>
  <div class="cell"><div class="k">{len(prot['physical_tests'])}</div>
    <div class="l">physical tests &mdash; appearance, viscosity, separation,
      odour</div></div>
  <div class="cell"><div class="k warn">{prot['rule_of_thumb']['12_weeks_at_40c_approximates_months_at_25c']}</div>
    <div class="l">months at 25 &deg;C that 12 weeks at 40 &deg;C
      approximates &mdash; a rule of thumb, not a claim</div></div>
</div>
<p class="lede">The Arrhenius doubling-per-10&nbsp;K holds while one
mechanism dominates and stops holding the moment a second takes over, which
is exactly the case anybody cares about. Real-time data is what supports a
shelf-life claim. There is also a
<a href="formulation_notes.md">written teardown of why a mattifying gel
sunscreen is hard in India</a> &mdash; filter load against a gel claim, white
cast against skin tone, avobenzone's photo-instability, and the gap between
SPF tested at 2&nbsp;mg/cm&sup2; and SPF delivered.</p>

<h2>The bug worth recording</h2>
<div class="bug">
<span class="tag">Wrong direction of error</span>
<p>My first version reported <strong>"no limit found in my sources" as "not
permitted at any level."</strong> Absence of evidence rendered as
prohibition. It killed the retinol serum and both arbutin formulas in India —
three compliant products, on the strength of my own incomplete reading.</p>
<p>Those now return <code>unchecked</code>, naming the ingredient, the
concentration, and the fact that someone has to read the full standard before
sign-off. In a regulatory tool this is the dangerous direction: a missed limit
gets caught downstream by someone else; an invented one quietly kills a
product nobody re-examines.</p>
</div>

<h2>What this covers, and what it does not</h2>
<div class="grid">
  <div class="cell"><div class="k">{c['ingredients_in_registry']}</div>
    <div class="l">ingredients in the registry</div></div>
  <div class="cell"><div class="k">{c['with_an_india_rule']}</div>
    <div class="l">carry an India rule</div></div>
  <div class="cell"><div class="k warn">{c['rules_marked_unverified']}</div>
    <div class="l">rules marked unverified rather than guessed</div></div>
  <div class="cell"><div class="k">
      {100*c['share_of_is4707_restricted_covered']:.1f}%</div>
    <div class="l">of the 313-entry restricted list</div></div>
</div>
<p class="lede">IS 4707 runs to four parts: 154 permitted colourants, 1,614
prohibited and 313 restricted substances, 53 preservatives and 29 UV filters.
This covers a verified slice of Parts 2 and 3 and <strong>none of Part
4</strong> — which is why the gel sunscreen reports what it has not checked
instead of passing clean. That is the category the brand is betting on, so
it is the first gap I would close.</p>
<p class="lede">Ingredients still needing the full standard read:
<strong>{', '.join(d['ingredients_needing_a_source_read'])}</strong>.</p>

<footer>Pavitra Seth · BITS Pilani, M.Sc. Chemistry &amp; B.E. Mechanical ·
built for the Deconstruct PS-II R&amp;D application, November 2026 ·
sources: IS 4707 Parts 1–4 (2020–2025) and Regulation (EU) 2024/996 ·
<a href="https://github.com/f20220970-debug/india-formulation-compliance-lab">source</a>
· not affiliated with Deconstruct</footer>
</div>"""


def main() -> int:
    DOCS.mkdir(exist_ok=True)
    html = build()
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print(f"wrote docs/index.html ({len(html):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
