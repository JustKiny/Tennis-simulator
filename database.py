import sqlite3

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