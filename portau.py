#game based off of:
#https://www.warframe.com/en/portau-rules

from typing import Any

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

#observation space, each observation category's starting index
#   SLOT_EMPTY board: 0-12      (13 total, binary)
#   SLOT_OCCUPIED board: 13-25  (13 total, binary)
#   SLOT_JOKER board: 26-38     (13 total, binary)
#   DISCARD_READY hand: 39-52   (14 total, int)
#   NOT_DISCARD_READY hand: 53-66    (14 total, int)
#   opponent hand: 67-80        (14 total, int)
#   unseen cards: 81-94         (14 total, int)
#   scores: 95-96               (2  total, int)
OBSERVATION1_EMPTY_BOARD = 0
OBSERVATION2_OCCUPIED_BOARD = 13
OBSERVATION3_JOKER_BOARD = 26
OBSERVATION4_READY_HAND = 39
OBSERVATION5_NOT_READY_HAND = 53
OBSERVATION6_OPPONENT_HAND = 67
OBSERVATION7_UNSEEN_CARDS = 81
OBSERVATION8_SCORES = 95
OBSERVATION_SPACE_SIZE = 97

class IllegalMoveException(Exception):
    "Illegal move played"

#player 0 vs player 1
class PortauGame:

    #see reset() for the class variables
    def __init__(self, rng=None):
        self.rng = rng if rng else np.random.default_rng()
        self.reset()

    #manually set all class variables, mostly for testing
    def set_game_state(self, board, hands, deck, remaining_deck, scores, current_player, over, mask_cache=[], outcome_type="") -> None:
        self.board, self.hands, self.deck, self.remaining_deck, self.scores, self.current_player, self.over = board, hands, deck, remaining_deck, scores, current_player, over
        self._mask_cache = mask_cache
        self.outcome_type = outcome_type

    #draw 1 card, returns the drawn card's ID
    def deck_draw(self) -> int | None:

        #return None if deck is empty
        if not self.deck:
            return None

        card = self.deck.pop()

        #account for the drawn card
        self.remaining_deck[card] -= 1

        return card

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
        self.remaining_deck = [4 for x in range(TOTAL_CARD_TYPES)]
        #score of player 0, then player 1
        self.scores = [0,0]
        #current_player is either player 0 or player 1
        self.current_player = int(self.rng.integers(2))
        self.over = False
        self._mask_cache = [False for x in range(ACTION_SPACE_SIZE)]
        self.outcome_type = "in progress"

        #set up board, then shuffle deck
        
        #take out a non-joker card, place it onto the board
        starting_card = self.deck.pop(int(self.rng.integers(TOTAL_CARD_TYPES - 1)) * 4)
        self.board[starting_card] = SLOT_OCCUPIED

        #account for the starting card
        self.remaining_deck[starting_card] -= 1

        #shuffling deck
        self.rng.shuffle(self.deck)

        #setting up hands

        #give each player their cards
        #   player 0, then player 1
        #   4 cards for each player
        for player in range(2):
            for _ in range(4):
                card = self.deck_draw()
                assert card is not None, "reset() failed to give starting hands"
                self.hands[player][DISCARD_READY][card] += 1

        #set up the mask cache for whoever goes first
        self._mask_cache = self.legal_mask(self.current_player)

    #checks if your move is legal, assuming you have the card
    #   True if legal, False if illegal
    def check_slot(self, slot:int, joker=False) -> bool:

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
    def place(self, slot:int, joker=False, points_only=False) -> int:

        #if the move is illegal, return None
        if not self.check_slot(slot, joker):
            raise IllegalMoveException(f"place({slot}, {joker=}, {points_only=})")
        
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
    def score_diff(self, me:int) -> int:
        #ensure the player number is valid
        assert me in (0,1), f"score_diff({me}) not acceptable"

        player_0_points = self.scores[0]
        player_1_points = self.scores[1]

        if me == 0:
            return player_0_points - player_1_points
        return player_1_points - player_0_points

    #1 if winning, -1 if losing, 0 if it's a draw/tie
    def outcome(self, me:int) -> int:
        #ensure the game is over
        assert self.over, f"outcome({me}) called before game over"

        diff = self.score_diff(me)
        if diff > 0: return 1
        if diff < 0: return -1
        return 0

    #returns a True-False list of size ACTION_SPACE_SIZE, True if the action is legal, False if illegal
    def legal_mask(self, me:int) -> list[bool]:
        #ensure the game isn't over
        if self.over: return [False] * ACTION_SPACE_SIZE

        #ensure the player number is valid
        assert me in (0,1), f"legal_mask(self, {me}) not acceptable"

        #ensure it's the player's turn
        assert me == self.current_player, f"legal_mask(self, {me}) used during opponent's turn"

        #creating the mask, in chunks according to action category
        mask = [False] * ACTION_SPACE_SIZE

        #playing non-joker: actions 0 to 12 (13 total)
        for i in range(ACTION1_CARD, ACTION2_JOKER):
            #legal if the player has that card and the slot is unoccupied
            if (self.hands[me][DISCARD_READY][i] > 0 or
                self.hands[me][NOT_DISCARD_READY][i] > 0) and self.check_slot(i,joker=False):
                mask[i] = True

        #playing joker: actions 13 to 25 (13 total)
        #having a joker means that it's playable in any EMPTY slot
        if (self.hands[me][DISCARD_READY][JOKER_ID] > 0 or
            self.hands[me][NOT_DISCARD_READY][JOKER_ID] > 0):
                
                for i in range(ACTION2_JOKER,ACTION3_DISCARD):
                    if self.check_slot(i-ACTION2_JOKER,joker=True):
                        mask[i] = True

        #discard: 26-39 (14 total)
        #check if the player can spend at least 1 point
        if self.scores[me] > 0:
            #legal to discard a card if you have at least 1 in DISCARD_READY
            for i in range(ACTION3_DISCARD, ACTION4_FULL_DISCARD):
                if (self.hands[me][DISCARD_READY][i-ACTION3_DISCARD] > 0):
                    mask[i] = True

        #if there's nothing playable and no cards can be discarded, allow a full discard
        if (True not in mask[ACTION1_CARD:ACTION3_DISCARD] and
            sum(self.hands[me][DISCARD_READY]) == 0):
            mask[ACTION4_FULL_DISCARD] = True

        return mask

    #applying a player's action to the game
    #   returns True while it's still the player turn, False otherwise
    def step(self, me:int, action:int) -> bool:

        #ensuring the game isn't over
        assert not self.over, "game is already over"
        
        #ensuring it's a legal move
        assert self._mask_cache[action], f"step({me}, {action}) tries to do an illegal move"

        #playing a regular card
        if ACTION1_CARD <= action < ACTION2_JOKER:
            #take the card from the player, starting from the NOT_DISCARD_READY hand
            if self.hands[me][NOT_DISCARD_READY][action] > 0:
                self.hands[me][NOT_DISCARD_READY][action] -= 1
            else:
                self.hands[me][DISCARD_READY][action] -= 1

            #place the card and award the points
            points = self.place(action,joker=False)
            self.scores[me] += points

            #if it was a joker steal, give the player the joker
            if points == 1:
                self.hands[me][DISCARD_READY][JOKER_ID] += 1

        #playing a joker
        elif ACTION2_JOKER <= action < ACTION3_DISCARD:
            #take the joker from the player, starting from the NOT_DISCARD_READY hand
            if self.hands[me][NOT_DISCARD_READY][JOKER_ID] > 0:
                self.hands[me][NOT_DISCARD_READY][JOKER_ID] -= 1
            else:
                self.hands[me][DISCARD_READY][JOKER_ID] -= 1

            #place the card and award the points
            points = self.place(action-ACTION2_JOKER,joker=True)
            self.scores[me] += points

        #discarding a card
        elif ACTION3_DISCARD <= action < ACTION4_FULL_DISCARD:

            #spend 1 point to discard
            self.scores[me] -= 1

            #take out the card from the player's DISCARD_READY hand
            self.hands[me][DISCARD_READY][action-ACTION3_DISCARD] -= 1

            #draw a new card
            card = self.deck_draw()

            #if no cards left, end the game
            if card is None:
                self.over = True
                self.outcome_type = "deck exhausted after discard"
                return True

            #place it in the player's NOT_DISCARD_READY hand
            self.hands[me][NOT_DISCARD_READY][card] += 1

            #checking if there are legal moves left
            self._mask_cache = self.legal_mask(me)
            if True not in self._mask_cache:
                self.over = True
                self.outcome_type = "no legal moves after discard"
                return True

            #end the step early so it's still this player's turn
            return True

        #full discarding
        elif action == ACTION4_FULL_DISCARD:
            
            #take out all cards from the player's NOT_DISCARD_READY hand
            self.hands[me][NOT_DISCARD_READY] = [0 for x in range(TOTAL_CARD_TYPES)]

        #if no moves are made
        else:
            self.over = True
            self.outcome_type = "no moves made during step()"
            return False

        #if the board is full, end the game immediately
        if SLOT_EMPTY not in self.board:
            self.over = True
            self.outcome_type = "board filled"
            return False

        #refill the player's hand if needed
        cards_in_hand = sum(self.hands[me][DISCARD_READY]) + sum(self.hands[me][NOT_DISCARD_READY])
        for _ in range(4 - cards_in_hand):
            card = self.deck_draw()

            #if no cards left, end the game
            if card is None:
                self.over = True
                self.outcome_type = "deck exhausted during refill"
                return False


            self.hands[me][DISCARD_READY][card] += 1

        #move the NOT_DISCARD_READY hand to DISCARD_READY
        self.hands[me][DISCARD_READY] = [x + y for x, y in zip(self.hands[me][NOT_DISCARD_READY], self.hands[me][DISCARD_READY])]
        self.hands[me][NOT_DISCARD_READY] = [0 for x in range(TOTAL_CARD_TYPES)]
        
        #end the player's turn
        self.current_player = 0 if me == 1 else 1

        #checking if other player can move
        self._mask_cache = self.legal_mask(0 if me else 1)
        self.over = True if True not in self._mask_cache else False
        if self.over: self.outcome_type = "no legal moves for opponent after step()"
        
        return False

    #returns an observation list from the player's perspective
    def observation(self, me:int) -> list[int]:
        obs = [0 for x in range(OBSERVATION_SPACE_SIZE)]

        #filling in observation space by category

        #board: 0-38 (13 total, binary)
        for i, slot in enumerate(self.board):
            if slot == SLOT_EMPTY:
                obs[i] = 1
            elif slot == SLOT_OCCUPIED:
                obs[i+OBSERVATION2_OCCUPIED_BOARD] = 1
            elif slot == SLOT_JOKER:
                obs[i+OBSERVATION3_JOKER_BOARD] = 1

        #DISCARD_READY hand: 39-52 (14 total, int)
        for card in range(TOTAL_CARD_TYPES):
            obs[card+OBSERVATION4_READY_HAND] = self.hands[me][DISCARD_READY][card]

        #NOT_DISCARD_READY hand: 53-66 (14 total, int)
        for card in range(TOTAL_CARD_TYPES):
            obs[card+OBSERVATION5_NOT_READY_HAND] = self.hands[me][NOT_DISCARD_READY][card]

        #opponent's hand: 67-80 (14 total, int)
        for card in range(TOTAL_CARD_TYPES):
            obs[card+OBSERVATION6_OPPONENT_HAND] = self.hands[0 if me else 1][DISCARD_READY][card]

        #unseen cards: 81-94 (14 total, int)
        for card in range(TOTAL_CARD_TYPES):
            obs[card+OBSERVATION7_UNSEEN_CARDS] = self.remaining_deck[card]

        #scores: 95-96 (2 total, int)
        obs[OBSERVATION8_SCORES], obs[OBSERVATION8_SCORES+1] = self.scores[me], self.scores[0 if me else 1]

        return obs

    def get_mask_cache(self) -> list[bool]:
        return self._mask_cache
