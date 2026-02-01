# template.py
#
# COPY THIS FILE, RENAME IT, AND EDIT THE LOGIC INSIDE `decide`.
# DO NOT change the function names or their argument order.

STRATEGY_NAME = "REPLACE_WITH_YOUR_TEAM_NAME"


def init_state():
    """
    Optional.
    Return any object you want to keep as internal state between rounds
    in a single 50-round simulation.

    If you don't need state, you can just:
        return {}
    or
        return None
    """
    return {}


def decide(round_index, my_history, group_size, endowment, multiplier, state):
    """
    MUST return a single integer: your contribution this round in [0, endowment].

    Arguments:
    - round_index: int, 0-based index of the current round (0..T-1)
    - my_history: list of dicts, one per PAST round (empty list on round 0).
        Each element looks like:
        {
            "my_contribution": int,
            "my_payoff": float,
            "group_contributions": [int, int, ..., int],  # len = group_size
            "group_size": int
        }
    - group_size: number of players in your group (e.g. 5)
    - endowment: tokens you receive at start of each round (e.g. 10)
    - multiplier: public-goods multiplier m (e.g. 1.5)
    - state: whatever object you returned from init_state(), possibly updated
             by update_state() between rounds

    Return:
    - contribution: int between 0 and endowment (inclusive)
    """
    # ----- EXAMPLE DUMB STRATEGY (replace this with your own logic) -----
    # Contribute half the endowment if the last group's average was high,
    # otherwise contribute a small amount.
    if not my_history:
        # first round: simple default
        return endowment // 2

    last_round = my_history[-1]
    avg_group_contrib = sum(last_round["group_contributions"]) / last_round["group_size"]

    if avg_group_contrib >= endowment / 2:
        contribution = endowment * 3 // 4     # be more generous
    else:
        contribution = endowment // 4         # be stingy

    # Clamp just in case
    contribution = max(0, min(endowment, int(contribution)))
    return contribution


def update_state(round_index, my_history, group_size, endowment, multiplier,
                 state, my_contribution, my_payoff):
    """
    Optional.
    Use this to update your internal state after seeing the result of this round.

    Arguments:
    - round_index: int, round that just finished
    - my_history: same list as in decide(), but INCLUDING the current round
    - group_size, endowment, multiplier: same as in decide()
    - state: the state object you returned from init_state()
    - my_contribution: your contribution THIS round
    - my_payoff: your payoff THIS round
    """
    # Example: track running average payoff in your state
    if state is None:
        return

    total_payoff = state.get("total_payoff", 0.0) + my_payoff
    rounds = state.get("rounds", 0) + 1
    state["total_payoff"] = total_payoff
    state["rounds"] = rounds
    state["avg_payoff"] = total_payoff / rounds
