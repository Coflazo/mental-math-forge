import random

from .chapter_1_utils import build_question

MODULE_ID = "chapter_1_three_to_four_digit_addition"


def generate_question():
    a = random.randint(10, 99) * 10
    if random.random() < 0.7:
        a = random.randint(10, 99) * 100
    b = random.randint(10, 999)
    if random.random() < 0.35:
        b = random.randint(1, 99) * 10

    if a < 1000:
        a += random.randint(10, 80) * 100

    hundreds = (b // 100) * 100
    rest = b - hundreds
    after_hundreds = a + hundreds
    answer = a + b

    if hundreds:
        steps = [
            f"Break {b} into {hundreds} + {rest}.",
            f"{a} + {hundreds} = {after_hundreds}.",
            f"{after_hundreds} + {rest} = {answer}.",
        ]
    else:
        tens = (b // 10) * 10
        ones = b % 10
        first = a + tens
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
        "left_to_right_larger_addition",
        steps,
        "medium",
    )
