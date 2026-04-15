import random

# =========================================================
# CONFIG: 1 = enabled, 0 = disabled
# =========================================================

mappool = {
    # Story / core
    "T_Killhouse": 1,
    "T_Deposit": 1,
    "T_Financier": 1,
    "T_Withdrawal": 1,
    "T_Blacksite": 1,
    "T_Lakehouse": 1,
    "T_Scientist": 1,
    "T_SCRS": 1,
    "T_BlackDusk": 1,

    # Night Heists
    "R_Auction": 0,
    "R_Gala": 0,
    "R_Cache": 0,

    # Freelance Heists
    "F_Setup": 0,
    "F_Lockup": 0,
    "F_Score": 0,
}

tacticspool = {
    "Stealth": 1,
    "Loud": 1,
}

# Optional: uncomment for repeatable results
# random.seed(12345)

# =========================================================
# DISPLAY NAMES
# =========================================================

MISSION_NAMES = {
    "T_Killhouse": "The Killhouse",
    "T_Deposit": "The Deposit",
    "T_Financier": "The Financier",
    "T_Withdrawal": "The Withdrawal",
    "T_Blacksite": "The Blacksite",
    "T_Lakehouse": "The Lakehouse",
    "T_Scientist": "The Scientist",
    "T_SCRS": "The SCRS",
    "T_BlackDusk": "Black Dusk",
    "R_Auction": "The Auction",
    "R_Gala": "The Gala",
    "R_Cache": "The Cache",
    "F_Setup": "The Setup",
    "F_Lockup": "The Lockup",
    "F_Score": "The Score",
}

ALL_MISSIONS = set(MISSION_NAMES.keys())

# Black Dusk daily challenges are loud-only
MISSION_TACTIC_RESTRICTIONS = {
    "T_BlackDusk": {"Loud"},
}

# =========================================================
# UTIL
# =========================================================

def validate_bit_pool(pool, pool_name):
    for key, value in pool.items():
        if value not in (0, 1):
            raise ValueError(f"{pool_name}[{key!r}] must be 0 or 1, got {value!r}")

def enabled_keys(pool):
    return [k for k, v in pool.items() if v == 1]

def get_valid_map_tactic_pairs(mappool, tacticspool):
    enabled_maps = enabled_keys(mappool)
    enabled_tactics = enabled_keys(tacticspool)

    pairs = []
    for mission in enabled_maps:
        allowed_tactics = MISSION_TACTIC_RESTRICTIONS.get(mission, {"Stealth", "Loud"})
        for tactic in enabled_tactics:
            if tactic in allowed_tactics:
                pairs.append((mission, tactic))
    return pairs

def mission_set(*names):
    return set(names)

def eligible_for_modifier(mod, mission, tactic):
    # tactic check
    if tactic not in mod["tactics"]:
        return False

    # include check
    include = mod.get("include")
    if include is not None and mission not in include:
        return False

    # common exclude check
    exclude = mod.get("exclude", set())
    if mission in exclude:
        return False

    # tactic-specific exclude check
    exclude_by_tactic = mod.get("exclude_by_tactic", {})
    if mission in exclude_by_tactic.get(tactic, set()):
        return False

    return True

def takedown_limit_for_mission(mission):
    if mission == "T_SCRS":
        return 6
    return 4

def render_text(template, mission):
    if "{X}" in template:
        return template.replace("{X}", str(takedown_limit_for_mission(mission)))
    return template

# =========================================================
# MODIFIERS
# effect = gameplay effect
# desc   = paraphrased in-game flavor text
# =========================================================

