# template.py
#
# COPY THIS FILE, RENAME IT, AND EDIT THE LOGIC INSIDE `decide`.
# DO NOT change function names or their argument order.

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


def decide(round_index, my_history, group_size, endowment, multiplier, punishment_factor, state):
    """
    MUST return a pair: (contribution, punishments)

    Arguments:
    - round_index: int, 0-based index of the current round (0..T-1)
    - my_history: list of dicts, one per PAST round (empty list on round 0).
        Each element looks like:
        {
            "my_contribution": int,
            "my_payoff": float,
            "group_contributions": [int, int, ..., int],      # len = group_size
            "my_punishments_given": [int, ..., int],          # len = group_size
            "punishments_received": [int, ..., int],          # len = group_size
            "group_size": int
        }
    - group_size: number of players in your group (e.g. 5–100)
    - endowment: tokens you receive at start of each round (e.g. 10)
    - multiplier: public-goods multiplier m (e.g. 1.5)
    - punishment_factor: k, how much 1 punishment token costs the target (e.g. 3.0)
    - state: whatever object you returned from init_state(), possibly updated
             by update_state() between rounds

    Return:
    - contribution: int between 0 and endowment (inclusive)
    - punishments: list of non-negative ints, length = group_size.
        punishments[j] = how many punishment tokens YOU spend on player j.
        The simulator will automatically force punishments to yourself to 0.
    """
    # ----- EXAMPLE DUMB STRATEGY (replace this with your own logic) -----
    # Simple heuristic:
    # - Contribute half if last average was high, else small amount.
    # - Punish very low contributors a tiny bit.

    # Default contribution on first round
    if not my_history:
        contribution = endowment // 2
        punishments = [0] * group_size
        return contribution, punishments

    last_round = my_history[-1]
    group_contribs = last_round["group_contributions"]
    avg_group_contrib = sum(group_contribs) / last_round["group_size"]

    # Contribution rule
    if avg_group_contrib >= endowment / 2:
        contribution = int(endowment * 0.7)
    else:
        contribution = int(endowment * 0.3)

    # Punishment rule: punish people far below the last-round average
    punishments = [0] * group_size
    threshold = avg_group_contrib * 0.5
    for j, c_j in enumerate(group_contribs):
        if c_j < threshold:
            punishments[j] = 1  # spend 1 token to punish this player
        else:
            punishments[j] = 0

    # Clamp contribution to [0, endowment]
    contribution = max(0, min(endowment, int(contribution)))

    return contribution, punishments


def update_state(round_index, my_history, group_size, endowment, multiplier, punishment_factor,
                 state, my_contribution, my_payoff, my_punishments_given, my_punishments_received):
    """
    Optional.
    Use this to update your internal state after seeing the result of this round.

    Arguments:
    - round_index: int, round that just finished
    - my_history: same list as in decide(), but INCLUDING the current round
    - group_size, endowment, multiplier, punishment_factor: same as in decide()
    - state: the state object you returned from init_state()
    - my_contribution: your contribution THIS round
    - my_payoff: your payoff THIS round
    - my_punishments_given: list[int], what you spent on each player THIS round
    - my_punishments_received: list[int], what each player spent on punishing you THIS round
    """
    if state is None:
        return

    total_payoff = state.get("total_payoff", 0.0) + my_payoff
    rounds = state.get("rounds", 0) + 1
    state["total_payoff"] = total_payoff
    state["rounds"] = rounds
    state["avg_payoff"] = total_payoff / rounds
