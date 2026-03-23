"""
Nation Profile Generator for GeopoliticalEntity
Automates profile creation using World Bank, SIPRI, IMF, and CIA Factbook data.

Usage:
    python generate_nation_profiles.py --nation "Afghanistan" --output nations_registry.py
    python generate_nation_profiles.py --batch nations_list.txt --output nations_registry.py
"""

import argparse
import json
import sys
from typing import Dict, Any, Optional
from pathlib import Path

# Mock data sources (replace with actual API calls in production)
WORLD_BANK_DATA = {
    "Afghanistan": {
        "population": 40099462,
        "gdp": 20.24e9,
        "gdp_per_capita": 507.11,
        "gdp_growth_rate": -20.7,
        "unemployment_rate": 13.3,
        "inflation_rate": 2.3,
        "gini_coefficient": 29.4,
        "life_expectancy": 63.2,
        "literacy_rate": 43.0
    },
    # Add more nations as needed
}

SIPRI_DATA = {
    "Afghanistan": {
        "military_expenditure": 0.19e9,
        "military_expenditure_pct_gdp": 0.9,
        "active_military_personnel": 0  # Taliban forces not counted
    },
}

CIA_FACTBOOK_DATA = {
    "Afghanistan": {
        "official_name": "Islamic Emirate of Afghanistan",
        "capital": "Kabul",
        "region": "Asia",
        "subregion": "Southern Asia",
        "government_type": "Theocratic; the United States does not recognize the Taliban Government",
        "head_of_state": "Mullah Haibatullah AKHUNDZADA",
        "official_languages": ["Dari Persian", "Pashto"],
        "major_religions": ["Sunni Muslim 84.7-89.7%", "Shia Muslim 10-15%"],
        "internet_penetration": 18.4,
        "natural_resources": ["natural gas", "petroleum", "coal", "copper", "chromite", "talc"]
    },
}

IMF_DATA = {
    "Afghanistan": {
        "political_stability_index": -2.5,  # -2.5 to 2.5 scale
        "human_development_index": 0.478
    },
}

ALLIANCE_DATA = {
    "Afghanistan": ["SAARC", "OIC"],
}

CYBER_DATA = {
    "Afghanistan": {
        "cyber_defense_ranking": 180,  # out of 195 nations
        "cyber_attack_frequency": "Low"
    },
}

ADDITIONAL_DATA = {
    "Afghanistan": {
        "nuclear_capability": False,
        "cbdc_status": "None",
        "crypto_adoption_index": 2.1,
        "water_stress_level": "High",
        "energy_sources": ["Hydroelectric", "Imported fossil fuels"],
        "major_industries": ["Agriculture", "Mining", "Textiles"]
    },
}


def get_nation_data(nation_name: str) -> Dict[str, Any]:
    """
    Aggregate data from all sources for a nation.
    
    Args:
        nation_name: Name of the nation (e.g., "Afghanistan")
    
    Returns:
        Dictionary with all nation data
    """
    # In production, this would make actual API calls
    # For now, use mock data
    
    wb_data = WORLD_BANK_DATA.get(nation_name, {})
    sipri_data = SIPRI_DATA.get(nation_name, {})
    cia_data = CIA_FACTBOOK_DATA.get(nation_name, {})
    imf_data = IMF_DATA.get(nation_name, {})
    alliance_data = ALLIANCE_DATA.get(nation_name, [])
    cyber_data = CYBER_DATA.get(nation_name, {})
    additional_data = ADDITIONAL_DATA.get(nation_name, {})
    
    if not wb_data:
        print(f"WARNING: No World Bank data for {nation_name}")
    
    # Merge all data sources
    return {
        "name": nation_name,
        "entity_type": "COUNTRY",
        "official_name": cia_data.get("official_name", nation_name),
        "region": cia_data.get("region", "Unknown"),
        "subregion": cia_data.get("subregion", "Unknown"),
        "capital": cia_data.get("capital", "Unknown"),
        "population": wb_data.get("population", 0),
        "gdp": wb_data.get("gdp", 0.0),
        "gdp_per_capita": wb_data.get("gdp_per_capita", 0.0),
        "gdp_growth_rate": wb_data.get("gdp_growth_rate", 0.0),
        "unemployment_rate": wb_data.get("unemployment_rate", 0.0),
        "inflation_rate": wb_data.get("inflation_rate", 0.0),
        "government_type": cia_data.get("government_type", "Unknown"),
        "political_stability_index": imf_data.get("political_stability_index", 0.0),
        "head_of_state": cia_data.get("head_of_state", "Unknown"),
        "major_alliances": alliance_data,
        "major_industries": additional_data.get("major_industries", []),
        "trade_partners": [],  # To be filled manually or via trade data API
        "military_expenditure": sipri_data.get("military_expenditure", 0.0),
        "military_expenditure_pct_gdp": sipri_data.get("military_expenditure_pct_gdp", 0.0),
        "active_military_personnel": sipri_data.get("active_military_personnel", 0),
        "nuclear_capability": additional_data.get("nuclear_capability", False),
        "official_languages": cia_data.get("official_languages", []),
        "major_religions": cia_data.get("major_religions", []),
        "energy_sources": additional_data.get("energy_sources", []),
        "natural_resources": cia_data.get("natural_resources", []),
        "internet_penetration": cia_data.get("internet_penetration", 0.0),
        "literacy_rate": wb_data.get("literacy_rate", 0.0),
        "human_development_index": imf_data.get("human_development_index", 0.0),
        "gini_coefficient": wb_data.get("gini_coefficient", 0.0),
        "life_expectancy": wb_data.get("life_expectancy", 0.0),
        "cyber_defense_ranking": cyber_data.get("cyber_defense_ranking", 0),
        "cyber_attack_frequency": cyber_data.get("cyber_attack_frequency", "Unknown"),
        "cbdc_status": additional_data.get("cbdc_status", "None"),
        "crypto_adoption_index": additional_data.get("crypto_adoption_index", 0.0),
        "water_stress_level": additional_data.get("water_stress_level", "Unknown")
    }


