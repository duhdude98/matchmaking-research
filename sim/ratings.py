from sim.players import generate_players
from sim.match import play_match
import numpy as np
from scipy.stats import spearmanr
import pandas as pd
from glicko2 import Player as GlickoPlayer
import trueskill

CHECK_EVERY = 1000 # how often we take a snapshot of the stats
SETTLE_THRESHOLD = 100 # how close the rating must be to true skill to be "settled"

TS_ENV = trueskill.TrueSkill(mu=1500, sigma=500, beta=250, tau=5, draw_probability=0) # this creates the environment for the true skills to wirk (also all the default values for true skill are x60 to account for scale and comparisons sake)


def calc_win_probability(rating_1, rating_2):
    return 1 / (1 + 10**((rating_2-rating_1) / 400)) # takes two ratings and calculates the win probabilty of the first rating 1 winning (remember this the the estimate of the system of this rating winning, not the true skill/level the player actually is - its what the system thinks is gonna happen)

def elo_update(winner, loser, K=32): # winner and loser will come from the play_match function so obviously, surprises can sometimes happen
    # Calculate the probability that the winner would have won
    Pa = calc_win_probability(winner.rating, loser.rating)

    # Calculate the proability that the loser would have won
    Pb = calc_win_probability(loser.rating, winner.rating)

    # Update the Elo Ratings
    winner.rating = winner.rating + K * (1 - Pa) # These two assume the first player parameter obviously wins the match and loser lost
    loser.rating = loser.rating + K * (-Pb)

def elo_update16(winner, loser, K=16): # winner and loser will come from the play_match function so obviously, surprises can sometimes happen
    # Calculate the probability that the winner would have won
    Pa = calc_win_probability(winner.rating, loser.rating)

    # Calculate the proability that the loser would have won
    Pb = calc_win_probability(loser.rating, winner.rating)

    # Update the Elo Ratings
    winner.rating = winner.rating + K * (1 - Pa) # These two assume the first player parameter obviously wins the match and loser lost
    loser.rating = loser.rating + K * (-Pb)

def elo_update64(winner, loser, K=64): # winner and loser will come from the play_match function so obviously, surprises can sometimes happen
    # Calculate the probability that the winner would have won
    Pa = calc_win_probability(winner.rating, loser.rating)

    # Calculate the proability that the loser would have won
    Pb = calc_win_probability(loser.rating, winner.rating)

    # Update the Elo Ratings
    winner.rating = winner.rating + K * (1 - Pa) # These two assume the first player parameter obviously wins the match and loser lost
    loser.rating = loser.rating + K * (-Pb)

def glicko_update(winner, loser): # for glicko, they use the winners ratings and rd to calc the losers new rating and vice versa so the old values for both must be saved. Otherwise, the losers values would be updated with the wrong winner values and vice versa.
    winner_old_rating = winner.glicko.rating
    winner_old_rd = winner.glicko.rd

    loser_old_rating = loser.glicko.rating
    loser_old_rd = loser.glicko.rd


    winner.glicko.update_player([loser_old_rating], [loser_old_rd], [1])
    loser.glicko.update_player([winner_old_rating], [winner_old_rd], [0])

    winner.rating = winner.glicko.rating
    loser.rating = loser.glicko.rating

def true_skill_update(winner, loser):
    winner.ts, loser.ts = TS_ENV.rate_1vs1(winner.ts, loser.ts) # uses true skill library to calculate winner, loser and calculate ratings and whatnot
    winner.rating = winner.ts.mu # in ts, mu is the rating variable
    loser.rating = loser.ts.mu

def check_settled(player):
    if player.settled_at is None and abs(player.rating-player.true_skill) < SETTLE_THRESHOLD:
        player.settled_at = player.games_played

