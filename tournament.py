import csv

from engine import (
    TicTacToe,
    RandomAgent,
    MinimaxAgent,
    NegamaxAgent,
    ExpectiminimaxAgent,
    ProbabilisticTicTacToe,
)
from play_match import play_agent_vs_agent, silent_log


DEPTH = 4
GAMES_PER_PAIR = 10
OUTPUT_CSV = "tournament_det_ab.csv"
FAIL_PROB = 0.0

AGENTS = {
    # "random": lambda symbol: RandomAgent(symbol),
    "minimax_d4": lambda symbol: MinimaxAgent(symbol, ab_pruning=False),
    "minimax_ab_d4": lambda symbol: MinimaxAgent(symbol, ab_pruning=True),
    # "negamax_d4": lambda symbol: NegamaxAgent(symbol, max_depth=DEPTH, ab_pruning=False),
    # "negamax_ab_d4": lambda symbol: NegamaxAgent(symbol, max_depth=DEPTH, ab_pruning=True),
    # "expectiminimax_d4": lambda symbol: ExpectiminimaxAgent(symbol, max_depth=DEPTH),
}


def winner_name_from_symbol(winner_symbol, x_name, o_name):
    if winner_symbol is None:
        return "DRAW"
    if winner_symbol == "X":
        return x_name
    if winner_symbol == "O":
        return o_name
    raise RuntimeError(f"Unexpected winner symbol: {winner_symbol}")


def run_tournament():
    rows = []
    agent_items = list(AGENTS.items())

    for first_name, first_factory in agent_items:
        for second_name, second_factory in agent_items:
            for _ in range(GAMES_PER_PAIR // 2):
                game = ProbabilisticTicTacToe(fail_probability=FAIL_PROB)
                x_agent = first_factory("X")
                o_agent = second_factory("O")

                result = play_agent_vs_agent(
                    game,
                    x_agent,
                    o_agent,
                    log=silent_log,
                    starting_player="X",
                )

                rows.append({
                    "X": first_name,
                    "O": second_name,
                    "winner": winner_name_from_symbol(result["winner"], first_name, second_name),
                    "X_time": result["X_time"],
                    "O_time": result["O_time"],
                    "X_moves": result["X_moves"],
                    "O_moves": result["O_moves"],
                    "X_time_per_move": result["X_time_per_move"],
                    "O_time_per_move": result["O_time_per_move"],
                })

            for _ in range(GAMES_PER_PAIR // 2):
                game = ProbabilisticTicTacToe(fail_probability=FAIL_PROB)
                x_agent = second_factory("X")
                o_agent = first_factory("O")

                result = play_agent_vs_agent(
                    game,
                    x_agent,
                    o_agent,
                    log=silent_log,
                    starting_player="X",
                )

                rows.append({
                    "X": second_name,
                    "O": first_name,
                    "winner": winner_name_from_symbol(result["winner"], second_name, first_name),
                    "X_time": result["X_time"],
                    "O_time": result["O_time"],
                    "X_moves": result["X_moves"],
                    "O_moves": result["O_moves"],
                    "X_time_per_move": result["X_time_per_move"],
                    "O_time_per_move": result["O_time_per_move"],
                })

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "X", "O", "winner",
                "X_time", "O_time",
                "X_moves", "O_moves",
                "X_time_per_move", "O_time_per_move",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} games to {OUTPUT_CSV}")


if __name__ == "__main__":
    run_tournament()