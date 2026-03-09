from enum import Enum

class Move(str, Enum):
    ROCK = "rock"
    PAPER = "paper"
    SCISSORS = "scissors"

    def beats(self):
        if self is Move.ROCK:
            return Move.SCISSORS
        if self is Move.PAPER:
            return Move.ROCK
        return Move.PAPER

    def loses_to(self):
        if self is Move.ROCK:
            return Move.PAPER
        if self is Move.PAPER:
            return Move.SCISSORS
        return Move.ROCK

MOVES = list(Move)
