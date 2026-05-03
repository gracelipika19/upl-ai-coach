def classify_prediction(confidence):
    if confidence > 70:
        return "SAFE"
    elif confidence >= 50:
        return "BALANCED"
    else:
        return "RISKY"

def recommend_strategy(predictions, current_weekly_score, target_score=500):
    avg_confidence = sum([p['confidence'] for p in predictions.values()]) / len(predictions)
    
    gap = target_score - current_weekly_score
    
    if gap > 200:
        recommended = "Aggressive"
    elif gap < 50:
        recommended = "Conservative"
    else:
        recommended = "Balanced"
        
    return {
        "recommended": recommended,
        "avg_confidence": avg_confidence,
        "classifications": {k: classify_prediction(v['confidence']) for k, v in predictions.items()}
    }
