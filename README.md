## looking to make a neural network trained to play Portau (card game)

# Portau: https://www.warframe.com/en/portau-rules

portau.py is the game engine, made to allow 2 neural networks to play against each other

bots.py has some test bots, no machine learning yet

bot_lobbies.py is used for bot testing

portau_gym.py is used for putting a gymnasium wrapper around the portay.py game engine, useful for neural network training

### Planning to mainly use PyTorch for neural networks

will eventually make it easily playable for people

# action space and observation space

## observation space (97 observables)

the bot/nn sees the entire observation space before making an action

### format >>> category: {first-last inclusive index} (index total)

SLOT_EMPTY board: 0-12           (13 total, binary)

SLOT_OCCUPIED board: 13-25       (13 total, binary)

SLOT_JOKER board: 26-38          (13 total, binary)

DISCARD_READY hand: 39-52        (14 total, int)

NOT_DISCARD_READY hand: 53-66    (14 total, int)

opponent hand: 67-80             (14 total, int)

unseen cards: 81-94              (14 total, int)

scores: 95-96                    (2  total, int)

## action space (41 actions)

the bot/nn does one legal action per step

### format >>> category: {first-last inclusive index} (index total)

non-joker: 0-12   (13 total)

joker: 13-25      (13 total)

discard: 26-39    (14 total)

full discard: 40
