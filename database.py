import sqlite3
# Strength of Schedule (SoS) Tournament Weights
# These K-factors dictate how much a player's Elo changes after a match
TOURNAMENT_K_FACTORS = {
    "Grand Slam": 32,
    "ATP/WTA 1000": 24,
    "ATP/WTA 500": 16,
    "ATP/WTA 250": 12,
    "Challenger": 8,
    "ITF/Qualifying": 4
}
def calculate_elo_expected_win(elo_a, elo_b):
    """Standard Elo formula returning the expected win probability for Player A."""
    return 1 / (1 + 10 ** ((elo_b - elo_a) / 400))

def update_player_elo(winner_elo, loser_elo, tournament_tier):
    """Updates ratings post-match using the Strength of Schedule K-factor."""
    k = TOURNAMENT_K_FACTORS.get(tournament_tier, 8) # Default to Challenger weight
    
    expected_win = calculate_elo_expected_win(winner_elo, loser_elo)
    
    # Winner gains points, loser loses points based on the gap
    new_winner_elo = winner_elo + k * (1 - expected_win)
    new_loser_elo = loser_elo - k * expected_win
    
    return round(new_winner_elo, 1), round(new_loser_elo, 1)
def adjust_serve_prob_for_sos(raw_serve_prob, player_elo, opponent_elo):
    """
    Adjusts a player's historical serve win percentage based on the Elo gap.
    Prevents lower-tier players with inflated stats from dominating Monte Carlo.
    """
    # Calculate the rating gap
    elo_diff = player_elo - opponent_elo
    
    # For every 100 points of Elo difference, adjust the serve win rate by 1% (0.01)
    # A 400 point deficit (ITF vs Top 30) = -0.04 (A massive 4% drop in serve win rate)
    sos_multiplier = elo_diff / 10000.0  
    
    adjusted_prob = raw_serve_prob + sos_multiplier
    
    # Cap the point probability to realistic tennis extremes (45% to 85%)
    return max(0.45, min(adjusted_prob, 0.85))
def initialize_database():
    """Creates the SQLite database and tables for players and match history."""
    conn = sqlite3.connect("tennis_engine.db")
    cursor = conn.cursor()
    
    # Create Players Table (Stores custom metrics and surface ELOs)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            player_id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT UNIQUE NOT NULL,
            surface_type TEXT NOT NULL,
            surface_elo REAL DEFAULT 1500.0,
            serve_win_prob REAL,
            return_win_prob REAL,
            fatigue_index REAL DEFAULT 0.0,
            pressure_index REAL DEFAULT 0.5
        )
    """)
    
    # Create Matches Table (Stores historical data for our Monte Carlo runs)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            match_id INTEGER PRIMARY KEY AUTOINCREMENT,
            tournament_name TEXT,
            surface TEXT,
            player_a TEXT,
            player_b TEXT,
            winner TEXT,
            predicted_prob_a REAL,
            actual_result INTEGER
        )
    """)
    
    conn.commit()
    conn.close()
    print("Database 'tennis_engine.db' and tables initialized successfully.")

if __name__ == "__main__":
    initialize_database()