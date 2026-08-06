import numpy as np

def simulate_game(server_win_prob):
    """Simulate a single tennis game."""
    server_points = 0
    returner_points = 0
    
    while True:
        # Random number between 0 and 1. If less than probability, server wins point.
        if np.random.random() < server_win_prob:
            server_points += 1
        else:
            returner_points += 1
            
        # Win condition: 4 points (which is "Game") AND leading by at least 2
        if server_points >= 4 and (server_points - returner_points) >= 2:
            return 1 # Server wins game
        elif returner_points >= 4 and (returner_points - server_points) >= 2:
            return 0 # Returner wins game

def simulate_tiebreaker(server_prob, returner_prob):
    """Simulate a 7-point tiebreaker."""
    points_a = 0
    points_b = 0
    total_points = 0
    
    while True:
        # In a tiebreaker, serving alternates (Player A serves point 1, B serves 2 & 3, A serves 4 & 5...)
        serving = "A" if (total_points % 4 == 0) or (total_points % 4 == 3) else "B"
        
        if serving == "A":
            if np.random.random() < server_prob:
                points_a += 1
            else:
                points_b += 1
        else:
            if np.random.random() < returner_prob:
                points_b += 1
            else:
                points_a += 1
                
        total_points += 1
        
        # Win condition: First to 7, win by 2
        if points_a >= 7 and (points_a - points_b) >= 2:
            return 1 # Player A wins tiebreak
        elif points_b >= 7 and (points_b - points_a) >= 2:
            return 0 # Player B wins tiebreak

def simulate_set(prob_a, prob_b, server):
    """Simulate a single set (first to 6 games, win by 2, or tiebreak)."""
    games_a = 0
    games_b = 0
    
    while True:
        if games_a == 6 and games_b == 6:
            # Play a tiebreaker
            return simulate_tiebreaker(prob_a, prob_b)
            
        if server == "A":
            if simulate_game(prob_a):
                games_a += 1
            else:
                games_b += 1
            server = "B" # Switch server
        else:
            if simulate_game(prob_b):
                games_b += 1
            else:
                games_a += 1
            server = "A" # Switch server
            
        # Win condition for a set
        if games_a >= 6 and (games_a - games_b) >= 2:
            return 1 # Player A wins set
        elif games_b >= 6 and (games_b - games_a) >= 2:
            return 0 # Player B wins set

def simulate_match(prob_a, prob_b, num_simulations=10000):
    """Run Monte Carlo simulation for best-of-3 sets match (Challenger level)."""
    player_a_wins = 0
    
    for _ in range(num_simulations):
        sets_a = 0
        sets_b = 0
        server = "A" # Assume Player A serves first (can be randomized later)
        
        while sets_a < 2 and sets_b < 2:
            set_winner = simulate_set(prob_a, prob_b, server)
            if set_winner == 1:
                sets_a += 1
            else:
                sets_b += 1
                
        if sets_a == 2:
            player_a_wins += 1
            
    a_win_pct = (player_a_wins / num_simulations) * 100
    b_win_pct = 100 - a_win_pct
    return round(a_win_pct, 2), round(b_win_pct, 2)
def run_monte_carlo_simulation(player_a_name, player_b_name, surface):
    """
    Wrapper function called by aggregator.py.
    Passes serve probabilities to simulate_match and returns Player A's win probability as a decimal.
    """
    # Baseline serve point probabilities (these can be pulled dynamically from database.py)
    prob_a = 0.68  # Player A serve point win rate
    prob_b = 0.62  # Player B serve point win rate
    
    a_win_pct, b_win_pct = simulate_match(prob_a, prob_b, num_simulations=10000)
    
    # Convert percentage (77.21) to decimal (0.7721) for aggregator calculations
    return a_win_pct / 100.0
# --- TEST THE ENGINE ---
# Let's say Player A has an elite serve (wins 68% of points on serve)
# Player B has an average serve (wins 62% of points on serve)
probability_a = 0.68
probability_b = 0.62
iterations = 10000

print(f"Running {iterations} simulations...")
a_chance, b_chance = simulate_match(probability_a, probability_b, iterations)

print("--- RESULTS ---")
print(f"Player A Win Probability: {a_chance}%")
print(f"Player B Win Probability: {b_chance}%")