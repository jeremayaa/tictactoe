import time
from engine import TicTacToe, ProbabilisticTicTacToe, MinimaxAgent, NegamaxAgent


def deterministic_view(prob_game: ProbabilisticTicTacToe) -> TicTacToe:
    game_view = TicTacToe()
    game_view.board = [row[:] for row in prob_game.board]
    game_view.current_player = prob_game.current_player
    game_view.last_move_failed = False
    return game_view


def game_for_agent(agent, game):
    deterministic_agents = (MinimaxAgent, NegamaxAgent)

    if isinstance(game, ProbabilisticTicTacToe) and isinstance(agent, deterministic_agents):
        return deterministic_view(game)

    return game


def silent_log(*args, **kwargs):
    pass


def play_agent_vs_agent(game, x_agent, o_agent, log=print, starting_player="X"):
    if starting_player not in ("X", "O"):
        raise ValueError("starting_player must be 'X' or 'O'.")

    game.current_player = starting_player

    agents = {
        "X": x_agent,
        "O": o_agent,
    }

    move_time = {
        "X": 0.0,
        "O": 0.0,
    }

    move_count = {
        "X": 0,
        "O": 0,
    }

    log(f"Game: {game.__class__.__name__}")
    log(f"X: {x_agent.__class__.__name__}")
    log(f"O: {o_agent.__class__.__name__}")
    log(f"Starting player: {starting_player}\n")

    while not game.is_terminal():
        game.print_board(log=log)

        current = game.current_player
        agent = agents[current]

        planning_game = game_for_agent(agent, game)

        t0 = time.perf_counter()
        move = agent.choose_move(planning_game)
        t1 = time.perf_counter()

        move_time[current] += (t1 - t0)
        move_count[current] += 1

        action_word = "tries" if isinstance(game, ProbabilisticTicTacToe) else "plays"
        log(f"{agent.__class__.__name__} ({current}) {action_word}: {move[0]} {move[1]}")

        game.make_move(move)

        if isinstance(game, ProbabilisticTicTacToe):
            if game.last_move_failed:
                log("-> Move failed! No mark was placed.\n")
            else:
                log("-> Move succeeded.\n")
        else:
            log()

    game.print_board(log=log)

    winner_symbol = game.winner()
    if winner_symbol is None:
        log("Result: Draw")
    else:
        log(f"Result: {winner_symbol} wins")

    return {
        "winner": winner_symbol,
        "X_time": move_time["X"],
        "O_time": move_time["O"],
        "X_moves": move_count["X"],
        "O_moves": move_count["O"],
        "X_time_per_move": move_time["X"] / move_count["X"] if move_count["X"] else 0.0,
        "O_time_per_move": move_time["O"] / move_count["O"] if move_count["O"] else 0.0,
    }

# if __name__ == "__main__":
#     play_agent_vs_agent(NegamaxAgent, MinimaxAgent)