import random

from .chapter_1_utils import build_question, split_tens_ones

MODULE_ID = "chapter_1_two_digit_subtraction_no_borrow"


def generate_question():
    while True:
        a = random.randint(20, 99)
        b = random.randint(10, min(89, a - 1))
        if b % 10 <= a % 10:
            break

    tens, ones = split_tens_ones(b)
    first = a - tens
    answer = a - b
    steps = [
        f"Break {b} into {tens} + {ones}.",
        f"{a} − {tens} = {first}.",
        f"{first} − {ones} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} − {b}",
        [a, b],
        answer,
        "left_to_right_subtract_tens_then_ones",
        steps,
        "easy",
    )
