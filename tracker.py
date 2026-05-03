import json
import os

HISTORY_FILE = "data/user_history.json"

def load_history():
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_history(history):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

def add_prediction_result(match, category, predicted, actual):
    history = load_history()
    is_correct = predicted.lower() == actual.lower()
    entry = {
        "match": match,
        "category": category,
        "predicted": predicted,
        "actual": actual,
        "is_correct": is_correct
    }
    history.append(entry)
    save_history(history)
    
def get_accuracy_insights():
    history = load_history()
    if not history:
        return {"overall": 0.0, "categories": {}, "insight": "No prediction history yet. Start predicting!"}
        
    categories = {}
    for entry in history:
        cat = entry['category']
        if cat not in categories:
            categories[cat] = {"correct": 0, "total": 0}
        categories[cat]['total'] += 1
        if entry['is_correct']:
            categories[cat]['correct'] += 1
            
    cat_accuracy = {k: (v['correct']/v['total'])*100 for k, v in categories.items()}
    overall_correct = sum(v['correct'] for v in categories.values())
    overall_total = sum(v['total'] for v in categories.values())
    overall_acc = (overall_correct / overall_total) * 100 if overall_total > 0 else 0.0
    
    weakest_cat = min(cat_accuracy, key=cat_accuracy.get) if cat_accuracy else None
    insight = f"You are weak in {weakest_cat} predictions ({cat_accuracy[weakest_cat]:.1f}% accuracy)." if weakest_cat else "Keep predicting to get insights!"
    
    return {
        "overall": overall_acc,
        "categories": cat_accuracy,
        "insight": insight
    }
