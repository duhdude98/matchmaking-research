import pandas as pd
import matplotlib.pyplot as plt

systems = ["elo", "glicko2", "true skill"]

for name in systems:
    df = pd.read_csv(f"results/{name}.csv")
    plt.plot(df["games_per_player"], df["mean_abs_error"], label=name)

    # loops through the systems and plots on the same chart all the values of games per players against mean absolute error

plt.xlabel("Games per player")
plt.ylabel("Mean absolute error (rating points)")
plt.title("How quickly each system learns true skill")
plt.legend() # shows key
plt.savefig("figures/error_vs_games.png", dpi=200)
plt.close() # clears the chart so the next one starts fresh

for name in systems:
    df = pd.read_csv(f"results/{name}.csv")
    plt.plot(df["games_per_player"], df["spearman"], label=name)

    # loops through the systems and plots on the same chart all the values of games per players against spearman correlation

plt.xlabel("Games per player")
plt.ylabel("Spearman correlation")
plt.title("How well each system ranks players by true skill")
plt.legend() # shows key
plt.savefig("figures/spearman_vs_games.png", dpi=200)
plt.close() # clears the chart so the next one starts fresh