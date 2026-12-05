import portau as pt
import bots
import numpy as np
import time

start = time.perf_counter()
start_ns = time.perf_counter_ns()

NUM_GAMES = 10000

game = pt.PortauGame(rng=np.random.default_rng())
heu = bots.HeuristicBot()
ran = bots.RandomBot()
bran = bots.BetterRandomBot()

results = {}

#function for playing each game
def play(p1, p2):
    me = int(game.rng.integers(0,1))
    opp = 0 if me else 1

    #game loop
    while not game.over:
        if game.current_player == me:
            game.step(me, p1.act(game.observation(me), game.get_mask_cache()))
        elif game.current_player == opp:
            game.step(opp, p2.act(game.observation(opp), game.get_mask_cache()))

    #saving result
    if results.get((game.outcome(me), game.outcome_type), False):
        results[(game.outcome(me), game.outcome_type)] += 1
    else:
        results[(game.outcome(me), game.outcome_type)] = 1

    #refreshing the game
    game.reset()

#playing a number of games
p1 = heu
p2 = bran
for i in range(NUM_GAMES):
    play(p1, p2)

end = time.perf_counter()
end_ns = time.perf_counter_ns()

#show results
print(f"\nResults of {p1} vs {p2}:")

print(f"\nnumber of games: {NUM_GAMES} games")
print(f"total time taken: {round(end-start,3)} seconds")
print(f"time per game: {round(((end_ns-start_ns)/NUM_GAMES)/1000000,6)} miliseconds")

print("\n(Ending type: amount of games)")
for key,value in results.items():
    print(f"{key[1]}: {value} games ({value/NUM_GAMES})")
