import random

from .chapter_1_utils import build_question, split_hundreds_tens_ones

MODULE_ID = "chapter_1_three_digit_subtraction_no_borrow"


def generate_question():
    hundreds_a = random.randint(2, 9)
    tens_a = random.randint(1, 9)
    ones_a = random.randint(1, 9)
    hundreds_b = random.randint(1, hundreds_a - 1)
    tens_b = random.randint(0, tens_a)
    ones_b = random.randint(0, ones_a)

    a = hundreds_a * 100 + tens_a * 10 + ones_a
    b = hundreds_b * 100 + tens_b * 10 + ones_b
    hundreds, tens, ones = split_hundreds_tens_ones(b)
    first = a - hundreds
    second = first - tens
    answer = a - b
    steps = [
        f"Break {b} into {hundreds} + {tens} + {ones}.",
        f"{a} − {hundreds} = {first}.",
        f"{first} − {tens} = {second}.",
        f"{second} − {ones} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} − {b}",
        [a, b],
        answer,
        "left_to_right_subtract_hundreds_tens_ones",
        steps,
        "medium",
    )
