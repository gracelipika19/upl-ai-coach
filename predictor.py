from api_client import get_team_form, get_player_stats
import random

CONTEXT_DATA = {
    "players": {
        "Virat Kohli": {"avg": 50, "strike_rate": 140, "recent_form": 80},
        "Rohit Sharma": {"avg": 45, "strike_rate": 135, "recent_form": 75},
        "Suryakumar Yadav": {"avg": 48, "strike_rate": 150, "recent_form": 85},
        "KL Rahul": {"avg": 47, "strike_rate": 130, "recent_form": 70},
        "Jasprit Bumrah": {"avg": 10, "strike_rate": 0, "recent_form": 90},
        "Ruturaj Gaikwad": {"avg": 40, "strike_rate": 135, "recent_form": 80},
        "MS Dhoni": {"avg": 38, "strike_rate": 135, "recent_form": 65},
        "Ravindra Jadeja": {"avg": 35, "strike_rate": 140, "recent_form": 75},
        "Matheesha Pathirana": {"avg": 20, "strike_rate": 110, "recent_form": 85},
    },
    "teams": {
        "CSK": {"form": 80, "batting": 75, "bowling": 70},
        "MI": {"form": 75, "batting": 78, "bowling": 72},
        "RCB": {"form": 60, "batting": 85, "bowling": 60},
        "RR": {"form": 85, "batting": 80, "bowling": 85},
        "KKR": {"form": 80, "batting": 80, "bowling": 80},
    }
}

def solve_mcq(question, options, context=None):
    if context is None:
        context = CONTEXT_DATA
        
    scores = {}

    for opt in options:
        score = 0

        if opt in context["players"]:
            p = context["players"][opt]
            score = (
                0.5 * p["avg"] +
                0.3 * p["recent_form"] +
                0.2 * p["strike_rate"]
            )

        elif opt in context["teams"]:
            t = context["teams"][opt]
            score = (
                0.4 * t["form"] +
                0.3 * t["batting"] +
                0.3 * t["bowling"]
            )

        else:
            score = 50  # fallback neutral score

        scores[opt] = score

    best = max(scores, key=scores.get) if scores else None
    
    total = sum(scores.values())
    confidence = (scores[best] / total) * 100 if total and best else 0

    # Strategy classification
    sorted_scores = sorted(scores.values(), reverse=True) if scores else [0, 0]
    if len(sorted_scores) > 1:
        diff = sorted_scores[0] - sorted_scores[1]
    else:
        diff = 0

    if diff > 20:
        strategy = "SAFE"
    elif diff > 10:
        strategy = "BALANCED"
    else:
        strategy = "RISKY"

    return {
        "best": best,
        "confidence": confidence,
        "strategy": strategy,
        "scores": scores
    }

def predict_match(team_a, team_b, pitch_type):
    form_a = get_team_form(team_a)
    form_b = get_team_form(team_b)
    
    score_a = form_a['win_rate'] * 100
    score_b = form_b['win_rate'] * 100
    
    if pitch_type == "Spin-friendly":
        if team_a in ["CSK", "KKR"]: score_a += 15
        if team_b in ["CSK", "KKR"]: score_b += 15
    elif pitch_type == "Pace-friendly":
        if team_a in ["MI", "RCB"]: score_a += 15
        if team_b in ["MI", "RCB"]: score_b += 15
        
    total_score = score_a + score_b
    prob_a = (score_a / total_score) * 100 if total_score > 0 else 50
    
    winner = team_a if prob_a >= 50 else team_b
    confidence = max(prob_a, 100 - prob_a)
    
    players_a = get_player_stats(team_a)
    players_b = get_player_stats(team_b)
    all_players = players_a + players_b
    
    batsmen = [p for p in all_players if p['role'] in ['Batsman', 'Allrounder']]
    bowlers = [p for p in all_players if p['role'] in ['Bowler', 'Allrounder']]
    
    batsmen.sort(key=lambda x: x['form'] * x['avg_points'], reverse=True)
    bowlers.sort(key=lambda x: x['form'] * x['avg_points'], reverse=True)
    
    top_batsman = batsmen[0] if batsmen else {"name": "Unknown Batsman", "form": 0.5}
    top_bowler = bowlers[0] if bowlers else {"name": "Unknown Bowler", "form": 0.5}
    
    bat_confidence = top_batsman.get('form', 0.5) * 100
    bowl_confidence = top_bowler.get('form', 0.5) * 100
    
    base_runs = 160
    if pitch_type == "Flat": base_runs += 30
    elif pitch_type == "Balanced": base_runs += 10
    elif pitch_type == "Spin-friendly": base_runs -= 20
    elif pitch_type == "Pace-friendly": base_runs -= 10
    
    run_variation = random.randint(-5, 5)
    lower_bound = int(base_runs + run_variation)
    upper_bound = lower_bound + 20
    runs_range = f"{lower_bound}-{upper_bound}"
    runs_confidence = 65.0 
    
    return {
        "winner": {"prediction": winner, "confidence": min(99.0, confidence)},
        "top_batsman": {"prediction": top_batsman['name'], "confidence": min(99.0, bat_confidence)},
        "top_bowler": {"prediction": top_bowler['name'], "confidence": min(99.0, bowl_confidence)},
        "runs_range": {"prediction": runs_range, "confidence": min(99.0, runs_confidence)},
        "team_a_stats": form_a,
        "team_b_stats": form_b
    }
