import portau as pt
import numpy as np

#randomly picks a legal move
class RandomBot:
    #set up rng
    def __init__(self, rng=None):
        self.rng : np.random.Generator = rng if rng else np.random.default_rng()

    #pick a random legal action index
    def act(self, obs, mask) -> int:
        legal = [i for i, ok in enumerate(mask) if ok]
        return legal[int(self.rng.integers(len(legal)))]

    def __str__(self) -> str:
        return "RandomBot"

#randomly picks a legal move, prioritizing placing a card over discarding
class BetterRandomBot:
    #set up rng
    def __init__(self, rng=None):
        self.rng : np.random.Generator = rng if rng else np.random.default_rng()

    #pick a random legal action index, prioritize placing cards over discarding
    def act(self, obs, mask) -> int:
        #try to play a card
        plays = [i for i, ok in enumerate(mask[pt.ACTION1_CARD:pt.ACTION3_DISCARD]) if ok]
        if plays:
            return plays[int(self.rng.integers(len(plays)))]

        #discard if needed
        other_plays = [i+pt.ACTION3_DISCARD for i, ok in enumerate(mask[pt.ACTION3_DISCARD:pt.ACTION_SPACE_SIZE]) if ok]
        return other_plays[int(self.rng.integers(len(other_plays)))]

    def __str__(self) -> str:
        return "BetterRandomBot"

#picks the move that scores the most points immediately
class HeuristicBot:

    #pick the highest point action index
    def act(self, obs, mask) -> int:

        #reconstruct board
        board = [-1 for x in range(pt.BOARD_SIZE)]
        for i in range(pt.OBSERVATION1_EMPTY_BOARD,pt.OBSERVATION2_OCCUPIED_BOARD):
            if obs[i]:
                board[i] = pt.SLOT_EMPTY
        for i in range(pt.OBSERVATION2_OCCUPIED_BOARD,pt.OBSERVATION3_JOKER_BOARD):
            if obs[i]:
                board[i-pt.OBSERVATION2_OCCUPIED_BOARD] = pt.SLOT_OCCUPIED
        for i in range(pt.OBSERVATION3_JOKER_BOARD,pt.OBSERVATION4_READY_HAND):
            if obs[i]:
                board[i-pt.OBSERVATION3_JOKER_BOARD] = pt.SLOT_JOKER

        #looking for placable cards, pick best choice

        best_action = -1
        most_points = -1

        #regular cards
        for i, action in enumerate(mask[pt.ACTION1_CARD:pt.ACTION2_JOKER]):
            if action:
                points = pt.place(board, i, joker=False, points_only=True)
                if points > most_points:
                    best_action = i
                    most_points = points

        #joker
        for i, action in enumerate(mask[pt.ACTION2_JOKER:pt.ACTION3_DISCARD]):
            if action:
                points = pt.place(board, i, joker=True, points_only=True)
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

    def __str__(self) -> str:
        return "HeuristicBot"
