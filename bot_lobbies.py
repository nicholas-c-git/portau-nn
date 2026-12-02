import portau as pt
import bots
import numpy as np

game = pt.PortauGame(rng=np.random.default_rng())
heu = bots.HeuristicBot()
ran = bots.RandomBot()

results = {}

def play(p1, p2):
    me = game.current_player
    opp = 0 if me else 1

    #game loop
    while not game.over:
        if game.current_player == me:
            game.step(me, p1.act(game.observation(me), game.legal_mask(me)))
        elif game.current_player == opp:
            game.step(opp, p2.act(game.observation(opp), game.legal_mask(opp)))

    #saving result
    if results.get((game.outcome(me), game.outcome_type), False):
        results[(game.outcome(me), game.outcome_type)] += 1
    else:
        results[(game.outcome(me), game.outcome_type)] = 1

    #refreshing the game
    game.reset()

for i in range(10000):
    play(heu, ran)

print(results.items())
