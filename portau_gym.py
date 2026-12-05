import gymnasium as gym

import portau as pt
import numpy as np

np_float_dtype = np.float32
HYBRID_REWARD_WEIGHT = 0.05

class PortauGym(gym.Env):

    #initialize the gym using the players/bots and maximum number of steps
    #reward is a string key in a dict in step()
    #opponent argument should have an act() method
    def __init__(self, reward, opponent, max_steps=500):
        self.observation_space = gym.spaces.Box(low=0, high=105, shape=(97,),dtype=np_float_dtype)
        self.action_space = gym.spaces.Discrete(41)
        self.reward = reward
        self.opponent = opponent
        self.max_steps = max_steps

        self.steps = 0
        self.game = pt.PortauGame()
        self.me = 0

    #starting a fresh game, might need "options" argument
    #randomizes who goes first, let's the opponent act if it's their turn first
    #returns (obs, info)
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        self.game.rng = self.np_random
        self.me = int(self.game.rng.integers(0,1))
        self.game.reset()

        while self.me != self.game.current_player:
            opp = 0 if self.me else 1
            self.game.step(me=opp, action=self.opponent.act(self.game.observation(me=opp), self.game.get_mask_cache()))
            self.steps += 1

        return (self.game.observation(me=self.me), self.game.get_mask_cache())

    #1 step in your player's perspective
    #returns (obs, reward, terminated, truncated, info)
    def step(self, action):
        before = self.game.score_diff(me=self.me)

        self.game.step(self.me, action=action)
        self.steps += 1

        after = self.game.score_diff(me=self.me)

        #do opponent turn(s) if necessary
        while self.me != self.game.current_player:
            opp = 0 if self.me else 1
            self.game.step(me=opp, action=self.opponent.act(self.game.observation(me=opp), self.game.get_mask_cache()))
            self.steps += 1


        reward = {
            "win_loss" : self.game.outcome(me=self.me) if self.game.over else 0,
            "score_diff" : after-before,
            "both" : self.game.outcome(me=self.me) if self.game.over else (HYBRID_REWARD_WEIGHT * (after-before)),
        }

        return (np.array(self.game.observation(me=self.me), dtype=np_float_dtype),
                reward[self.reward],
                self.game.over,
                self.steps >= self.max_steps,
                {"mask_cache":self.game.get_mask_cache()}
                )
                