# Drawdown recovery: why a loss needs a bigger gain

A **simulated teaching case**. A drawdown is the fall from a previous peak. Recovering from it takes a larger percentage gain than the loss, and two strategies with the same expected return can have very different drawdowns. All data is synthetic.

![Required gain, drawdown depth and time underwater](drawdown.png)

## The arithmetic
Lose a fraction L, and you need a gain of L / (1 - L) to get back to even.

| Loss from peak | 10% | 20% | 30% | 50% | 75% |
|---|---|---|---|---|---|
| Gain needed | 11.1% | 25.0% | 42.9% | 100.0% | 300.0% |

## Simulation (20,000 paths per strategy, 5 years, seed 42)
Both strategies have an expected return of 8% a year. Only the volatility differs.

| | Calm (10% vol) | Wild (25% vol) |
|---|---|---|
| Mean final value of 1.00 | 1.49 | 1.50 |
| Median final value | 1.46 | 1.29 |
| Median worst drawdown | 14.3% | 41.6% |
| 5th to 95th percentile worst drawdown | 8.9% to 24.8% | 25.4% to 65.4% |
| Chance worst drawdown is 20% or more | 15.5% | 99.6% |
| Chance worst drawdown is 40% or more | 0.1% | 54.7% |
| Median longest time below a previous high | 1.47 years | 2.52 years |
| Chance of a stretch longer than 2 years | 29.3% | 65.0% |
| Chance of ending below the start | 4.4% | 32.5% |

The averages match, but the median does not. A few big winners lift the mean of the wild strategy while the typical path does worse.

## How the code measures it
1. Compound daily returns into an equity curve.
2. Track the running peak (high-water mark).
3. Drawdown = 1 - equity / peak. The worst value on a path is its maximum drawdown.
4. Count the longest run of days with drawdown above zero.

## Run it
```bash
pip install -r requirements.txt
python drawdown_sim.py
```

## Limits
Daily returns are independent and normal, with constant volatility and no costs. Real returns have fatter tails and volatility that clusters, so real drawdowns are usually worse than these. Results depend on the 5-year window.

## Possible extensions
Fat-tailed returns, Calmar ratio, drawdown-based risk limits, comparing against historical index data.

*For learning purposes, not financial advice.*
