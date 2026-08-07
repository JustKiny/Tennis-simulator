import os
import time
from dotenv import load_dotenv
from google import genai
from database import adjust_serve_prob_for_sos
from monte_carlo import run_monte_carlo_simulation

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
    """
    if cpi > 40:
        if serve_rating_a > serve_rating_b:
            boost = (cpi - 40) * 0.003
            prob_a = min(0.95, prob_a + boost)
        elif serve_rating_b > serve_rating_a:
            boost = (cpi - 40) * 0.003
            prob_a = max(0.05, prob_a - boost)
    return round(prob_a, 4)

def evaluate_variance_risk(prob_a):
    """Flags matches where the mathematical probability is near 50/50."""
    prob_pct = prob_a * 100
    if 48.0 <= prob_pct <= 55.0:
        return "⚠️ HIGH VARIANCE TRAP: NO BET RECOMMENDED", True
    elif 45.0 <= prob_pct < 48.0 or 55.0 < prob_pct <= 58.0:
        return "⚡ MODERATE VARIANCE: PROCEED WITH CAUTION", False
    else:
        return "✅ CLEAR VALUE EDGE DETECTED", False

def calculate_kelly_stake(prob_win, decimal_odds, bankroll_fraction=0.25):
    """Calculates optimal stake percentage using Fractional Kelly Criterion."""
    b = decimal_odds - 1.0
    q = 1.0 - prob_win
    f_star = (b * prob_win - q) / b
    
    if f_star <= 0:
        return 0.0
    
    return round(f_star * bankroll_fraction * 100, 2)

# ---------------------------------------------------------
# MAIN EVALUATION ENGINE
# ---------------------------------------------------------
def evaluate_matchup(player_a_name, player_b_name, surface, cpi=40.0, decimal_odds_a=1.90, player_a_elo=1500, player_b_elo=1500):
    print(f"\n--- DUAL-BRAIN ANALYSIS: {player_a_name} vs {player_b_name} ({surface} | CPI: {cpi}) ---")
    
    # 1. Run Math Brain (Monte Carlo)
    raw_prob_a = run_monte_carlo_simulation(player_a_name, player_b_name, surface)
    
    # Mock serve ratings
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
    - Player A: {player_a_name} (Elo: {player_a_elo})
    - Player B: {player_b_name} (Elo: {player_b_elo})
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
    upcoming_matches = [
        {"player_a": "Viktorija Golubic", "player_b": "Iga Swiatek", "surface": "Hard", "cpi": 43.5, "odds_a": 9.20, "elo_a": 1650, "elo_b": 2058},
        {"player_a": "Jessica Pegula", "player_b": "Kamilla Rakhimova", "surface": "Hard", "cpi": 43.5, "odds_a": 1.15, "elo_a": 1980, "elo_b": 1610},
        {"player_a": "Aryna Sabalenka", "player_b": "Shuai Zhang", "surface": "Hard", "cpi": 43.5, "odds_a": 1.08, "elo_a": 2020, "elo_b": 1580},
        {"player_a": "Talia Gibson", "player_b": "Ekaterina Alexandrova", "surface": "Hard", "cpi": 43.5, "odds_a": 2.31, "elo_a": 1500, "elo_b": 1804}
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
                decimal_odds_a=match["odds_a"],
                player_a_elo=match.get("elo_a", 1500),
                player_b_elo=match.get("elo_b", 1500)
            )
            time.sleep(2)  # Pauses 2 seconds between API calls to prevent quota errors
        except Exception as e:
            print(f"Error evaluating {match['player_a']} vs {match['player_b']}: {e}")
        print("\n" + "="*50 + "\n")