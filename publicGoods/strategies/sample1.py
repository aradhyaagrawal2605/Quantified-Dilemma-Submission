
# Example strategy: contributes a random amount each round.

import random

STRATEGY_NAME = "RandomBot1"


def init_state():
    # No internal state needed for this bot
    return None


def decide(round_index, my_history, group_size, endowment, multiplier, state):
    # Pick a random integer between 0 and endowment
    return random.randint(0, endowment)


def update_state(round_index, my_history, group_size, endowment, multiplier,
                 state, my_contribution, my_payoff):
    # Stateless bot; nothing to do
    pass
