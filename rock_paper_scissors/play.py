from rock_paper_scissors.move import Move
from rock_paper_scissors.player import Hero
import json
import random
import sys


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        print(random.choice(list(Move)))
        return

    history_strings = data.get("history", [])
    history = []
    for move_str in history_strings:
        try:
            history.append(Move(move_str))
        except ValueError:
            continue

    hero = Hero.with_opponent_history(history)
    move = hero.play()
    print(move.value)

if __name__ == "__main__":
    main()
