# simulator.py
#
# Public Goods WITH PUNISHMENT simulator:
# - Loads ALL strategy .py files from a directory
# - Runs ONE simulation of 50 rounds
# - Everyone is in the SAME group
# - Payoff per round:
#     payoff_i = endowment - c_i - sum_j p_ij
#                + multiplier * (sum_k c_k) / G
#                - punishment_factor * sum_j p_ji
# - Prints top 10 strategies by average payoff

import os
import importlib.util
from dataclasses import dataclass
from typing import Any, List, Dict


# ========= GAME CONFIG =========
STRATEGIES_DIR = "strategies"   # directory with punishment strategies
ENDOWMENT = 10                         # tokens per round
MULTIPLIER = 1.5                       # public good multiplier m (1 < m < group_size)
PUNISHMENT_FACTOR = 3.0                # k: how much 1 punishment token costs the target
MAX_PUNISH_PER_TARGET = 5              # clamp each p_ij to [0, MAX_PUNISH_PER_TARGET]
N_ROUNDS = 50                          # rounds in this test simulation
# ===============================


@dataclass
class Player:
    name: str
    module: Any
    state: Any
    history: List[Dict]
    total_payoff: float = 0.0


def load_strategies_from_directory(directory: str) -> List[Player]:
    """
    Loads all .py files in `directory` as strategy modules.

    Each valid file must define:
      - STRATEGY_NAME: str
      - decide(round_index, my_history, group_size, endowment, multiplier,
               punishment_factor, state) -> (contribution, punishments)

    Optional:
      - init_state() -> any
      - update_state(round_index, my_history, group_size, endowment, multiplier,
                     punishment_factor, state,
                     my_contribution, my_payoff,
                     my_punishments_given, my_punishments_received) -> None

    Any file that errors is skipped with a warning.
    """
    players: List[Player] = []

    for filename in os.listdir(directory):
        if not filename.endswith(".py"):
            continue

        path = os.path.join(directory, filename)
        module_name = os.path.splitext(filename)[0]

        try:
            spec = importlib.util.spec_from_file_location(module_name, path)
            if spec is None or spec.loader is None:
                print(f"[WARN] Skipping {filename}: could not create spec/loader")
                continue

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)  # type: ignore

            # Basic validation
            if not hasattr(module, "STRATEGY_NAME"):
                raise ValueError("missing STRATEGY_NAME")
            if not hasattr(module, "decide"):
                raise ValueError("missing decide(..)")

            # Use the file base name as the visible ID so you can map back to participants easily
            name = module_name

            # Optional init_state
            if hasattr(module, "init_state"):
                state = module.init_state()
            else:
                state = None

            players.append(Player(name=name, module=module, state=state, history=[]))

        except Exception as e:
            print(f"[WARN] Skipping {filename} due to error: {e}")

    return players


