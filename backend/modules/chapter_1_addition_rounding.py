import random

from .chapter_1_utils import build_question, next_multiple_of_10, next_multiple_of_100, next_multiple_of_1000

MODULE_ID = "chapter_1_addition_rounding"


def _round_target(n):
    if n >= 995:
        return next_multiple_of_1000(n)
    if n >= 95:
        return next_multiple_of_100(n)
    return next_multiple_of_10(n)


def generate_question():
    a = random.randint(100, 9999)
    base = random.choice([20, 30, 40, 50, 60, 70, 80, 90, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 2000, 3000])
    adjustment = random.randint(1, 5)
    b = base - adjustment
    if b < 10:
        b = 19
    target = _round_target(b)
    extra = target - b
    rounded_sum = a + target
    answer = a + b
    difficulty = "hard" if target >= 1000 or a + b >= 10000 else "medium"
    steps = [
        f"{b} is close to {target}.",
        f"{a} + {target} = {rounded_sum}.",
        f"You added {extra} too much.",
        f"{rounded_sum} − {extra} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} + {b}",
        [a, b],
        answer,
        "add_round_number_then_subtract_extra",
        steps,
        difficulty,
    )
