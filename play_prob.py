from engine import ProbabilisticTicTacToe, MinimaxAgent, ExpectiminimaxAgent, NegamaxAgent, RandomAgent
from play_match import play_agent_vs_agent, silent_log


if __name__ == "__main__":
    
    game = ProbabilisticTicTacToe(fail_probability=0.2)
    x_agent = NegamaxAgent("X", max_depth=3)
    o_agent = MinimaxAgent("O", max_depth=4)

    winner_agent = play_agent_vs_agent(game, x_agent, o_agent, log=silent_log, starting_player='X')
    print(winner_agent)