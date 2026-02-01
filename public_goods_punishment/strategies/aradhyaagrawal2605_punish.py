STRATEGY_NAME = "aradhya_agrawal"

def init_state():
    return {}

def decide(round_index, my_history, group_size, endowment, multiplier, punishment_factor, state):
    if round_index == 49:
        return 0, [0] * group_size

    if round_index == 0:
        return endowment, [0] * group_size

    last_round = my_history[-1]
    group_contribs = last_round["group_contributions"]
    my_last_contrib = last_round["my_contribution"]

    others_contribs = list(group_contribs)
    if my_last_contrib in others_contribs:
        others_contribs.remove(my_last_contrib)
    
    others_sorted = sorted(others_contribs)
    
    if not others_sorted:
        contribution = endowment
    else:
        if group_size <= 3:
            contribution = others_sorted[0]  
        else:
            min_val = others_sorted[0]
            second_min = others_sorted[1]
            
            if second_min >= 8:
                contribution = second_min
            else:
                contribution = min_val

    return contribution, [0] * group_size

def update_state(round_index, my_history, group_size, endowment, multiplier, punishment_factor,
                 state, my_contribution, my_payoff, my_punishments_given, my_punishments_received):
    pass