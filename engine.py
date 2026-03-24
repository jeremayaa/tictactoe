import random
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

import random


Board = List[List[str]]
Move = Tuple[int, int]

class TicTacToe:
    def __init__(self) -> None:
        self.board: Board = [[" " for _ in range(3)] for _ in range(3)]
        self.current_player: str = "X"
        self.last_move_failed: bool = False

    def copy(self) -> "TicTacToe":
        new_game = TicTacToe()
        new_game.board = [row[:] for row in self.board]
        new_game.current_player = self.current_player
        new_game.last_move_failed = self.last_move_failed
        return new_game

    def available_moves(self) -> List[Move]:
        moves = []
        for r in range(3):
            for c in range(3):
                if self.board[r][c] == " ":
                    moves.append((r, c))
        return moves

    def is_valid_move(self, move: Move) -> bool:
        r, c = move
        return 0 <= r < 3 and 0 <= c < 3 and self.board[r][c] == " "

    def make_move(self, move: Move) -> bool:
        if not self.is_valid_move(move):
            return False

        self.last_move_failed = False
        r, c = move
        self.board[r][c] = self.current_player
        self.current_player = "O" if self.current_player == "X" else "X"
        return True

    def move_outcomes(self, move: Move) -> List[Tuple[float, "TicTacToe"]]:
        if not self.is_valid_move(move):
            return []

        next_game = self.copy()
        next_game.make_move(move)
        return [(1.0, next_game)]

    def winner(self) -> Optional[str]:
        lines = []
        lines.extend(self.board)

        for c in range(3):
            lines.append([self.board[r][c] for r in range(3)])

        lines.append([self.board[i][i] for i in range(3)])
        lines.append([self.board[i][2 - i] for i in range(3)])

        for line in lines:
            if line[0] != " " and line[0] == line[1] == line[2]:
                return line[0]

        return None

    def is_draw(self) -> bool:
        return self.winner() is None and len(self.available_moves()) == 0

    def is_terminal(self) -> bool:
        return self.winner() is not None or self.is_draw()

    def print_board(self, log=print) -> None:
        log("\n    0   1   2")
        for r in range(3):
            log(f"{r}   " + " | ".join(self.board[r]))
            if r < 2:
                log("   ---+---+---")
        log()


class ProbabilisticTicTacToe(TicTacToe):
    def __init__(self, fail_probability: float = 0.2) -> None:
        super().__init__()
        self.fail_probability = fail_probability

    def copy(self) -> "ProbabilisticTicTacToe":
        new_game = ProbabilisticTicTacToe(self.fail_probability)
        new_game.board = [row[:] for row in self.board]
        new_game.current_player = self.current_player
        new_game.last_move_failed = self.last_move_failed
        return new_game

    def make_move(self, move: Move) -> bool:
        if not self.is_valid_move(move):
            return False

        self.last_move_failed = random.random() < self.fail_probability

        if not self.last_move_failed:
            r, c = move
            self.board[r][c] = self.current_player

        self.current_player = "O" if self.current_player == "X" else "X"
        return True

    def move_outcomes(self, move: Move) -> List[Tuple[float, "ProbabilisticTicTacToe"]]:
        if not self.is_valid_move(move):
            return []

        # Success branch
        success_game = self.copy()
        success_game.last_move_failed = False
        r, c = move
        success_game.board[r][c] = success_game.current_player
        success_game.current_player = "O" if success_game.current_player == "X" else "X"

        # Failure branch
        fail_game = self.copy()
        fail_game.last_move_failed = True
        fail_game.current_player = "O" if fail_game.current_player == "X" else "X"

        return [
            (1.0 - self.fail_probability, success_game),
            (self.fail_probability, fail_game),
        ]
    

class Agent(ABC):
    def __init__(self, symbol: str) -> None:
        self.symbol = symbol

    @abstractmethod
    def choose_move(self, game: TicTacToe) -> Move:
        pass


class SearchAgent(Agent):
    def _evaluate(self, game: TicTacToe) -> float:
        opponent = "O" if self.symbol == "X" else "X"

        my_two = self._count_n_in_row(game, self.symbol, n=2, empty=1)
        opp_two = self._count_n_in_row(game, opponent, n=2, empty=1)
        my_one = self._count_n_in_row(game, self.symbol, n=1, empty=2)
        opp_one = self._count_n_in_row(game, opponent, n=1, empty=2)

        return 0.6 * (my_two - opp_two) + 0.2 * (my_one - opp_one)

    def _count_n_in_row(self, game: TicTacToe, symbol: str, n: int, empty: int) -> int:
        count = 0
        for line in self._lines(game):
            if line.count(symbol) == n and line.count(" ") == empty:
                count += 1
        return count

    def _lines(self, game: TicTacToe) -> List[List[str]]:
        lines = []

        lines.extend(game.board)

        for c in range(3):
            lines.append([game.board[r][c] for r in range(3)])

        lines.append([game.board[i][i] for i in range(3)])
        lines.append([game.board[i][2 - i] for i in range(3)])

        return lines
    

class HumanAgent(Agent):
    def choose_move(self, game: TicTacToe) -> Move:
        while True:
            raw = input(f"Player {self.symbol}, enter move as: row col (e.g. 1 1): ").strip()
            parts = raw.split()

            if len(parts) != 2:
                print("Please enter exactly two integers, e.g. 1 1")
                continue

            try:
                r, c = map(int, parts)
            except ValueError:
                print("Row and column must be integers.")
                continue

            move = (r, c)
            if not game.is_valid_move(move):
                print("Invalid move. Use coordinates 0..2 and choose an empty cell.")
                continue

            return move