def run_public_goods_with_punishment(
    players: List[Player],
    n_rounds: int,
    endowment: int,
    multiplier: float,
    punishment_factor: float,
    verbose: bool = False,
):
    """
    Single public goods WITH PUNISHMENT simulation with all players in ONE group.

    Per round:
      - Each player chooses a contribution c_i ∈ [0, endowment]
        and a punishment vector p_i = [p_i0, ..., p_i(G-1)]
      - Total contribution C = Σ c_i
      - Payoff:
          payoff_i = endowment - c_i - Σ_j p_ij
                     + multiplier * C / G
                     - punishment_factor * Σ_j p_ji
    """
    group_size = len(players)

    # Reset history and payoff
    for p in players:
        p.history = []
        p.total_payoff = 0.0

    for t in range(n_rounds):
        contributions: List[int] = []
        punish_matrix: List[List[int]] = []

        # 1) Ask each player for (contribution, punishments)
        for p in players:
            try:
                contrib, punishments = p.module.decide(
                    t,              # round_index
                    p.history,      # my_history (past only)
                    group_size,
                    endowment,
                    multiplier,
                    punishment_factor,
                    p.state,
                )
            except Exception as e:
                print(f"[WARN] Error in decide() for {p.name} on round {t}: {e}")
                contrib = 0
                punishments = [0] * group_size

            # Clamp contribution
            contrib = int(contrib)
            contrib = max(0, min(endowment, contrib))

            # Normalize punishments list length
            if not isinstance(punishments, list):
                punishments = [0] * group_size
            else:
                punishments = list(punishments)

            if len(punishments) < group_size:
                punishments += [0] * (group_size - len(punishments))
            elif len(punishments) > group_size:
                punishments = punishments[:group_size]

            # Clamp each punishment token to [0, MAX_PUNISH_PER_TARGET]
            for j in range(group_size):
                val = int(punishments[j])
                if val < 0:
                    val = 0
                if val > MAX_PUNISH_PER_TARGET:
                    val = MAX_PUNISH_PER_TARGET
                punishments[j] = val

            contributions.append(contrib)
            punish_matrix.append(punishments)

        # Ensure no self-punishment (just in case)
        for i in range(group_size):
            punish_matrix[i][i] = 0

        # 2) Compute payoffs
        total_contrib = sum(contributions)
        public_return = multiplier * total_contrib / group_size

        payoffs: List[float] = []
        for i in range(group_size):
            c_i = contributions[i]
            spent = sum(punish_matrix[i])                # Σ_j p_ij
            received = sum(punish_matrix[j][i] for j in range(group_size))  # Σ_j p_ji

            payoff = endowment - c_i - spent + public_return - punishment_factor * received
            payoffs.append(payoff)
            players[i].total_payoff += payoff

        # 3) Update history & state
        for i, p in enumerate(players):
            my_pun_given = punish_matrix[i][:]
            my_pun_received = [punish_matrix[j][i] for j in range(group_size)]

            record = {
                "my_contribution": contributions[i],
                "my_payoff": payoffs[i],
                "group_contributions": contributions[:],
                "my_punishments_given": my_pun_given,
                "punishments_received": my_pun_received,
                "group_size": group_size,
            }
            p.history.append(record)

            if hasattr(p.module, "update_state"):
                try:
                    p.module.update_state(
                        t,
                        p.history,
                        group_size,
                        endowment,
                        multiplier,
                        punishment_factor,
                        p.state,
                        contributions[i],
                        payoffs[i],
                        my_pun_given,
                        my_pun_received,
                    )
                except Exception as e:
                    print(f"[WARN] Error in update_state() for {p.name} on round {t}: {e}")

        if verbose:
            avg_contrib = total_contrib / group_size
            print(
                f"Round {t:2d} | avg contrib={avg_contrib:.2f} | "
                f"total contrib={total_contrib} | first 5 contribs={contributions[:5]}"
            )


def main():
    players = load_strategies_from_directory(STRATEGIES_DIR)
    n_players = len(players)
    if n_players == 0:
        raise RuntimeError(f"No valid strategy files found in directory '{STRATEGIES_DIR}'")

    print(f"Loaded {n_players} strategies from '{STRATEGIES_DIR}'")
    print(f"Running one 50-round Public Goods WITH PUNISHMENT simulation with all strategies in one group.\n")

    run_public_goods_with_punishment(
        players=players,
        n_rounds=N_ROUNDS,
        endowment=ENDOWMENT,
        multiplier=MULTIPLIER,
        punishment_factor=PUNISHMENT_FACTOR,
        verbose=False,
    )

    # Leaderboard: sort by average payoff per round
    total_rounds = N_ROUNDS
    ranked = sorted(players, key=lambda p: p.total_payoff, reverse=True)

    print("Top 10 strategies (this 50-round sim, with punishment):")
    for i, p in enumerate(ranked[:10], start=1):
        avg = p.total_payoff / total_rounds
        print(f"{i:2d}. {p.name:30s} total={p.total_payoff:8.2f}  avg/round={avg:6.3f}")


if __name__ == "__main__":
    main()
