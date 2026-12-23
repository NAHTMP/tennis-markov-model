"""
analyze_atp_real.py

Reads data/atp_serve_dataset.csv and compares:
- analytic game-win probability (Markov);
- Monte Carlo estimate of the same game;
using serve-point probabilities observed in real ATP matches.

Run after prepare_atp_dataset.py.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_FILE = "data/atp_serve_dataset.csv"
NUM_SIMULATIONS = 10_000
SEED = 42


def analytic_game_win_prob(p):
    q = 1.0 - p
    return (
        p**4
        + 4 * p**4 * q
        + 10 * p**4 * q**2
        + (20 * p**5 * q**3) / (p**2 + q**2)
    )


def simulate_game(p, rng):
    server_points = 0
    receiver_points = 0

    while True:
        if rng.random() < p:
            server_points += 1
        else:
            receiver_points += 1

        if server_points >= 4 and server_points - receiver_points >= 2:
            return True
        if receiver_points >= 4 and receiver_points - server_points >= 2:
            return False


def simulate_monte_carlo(p, n, rng):
    wins = sum(simulate_game(p, rng) for _ in range(n))
    return wins / n


def main():
    df = pd.read_csv(DATA_FILE)
    real_p = pd.to_numeric(
        df["serve_point_win_prob"], errors="coerce"
    ).dropna()
    real_p = real_p[real_p.between(0, 1)]

    if real_p.empty:
        raise ValueError("The dataset contains no valid probabilities.")

    # Nine representative values sampled from the real distribution.
    quantiles = np.linspace(0.10, 0.90, 9)
    p_values = np.quantile(real_p, quantiles)

    rng = np.random.default_rng(SEED)
    print(
        f"{'p real':<12} | {'P game analytic':<19} | "
        f"{'P game Monte Carlo':<20} | {'Error':<10}"
    )
    print("-" * 72)

    analytic_results = []
    mc_results = []

    for p in p_values:
        p_analytic = analytic_game_win_prob(float(p))
        p_mc = simulate_monte_carlo(
            float(p), NUM_SIMULATIONS, rng
        )
        analytic_results.append(p_analytic)
        mc_results.append(p_mc)
        print(
            f"{p:<12.4f} | {p_analytic:<19.4f} | "
            f"{p_mc:<20.4f} | {abs(p_analytic-p_mc):<10.4f}"
        )

    print("\nDataset summary:")
    print(f"Player-match observations: {len(real_p):,}")
    print(f"Mean serve-point win probability: {real_p.mean():.4f}")
    print(f"Standard deviation: {real_p.std():.4f}")

    p_curve = np.linspace(0.01, 0.99, 200)
    analytic_curve = [analytic_game_win_prob(p) for p in p_curve]

    plt.figure(figsize=(9, 6))
    plt.plot(
        p_curve, analytic_curve, "b-",
        label="Analytic model (Markov)", linewidth=2.5
    )
    plt.plot(
        p_values, mc_results, "ro",
        label=f"Monte Carlo (N={NUM_SIMULATIONS:,})",
        markersize=8
    )
    plt.scatter(
        p_values, analytic_results,
        marker="x", s=65,
        label="Analytic values at real quantiles"
    )
    plt.title(
        "Game-win probability with real ATP data",
        fontsize=13, fontweight="bold"
    )
    plt.xlabel("Observed serve-point win probability")
    plt.ylabel("Game-win probability")
    plt.axvline(x=0.5, color="gray", linestyle="--", alpha=0.7)
    plt.axhline(y=0.5, color="gray", linestyle="--", alpha=0.7)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
