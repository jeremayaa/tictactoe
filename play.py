from engine import HumanAgent, RandomAgent, ProbabilisticTicTacToe


def play_game(human_symbol: str = "X", computer_agent_class=RandomAgent) -> None:
    game = ProbabilisticTicTacToe()

    if human_symbol not in ("X", "O"):
        raise ValueError("human_symbol must be 'X' or 'O'.")

    computer_symbol = "O" if human_symbol == "X" else "X"

    human = HumanAgent(human_symbol)
    computer = computer_agent_class(computer_symbol)

    agents = {
        human_symbol: human,
        computer_symbol: computer,
    }

    print("Probabilistic Tic-Tac-Toe")
    print("Coordinates are: row col")
    print("Rows and columns go from 0 to 2.")
    print("Example: 1 1 is the center.\n")

    while not game.is_terminal():
        game.print_board()
        current = game.current_player
        agent = agents[current]

        move = agent.choose_move(game)

        if not isinstance(agent, HumanAgent):
            print(f"Computer ({agent.__class__.__name__}, {current}) tries: {move[0]} {move[1]}")

        game.make_move(move)

        if game.last_move_failed:
            print(f"Move {move[0]} {move[1]} failed! No mark was placed.\n")
        else:
            print(f"Move {move[0]} {move[1]} succeeded.\n")

    game.print_board()

    winner = game.winner()
    if winner is None:
        print("Draw.")
    else:
        print(f"Winner: {winner}")


if __name__ == "__main__":
    COMPUTER_AGENT_CLASS = RandomAgent
    HUMAN_SYMBOL = "X"

    play_game(human_symbol=HUMAN_SYMBOL, computer_agent_class=COMPUTER_AGENT_CLASS)