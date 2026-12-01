from sim.players import generate_players
from sim.match import play_match
import numpy as np

def calc_win_probability(rating_1, rating_2):
    return 1 / (1 + 10**((rating_2-rating_1) / 400)) # takes two ratings and calculates the win probabilty of the first rating 1 winning (remember this the the estimate of the system of this rating winning, not the true skill/level the player actually is - its what the system thinks is gonna happen)

K = 32
# Function to calculate Elo rating
# K is a constant.
def elo_rating(winner, loser, K): # winner and loser will come from the play_match function so obviously, surprises can sometimes happen

    # Calculate the Winning Probability of Player A
    Pa = calc_win_probability(winner.rating, loser.rating)

    # Calculate the Winning Probability of Player B
    Pb = calc_win_probability(loser.rating, winner.rating)

    # Update the Elo Ratings
    winner.rating = winner.rating + K * (1 - Pa) # These two assume the first player parameter obviously wins the match, hence their elo increases and loser decreases - if the winner had a lower rating than loser, their rating would increase at a greater proportion
    loser.rating = loser.rating + K * (-Pb)

if __name__ == "__main__": # only if this is the current file being ran directly

   seed = 42
   rng = np.random.default_rng(seed) # holds the random dice generator
   players_list = generate_players()

   for i in range (50000):
        player_a, player_b = rng.choice(players_list, size=2, replace=False) # this takes two players from our players list and the replace means the same player cant be chose twice so nobody plays themselves
        winner, loser = play_match(player_a, player_b, rng) # picks winner and loser from those two players that were picked
        elo_rating(winner, loser, K)

        games_played = (i+1)

        if (i + 1) % 10000 == 0: # every 10k matches played
            players_true_skills = []
            players_ratings = []
            for i in range(len(players_list)): # compiles list of all true skills and ratings
                players_true_skills.append(players_list[i].true_skill)
                players_ratings.append(players_list[i].rating)

            rating_true_skill_diff = [abs(p.rating - p.true_skill) for p in players_list]

            rating_true_skill_dev = np.mean(rating_true_skill_diff) # mean of how much each players rating deviates from their true skill
            correlation = np.corrcoef(players_ratings, players_true_skills)[0, 1] # returns correlation how whether the best players in terms of skill are those with the best rating too - ideally in a perfect elo system this would be the case as that means they r all ranked fairly according to skill - is is the pmcc is stats
            ratings_mean = np.mean(players_ratings) # must always be 1500 (or whatever they started with) as whatever one gains, the other loses

            print(f"Rating to true skill deviation: {rating_true_skill_dev:.1f}")
            print(f"Correlation between ratings and true skill: {correlation:.2f}")
            print(f"Mean rating: {ratings_mean:.2f}")
            print(f"Games played: {games_played}")
            print("")

top_players = sorted(players_list, key=lambda p: p.rating, reverse=True) # makes a new list sorted based of ratings from highest to lowest 

for p in top_players[:5]: # prints top 5 of list
    print(p)