def simulate_strategies(predictions):
    total_expected_base = sum([(p['confidence'] / 100.0) * 100 for p in predictions.values()])
    
    safe_expected = (total_expected_base * 0.8) * 0.9 + (total_expected_base * 0.2) * 0.1
    balanced_expected = (total_expected_base * 1.0) * 0.75 + (total_expected_base * 0.3) * 0.25
    aggressive_expected = (total_expected_base * 1.2) * 0.6 + (total_expected_base * 0.1) * 0.4
    
    return {
        "Safe Strategy": {"Expected Points": round(safe_expected, 1), "Risk Level": "Low"},
        "Balanced Strategy": {"Expected Points": round(balanced_expected, 1), "Risk Level": "Medium"},
        "Aggressive Strategy": {"Expected Points": round(aggressive_expected, 1), "Risk Level": "High"}
    }
