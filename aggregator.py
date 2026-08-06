import os
from dotenv import load_dotenv
from google import genai
from monte_carlo import run_monte_carlo_simulation  # Assuming your Monte Carlo function
#from database import get_player_stats             # Assuming your database lookup

# Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

client = genai.Client(api_key=api_key)

# ---------------------------------------------------------
# ANALYTICAL ENHANCEMENT FUNCTIONS
# ---------------------------------------------------------

def apply_cpi_adjustment(prob_a, serve_rating_a, serve_rating_b, cpi=40.0):
    """
    Adjusts baseline probability based on Court Pace Index (CPI).
    CPI > 40 = Fast court (favors heavy servers).
    CPI < 35 = Slow court (favors defensive point construction).
    """
    if cpi > 40:
        # Fast court boost for stronger server
        if serve_rating_a > serve_rating_b:
            boost = (cpi - 40) * 0.003
            prob_a = min(0.95, prob_a + boost)
        elif serve_rating_b > serve_rating_a:
            boost = (cpi - 40) * 0.003
            prob_a = max(0.05, prob_a - boost)
    return round(prob_a, 4)


def evaluate_variance_risk(prob_a):
    """
    Flags matches where the mathematical probability is near 50/50.
    Returns recommendation status and risk flag.
    """
    prob_pct = prob_a * 100
    if 48.0 <= prob_pct <= 55.0:
        return "⚠️ HIGH VARIANCE TRAP: NO BET RECOMMENDED", True
    elif 45.0 <= prob_pct < 48.0 or 55.0 < prob_pct <= 58.0:
        return "⚡ MODERATE VARIANCE: PROCEED WITH CAUTION", False
    else:
        return "✅ CLEAR VALUE EDGE DETECTED", False


def calculate_kelly_stake(prob_win, decimal_odds, bankroll_fraction=0.25):
    """
    Calculates optimal stake percentage using Fractional Kelly Criterion.
    """
    b = decimal_odds - 1.0
    q = 1.0 - prob_win
    f_star = (b * prob_win - q) / b
    
    if f_star <= 0:
        return 0.0  # Negative EV - Do not bet
    
    return round(f_star * bankroll_fraction * 100, 2)


# ---------------------------------------------------------
# MAIN EVALUATION ENGINE
# ---------------------------------------------------------

def evaluate_matchup(player_a_name, player_b_name, surface, cpi=40.0, decimal_odds_a=1.90):
    print(f"\n--- DUAL-BRAIN ANALYSIS: {player_a_name} vs {player_b_name} ({surface} | CPI: {cpi}) ---")
    
    # 1. Run Math Brain (Monte Carlo)
    raw_prob_a = run_monte_carlo_simulation(player_a_name, player_b_name, surface)
    
    # Mock serve ratings for CPI adjustment (pull these from database in practice)
    serve_rating_a = 85.0 
    serve_rating_b = 78.0
    
    # 2. Apply CPI Speed Multiplier
    cpi_adjusted_prob_a = apply_cpi_adjustment(raw_prob_a, serve_rating_a, serve_rating_b, cpi)
    prob_b = 1.0 - cpi_adjusted_prob_a
    
    # 3. Check Risk Status & Kelly Sizing
    risk_status, is_trap = evaluate_variance_risk(cpi_adjusted_prob_a)
    recommended_stake_pct = calculate_kelly_stake(cpi_adjusted_prob_a, decimal_odds_a)
    
    print(f"Math Brain Baseline -> {player_a_name}: {raw_prob_a*100:.2f}% | {player_b_name}: {(1-raw_prob_a)*100:.2f}%")
    print(f"CPI-Adjusted Prob   -> {player_a_name}: {cpi_adjusted_prob_a*100:.2f}%")
    print(f"Engine Status       -> {risk_status}")
    if not is_trap and recommended_stake_pct > 0:
        print(f"Kelly Rec. Stake    -> {recommended_stake_pct}% of total bankroll (Odds: {decimal_odds_a})")
    
    # 4. Construct Payload for LLM Reasoning Brain
    llm_prompt_payload = f"""
    You are an expert sports analytics reasoning engine reviewing a tennis matchup.
    
    Matchup Details:
    - Player A: {player_a_name}
    - Player B: {player_b_name}
    - Surface: {surface} (Court Pace Index: {cpi})
    - CPI-Adjusted Win Probabilities: {player_a_name}: {cpi_adjusted_prob_a*100:.1f}%, {player_b_name}: {prob_b*100:.1f}%
    - Risk Flag: {risk_status}
    
    Tasks:
    1. Confirm or adjust the final projected winner based on physical/tactical factors.
    2. Identify the single biggest tactical vulnerability that could cause an upset.
    3. If the risk flag indicates a high variance trap, explicitly warn why the math baseline is unreliable here.
    """
    
    print("\nSending payload to Gemini Reasoning Brain...")
    
    try:
        response = client.models.generate_content(
            model='gemini-3.6-flash',
            contents=llm_prompt_payload,
        )
        print("\n--- GEMINI ANALYTICAL REPORT ---")
        print(response.text)
        
    except Exception as e:
        print(f"Error connecting to Gemini API: {e}")


