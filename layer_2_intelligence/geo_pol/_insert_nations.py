"""One-time script to insert Canada and Switzerland into nations_registry.py"""
import sys

REGISTRY_FILE = "nations_registry.py"

with open(REGISTRY_FILE, encoding="utf-8-sig") as f:
    content = f.read()

# Verify they don't already exist
if "CANADA = _e(" in content:
    print("CANADA already exists, skipping")
    sys.exit(0)

# Find the REGISTRY dict marker
reg_idx = content.find("REGISTRY: Dict[str, GeopoliticalEntity]")
if reg_idx == -1:
    print("ERROR: Could not find REGISTRY dict")
    sys.exit(1)

# Find the last ) before REGISTRY (end of AZERBAIJAN definition)
last_paren = content.rfind(")\n", 0, reg_idx)
if last_paren == -1:
    print("ERROR: Could not find closing paren before REGISTRY")
    sys.exit(1)

insert_point = last_paren + 2  # after ")\n"

canada_switzerland = '''
CANADA = _e(
    name="Canada",
    entity_type=EntityType.COUNTRY,
    official_name="Canada",
    region="Americas",
    subregion="Northern America",
    capital="Ottawa",
    population=41_000_000,
    gdp=2_200_000_000_000,
    gdp_per_capita=53_660,
    gdp_growth_rate=1.5,
    unemployment_rate=5.4,
    inflation_rate=3.4,
    government_type="Federal Parliamentary Constitutional Monarchy",
    political_stability_index=72.0,
    head_of_state="King Charles III (represented by Governor General)",
    head_of_government="Mark Carney",
    major_alliances=["NATO", "Five Eyes", "G7", "NORAD", "CUSMA", "CPTPP", "Commonwealth"],
    major_industries=["Energy", "Mining", "Finance", "Technology", "Agriculture", "Forestry", "Aerospace"],
    trade_partners=["United States", "China", "United Kingdom", "Japan", "Mexico", "Germany"],
    military_expenditure=26_500_000_000,
    military_expenditure_pct_gdp=1.38,
    active_military_personnel=68_000,
    nuclear_capability=False,
    official_languages=["English", "French"],
    major_religions=["Christianity", "Islam", "Hinduism", "Sikhism", "Judaism"],
    energy_sources={"Hydro": 60, "Oil": 17, "Nuclear": 15, "Gas": 5, "Renewables": 3},
    natural_resources=["Oil", "Natural Gas", "Timber", "Uranium", "Potash", "Lithium", "Cobalt", "Nickel"],
    internet_penetration=0.97,
    literacy_rate=0.99,
    human_development_index=0.929,
    gini_coefficient=31.0,
    life_expectancy=82.3,
    cyber_defense_ranking=8,
    cyber_attack_frequency=200,
    cbdc_status="Research phase",
    crypto_adoption_index=0.5,
    water_stress_level="Low",
    attributes={
        "arctic_sovereignty": True,
        "indigenous_reconciliation": "Truth and Reconciliation Commission (ongoing)",
        "energy_self_sufficiency": 1.0,
        "critical_minerals": ["Lithium", "Cobalt", "Potash", "Uranium"],
        "intelligence_alliances": ["Five Eyes", "NORAD"],
    },
)

SWITZERLAND = _e(
    name="Switzerland",
    entity_type=EntityType.COUNTRY,
    official_name="Swiss Confederation",
    region="Europe",
    subregion="Western Europe",
    capital="Bern",
    population=8_800_000,
    gdp=800_000_000_000,
    gdp_per_capita=90_910,
    gdp_growth_rate=1.3,
    unemployment_rate=2.0,
    inflation_rate=1.7,
    government_type="Federal Parliamentary Republic (Direct Democracy)",
    political_stability_index=90.0,
    head_of_state="Federal Council (rotating presidency)",
    major_alliances=["EFTA", "Schengen", "Partnership for Peace", "WTO", "UN"],
    major_industries=["Finance", "Pharmaceuticals", "Technology", "Watchmaking", "Precision Instruments", "Tourism"],
    trade_partners=["Germany", "United States", "France", "Italy", "China", "United Kingdom"],
    military_expenditure=6_500_000_000,
    military_expenditure_pct_gdp=0.81,
    active_military_personnel=21_000,
    nuclear_capability=False,
    official_languages=["German", "French", "Italian", "Romansh"],
    major_religions=["Christianity", "Islam", "Judaism"],
    energy_sources={"Hydro": 36, "Nuclear": 33, "Renewables": 15, "Gas": 12, "Oil": 4},
    natural_resources=["Hydropower", "Timber", "Salt"],
    internet_penetration=0.96,
    literacy_rate=0.99,
    human_development_index=0.962,
    gini_coefficient=33.1,
    life_expectancy=83.4,
    cyber_defense_ranking=7,
    cyber_attack_frequency=500,
    cbdc_status="Pilot (Project Helvetia with BIS)",
    crypto_adoption_index=0.65,
    water_stress_level="Low",
    attributes={
        "neutrality_since": 1815,
        "crypto_valley": "Zug - global blockchain hub",
        "banking_secrecy_index": 0.6,
        "frozen_russian_assets_bn": 50,
        "referendum_frequency_annual": 5.2,
        "finma_aml_fines_annual_m": 50,
        "r_and_d_pct_gdp": 3.5,
    },
)

'''

new_content = content[:insert_point] + canada_switzerland + content[insert_point:]

with open(REGISTRY_FILE, "w", encoding="utf-8-sig") as f:
    f.write(new_content)

print("Inserted CANADA and SWITZERLAND definitions")

# Verify syntax
with open(REGISTRY_FILE, encoding="utf-8-sig") as f:
    verify = f.read()
compile(verify, REGISTRY_FILE, "exec")
print("Syntax check: PASSED")
print(f"CANADA defined: {'CANADA = _e(' in verify}")
print(f"SWITZERLAND defined: {'SWITZERLAND = _e(' in verify}")