def run_simulation(system_name, update_function, player_amount=1000, num_matches = 50000, seed=42):
        rng = np.random.default_rng(seed) # holds the random dice generator
        players_list = generate_players(player_amount=player_amount, seed=seed)
        results = []

        for player in players_list:
            player.glicko = GlickoPlayer() # no parameters so the system starts from original settings
            player.ts = TS_ENV.create_rating() 

        for i in range (num_matches):
           player_a, player_b = rng.choice(players_list, size=2, replace=False) # this takes two players from our players list and the replace means the same player cant be chose twice so nobody plays themselves
           winner, loser = play_match(player_a, player_b, rng) # picks winner and loser from those two players that were picked
           matches_played = (i+1)
           update_function(winner, loser)
           check_settled(winner) # so for each match just checks whether either of them involved settled during that match
           check_settled(loser)

           if (i + 1) % CHECK_EVERY == 0: # every "check_every" matches played
               players_true_skills = []
               players_ratings = []
               for j in range(len(players_list)): # compiles list of all true skills and ratings
                    players_true_skills.append(players_list[j].true_skill)
                    players_ratings.append(players_list[j].rating)

               rating_true_skill_diff = [abs(p.rating - p.true_skill) for p in players_list]

               avg_games_played = ((i+1) * 2) / player_amount 
               rating_true_skill_dev = np.mean(rating_true_skill_diff) # mean of how much each players rating deviates from their true skill
               rho = spearmanr(players_ratings, players_true_skills).statistic # calculates spearmans correlation
               ratings_mean = np.mean(players_ratings) # should stay as 1500 for Elo only as its zero sum but Glicko-2 and TrueSkill can change

               results.append({
        "matches": i + 1,
        "games_per_player": avg_games_played,
        "mean_abs_error": rating_true_skill_dev,
        "spearman": rho,
})
        far_players = [p for p in players_list if abs(p.true_skill - 1500) > SETTLE_THRESHOLD] # only players who started more than 100 away from their true skill
        settled_players = [p.settled_at for p in far_players if p.settled_at is not None] # of those, the ones that settled, and when

        rating_true_skill_dev = rating_true_skill_dev.round(2)
        rho = rho.round(3)
        ratings_mean = ratings_mean.round(2)
        
        key_stats = {
        "System" : system_name,
        "Error" : float(rating_true_skill_dev),
        "Seed" : seed,
        "Spearman" : float(rho),
        "Mean" : float(ratings_mean),
        "Matches" : matches_played,
        "Not settled": len(far_players) - len(settled_players),
        "Players tested" : len(far_players),
        "Median games to settle" : float(np.median(settled_players)) # median not affected by skewness like mean
        }

        print(key_stats)
        print("")
# the key stats only contains the stats by the end wheras the results contain all the stats every 1000th game which is plotted

        table = pd.DataFrame(results).round(3)
        table.to_csv(f"results/{system_name}_seed{seed}.csv", index=False)

        return key_stats
 
if __name__ == "__main__": # only if this is the current file being ran directly

    systems = ["elo", "glicko2", "true_skill", "elo_k16", "elo_k64"]
    systems_update = [elo_update, glicko_update, true_skill_update, elo_update16, elo_update64]

    summaries = []
    for i in range(len(systems)):
        system = systems[i]
        system_update_function = systems_update[i]
        for j in range(0,6):
           key_stats = run_simulation(system_name=system, update_function = system_update_function, seed = j)
           summaries.append(key_stats)

    table = pd.DataFrame(summaries).round(3)
    table.to_csv(f"results/summary.csv", index=False)

    averages = table.drop(columns="Seed").groupby("System").mean(numeric_only=True) # removes seed from the table as its irrelevant
    averages.to_csv("results/summary_avg.csv")

    elo_long = run_simulation(update_function=elo_update, num_matches=200000, system_name="elo_long")
    glicko2_long = run_simulation(update_function=glicko_update, num_matches=200000, system_name="glicko2_long")
    true_skill_long = run_simulation(update_function=true_skill_update, num_matches=200000, system_name="true_skill_long")
    summaries_long = [elo_long, glicko2_long, true_skill_long]
    table1 = pd.DataFrame(summaries_long).round(3)
    table1.to_csv("results/summary_long.csv", index = False)