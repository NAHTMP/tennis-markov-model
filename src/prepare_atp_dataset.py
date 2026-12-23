"""
prepare_atp_dataset.py

Downloads historical ATP results from Jeff Sackmann's dataset (1991-2025),
builds one row per player-match, and computes the empirical probability
of winning a point on serve.

Original source:
  https://github.com/JeffSackmann/tennis_atp
Mirror used:
  https://github.com/Aneeshers/tennis-sackmann-archive

Original dataset license: CC BY-NC-SA 4.0.
Non-commercial use, attribution, share-alike.

Install:
  pip install -r requirements.txt
Run:
  python src/prepare_atp_dataset.py
"""

from io import StringIO
from pathlib import Path
import time

import pandas as pd
import requests

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "Aneeshers/tennis-sackmann-archive/main/atp/atp_matches_{}.csv"
)
START_YEAR = 1991
END_YEAR = 2025
OUTPUT_DIR = Path("data")
OUTPUT_DIR.mkdir(exist_ok=True)


def download_season(year):
    url = BASE_URL.format(year)
    response = requests.get(url, timeout=60)
    if response.status_code == 404:
        print(f"[WARN] No file for {year}; skipping.")
        return None
    response.raise_for_status()
    return pd.read_csv(StringIO(response.text), low_memory=False)


def analytic_game_win_prob(p):
    q = 1.0 - p
    return (
        p**4
        + 4 * p**4 * q
        + 10 * p**4 * q**2
        + (20 * p**5 * q**3) / (p**2 + q**2)
    )


def build():
    seasons = []
    for year in range(START_YEAR, END_YEAR + 1):
        try:
            season = download_season(year)
            if season is not None and not season.empty:
                seasons.append(season)
                print(f"[OK] {year}: {len(season):,} matches downloaded")
        except Exception as exc:
            print(f"[ERROR] {year}: {exc}")
        time.sleep(0.15)

    if not seasons:
        raise RuntimeError(
            "No seasons were downloaded. Check your internet connection "
            "and that the source repository is still available."
        )

    matches = pd.concat(seasons, ignore_index=True)

    # Keep only matches with enough statistics to calculate both players' p.
    REQUIRED_COLUMNS = [
        "tourney_date", "tourney_name", "surface", "round", "score",
        "winner_name", "loser_name", "winner_rank", "loser_rank",
        "w_svpt", "w_1stWon", "w_2ndWon",
        "l_svpt", "l_1stWon", "l_2ndWon",
    ]
    missing = [column for column in REQUIRED_COLUMNS if column not in matches.columns]
    if missing:
        raise ValueError(f"Expected columns missing from CSV: {missing}")

    NUMERIC_COLUMNS = [
        "w_svpt", "w_1stWon", "w_2ndWon",
        "l_svpt", "l_1stWon", "l_2ndWon",
        "winner_rank", "loser_rank", "minutes",
    ]
    for column in NUMERIC_COLUMNS:
        if column in matches.columns:
            matches[column] = pd.to_numeric(matches[column], errors="coerce")
    matches = matches.dropna(
        subset=[
            "w_svpt", "w_1stWon", "w_2ndWon",
            "l_svpt", "l_1stWon", "l_2ndWon",
        ]
    ).copy()

    # Avoid division by zero and impossible values.
    matches = matches[
        (matches["w_svpt"] > 0) &
        (matches["l_svpt"] > 0)
    ].copy()

    matches["winner_p_point"] = (
        matches["w_1stWon"] + matches["w_2ndWon"]
    ) / matches["w_svpt"]
    matches["loser_p_point"] = (
        matches["l_1stWon"] + matches["l_2ndWon"]
    ) / matches["l_svpt"]

    # Validate that probabilities are in the physical range [0, 1].
    matches = matches[
        matches["winner_p_point"].between(0, 1) &
        matches["loser_p_point"].between(0, 1)
    ].copy()

    COMMON_FIELDS = {
        "tourney_date": "tourney_date",
        "tourney_name": "tourney_name",
        "surface": "surface",
        "round": "round",
        "score": "score",
        "duration_min": "minutes",
    }
    base = pd.DataFrame()
    for new_name, original_name in COMMON_FIELDS.items():
        if original_name in matches.columns:
            base[new_name] = matches[original_name]

    winners = base.copy()
    winners["player"] = matches["winner_name"].values
    winners["opponent"] = matches["loser_name"].values
    winners["player_rank"] = matches["winner_rank"].values
    winners["opponent_rank"] = matches["loser_rank"].values
    winners["serve_points_played"] = matches["w_svpt"].values
    winners["first_serve_points_won"] = matches["w_1stWon"].values
    winners["second_serve_points_won"] = matches["w_2ndWon"].values
    winners["serve_point_win_prob"] = matches["winner_p_point"].values
    winners["won_match"] = 1

    losers = base.copy()
    losers["player"] = matches["loser_name"].values
    losers["opponent"] = matches["winner_name"].values
    losers["player_rank"] = matches["loser_rank"].values
    losers["opponent_rank"] = matches["winner_rank"].values
    losers["serve_points_played"] = matches["l_svpt"].values
    losers["first_serve_points_won"] = matches["l_1stWon"].values
    losers["second_serve_points_won"] = matches["l_2ndWon"].values
    losers["serve_point_win_prob"] = matches["loser_p_point"].values
    losers["won_match"] = 0

    dataset = pd.concat([winners, losers], ignore_index=True)
    dataset["analytic_game_win_prob"] = dataset["serve_point_win_prob"].apply(
        analytic_game_win_prob
    )

    # Observation ID lets each output row be traced to its source match.
    dataset.insert(0, "observation_id", range(1, len(dataset) + 1))
    dataset["source"] = "Jeff Sackmann - tennis_atp"

    csv_path = OUTPUT_DIR / "atp_serve_dataset.csv"
    xlsx_path = OUTPUT_DIR / "atp_serve_dataset.xlsx"
    dataset.to_csv(csv_path, index=False, encoding="utf-8-sig")
    dataset.to_excel(xlsx_path, index=False)

    print("\n========== SUMMARY ==========")
    print(f"Original matches downloaded: {len(matches):,}")
    print(f"Player-match observations: {len(dataset):,}")
    print(f"Requested range: {START_YEAR}-{END_YEAR}")
    print(f"CSV created: {csv_path.resolve()}")
    print(f"Excel created: {xlsx_path.resolve()}")
    print("\nMain columns:")
    print(dataset[[
        "player", "opponent", "surface",
        "serve_point_win_prob", "analytic_game_win_prob", "won_match",
    ]].head(10).to_string(index=False))


if __name__ == "__main__":
    build()
