import random
import numpy as np

class PortauGame:

    #current_player, over
    def __init__(self,
                 board=[0 for x in range(13)],
                 hands=[[[0 for x in range(14)],[0 for x in range(14)]],
                        [[0 for x in range(14)],[0 for x in range(14)]]],   #array structure: [which player][old or new cards][card amounts]
                 deck={x:4 for x in range(14)},
                 scores=[0,0],
                 rng=np.random.default_rng(seed=568)
                ):
        self.board = board
        self.hands = hands
        self.deck = deck
        self.scores = scores
        self.rng = rng

        #by default, the board starts empty, but portau doesn't start with an empty board
        if self.board == [0 for x in range(13)]:
            #draw until non-joker, place it before game start
            pass

        #hands empty by default
        if [0 for x in range(14)] in [(hand for hand in player) for player in self.hands]:
            #draw 4 for each player
            #deck is a dict, so drawing will be a draw() function that uses rng to draw randomly
            pass

    #Shuffle, take one random non-joker card from the deck onto the board, deal 4 each, scores 0, random first player
    def reset(rng):
        pass

    #Apply one action (0–40, as in lesson 3A). Assert it's legal.
    def step(action):
        pass

    #41 bools
    def legal_mask(p):
        pass

    #~97 floats from p's perspective (lesson 3A layout, counts divided by 4, scores scaled to roughly 0–1; document your scale constant)
    def observation(p):
        pass

    #my score minus opponent's
    def score_diff(p):
        pass

    def winner():
        pass