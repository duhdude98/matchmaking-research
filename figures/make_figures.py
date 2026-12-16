import pandas as pd
import matplotlib.pyplot as plt

systems = ["elo", "glicko2", "true_skill", "elo_k16", "elo_k64"]
seeds = [0,1,2,3,4,5]

for seed in seeds:
    for name in systems:
       df = pd.read_csv(f"results/{name}_seed{seed}.csv")
       plt.plot(df["games_per_player"], df["mean_abs_error"], label=name)
    plt.xlabel("Games per player")
    plt.ylabel("Mean absolute error (rating points)")
    plt.title("How quickly each system learns true skill")
    plt.legend() # shows key
    plt.savefig(f"figures/error_vs_games_seed{seed}.png", dpi=200)
    plt.close() # clears the chart so the next one starts fresh
    # loops through the systems and plots on the same chart all the values of games per players against mean absolute error

for seed in seeds:
    for name in systems:
       df = pd.read_csv(f"results/{name}_seed{seed}.csv")
       plt.plot(df["games_per_player"], df["spearman"], label=name)
    plt.xlabel("Games per player")
    plt.ylabel("Spearman correlation")
    plt.title("How well each system ranks players by true skill")
    plt.legend() # shows key
    plt.savefig(f"figures/spearman_vs_games_seed{seed}.png", dpi=200)
    plt.close() # clears the chart so the next one starts fresh

    # loops through the systems and plots on the same chart all the values of games per players against spearman correlation