"""Drawdown recovery: why a loss needs a bigger gain, and how deep and long
drawdowns get for two strategies with the SAME expected return.

All data is synthetic (daily returns drawn from a normal distribution).
Run:  python drawdown_sim.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEED = 42
N_PATHS = 20_000
YEARS = 5
DAYS = 252 * YEARS
MU = 0.08                      # expected annual (arithmetic) return, same for both
VOLS = {"Calm (10% vol)": 0.10, "Wild (25% vol)": 0.25}

# --- 1. The arithmetic: gain needed to recover a loss -----------------------
def gain_to_recover(loss):
    """If you lose `loss` (0.2 = 20%), the gain needed to get back to even."""
    return loss / (1.0 - loss)

# --- 2. Simulate equity curves, measure drawdowns ---------------------------
def simulate(vol, rng):
    dt = 1 / 252
    daily_mu, daily_sd = MU * dt, vol * np.sqrt(dt)     # arithmetic daily mean
    r = rng.normal(daily_mu, daily_sd, size=(N_PATHS, DAYS))
    equity = np.cumprod(1.0 + r, axis=1)
    equity = np.concatenate([np.ones((N_PATHS, 1)), equity], axis=1)
    peak = np.maximum.accumulate(equity, axis=1)         # running high-water mark
    dd = 1.0 - equity / peak                             # drawdown, 0 = at a high
    max_dd = dd.max(axis=1)
    underwater = dd > 0
    # longest stretch (in days) spent below a previous high
    longest = np.zeros(N_PATHS, dtype=int)
    run = np.zeros(N_PATHS, dtype=int)
    for t in range(dd.shape[1]):
        run = np.where(underwater[:, t], run + 1, 0)
        longest = np.maximum(longest, run)
    return equity, max_dd, longest, dd

def main():
    rng = np.random.default_rng(SEED)
    print("Gain needed to recover a loss")
    for L in (0.10, 0.20, 0.30, 0.50, 0.75):
        print(f"  lose {L:>4.0%} -> need +{gain_to_recover(L):.1%}")

    res = {}
    for name, vol in VOLS.items():
        eq, mdd, longest, dd = simulate(vol, rng)
        res[name] = dict(eq=eq, mdd=mdd, longest=longest, dd=dd)
        final = eq[:, -1]
        print(f"\n{name}  ({N_PATHS:,} paths, {YEARS} years, expected return {MU:.0%}/yr)")
        print(f"  median final value        : {np.median(final):.3f}")
        print(f"  mean final value          : {final.mean():.3f}")
        print(f"  median max drawdown       : {np.median(mdd):.1%}")
        print(f"  5th-95th pct max drawdown : {np.percentile(mdd,5):.1%} to {np.percentile(mdd,95):.1%}")
        print(f"  P(max drawdown >= 20%)    : {(mdd >= .20).mean():.1%}")
        print(f"  P(max drawdown >= 40%)    : {(mdd >= .40).mean():.1%}")
        print(f"  median longest underwater : {np.median(longest)/252:.2f} years")
        print(f"  P(underwater > 2 years)   : {(longest > 2*252).mean():.1%}")
        print(f"  P(ending below start)     : {(final < 1).mean():.1%}")

    plot(res)

def plot(res):
    BG, INK, MUTED = "#0B1220", "#F4F6FB", "#A9B6CF"
    BLUE, ORANGE = "#3987e5", "#d95926"
    cols = {"Calm (10% vol)": BLUE, "Wild (25% vol)": ORANGE}
    plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                         "text.color": INK, "font.size": 11})
    fig, ax = plt.subplots(1, 3, figsize=(16, 5.4))
    fig.suptitle("Drawdown recovery: a loss needs a bigger gain (simulated, synthetic data)",
                 fontsize=15, fontweight="bold", y=1.0)

    # (a) required gain
    L = np.linspace(0, 0.8, 200)
    ax[0].plot(L * 100, gain_to_recover(L) * 100, color=ORANGE, lw=2.5)
    ax[0].plot(L * 100, L * 100, color=MUTED, lw=1.5, ls="--")
    for l in (0.2, 0.5):
        g = gain_to_recover(l) * 100
        ax[0].scatter([l * 100], [g], color=ORANGE, zorder=3, s=45)
        ax[0].annotate(f"-{l:.0%} needs +{g:.0f}%", (l * 100, g), textcoords="offset points",
                       xytext=((-8, 10) if l > .3 else (14, -22)), ha=("right" if l > .3 else "left"), color=INK) if l > .3 else ax[0].annotate(f"-{l:.0%} needs +{g:.0f}%", (l * 100, g), xytext=(3, 150), color=INK, arrowprops=dict(arrowstyle="-", color=MUTED))
    ax[0].text(62, 55, "gain = loss", color=MUTED, rotation=33)
    ax[0].set_xlabel("Loss from the peak (%)"); ax[0].set_ylabel("Gain needed to get back (%)")
    ax[0].set_title("The arithmetic", color=INK, loc="left"); ax[0].set_ylim(0, 420)

    # (b) max drawdown distribution
    bins = np.linspace(0, 0.9, 46)
    for name, d in res.items():
        ax[1].hist(d["mdd"] * 100, bins=bins * 100, alpha=.65, color=cols[name], label=name)
        med = np.median(d["mdd"]) * 100
        ax[1].axvline(med, color=cols[name], lw=2, ls=":")
        ax[1].text(med + 1.2, ax[1].get_ylim()[1] * .62, f"median {med:.0f}%", color=INK,
                   rotation=90, va="bottom", fontsize=10)
    ax[1].set_xlabel("Worst drawdown over 5 years (%)"); ax[1].set_ylabel("Simulated paths")
    ax[1].set_title("Same 8% expected return, different pain", color=INK, loc="left")
    ax[1].legend(frameon=False, loc="upper right")

    # (c) longest time underwater
    for name, d in res.items():
        yrs = np.sort(d["longest"] / 252)
        ax[2].plot(yrs, 100 * (1 - np.arange(len(yrs)) / len(yrs)), color=cols[name], lw=2.5, label=name)
    ax[2].set_xlabel("Longest time below a previous high (years)")
    ax[2].set_ylabel("Paths with a stretch at least this long (%)")
    ax[2].set_title("How long it can last", color=INK, loc="left")
    ax[2].set_xlim(0, YEARS); ax[2].legend(frameon=False, loc="upper right")

    for a in ax:
        for s in ("top", "right"): a.spines[s].set_visible(False)
        a.grid(color=MUTED, alpha=.15)
    fig.text(0.01, -0.02, "Daily returns ~ Normal, independent, no costs, 20,000 paths per strategy, seed 42. "
             "Education only.", color=MUTED, fontsize=9)
    fig.tight_layout()
    fig.savefig("drawdown.png", dpi=160, bbox_inches="tight", facecolor=BG)

if __name__ == "__main__":
    main()
