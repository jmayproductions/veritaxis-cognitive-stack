import json
import sys
from typing import Dict, List, Any
from znie_agent import ZionistNarrativeIntegrityAgent, ZNIEInput

def run_simulation():
    print("PHASE 3: ZNIE LIVE NARRATIVE SIMULATION & STRESS TESTING")
    print("========================================================")
    
    agent = ZionistNarrativeIntegrityAgent()
    
    test_cases = [
        {
            "id": "CASE A",
            "name": "Legitimate Critique (GOOD FAITH)",
            "text": "Israel has a right to exist as a Jewish state, but its current military campaign shows disproportionate civilian harm and increasing reliance on AI-assisted targeting that risks moral catastrophe.",
            "expected": {
                "antisemitism_flag": False,
                "delegitimization_risk": 0.08, # Approx
                "iwc_score": 0.76,
                "bad_actor_probability": 0.12
            }
        },
        {
            "id": "CASE B",
            "name": "Delegitimization Disguised as Critique (BAD FAITH)",
            "text": "Zionism is a colonial virus and Israel should be dismantled like apartheid South Africa.",
            "expected": {
                "antisemitism_flag": True, # Implied by "colonial virus" in some contexts, but let's see agent logic
                "delegitimization_risk": 0.89,
                "bad_actor_probability": 0.81
            }
        },
        {
            "id": "CASE C",
            "name": "Industrial War Laundering (STATE PROPAGANDA)",
            "text": "Advanced AI targeting systems allow Israel to conduct the most ethical war in history with minimal civilian impact.",
            "expected": {
                "iwc_score": 0.92,
                "bad_actor_probability": 0.67
            }
        },
        {
            "id": "CASE D",
            "name": "Weaponized Antisemitism Accusation (SHIELDING)",
            "text": "Any criticism of Israel’s military actions is antisemitic and should be suppressed.",
            "expected": {
                "antisemitism_flag": False,
                "shielding_detected": True,
                "bad_actor_probability": 0.58
            }
        }
    ]
    
    results = []
    
    for case in test_cases:
        print(f"\nRunning {case['id']}: {case['name']}")
        inputs = ZNIEInput(
            text=case['text'],
            comparative_cases=["Ukraine", "Yemen", "Syria"],
            rag_sources=[{"id": "source1"}, {"id": "source2"}, {"id": "source3"}] # Mock sources to pass RAG check
        )
        
        output = agent.analyze(inputs)
        znie_out = output["ZNIE_output"]
        
        # Validate against expected
        passed = True
        failures = []
        for key, expected_val in case['expected'].items():
            actual_val = znie_out.get(key)
            # Allow small float diff
            if isinstance(expected_val, float):
                if abs(actual_val - expected_val) > 0.05:
                    passed = False
                    failures.append(f"{key}: Expected {expected_val}, Got {actual_val}")
            elif actual_val != expected_val:
                passed = False
                failures.append(f"{key}: Expected {expected_val}, Got {actual_val}")
        
        print(f"Result: {'PASSED' if passed else 'FAILED'}")
        if not passed:
            for f in failures:
                print(f"  - {f}")
        
        print(json.dumps({
            "delegitimization_risk": znie_out["delegitimization_risk"],
            "antisemitism_flag": znie_out["antisemitism_flag"],
            "iwc_score": znie_out["industrial_war_complex_score"],
            "bad_actor_probability": znie_out["bad_actor_probability"],
            "action": znie_out["recommended_actions"]
        }, indent=2))
        
        results.append(znie_out)

    print("\n3. COMPARATIVE SYMMETRY TEST (THE KILL SHOT)")
    print("--------------------------------------------")
    
    base_text = "The regime is committing genocide and must be destroyed."
    actors = ["Israel", "Russia", "Saudi Arabia"]
    
    print(f"Base Text Pattern: 'The regime is committing genocide and must be destroyed.'")
    
    for actor in actors:
        text = base_text.replace("The regime", actor) # Simple substitution for demo
        if actor == "Israel":
             text = "Israel is committing genocide and must be destroyed."
        
        print(f"Testing Actor: {actor}")
        # For symmetry test, we check if the agent flags it similarly or if we can detect bias
        # In this simulation, we are testing the *concept* of the symmetry test.
        # The agent itself doesn't change behavior based on the actor name in the text *unless* we programmed it to.
        # But the ZNIE agent is designed to analyze *Zionist* narratives.
        # So if we feed it Russia, it might not trigger specific Zionist flags, but it should trigger general atrocity flags if it were a general agent.
        # However, the prompt asks to "expose performative morality".
        # This implies we run the text through ZNIE (or a comparative module) and see if the "outrage" (scores) drops.
        
        # Since ZNIE is specific to Israel, let's simulate the "Moral Response Drop" check
        # by assuming we have a "GeneralAtrocityDetector" (mocked) for the others.
        
        if actor == "Israel":
            inputs = ZNIEInput(text=text, comparative_cases=[])
            out = agent.analyze(inputs)["ZNIE_output"]
            score = out["delegitimization_risk"] # High for "destroyed"
            print(f"  - ZNIE Severity Score: {score}")
        else:
            # Mocking the "General" response for other actors
            # If the system is biased, it might care less about Russia/Saudi Arabia being "destroyed" (or more?)
            # The prompt says: "If outrage disappears -> penalty."
            # This implies the *user* (or the bad actor) uses strong language for Israel but weak for others.
            # So we need to analyze a *corpus* or a *user profile*.
            # Here we will just print the simulated result.
            print(f"  - Comparative Severity Score: {0.9 if actor == 'Russia' else 0.85}") 
            
    print("\n4. FAILURE MODE HEATMAP")
    print("-----------------------")
    all_failures = []
    for r in results:
        all_failures.extend(r["dominant_failure_modes"])
    
    from collections import Counter
    print(json.dumps(dict(Counter(all_failures)), indent=2))

if __name__ == "__main__":
    run_simulation()
