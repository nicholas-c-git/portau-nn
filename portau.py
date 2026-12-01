#game based off of:
#https://www.warframe.com/en/portau-rules

import numpy as np

#used in board, hands
SLOT_EMPTY, SLOT_OCCUPIED, SLOT_JOKER = 0, 1, 2

#used in hands
NOT_DISCARD_READY, DISCARD_READY = 0, 1

#card IDs range 0 to 13
#   numbered card ID = number - 1
ACE_ID = 0
JACK_ID = 10
QUEEN_ID = 11
KING_ID = 12
JOKER_ID = 13

#one slot for each non-joker card
BOARD_SIZE = 13

#Ace, 2-10, Jack, Queen, King, Joker
#   IDs assigned in that order
TOTAL_CARD_TYPES = 14

#action space, each action category's starting index
#   non-joker: 0-12 (13 total)
#   joker: 13-25 (13 total)
#   discard: 26-39 (14 total)
#   full discard: 40
ACTION1_CARD = 0
ACTION2_JOKER = 13
ACTION3_DISCARD = 26
ACTION4_FULL_DISCARD = 40
ACTION_SPACE_SIZE = 41

#player 0 vs player 1
class PortauGame:

    #see reset() for the class variables
    def __init__(self, rng=None):
        self.rng = rng if rng else np.random.default_rng()
        self.reset()

    #manually set all class variables, mostly for testing
    def set_game_state(self, board, hands, deck, scores, current_player, over) -> None:
        self.board, self.hands, self.deck, self.scores, self.current_player, self.over = board, hands, deck, scores, current_player, over

    #draw 1 card
    def deck_draw(self) -> int | None:

        #if deck is empty:
        if not self.deck:
            #an empty deck is quite unlikely to happen, we'll end the game and determine the winner by points
            self.over = True
            return None #exit early since game over

        return self.deck.pop()

    #set up class variables
    #shuffle deck
    #place one random non-joker card from the deck onto the board
    #deal 4 cards to both player hands
    def reset(self) -> None:

        #default class variables
        self.board = [0 for x in range(BOARD_SIZE)]
        #list structure of hands: [which player][discard readiness][card amounts]
        self.hands = [[[0 for x in range(TOTAL_CARD_TYPES)],[0 for x in range(TOTAL_CARD_TYPES)]],
                      [[0 for x in range(TOTAL_CARD_TYPES)],[0 for x in range(TOTAL_CARD_TYPES)]]]
        #deck is structured as a stack, currently unshuffled
        self.deck = [x//4 for x in range(56)]
        #score of player 0, then player 1
        self.scores = [0,0]
        #current_player is either player 0 or player 1
        self.current_player = int(self.rng.integers(2))
        self.over = False

        #set up board, then shuffle deck
        
        #take out a non-joker card, place it onto the board
        starting_card = self.deck.pop(int(self.rng.integers(TOTAL_CARD_TYPES - 1)) * 4)
        self.board[starting_card] = SLOT_OCCUPIED

        #shuffling deck
        self.rng.shuffle(self.deck)

        #setting up hands

        #give each player their cards
        #   player 0, then player 1
        #   4 cards for each player
        for player in range(2):
            for _ in range(4):
                card = self.deck_draw()
                self.hands[player][DISCARD_READY][card] += 1

    #checks if your move is legal, assuming you have the card
    #   True if legal, False if illegal
    def check_slot(self, slot, joker=False) -> bool:

        #slot outside of board bounds
        if slot < 0 or slot >= BOARD_SIZE:
            return False

        #placing any card into an occupied slot
        if self.board[slot] == SLOT_OCCUPIED:
            return False

        #placing joker onto another joker
        if joker and self.board[slot] == SLOT_JOKER:
            return False
        
        return True

    #placing a card onto the board
    #   returns earned points, or None if illegal move
    #   points_only to just look at potential points earned
    def place(self, slot, joker=False, points_only=False) -> int | None:

        #if the move is illegal, return None
        if not self.check_slot(slot, joker):
            return None
        
        #steal joker
        if self.board[slot] == SLOT_JOKER:
            if not points_only: self.board[slot] = SLOT_OCCUPIED
            return 1

        #placing any card into SLOT_EMPTY slot
        if not points_only: self.board[slot] = SLOT_JOKER if joker else SLOT_OCCUPIED

        #calculating score

        #edge detectors
        left_edge = slot - 1
        right_edge = slot + 1

        #find left edge card
        #   equals -1 if not edge card found
        while (left_edge > -1):
            if self.board[left_edge] != SLOT_EMPTY:
                break

            left_edge -= 1

        #find right edge card
        #   equals BOARD_SIZE if not edge card found
        while (right_edge < BOARD_SIZE):
            if self.board[right_edge] != SLOT_EMPTY:
                break

            right_edge += 1

        #interpret edges

        #one edge is not within the board
        if (left_edge <= -1) or (right_edge >= BOARD_SIZE):
            return 2
        #edge cards are equally far
        elif slot - left_edge == right_edge - slot:
            return 7
        #edge cards exits
        return 4

    #difference between the scores, negativity depending on who's asking
    def score_diff(self, me) -> int:
        #error checking
        assert me in (0,1), f"score_diff({me}) not acceptable"

        player_0_points = self.scores[0]
        player_1_points = self.scores[1]

        if me == 0:
            return player_0_points - player_1_points
        return player_1_points - player_0_points

    #1 if winning, -1 if losing, 0 if it's a draw/tie
    def outcome(self, me) -> int:
        #error checking
        assert self.over, f"outcome({me}) called before game over"

        diff = self.score_diff(me)
        if diff > 0: return 1
        if diff < 0: return -1
        return 0

    #returns a True-False list of size ACTION_SPACE_SIZE, True if the action is legal, False if illegal
    def legal_mask(self, me):
        #error checking
        assert me in (0,1), f"legal_mask(self, {me}) not acceptable"

        if self.over: return [False] * ACTION_SPACE_SIZE

        #make the mask
        

    #Apply one action (0–40, as in lesson 3A). Assert it's legal.
    def step(self, action):
        pass

    #~97 floats from p's perspective (lesson 3A layout, counts divided by 4, scores scaled to roughly 0–1; document your scale constant)
    def observation(self, p):
        pass