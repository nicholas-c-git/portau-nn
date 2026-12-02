import portau as pt
import bots
import numpy as np
import time

start = time.perf_counter()

game = pt.PortauGame(rng=np.random.default_rng())
heu = bots.HeuristicBot()
ran = bots.RandomBot()
bran = bots.BetterRandomBot()

results = {}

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

for i in range(10000): # ten thousand games
    play(heu, bran)

print(results.items())

end = time.perf_counter()

print(f"time taken: {end-start}")