if __name__ == "__main__":
    # 20 Live Matches scheduled for August 6, 2026 (WTA Toronto & ATP Montreal)
    upcoming_matches = [
        # WTA Toronto Singles (Hard Court CPI: 43.5)
        {"player_a": "Viktorija Golubic", "player_b": "Iga Swiatek", "surface": "Hard", "cpi": 43.5, "odds_a": 9.20},
        {"player_a": "Jessica Pegula", "player_b": "Kamilla Rakhimova", "surface": "Hard", "cpi": 43.5, "odds_a": 1.15},
        {"player_a": "Aryna Sabalenka", "player_b": "Shuai Zhang", "surface": "Hard", "cpi": 43.5, "odds_a": 1.08},
        {"player_a": "Liudmila Samsonova", "player_b": "Alexandra Eala", "surface": "Hard", "cpi": 43.5, "odds_a": 1.25},
        {"player_a": "Talia Gibson", "player_b": "Ekaterina Alexandrova", "surface": "Hard", "cpi": 43.5, "odds_a": 2.31},
        {"player_a": "Anna Kalinskaya", "player_b": "Diana Shnaider", "surface": "Hard", "cpi": 43.5, "odds_a": 1.85},
        {"player_a": "Marta Kostyuk", "player_b": "Madison Keys", "surface": "Hard", "cpi": 43.5, "odds_a": 2.10},
        {"player_a": "Nikola Bartunkova", "player_b": "Amanda Anisimova", "surface": "Hard", "cpi": 43.5, "odds_a": 3.40},
        {"player_a": "Elina Svitolina", "player_b": "Anastasia Potapova", "surface": "Hard", "cpi": 43.5, "odds_a": 1.60},
        
        # WTA Toronto Doubles (Hard Court CPI: 43.5)
        {"player_a": "E. Perez / D. Schuurs", "player_b": "L. Kichenok / M. Lumsden", "surface": "Hard", "cpi": 43.5, "odds_a": 1.45},
        {"player_a": "E. Alexandrova / G. Dabrowski", "player_b": "C. Gauff / C. McNally", "surface": "Hard", "cpi": 43.5, "odds_a": 2.50},
        {"player_a": "B. Fernandez / L. Fernandez", "player_b": "E. Mertens / D. Shnaider", "surface": "Hard", "cpi": 43.5, "odds_a": 3.10},
        {"player_a": "X. Jiang / F. Wu", "player_b": "M. Bouzkova / L. Noskova", "surface": "Hard", "cpi": 43.5, "odds_a": 2.75},
        {"player_a": "S. Hunter / D. Krawczyk", "player_b": "K. Piter / J. Tjen", "surface": "Hard", "cpi": 43.5, "odds_a": 1.20},
        {"player_a": "A. Li / C. Tauson", "player_b": "M. Kempen / A. Panova", "surface": "Hard", "cpi": 43.5, "odds_a": 1.75},
        
        # ATP Montreal Singles & Doubles (Hard Court CPI: 42.0)
        {"player_a": "Alexander Zverev", "player_b": "Tomas Martin Etcheverry", "surface": "Hard", "cpi": 42.0, "odds_a": 1.22},
        {"player_a": "Felix Auger-Aliassime", "player_b": "Roman Safiullin", "surface": "Hard", "cpi": 42.0, "odds_a": 1.40},
        {"player_a": "Ben Shelton", "player_b": "Arthur Fils", "surface": "Hard", "cpi": 42.0, "odds_a": 1.65},
        {"player_a": "Taylor Fritz", "player_b": "Alejandro Tabilo", "surface": "Hard", "cpi": 42.0, "odds_a": 1.30},
        {"player_a": "Michelsen A. / Tiafoe F.", "player_b": "Arevalo M. / Pavic M.", "surface": "Hard", "cpi": 42.0, "odds_a": 5.20}
    ]

    print("==================================================")
    print("      RUNNING BATCH DUAL-BRAIN PREDICTIONS       ")
    print("==================================================")

    for match in upcoming_matches:
        try:
            evaluate_matchup(
                player_a_name=match["player_a"],
                player_b_name=match["player_b"],
                surface=match["surface"],
                cpi=match["cpi"],
                decimal_odds_a=match["odds_a"]
            )
        except Exception as e:
            print(f"Error evaluating {match['player_a']} vs {match['player_b']}: {e}")
        print("\n" + "="*50 + "\n")