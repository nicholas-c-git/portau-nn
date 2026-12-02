import portau as pt
import numpy as np

class RandomBot:
    #set up rng
    def __init__(self, rng=None):
        self.rng : np.random.Generator = rng if rng else np.random.default_rng()

    #pick a random legal action index
    def act(self, obs, mask) -> int:
        return int(self.rng.choice(np.flatnonzero(mask)))


class HeuristicBot:

    #pick the highest point action index
    def act(self, obs, mask) -> int:

        #reconstruct board
        game = pt.PortauGame()
        for i in range(pt.OBSERVATION1_EMPTY_BOARD,pt.OBSERVATION2_OCCUPIED_BOARD):
            if obs[i]:
                game.board[i] = pt.SLOT_EMPTY
        for i in range(pt.OBSERVATION2_OCCUPIED_BOARD,pt.OBSERVATION3_JOKER_BOARD):
            if obs[i]:
                game.board[i-pt.OBSERVATION2_OCCUPIED_BOARD] = pt.SLOT_OCCUPIED
        for i in range(pt.OBSERVATION3_JOKER_BOARD,pt.OBSERVATION4_READY_HAND):
            if obs[i]:
                game.board[i-pt.OBSERVATION3_JOKER_BOARD] = pt.SLOT_JOKER

        #looking for placable cards, pick best choice

        best_action = -1
        most_points = -1

        #regular cards
        for i, action in enumerate(mask[pt.ACTION1_CARD:pt.ACTION2_JOKER]):
            if action:
                points = game.place(i, joker=False, points_only=True)
                if points > most_points:
                    best_action = i
                    most_points = points

        #joker
        for i, action in enumerate(mask[pt.ACTION2_JOKER:pt.ACTION3_DISCARD]):
            if action:
                points = game.place(i, joker=True, points_only=True)
                if points > most_points:
                    best_action = i + pt.ACTION2_JOKER
                    most_points = points

        #if any card placable
        if best_action > -1:
            return best_action

        #discard
        if best_action == -1:
            for i, action in enumerate(mask[pt.ACTION3_DISCARD:pt.ACTION4_FULL_DISCARD]):
                if action:
                    return i + pt.ACTION3_DISCARD

        #attempt full discard
        if mask[pt.ACTION4_FULL_DISCARD]:
            return pt.ACTION4_FULL_DISCARD

        #nothing legal
        assert False, f"heuristic couldn't find a move\n{best_action, most_points}\n{obs}\n{mask}"
