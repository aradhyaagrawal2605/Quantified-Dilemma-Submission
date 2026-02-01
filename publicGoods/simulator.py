# simulator.py
#
# Public Goods game simulator:
# - Loads ALL strategy .py files from a directory
# - Runs ONE simulation of 50 rounds
# - Everyone is in the SAME group
# - Prints top 10 strategies by average payoff

import os
import importlib.util
from dataclasses import dataclass
from typing import Any, List, Dict


# ========= GAME CONFIG =========
STRATEGIES_DIR = "strategies"   # directory with all participants' strategies
ENDOWMENT = 10                  # tokens per round
MULTIPLIER = 1.5                # public good multiplier m (1 < m < group_size)
N_ROUNDS = 50                   # rounds in this test simulation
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
      - decide(round_index, my_history, group_size, endowment, multiplier, state) -> contribution

    Optional:
      - init_state() -> any
      - update_state(round_index, my_history, group_size, endowment, multiplier,
                     state, my_contribution, my_payoff) -> None

    Any file that errors (import/missing attributes/etc.) is skipped with a warning.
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


def run_public_goods_sim(
    players: List[Player],
    n_rounds: int,
    endowment: int,
    multiplier: float,
    verbose: bool = False,
):
    """
    Single public goods simulation with all players in ONE group.

    Per round:
      - Each player chooses a contribution c_i ∈ [0, endowment]
      - Total contribution C = Σ c_i
      - Per-player return = endowment - c_i + (multiplier * C / group_size)
    """
    group_size = len(players)

    # Reset history and payoff
    for p in players:
        p.history = []
        p.total_payoff = 0.0

    for t in range(n_rounds):
        contributions: List[int] = []

        # 1) Ask each player for contribution
        for p in players:
            try:
                contrib = p.module.decide(
                    t,              # round_index
                    p.history,      # my_history (past only, empty on round 0)
                    group_size,
                    endowment,
                    multiplier,
                    p.state,
                )
            except Exception as e:
                print(f"[WARN] Error in decide() for {p.name} on round {t}: {e}")
                contrib = 0

            # Clamp to [0, endowment]
            contrib = int(contrib)
            contrib = max(0, min(endowment, contrib))
            contributions.append(contrib)

        # 2) Compute payoffs
        total_contrib = sum(contributions)
        public_return = multiplier * total_contrib / group_size

        payoffs: List[float] = []
        for i, p in enumerate(players):
            payoff = endowment - contributions[i] + public_return
            p.total_payoff += payoff
            payoffs.append(payoff)

        # 3) Update history & state
        for i, p in enumerate(players):
            record = {
                "my_contribution": contributions[i],
                "my_payoff": payoffs[i],
                "group_contributions": contributions[:],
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
                        p.state,
                        contributions[i],
                        payoffs[i],
                    )
                except Exception as e:
                    print(f"[WARN] Error in update_state() for {p.name} on round {t}: {e}")

        if verbose:
            print(
                f"Round {t:2d} | contribs (first 10)={contributions[:10]} "
                f"| avg contrib={total_contrib / group_size:.2f}"
            )


def main():
    players = load_strategies_from_directory(STRATEGIES_DIR)
    n_players = len(players)
    if n_players == 0:
        raise RuntimeError(f"No valid strategy files found in directory '{STRATEGIES_DIR}'")

    print(f"Loaded {n_players} strategies from '{STRATEGIES_DIR}'")
    print(f"Running one simulation of {N_ROUNDS} rounds with all strategies in one group.\n")

    run_public_goods_sim(
        players=players,
        n_rounds=N_ROUNDS,
        endowment=ENDOWMENT,
        multiplier=MULTIPLIER,
        verbose=False,
    )

    # Leaderboard: sort by average payoff per round
    total_rounds = N_ROUNDS
    ranked = sorted(players, key=lambda p: p.total_payoff, reverse=True)

    print("Top 10 strategies (this 50-round sim):")
    for i, p in enumerate(ranked[:10], start=1):
        avg = p.total_payoff / total_rounds
        print(f"{i:2d}. {p.name:30s} total={p.total_payoff:8.2f}  avg/round={avg:6.3f}")


if __name__ == "__main__":
    main()