class RandomAgent(Agent):
    def choose_move(self, game: TicTacToe) -> Move:
        return random.choice(game.available_moves())


class MinimaxAgent(SearchAgent):
    def __init__(self, symbol: str, max_depth: int = 9, ab_pruning: bool = False) -> None:
        super().__init__(symbol)
        self.max_depth = max_depth
        self.ab_pruning = ab_pruning

    def choose_move(self, game: TicTacToe) -> Move:
        best_score = float("-inf")
        best_move = None

        alpha = float("-inf")
        beta = float("inf")

        for move in game.available_moves():
            next_game = game.copy()
            next_game.make_move(move)

            score = self._minimax(
                next_game,
                maximizing=False,
                depth=1,
                alpha=alpha,
                beta=beta,
            )

            if score > best_score:
                best_score = score
                best_move = move

            if self.ab_pruning:
                alpha = max(alpha, best_score)

        if best_move is None:
            raise RuntimeError("No legal moves available.")

        return best_move

    def _minimax(
        self,
        game: TicTacToe,
        maximizing: bool,
        depth: int,
        alpha: float,
        beta: float,
    ) -> float:
        winner = game.winner()

        if winner == self.symbol:
            return 1.0
        if winner is not None:
            return -1.0
        if game.is_draw():
            return 0.0

        if depth >= self.max_depth:
            return self._evaluate(game)

        if maximizing:
            best_score = float("-inf")

            for move in game.available_moves():
                next_game = game.copy()
                next_game.make_move(move)

                score = self._minimax(
                    next_game,
                    maximizing=False,
                    depth=depth + 1,
                    alpha=alpha,
                    beta=beta,
                )
                best_score = max(best_score, score)

                if self.ab_pruning:
                    alpha = max(alpha, best_score)
                    if alpha >= beta:
                        break

            return best_score

        best_score = float("inf")

        for move in game.available_moves():
            next_game = game.copy()
            next_game.make_move(move)

            score = self._minimax(
                next_game,
                maximizing=True,
                depth=depth + 1,
                alpha=alpha,
                beta=beta,
            )
            best_score = min(best_score, score)

            if self.ab_pruning:
                beta = min(beta, best_score)
                if alpha >= beta:
                    break

        return best_score  


class NegamaxAgent(SearchAgent):
    def __init__(self, symbol: str, max_depth: int = 9, ab_pruning: bool = False) -> None:
        super().__init__(symbol)
        self.max_depth = max_depth
        self.ab_pruning = ab_pruning

    def choose_move(self, game: TicTacToe) -> Move:
        best_score = float("-inf")
        best_move = None

        alpha = float("-inf")
        beta = float("inf")

        for move in game.available_moves():
            next_game = game.copy()
            next_game.make_move(move)

            score = -self._negamax(
                next_game,
                depth=1,
                alpha=-beta,
                beta=-alpha,
            )

            if score > best_score:
                best_score = score
                best_move = move

            if self.ab_pruning:
                alpha = max(alpha, best_score)

        if best_move is None:
            raise RuntimeError("No legal moves available.")

        return best_move

    def _negamax(
        self,
        game: TicTacToe,
        depth: int,
        alpha: float,
        beta: float,
    ) -> float:
        winner = game.winner()

        if winner == self.symbol:
            return 1.0
        if winner is not None:
            return -1.0
        if game.is_draw():
            return 0.0

        if depth >= self.max_depth:
            return self._evaluate(game)

        best_score = float("-inf")

        for move in game.available_moves():
            next_game = game.copy()
            next_game.make_move(move)

            score = -self._negamax(
                next_game,
                depth=depth + 1,
                alpha=-beta,
                beta=-alpha,
            )
            best_score = max(best_score, score)

            if self.ab_pruning:
                alpha = max(alpha, best_score)
                if alpha >= beta:
                    break

        return best_score


class ExpectiminimaxAgent(SearchAgent):
    def __init__(self, symbol: str, max_depth: int = 6) -> None:
        super().__init__(symbol)
        self.max_depth = max_depth

    def choose_move(self, game: TicTacToe) -> Move:
        best_score = float("-inf")
        best_move = None

        for move in game.available_moves():
            expected_score = self._expected_value_after_move(
                game,
                move,
                maximizing=False,
                depth=1,
            )

            if expected_score > best_score:
                best_score = expected_score
                best_move = move

        if best_move is None:
            raise RuntimeError("No legal moves available.")

        return best_move

    def _expected_value_after_move(
        self,
        game: TicTacToe,
        move: Move,
        maximizing: bool,
        depth: int,
    ) -> float:
        outcomes = game.move_outcomes(move)
        total = 0.0

        for probability, next_game in outcomes:
            total += probability * self._expectiminimax(
                next_game,
                maximizing=maximizing,
                depth=depth,
            )

        return total

    def _expectiminimax(
        self,
        game: TicTacToe,
        maximizing: bool,
        depth: int,
    ) -> float:
        winner = game.winner()

        if winner == self.symbol:
            return 1.0
        if winner is not None:
            return -1.0
        if game.is_draw():
            return 0.0

        if depth >= self.max_depth:
            return self._evaluate(game)

        if maximizing:
            best_score = float("-inf")
            for move in game.available_moves():
                score = self._expected_value_after_move(
                    game,
                    move,
                    maximizing=False,
                    depth=depth + 1,
                )
                best_score = max(best_score, score)
            return best_score

        best_score = float("inf")
        for move in game.available_moves():
            score = self._expected_value_after_move(
                game,
                move,
                maximizing=True,
                depth=depth + 1,
            )
            best_score = min(best_score, score)
        return best_score