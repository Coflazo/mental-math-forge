import random

from .chapter_1_utils import build_question, split_tens_ones

MODULE_ID = "chapter_1_two_digit_addition"


def _has_ones_carry(a, b):
    return (a % 10) + (b % 10) >= 10


def generate_question():
    difficulty = random.choice(["easy", "medium", "hard"])
    while True:
        a = random.randint(10, 99)
        b = random.randint(10, 99)
        total = a + b
        carries = _has_ones_carry(a, b)
        if difficulty == "easy" and not carries and total < 100:
            break
        if difficulty == "medium" and carries and total < 100:
            break
        if difficulty == "hard" and total >= 100:
            break

    tens, ones = split_tens_ones(b)
    first = a + tens
    answer = a + b
    steps = [
        f"Break {b} into {tens} + {ones}.",
        f"{a} + {tens} = {first}.",
        f"{first} + {ones} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} + {b}",
        [a, b],
        answer,
        "left_to_right_add_tens_then_ones",
        steps,
        difficulty,
    )
