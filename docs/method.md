# Markov derivation of the hold-serve probability

Let `p` be the probability that the server wins any one point and let
`q = 1 - p`. The model treats points as independent and identically
distributed.

## States and absorption

The score state starts at 0-0 and records the server's and receiver's
point totals. A game is absorbed as a server win or loss once at least
four points have been played and one player leads by two points.

Before 3-3, each point moves to the corresponding next score. At 3-3
(deuce), the relevant states are deuce, server advantage, and receiver
advantage. From deuce, a server point leads to server advantage and a
receiver point leads to receiver advantage. From either advantage state,
winning the next point absorbs the game; losing it returns the score to
deuce.

## Closed form

Before reaching deuce, the server can win:

- 4-0: `p^4`
- 4-1: `4 p^4 q`
- 4-2: `10 p^4 q^2`

The probability of reaching 3-3 after six points is
`20 p^3 q^3`. Let `D` be the probability of holding serve from deuce.
Winning the next two points holds serve with probability `p^2`; losing
the next two points loses the game with probability `q^2`; splitting
the next two points returns to deuce with probability `2pq`. Therefore:

    D = p^2 + 2pqD
    D = p^2 / (1 - 2pq) = p^2 / (p^2 + q^2)

Combining the pre-deuce wins with the deuce path gives:

    P(hold) = p^4 + 4 p^4 q + 10 p^4 q^2 + 20 p^5 q^3 / (p^2 + q^2)

## Reference values (from tests/test_prob_game.py)

- p = 0.5  → P(hold) = 0.5
- p = 0.6  → P(hold) ≈ 0.7357
- p = 0.7  → P(hold) ≈ 0.9008
