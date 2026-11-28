"""Representative formulations to run the checker against.

These are **archetypes, not anyone's actual formulas.** No brand's formulation
sheet is public, and inventing one and labelling it with a real brand's name
would be dishonest in both directions. What each one does represent is a
product type that an Indian skincare brand in the serum, sunscreen and scalp
categories plausibly ships, built at concentrations that sit inside the
ordinary ranges for that category.

The point is not the formulas. It is what the checker finds in them, and
whether those findings would survive an export decision.
"""

from __future__ import annotations

from .check import Formula

FORMULAS: list[Formula] = [

    Formula(
        name="BHA clarifying serum, 2%",
        category="face_serum",
        ph=3.5,
        actives={"Salicylic Acid": 2.0, "Niacinamide": 4.0,
                 "Phenoxyethanol": 0.9},
        note=("The standard Indian BHA serum. 2% is exactly the IS 4707 "
              "ceiling for a face product, which makes it a formula with no "
              "headroom: any overage on dispensing is a non-compliant batch."),
    ),

    Formula(
        name="Retinol night serum, 0.5%",
        category="face_serum",
        ph=5.5,
        actives={"Retinol": 0.5, "Niacinamide": 5.0, "Phenoxyethanol": 0.9},
        note=("0.5% retinol is an ordinary strength on an Indian shelf. The "
              "EU capped retinol at 0.3% in 2024/996, so this exact formula "
              "is an export blocker and nothing about it says so."),
    ),

    Formula(
        name="Brightening serum, alpha-arbutin 2%",
        category="face_serum",
        ph=5.0,
        actives={"Alpha-Arbutin": 2.0, "Niacinamide": 5.0,
                 "Phenoxyethanol": 0.9},
        note="Sits exactly on the EU face limit. Compliant, with no margin.",
    ),

    Formula(
        name="Vitamin C serum, 15%",
        category="face_serum",
        ph=3.2,
        actives={"Ascorbic Acid": 15.0, "Niacinamide": 4.0,
                 "Phenoxyethanol": 0.9},
        note=("The pair that launches a thousand forum arguments. Neither "
              "ingredient is restricted in either market, so a purely "
              "regulatory check passes it and the real problem is invisible."),
    ),

    Formula(
        name="Gentle AHA resurfacing serum",
        category="face_serum",
        ph=3.8,
        actives={"Glycolic Acid": 7.0, "Salicylic Acid": 0.5,
                 "Niacinamide": 2.0, "Phenoxyethanol": 0.9},
        note=("Marketed as gentle. Two free acids at a pH where both are "
              "largely un-ionised is the combination most likely to generate "
              "a sting complaint against that claim."),
    ),

    Formula(
        name="Mattifying gel sunscreen SPF 50",
        category="face_sunscreen",
        ph=5.5,
        actives={"Niacinamide": 2.0, "Phenoxyethanol": 0.9},
        note=("The category the brand is betting on. UV filters sit in IS "
              "4707 Part 4, which this registry does not cover, so the "
              "checker deliberately reports what it has not checked."),
    ),

    Formula(
        name="Anti-dandruff scalp serum",
        category="scalp_serum",
        ph=5.0,
        actives={"Climbazole": 0.4, "Salicylic Acid": 1.5,
                 "Niacinamide": 2.0},
        note=("A leave-on scalp product. Climbazole's leave-on limit was cut "
              "to 0.2% in the 2025 edition while the rinse-off shampoo limit "
              "stayed at 0.5% -- a formula carried over from a shampoo brief "
              "fails here and the number looks unremarkable."),
    ),

    Formula(
        name="Salicylic body lotion, 1%",
        category="body_lotion",
        ph=4.0,
        actives={"Salicylic Acid": 1.0, "Niacinamide": 3.0,
                 "Phenoxyethanol": 0.9},
        note=("1% salicylic acid in a body lotion was compliant under the "
              "2017 edition. The 2025 edition added a 0.5% body-lotion "
              "limit, so the same formula is now non-compliant without a "
              "single ingredient having changed."),
    ),

    Formula(
        name="Legacy preserved cream",
        category="face_cream",
        ph=5.5,
        actives={"Methylparaben": 0.4, "Ethylparaben": 0.3,
                 "Propylparaben": 0.1, "Butylparaben": 0.1,
                 "Niacinamide": 3.0},
        note=("Parabens are capped individually and as a group, and the "
              "butyl/propyl pair shares a third, much lower cap. Four "
              "individually legal numbers can still add up to a blocked "
              "formula."),
    ),

    Formula(
        name="Rinse-off scalp treatment",
        category="rinse_off_hair",
        ph=5.0,
        actives={"Salicylic Acid": 2.5, "Climbazole": 0.5,
                 "Methylisothiazolinone": 0.001},
        note=("Rinse-off is the permissive category: salicylic acid to 3%, "
              "climbazole to 0.5%, and MIT permitted at all. Move any of it "
              "to leave-on and it fails."),
    ),
]
