import random

from .chapter_1_utils import build_question, complement_to_100

MODULE_ID = "chapter_1_complements_to_100"


def generate_question():
    n = random.randint(1, 99)
    display = f"{n:02d}" if n < 10 and random.random() < 0.7 else str(n)
    answer = complement_to_100(n)

    if n % 10 == 0:
        steps = [
            f"{n} is {answer} away from 100.",
            f"{n} + {answer} = 100.",
        ]
    else:
        tens_digit = n // 10
        ones_digit = n % 10
        comp_tens = 9 - tens_digit
        comp_ones = 10 - ones_digit
        steps = [
            f"To find the complement of {display}, look for the distance to 100.",
            f"{tens_digit} needs {comp_tens} to reach 9.",
            f"{ones_digit} needs {comp_ones} to reach 10.",
            f"Complement: {answer}.",
        ]

    return build_question(
        MODULE_ID,
        f"Complement of {display}?",
        [n],
        answer,
        "complement_to_100",
        steps,
        "easy" if n >= 10 else "medium",
    )
