#
# report_rules.py - the knowledge base. domain vocabulary lives here and only here.
#
# three tiers: facts come from the report (material_stone), derived concepts
# are built from facts (inorganic, structural_risk), and violations are
# derived concepts whose name starts with "invalid:"
#

MATERIALS = {"stone", "ceramic", "metal", "wood", "textile"}
# insects and tarnish were added in Lab 4 Part E
DAMAGE = {"crack", "loose_base", "fading", "rot", "corrosion", "insects", "tarnish"}
SEVERITIES = {"none", "minor", "major"}


def rule(conclusion, *premises):
    return (frozenset(premises), conclusion)


CLAUSES = [
    # material classes
    rule("inorganic", "material_stone"),
    rule("inorganic", "material_ceramic"),
    rule("inorganic", "material_metal"),
    rule("organic", "material_wood"),
    rule("organic", "material_textile"),
    # everything that isn't metal. Horn clauses can't say "not metal", so the
    # class is spelled out one material at a time instead
    rule("nonmetal", "material_stone"),
    rule("nonmetal", "material_ceramic"),
    rule("nonmetal", "material_wood"),
    rule("nonmetal", "material_textile"),
    # any damage type counts as damage
    *[rule("has_damage", f"damage_{d}") for d in sorted(DAMAGE)],
    # derived concept
    rule("structural_risk", "damage_crack", "damage_loose_base"),
    # integrity constraints: a conclusion starting with "invalid:" is a violation
    rule("invalid:rot_on_inorganic", "damage_rot", "inorganic"),
    rule("invalid:corrosion_on_organic", "damage_corrosion", "organic"),
    rule("invalid:none_but_damaged", "severity_none", "has_damage"),
    rule("invalid:structural_risk_marked_minor", "structural_risk", "severity_minor"),
    # Part E: my own rules
    # wood-boring beetles and moths feed on organic material, they can't eat stone or metal
    rule("invalid:insects_on_inorganic", "damage_insects", "inorganic"),
    # tarnish is a reaction on a metal surface (silver, copper, brass), nothing else tarnishes
    rule("invalid:tarnish_on_nonmetal", "damage_tarnish", "nonmetal"),
]
