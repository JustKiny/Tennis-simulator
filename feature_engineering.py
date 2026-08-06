import sqlite3

def update_player_features(player_name, surface, serve_prob, return_prob, fatigue_delta=0.0):
    """Calculates and updates custom metrics for a player in the SQLite database."""
    conn = sqlite3.connect("tennis_engine.db")
    cursor = conn.cursor()
    
    # Check if player exists for this specific surface
    cursor.execute("""
        SELECT surface_elo, fatigue_index FROM players 
        WHERE player_name = ? AND surface_type = ?
    """, (player_name, surface))
    result = cursor.fetchone()
    
    if result:
        current_elo, current_fatigue = result
        new_fatigue = max(0.0, current_fatigue + fatigue_delta)
        # Update existing profile
        cursor.execute("""
            UPDATE players 
            SET serve_win_prob = ?, return_win_prob = ?, fatigue_index = ?
            WHERE player_name = ? AND surface_type = ?
        """, (serve_prob, return_prob, new_fatigue, player_name, surface))
    else:
        # Insert new player baseline profile
        cursor.execute("""
            INSERT INTO players (player_name, surface_type, surface_elo, serve_win_prob, return_win_prob, fatigue_index)
            VALUES (?, ?, 1500.0, ?, ?, ?)
        """, (player_name, surface, serve_prob, return_prob, fatigue_delta))
        
    conn.commit()
    conn.close()
    print(f"Features updated successfully for {player_name} on {surface} courts.")

if __name__ == "__main__":
    # Test feature engineering with dummy data for two players
    print("Injecting sample feature profiles into database...")
    update_player_features("Player Alpha", "Clay", serve_prob=0.68, return_prob=0.42, fatigue_delta=1.5)
    update_player_features("Player Beta", "Clay", serve_prob=0.62, return_prob=0.38, fatigue_delta=0.0)