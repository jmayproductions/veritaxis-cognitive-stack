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

def calculate_CA_score(fec_data):
    corp_ratio = fec_data["corporate_contributions"] / fec_data["total_receipts"]
    pac_ratio = fec_data["pac_contributions"] / fec_data["total_receipts"]
    combined = corp_ratio + pac_ratio
    if combined == 0:
        return 1
    elif combined <= 0.05:
        return 2
    elif combined <= 0.20:
        return 4
    elif combined <= 0.40:
        return 6
    elif combined <= 0.70:
        return 8
    else:
        return 10
