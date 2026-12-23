# tennis-markov-model

Stochastic model of tennis games using Markov chains, validated against
35 years of real ATP match data (1991–2025).

## What this is

- Downloads real ATP match results from Jeff Sackmann's public dataset
  (1991–2025), via the Aneeshers mirror.
- Builds one row per player-match (winner and loser as separate
  observations) and computes each player's empirical probability of
  winning a point on serve.
- Applies the classical Markov chain formula for the probability of
  holding serve, given the serve-point win probability.
- Validates the analytic formula against Monte Carlo simulation
  (10,000 games per quantile) across nine representative quantiles
  (10th–90th percentile) of the real serve-point distribution.

## Result

- 100,684 matches → 201,368 player-match observations.
- Mean serve-point win probability in the dataset: 0.628 (std 0.092).
- Maximum absolute error between the analytic formula and Monte Carlo
  across the nine quantiles: approximately 0.008.

## Model

Given p (probability of winning a point on serve) and q = 1 − p, the
probability of holding serve is:

    P(hold) = p^4 + 4 p^4 q + 10 p^4 q^2 + 20 p^5 q^3 / (p^2 + q^2)

This is the standard Markov chain derivation that accounts for deuce.

## How to run

    pip install -r requirements.txt
    python src/prepare_atp_dataset.py
    python src/analyze_atp_real.py

The first script downloads the ATP seasons (1991–2025) and writes
data/atp_serve_dataset.csv (and .xlsx). The second reads that file and
prints the comparison table plus the analytic-vs-Monte-Carlo plot.

Runtime data (data/) is gitignored; it is not redistributed.

## Structure

- src/      : Python source
- notebooks/ : cleaned Jupyter notebook with the original analysis
- data/     : runtime output (gitignored)
- docs/     : placeholder for figures and methodology notes
- tests/    : unit tests for the analytic formula

## Tests / verification

- `tests/test_prob_game.py` covers the analytic hold-serve formula
  with three cases (p = 0.5 → 0.5 by symmetry; p = 0.6 → ≈0.7357;
  p = 0.7 → ≈0.9008). Tests do not require network access or data.
- Scripts are syntax-checked with `python -m py_compile`.
- Run tests with:

      python -B -m unittest discover -s tests -v

## License

- Code: MIT — see LICENSE.
- Source data: Jeff Sackmann's tennis_atp dataset, CC BY-NC-SA 4.0.
  Downloaded at runtime; not redistributed in this repository.
  Use of the data is non-commercial and academic.

## Notes

- The model assumes i.i.d. serve points, the classical assumption used
  in the sports-analytics literature. Real matches have fatigue,
  momentum, and surface effects that this model does not attempt to
  capture.
- All randomized operations use a fixed seed (SEED = 42), so results are
  reproducible.