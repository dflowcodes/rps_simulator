from dataclasses import dataclass
import time
from rock_paper_scissors.player import OneMove, Biased, TrulyRandom, Cycle, Reactive, Markov, Hero
from rock_paper_scissors.move import Move


@dataclass(slots=True)
class Results:
    wins: int
    losses: int
    ties: int

    @property
    def successes(self) -> float:
        return (self.wins + self.ties) / (self.wins + self.ties + self.losses)


def result(hero_move, opp_move):
    if hero_move == opp_move:
        return "tie"
    if hero_move.beats() == opp_move:
        return "win"
    return "loss"


def simulate():
    players = [
        # OneMove(Move.ROCK),
        # TrulyRandom(list(Move)),
        # TrulyRandom([Move.ROCK, Move.SCISSORS]),
        # Cycle([Move.ROCK, Move.PAPER, Move.SCISSORS], 2),
        # Cycle([Move.ROCK, Move.PAPER], 1),
        # Cycle([Move.PAPER, Move.ROCK, Move.ROCK, Move.PAPER], 1),
        # Cycle([Move.SCISSORS, Move.ROCK, Move.PAPER, Move.SCISSORS, Move.ROCK], 0),
        # Biased.from_weights(0.12, 0.43, 0.45),
        # Biased.from_weights(0.24, 0.39, 0.37),
        # Reactive(list(Move), None),
        # Markov.with_laplace_smoothing(),
        Hero.with_opponent_history([]),
    ]

    total = Results(wins=0, losses=0, ties=0)
    wins_per_player = {}
    slow_hero_inits = 0

    for idx, opponent in enumerate(players):
        history = []  # opponent move history (max 10)
        hero_history = []
        wins = 0
        losses = 0
        ties = 0

        for _ in range(100000):
            start = time.perf_counter()
            hero = Hero.with_opponent_history(history)
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            if elapsed_ms > 100.0:
                slow_hero_inits += 1
                print(
                    f"Slow Hero initialization: {elapsed_ms:.3f} ms "
                    f"(opponent index={idx}, history_len={len(history)})"
                )
            hero_move = hero.play()

            opp_move = opponent.play()

            outcome = result(hero_move, opp_move)

            if outcome == "win":
                wins += 1
                total.wins += 1
            elif outcome == "loss":
                losses += 1
                total.losses += 1
            else:
                ties += 1
                total.ties += 1
            hero_history.append(hero_move)
            if isinstance(opponent, Hero):
                opponent.observe(hero_history[-10:])
            else:
                opponent.observe(hero_history)

            history.append(opp_move)
            if len(history) > 10:
                history.pop(0)

        wins_per_player[idx] = Results(wins=wins, losses=losses, ties=ties)

    total_games = total.wins + total.losses + total.ties
    overall = (total.wins + total.ties) / total_games if total_games else 0.0

    print("Overall Win+Tie %:", round(overall, 3))
    print("Per Player:", wins_per_player)
    print("Slow Hero initializations (>100ms):", slow_hero_inits)


if __name__ == "__main__":
    simulate()