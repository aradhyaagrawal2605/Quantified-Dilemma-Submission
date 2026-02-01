
# Example strategy with punishment:
# - Random contribution each round
# - Random light punishment for others

import random

STRATEGY_NAME = "RandomPunisher1"


def init_state():
    # private RNG 
    return {"rng": random.Random(12345)}


def decide(round_index, my_history, group_size, endowment, multiplier, punishment_factor, state):
    rng = state["rng"]

    # Random contribution between 0 and endowment
    contribution = rng.randint(0, endowment)

    # Random light punishment: 0 or 1 token per opponent
    punishments = []
    for j in range(group_size):
        # self-punishment will be forcefully set to 0 in simulator anyway
        punishments.append(rng.randint(0, 1))

    return contribution, punishments


def update_state(round_index, my_history, group_size, endowment, multiplier, punishment_factor,
                 state, my_contribution, my_payoff, my_punishments_given, my_punishments_received):
    # Stateless learning (we could track averages, but we keep this simple)
    pass
