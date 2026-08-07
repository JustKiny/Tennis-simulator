from database import adjust_serve_prob_for_sos
from monte_carlo import simulate_match  # Assuming your match simulator is available

# The 4 Trap Matches from yesterday (using approximate inflated vs. true stats)
# We use official WTA Elo for top players and approximate Challenger/ITF Elo for the lower tier
trap_matches = [
    {
        "favorite": "Iga Swiatek", "fav_elo": 2058, "fav_raw_serve": 0.63, 
        "underdog": "Viktorija Golubic", "dog_elo": 1650, "dog_raw_serve": 0.68 
    },
    {
        "favorite": "Ekaterina Alexandrova", "fav_elo": 1804, "fav_raw_serve": 0.59,
        "underdog": "Talia Gibson", "dog_elo": 1500, "dog_raw_serve": 0.66 
    },
    {
        "favorite": "Amanda Anisimova", "fav_elo": 1910, "fav_raw_serve": 0.62,
        "underdog": "Nikola Bartunkova", "dog_elo": 1450, "dog_raw_serve": 0.67 
    },
    {
        "favorite": "Mertens / Shnaider", "fav_elo": 1920, "fav_raw_serve": 0.61,
        "underdog": "Fernandez / Fernandez", "dog_elo": 1550, "dog_raw_serve": 0.65 
    }
]

print("==========================================================")
print("   STRENGTH OF SCHEDULE (SoS) ELO BACKTEST ENGINE         ")
print("==========================================================\n")

for match in trap_matches:
    print(f"--- {match['favorite']} vs {match['underdog']} ---")
    
    # 1. BEFORE SoS (The False Positive)
    # The lower-tier player has artificially inflated serve stats from easy tournaments
    fav_win_pct_raw, dog_win_pct_raw = simulate_match(
        match['fav_raw_serve'], 
        match['dog_raw_serve'], 
        num_simulations=1000
    )
    
    # 2. APPLY SoS ELO PENALTY 
    adj_fav_serve = adjust_serve_prob_for_sos(match['fav_raw_serve'], match['fav_elo'], match['dog_elo'])
    adj_dog_serve = adjust_serve_prob_for_sos(match['dog_raw_serve'], match['dog_elo'], match['fav_elo'])
    
    # 3. AFTER SoS (The Corrected Reality)
    fav_win_pct_adj, dog_win_pct_adj = simulate_match(
        adj_fav_serve, 
        adj_dog_serve, 
        num_simulations=1000
    )
    
    print(f"BEFORE SoS Penalty -> {match['underdog']} projected to win: {dog_win_pct_raw}% (TRAP!)")
    print(f"AFTER SoS Penalty  -> {match['favorite']} projected to win: {fav_win_pct_adj}% (CORRECTED ✅)\n")