def generate_python_code(nation_data: Dict[str, Any]) -> str:
    """
    Generate Python code for GeopoliticalEntity definition.
    
    Args:
        nation_data: Dictionary with all nation data
    
    Returns:
        Python code string ready to paste into nations_registry.py
    """
    # Convert nation name to constant name (e.g., "North Korea" -> "NORTH_KOREA")
    const_name = nation_data["name"].upper().replace(" ", "_").replace("-", "_")
    
    # Format lists nicely
    def format_list(items):
        if not items:
            return "[]"
        return "[" + ", ".join(f'"{item}"' for item in items) + "]"
    
    code = f'''
# Generated profile for {nation_data["name"]}
{const_name} = _e(
    name="{nation_data["name"]}",
    entity_type="{nation_data["entity_type"]}",
    official_name="{nation_data["official_name"]}",
    region="{nation_data["region"]}",
    subregion="{nation_data["subregion"]}",
    capital="{nation_data["capital"]}",
    population={nation_data["population"]},
    gdp={nation_data["gdp"]:.2e},
    gdp_per_capita={nation_data["gdp_per_capita"]:.2f},
    gdp_growth_rate={nation_data["gdp_growth_rate"]:.2f},
    unemployment_rate={nation_data["unemployment_rate"]:.2f},
    inflation_rate={nation_data["inflation_rate"]:.2f},
    government_type="{nation_data["government_type"]}",
    political_stability_index={nation_data["political_stability_index"]:.2f},
    head_of_state="{nation_data["head_of_state"]}",
    major_alliances={format_list(nation_data["major_alliances"])},
    major_industries={format_list(nation_data["major_industries"])},
    trade_partners={format_list(nation_data["trade_partners"])},
    military_expenditure={nation_data["military_expenditure"]:.2e},
    military_expenditure_pct_gdp={nation_data["military_expenditure_pct_gdp"]:.2f},
    active_military_personnel={nation_data["active_military_personnel"]},
    nuclear_capability={nation_data["nuclear_capability"]},
    official_languages={format_list(nation_data["official_languages"])},
    major_religions={format_list(nation_data["major_religions"])},
    energy_sources={format_list(nation_data["energy_sources"])},
    natural_resources={format_list(nation_data["natural_resources"])},
    internet_penetration={nation_data["internet_penetration"]:.2f},
    literacy_rate={nation_data["literacy_rate"]:.2f},
    human_development_index={nation_data["human_development_index"]:.3f},
    gini_coefficient={nation_data["gini_coefficient"]:.2f},
    life_expectancy={nation_data["life_expectancy"]:.2f},
    cyber_defense_ranking={nation_data["cyber_defense_ranking"]},
    cyber_attack_frequency="{nation_data["cyber_attack_frequency"]}",
    cbdc_status="{nation_data["cbdc_status"]}",
    crypto_adoption_index={nation_data["crypto_adoption_index"]:.2f},
    water_stress_level="{nation_data["water_stress_level"]}"
)
'''
    return code


def main():
    parser = argparse.ArgumentParser(description="Generate GeopoliticalEntity nation profiles")
    parser.add_argument("--nation", type=str, help="Single nation name to generate")
    parser.add_argument("--batch", type=Path, help="File with list of nation names (one per line)")
    parser.add_argument("--output", type=Path, default=Path("generated_profiles.py"), 
                       help="Output file for generated Python code")
    parser.add_argument("--json", action="store_true", help="Output JSON format instead of Python")
    
    args = parser.parse_args()
    
    nations_to_process = []
    
    if args.nation:
        nations_to_process = [args.nation]
    elif args.batch:
        if not args.batch.exists():
            print(f"ERROR: Batch file {args.batch} not found")
            sys.exit(1)
        with open(args.batch) as f:
            nations_to_process = [line.strip() for line in f if line.strip()]
    else:
        print("ERROR: Must specify --nation or --batch")
        parser.print_help()
        sys.exit(1)
    
    print(f"Processing {len(nations_to_process)} nation(s)...")
    
    all_data = []
    all_code = []
    
    for nation in nations_to_process:
        print(f"\n=== Processing: {nation} ===")
        try:
            nation_data = get_nation_data(nation)
            all_data.append(nation_data)
            
            if args.json:
                print(json.dumps(nation_data, indent=2))
            else:
                code = generate_python_code(nation_data)
                all_code.append(code)
                print(code)
        except Exception as e:
            print(f"ERROR processing {nation}: {e}")
            continue
    
    # Write to output file
    if args.json:
        with open(args.output, 'w') as f:
            json.dump(all_data, f, indent=2)
        print(f"\n✅ JSON data written to {args.output}")
    else:
        with open(args.output, 'w') as f:
            f.write("# Auto-generated GeopoliticalEntity profiles\n")
            f.write("# Generated using generate_nation_profiles.py\n")
            f.write("# Data sources: World Bank 2023, SIPRI 2023, IMF WEO 2024, CIA Factbook\n\n")
            f.write("from nations_registry import _e\n\n")
            for code in all_code:
                f.write(code)
        print(f"\n✅ Python code written to {args.output}")
    
    print(f"\n✅ Successfully processed {len(all_data)}/{len(nations_to_process)} nations")


if __name__ == "__main__":
    main()
