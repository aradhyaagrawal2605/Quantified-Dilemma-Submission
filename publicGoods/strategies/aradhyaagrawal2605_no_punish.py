# template.py
STRATEGY_NAME = "aradhya_agrawal"

def init_state():
    return {}

def decide(round_index, my_history, group_size, endowment, multiplier, state):
    if round_index == 49:
        return 0
    
    if round_index == 0:
        return endowment

    last_round = my_history[-1]
    group_contribs = list(last_round["group_contributions"])
    my_last_contrib = last_round["my_contribution"]

    if my_last_contrib in group_contribs:
        group_contribs.remove(my_last_contrib)

    if not group_contribs:
        match_min = 10 
    else:
        match_min = min(group_contribs)

    return match_min

def update_state(round_index, my_history, group_size, endowment, multiplier,
                 state, my_contribution, my_payoff):
    pass