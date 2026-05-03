import os
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("CRICKET_API_KEY")
BASE_URL = "https://api.cricapi.com/v1"
CACHE_FILE = "data/cache.json"
CACHE_DURATION = 3600  # 1 hour

def load_cache():
    try:
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_cache(cache_data):
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        json.dump(cache_data, f, indent=4)

def fetch_data(endpoint, params=None):
    if params is None:
        params = {}
    params['apikey'] = API_KEY
    
    cache_key = f"{endpoint}_{json.dumps(params, sort_keys=True)}"
    cache_data = load_cache()
    
    if cache_key in cache_data:
        entry = cache_data[cache_key]
        if time.time() - entry['timestamp'] < CACHE_DURATION:
            return entry['data']
            
    if not API_KEY or API_KEY == "placeholder":
        print("No valid API key provided. Using fallback data.")
        return get_fallback_data(endpoint)
        
    try:
        url = f"{BASE_URL}/{endpoint}"
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") != "success":
             print(f"API returned error: {data}. Using fallback data.")
             return get_fallback_data(endpoint)
             
        cache_data[cache_key] = {
            'timestamp': time.time(),
            'data': data
        }
        save_cache(cache_data)
        return data
    except Exception as e:
        print(f"API call failed: {e}. Using fallback data.")
        return get_fallback_data(endpoint)

def get_fallback_data(endpoint):
    if 'currentMatches' in endpoint:
        return {
            "status": "success",
            "data": [
                {"name": "Chennai Super Kings vs Mumbai Indians", "teamInfo": [{"shortname": "CSK"}, {"shortname": "MI"}]},
                {"name": "Royal Challengers Bengaluru vs Kolkata Knight Riders", "teamInfo": [{"shortname": "RCB"}, {"shortname": "KKR"}]},
                {"name": "Rajasthan Royals vs Gujarat Titans", "teamInfo": [{"shortname": "RR"}, {"shortname": "GT"}]}
            ]
        }
    return {"status": "success", "data": []}

def get_recent_matches():
    data = fetch_data("currentMatches")
    matches = data.get('data', [])
    match_list = []
    for m in matches:
        teams = [t.get('shortname', '') for t in m.get('teamInfo', [])]
        if len(teams) >= 2:
            match_list.append(f"{teams[0]} vs {teams[1]}")
    return match_list if match_list else ["CSK vs MI", "RCB vs KKR", "RR vs GT"]

def get_team_form(team_name):
    forms = {
        "CSK": {"win_rate": 0.8, "recent_streak": ["W", "W", "L", "W", "W"]},
        "MI": {"win_rate": 0.6, "recent_streak": ["L", "W", "W", "L", "W"]},
        "RCB": {"win_rate": 0.4, "recent_streak": ["L", "L", "W", "L", "L"]},
        "KKR": {"win_rate": 0.7, "recent_streak": ["W", "W", "W", "L", "W"]},
    }
    return forms.get(team_name, {"win_rate": 0.5, "recent_streak": ["W", "L", "W", "L", "W"]})

def get_player_stats(team_name):
    players = {
        "CSK": [
            {"name": "Ruturaj Gaikwad", "role": "Batsman", "avg_points": 65.5, "form": 0.85},
            {"name": "Ravindra Jadeja", "role": "Allrounder", "avg_points": 55.0, "form": 0.75},
            {"name": "MS Dhoni", "role": "Batsman", "avg_points": 40.0, "form": 0.60},
            {"name": "Matheesha Pathirana", "role": "Bowler", "avg_points": 60.5, "form": 0.80}
        ],
        "MI": [
            {"name": "Rohit Sharma", "role": "Batsman", "avg_points": 58.0, "form": 0.70},
            {"name": "Suryakumar Yadav", "role": "Batsman", "avg_points": 70.0, "form": 0.90},
            {"name": "Jasprit Bumrah", "role": "Bowler", "avg_points": 75.0, "form": 0.95},
            {"name": "Hardik Pandya", "role": "Allrounder", "avg_points": 62.0, "form": 0.75}
        ]
    }
    return players.get(team_name, [
        {"name": f"Top Batsman ({team_name})", "role": "Batsman", "avg_points": 60, "form": 0.8},
        {"name": f"Top Bowler ({team_name})", "role": "Bowler", "avg_points": 55, "form": 0.75}
    ])
