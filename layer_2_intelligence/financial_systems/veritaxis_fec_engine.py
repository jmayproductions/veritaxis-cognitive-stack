def simulate_fec_summary(name):
    """Simulate FEC data enrichment logic for Veritaxis scoring"""
    candidate_stub = {
        "Bernie Sanders": {
            "candidate_id": "S4VT00033",
            "total_receipts": 23000000,
            "pac_contributions": 0,
            "individual_contributions": 22000000,
            "corporate_contributions": 0
        },
        "Joe Manchin": {
            "candidate_id": "S0WV00090",
            "total_receipts": 11500000,
            "pac_contributions": 4500000,
            "individual_contributions": 3000000,
            "corporate_contributions": 4000000
        }
    }

    data = candidate_stub.get(name)
    if not data:
        return {"error": "Candidate not found in mock db."}

    pac_ratio = data["pac_contributions"] / data["total_receipts"]
    corp_ratio = data["corporate_contributions"] / data["total_receipts"]

    if pac_ratio == 0 and corp_ratio == 0:
        modifier = +3.0
        flag = "Rejects Corporate/PAC Contributions"
    elif pac_ratio > 0.25 or corp_ratio > 0.25:
        modifier = -3.0
        flag = "High PAC/Corporate Influence"
    else:
        modifier = 0.0
        flag = "Mixed Source Funding"

    return {
        "candidate_id": data["candidate_id"],
        "total_receipts": data["total_receipts"],
        "individual_contributions": data["individual_contributions"],
        "corporate_contributions": data["corporate_contributions"],
        "pac_contributions": data["pac_contributions"],
        "esa_modifier": modifier,
        "trigger_flag": flag
    }
import requests

FEC_API_KEY = "Hb7cnw4ZU2JpqNdMr0AM6pYlm1fZgUSr3LG1ykRr"
BASE_URL = "https://api.open.fec.gov/v1"

def get_candidate_financials(candidate_id, cycle=2024):
    url = f"{BASE_URL}/candidate/{candidate_id}/totals/"
    params = {
        "api_key": FEC_API_KEY,
        "election_full": True,
        "cycle": cycle
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        response_data = response.json()
        if "results" not in response_data or not response_data["results"]:
            return {"error": "No results found in API response."}

        data = response_data["results"][0]

        pac = data.get("pac_contributions", 0)
        corp = data.get("other_political_committee_contributions", 0)
        indiv = data.get("individual_contributions", 0)
        total = data.get("receipts", 1)

        pac_ratio = pac / total
        corp_ratio = corp / total

        if pac_ratio == 0 and corp_ratio == 0:
            modifier = +3.0
            flag = "Rejects Corporate/PAC Contributions"
        elif pac_ratio > 0.25 or corp_ratio > 0.25:
            modifier = -3.0
            flag = "High PAC/Corporate Influence"
        else:
            modifier = 0.0
            flag = "Mixed Source Funding"

        return {
            "candidate_id": candidate_id,
            "total_receipts": total,
            "individual_contributions": indiv,
            "corporate_contributions": corp,
            "pac_contributions": pac,
            "esa_modifier": modifier,
            "trigger_flag": flag
        }

    except Exception as e:
        return {"error": str(e)}
