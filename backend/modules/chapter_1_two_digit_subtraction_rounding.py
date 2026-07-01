import random

from .chapter_1_utils import build_question, next_multiple_of_10

MODULE_ID = "chapter_1_two_digit_subtraction_rounding"


def generate_question():
    while True:
        a = random.randint(20, 99)
        b = random.randint(10, min(89, a - 1))
        if b % 10 > a % 10:
            break

    rounded = next_multiple_of_10(b)
    adjustment = rounded - b
    rounded_result = a - rounded
    answer = a - b
    steps = [
        f"{b} rounds up to {rounded}.",
        f"{a} − {rounded} = {rounded_result}.",
        f"You subtracted {adjustment} too much.",
        f"{rounded_result} + {adjustment} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} − {b}",
        [a, b],
        answer,
        "subtract_round_number_then_add_back",
        steps,
        "medium",
    )
