import random

from .chapter_1_utils import build_question, split_hundreds_tens_ones

MODULE_ID = "chapter_1_three_digit_addition"


def generate_question():
    a = random.randint(100, 999)
    b = random.randint(100, 999)
    hundreds, tens, ones = split_hundreds_tens_ones(b)
    first = a + hundreds
    second = first + tens
    answer = a + b
    difficulty = "hard" if answer >= 1000 else "medium"
    steps = [
        f"Break {b} into {hundreds} + {tens} + {ones}.",
        f"{a} + {hundreds} = {first}.",
        f"{first} + {tens} = {second}.",
        f"{second} + {ones} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} + {b}",
        [a, b],
        answer,
        "left_to_right_add_hundreds_tens_ones",
        steps,
        difficulty,
    )
