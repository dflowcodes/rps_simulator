from collections import defaultdict
from dataclasses import dataclass
from rock_paper_scissors.move import MOVES, Move
from typing import Optional, Protocol
import random


class Player(Protocol):
    def play(self) -> Move:
        ...

    def observe(self, moves: list[Move]):
        ...


@dataclass(slots=True)
class OneMove(Player):
    """
    Plays a single move.
    """
    move: Move

    def play(self) -> Move:
        return self.move

    def observe(self, moves: list[Move]):
        pass


@dataclass(slots=True)
class TrulyRandom(Player):
    """
    Plays a random move.
    """
    moves: list

    def play(self) -> Move:
        return random.choice(self.moves)

    def observe(self, moves: list[Move]):
        pass


@dataclass(slots=True)
class Biased(Player):
    """
    Plays moves according to fixed probabilities.
    """
    moves: list[Move]
    weights: dict[Move, float]

    def play(self) -> Move:
        r = random.random()
        cumulative = 0.0
        for move in self.moves:
            cumulative += self.weights[move]
            if r <= cumulative:
                return move

        return self.moves[0]

    def observe(self, moves: list[Move]):
        pass

    @classmethod
    def from_weights(
        cls,
        rock_weight: float,
        paper_weight: float,
        scissors_weight: float,
    ) -> "Biased":
        total = rock_weight + paper_weight + scissors_weight
        if abs(total - 1.0) > 1e-9:
            raise ValueError("rock_weight + paper_weight + scissors_weight must equal 1.0")

        weights = {
            Move.ROCK: rock_weight,
            Move.PAPER: paper_weight,
            Move.SCISSORS: scissors_weight,
        }
        return cls(list(Move), weights)


@dataclass(slots=True)
class Cycle(Player):
    """
    Plays a sequence of moves in a cycle.
    """
    sequence: list[Move]
    index: int

    def play(self) -> Move:
        move = self.sequence[self.index]
        self.index = (self.index + 1) % len(self.sequence)
        return move

    def observe(self, moves: list[Move]):
        pass


@dataclass(slots=True)
class Reactive(Player):
    """
    Plays the move that beats the hero's last move.
    If no last move, plays random.
    """
    moves: list
    last_hero_move: Move | None

    def play(self) -> Move:
        if self.last_hero_move is None:
            return random.choice(self.moves)
        return self.last_hero_move.loses_to()

    def observe(self, moves: list[Move]):
        self.last_hero_move = moves[-1]


@dataclass(slots=True)
class Markov(Player):
    """
    First-order Markov model predicting hero's next move
    based on hero's last move. Machine learning FTW
    """
    transition_counts: dict
    last_hero_move: Optional[Move]
    moves: list

    def play(self) -> Move:
        predicted = self._predict_next_hero_move()
        return predicted.loses_to()

    def observe(self, moves: list[Move]):
        if self.last_hero_move is not None:
            self.transition_counts[self.last_hero_move][moves[-1]] += 1
        elif moves:
            self.last_hero_move = moves[-1]

    def _predict_next_hero_move(self):
        if self.last_hero_move is None:
            return random.choice(self.moves)

        transitions = self.transition_counts[self.last_hero_move]
        return max(transitions, key=transitions.get)

    @classmethod
    def with_laplace_smoothing(cls):
        counts = {
            move: {m: 1 for m in Move}
            for move in Move
        }
        return cls(counts, None, list(Move))


@dataclass(slots=True)
class Hero(Player):
    """
    This is the class that should succeed (win/tie) a very large percentage of games.
    Does so by inverting opponents tendencies to exploit them.
    Makes this more effective by detecting simple cycles.
    """
    history: list[Move]
    frequencies: dict[Move, int]

    def play(self) -> Move:
        if len(self.history) < 3:
            return random.choice(MOVES)

        if (cycle_length := self._suspect_cycle_of_length(5)) is not None:
            predicted = self.history[-cycle_length]
            return predicted.loses_to()

        total = len(self.history)

        probs = {
            Move.ROCK: self.frequencies[Move.ROCK] / total,
            Move.PAPER: self.frequencies[Move.PAPER] / total,
            Move.SCISSORS: self.frequencies[Move.SCISSORS] / total,
        }

        inverted = {
            Move.ROCK: probs[Move.SCISSORS],
            Move.PAPER: probs[Move.ROCK],
            Move.SCISSORS: probs[Move.PAPER],
        }

        r = random.random()
        cumulative = 0.0
        for move in Move:
            cumulative += inverted[move]
            if r <= cumulative:
                return move

        # Fallback (floating point safety)
        return Move.ROCK

    def observe(self, moves: list[Move]):
        self.history = moves
        freqs = defaultdict(int)
        for m in self.history:
            freqs[m] += 1

        self.frequencies = freqs

    @classmethod
    def with_opponent_history(cls, history: list[Move]) -> 'Hero':
        instance = cls([], {})
        instance.observe(history)
        return instance

    def _suspect_cycle_of_length(self, max_length: int=5) -> Optional[list[Move]]:
        n = len(self.history)

        for k in range(1, min(max_length, n // 2) + 1):
            matches = True

            for i in range(k, n):
                if self.history[i] != self.history[i - k]:
                    matches = False
                    break

            if matches:
                return k

        return None