MODIFIERS = [
    {
        "name": "No Aegis Armor",
        "tactics": {"Loud"},
        "effect": "Do not bring III-Aegis armor.",
        "desc": "Top-tier armor is banned for this run.",
    },
    {
        "name": "No Suppressors",
        "tactics": {"Stealth"},
        "effect": "Do not use suppressed weapons.",
        "desc": "Silencers are off-limits for this mission.",
    },
    {
        "name": "No Safecracking",
        "tactics": {"Stealth"},
        "include": mission_set("F_Setup", "T_Financier", "T_Deposit", "R_Cache", "T_SCRS"),
        "effect": "Do not crack safes manually.",
        "desc": "You must solve the mission without manual safecracking.",
    },
    {
        "name": "No Scrambler",
        "tactics": {"Stealth"},
        "exclude": mission_set("F_Lockup", "T_Financier", "T_Lakehouse", "T_Scientist", "T_SCRS", "T_Killhouse"),
        "effect": "Do not bring a keycard scrambler.",
        "desc": "Scramblers are banned for this challenge.",
    },
    {
        "name": "Bloodless",
        "tactics": {"Stealth"},
        "exclude": mission_set("T_Scientist"),
        "effect": "Do not kill anyone.",
        "desc": "Keep the mission completely clean.",
    },
    {
        "name": "Unskilled",
        "tactics": {"Stealth", "Loud"},
        "exclude": mission_set("F_Setup", "F_Lockup"),
        "effect": "Use a character with 40 perk points or fewer.",
        "desc": "Run the mission with a limited-skill build.",
    },
    {
        "name": "Small Arms Only",
        "tactics": {"Loud"},
        "exclude": mission_set("F_Score", "T_Killhouse"),
        "effect": "Only pistols and SMGs are allowed.",
        "desc": "Keep your loud loadout compact and light.",
    },
    {
        "name": "Criminal Arsenal",
        "tactics": {"Loud"},
        "exclude": mission_set("T_Killhouse"),
        "effect": "Only UP9, F57, Sawblade, and MM20 are allowed.",
        "desc": "Use a restricted criminal-grade weapon set.",
    },
    {
        "name": "No Hybrid Classes",
        "tactics": {"Stealth", "Loud"},
        "exclude_by_tactic": {
            "Stealth": mission_set("F_Lockup"),
            "Loud": mission_set("F_Lockup", "F_Score", "T_Blacksite"),
        },
        "effect": "Use a build with only one class perk line.",
        "desc": "No hybrid setups. Stick to a single specialization.",
    },
    {
        "name": "Cascade Arsenal",
        "tactics": {"Stealth", "Loud"},
        "exclude_by_tactic": {
            "Stealth": mission_set("T_Killhouse"),
            "Loud": mission_set("F_Lockup", "F_Score", "T_Killhouse"),
        },
        "effect": "Only Raven, CH-A, and 480 MCS are allowed.",
        "desc": "Use only this restricted Cascade weapon pool.",
    },
    {
        "name": "Armera Arsenal",
        "tactics": {"Loud"},
        "exclude": mission_set("F_Score", "T_Killhouse"),
        "effect": "Only Sawblade and MM20 are allowed.",
        "desc": "Your loud loadout is limited to Armera weapons only.",
    },
    {
        "name": "No Equipment Bags",
        "tactics": {"Loud"},
        "effect": "Do not use an equipment bag.",
        "desc": "Everything must fit in your normal inventory.",
    },
    {
        "name": "No Interrogation",
        "tactics": {"Stealth"},
        "include": mission_set("T_Financier", "T_Deposit", "T_Lakehouse", "T_Killhouse"),
        "effect": "Do not interrogate NPCs.",
        "desc": "No questioning anyone during the run.",
    },
    {
        "name": "No Heavy Armor",
        "tactics": {"Loud"},
        "exclude": mission_set("F_Score"),
        "effect": "Do not bring III-A Frontline or III-Aegis armor.",
        "desc": "Heavy armor is banned for this challenge.",
    },
    {
        "name": "No Lockpicks",
        "tactics": {"Stealth"},
        "exclude": mission_set("F_Setup", "T_Blacksite", "R_Gala", "R_Cache", "T_Scientist", "T_Killhouse"),
        "effect": "Do not bring lockpicks.",
        "desc": "You must clear the mission without lockpicks.",
    },
    {
        "name": "Inexperienced",
        "tactics": {"Stealth", "Loud"},
        "exclude_by_tactic": {
            "Stealth": mission_set("F_Setup", "R_Gala"),
            "Loud": mission_set("F_Lockup", "F_Score", "T_Blacksite", "T_Financier"),
        },
        "effect": "Use a character with 25 perk points or fewer.",
        "desc": "Play the mission with a very limited build.",
    },
    {
        "name": "No Explosives",
        "tactics": {"Loud"},
        "exclude": mission_set("T_Killhouse"),
        "effect": "Do not bring explosives or Thumpers.",
        "desc": "No explosive tools or weapons are allowed.",
    },
    {
        "name": "Takedown Limit",
        "tactics": {"Stealth"},
        "include": mission_set("F_Setup", "F_Lockup", "R_Auction", "T_Lakehouse", "T_Withdrawal", "T_SCRS"),
        "effect": "Do not neutralize more than {X} NPCs.",
        "desc": "You only get {X} takedowns. Use them carefully.",
    },
    {
        "name": "No Knockouts",
        "tactics": {"Stealth"},
        "include": mission_set("T_Scientist"),
        "effect": "Do not knock out NPCs.",
        "desc": "Finish the mission without knocking anyone out.",
    },
    {
        "name": "No Moving Bodies",
        "tactics": {"Stealth"},
        "exclude": mission_set("T_Blacksite", "R_Cache", "T_Scientist", "T_SCRS"),
        "effect": "Do not move or bag bodies.",
        "desc": "Where a body falls is where it stays.",
    },
    {
        "name": "No Disguise",
        "tactics": {"Stealth"},
        "include": mission_set("F_Setup", "R_Auction"),
        "effect": "Do not use disguises.",
        "desc": "No outfit swaps, no pretending.",
    },
]
# =========================================================
# MAIN GENERATOR
# =========================================================

def generate_daily_challenge():
    validate_bit_pool(mappool, "mappool")
    validate_bit_pool(tacticspool, "tacticspool")

    valid_pairs = get_valid_map_tactic_pairs(mappool, tacticspool)
    if not valid_pairs:
        raise RuntimeError("No valid map+tactic combinations are enabled.")

    mission, tactic = random.choice(valid_pairs)

    eligible_mods = [m for m in MODIFIERS if eligible_for_modifier(m, mission, tactic)]
    if len(eligible_mods) < 3:
        raise RuntimeError(
            f"Not enough eligible modifiers for {MISSION_NAMES[mission]} / {tactic}. "
            f"Found only {len(eligible_mods)}."
        )

    chosen_mods = random.sample(eligible_mods, 3)

    print("=" * 60)
    print("ENTRY POINT - CUSTOM DAILY CHALLENGE GENERATOR")
    print("=" * 60)
    print(f"Map Code : {mission}")
    print(f"Map Name : {MISSION_NAMES[mission]}")
    print(f"Tactic   : {tactic}")
    print("-" * 60)
    print("Modifiers:")
    for i, mod in enumerate(chosen_mods, start=1):
        effect = render_text(mod["effect"], mission)
        desc = render_text(mod["desc"], mission)
        print(f"{i}. {mod['name']}")
        print(f"   Effect      : {effect}")
        print(f"   Description : {desc}")
        print()
    print("=" * 60)

if __name__ == "__main__":
    generate_daily_challenge()