# Dual-Brain Tennis Prediction Engine

A hybrid quantitative and qualitative tennis betting engine that combines Monte Carlo point-level simulations with Gemini AI tactical reasoning.

## Features
- **Monte Carlo Simulator**: 10,000-point match simulation logic.
- **CPI Modifier**: Adjusts probabilities based on Court Pace Index (CPI).
- **Kelly Criterion**: Optimal stake sizing for bankroll management.
- **LLM Reasoning Brain**: Integrated with `gemini-3.6-flash` for tactical overrides and feature sanity checks.

## Setup
1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `.\venv\Scripts\Activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Create a `.env` file with your API key: `GEMINI_API_KEY=your_key_here`
6. Run the script: `python aggregator.py`