
# Example strategy with punishment:
# - Random contribution each round
# - Random light punishment for others

import random

STRATEGY_NAME = "RandomPunisher2"

import random

def init_state():
    return None

def decide(round_index, my_history, group_size, endowment, multiplier, punishment_factor, state):
    contribution = random.randint(0, endowment)
    punishments = [random.randint(0, 1) for _ in range(group_size)]
    return contribution, punishments



def update_state(round_index, my_history, group_size, endowment, multiplier, punishment_factor,
                 state, my_contribution, my_payoff, my_punishments_given, my_punishments_received):
    # Stateless learning (we could track averages, but we keep this simple)
    pass
