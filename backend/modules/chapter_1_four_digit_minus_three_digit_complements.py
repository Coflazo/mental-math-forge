import random

from .chapter_1_utils import build_question, complement_to_next_hundred, next_multiple_of_100

MODULE_ID = "chapter_1_four_digit_minus_three_digit_complements"


def generate_question():
    while True:
        a = random.randint(1000, 9999)
        b = random.randint(101, 999)
        if b % 100 == 0:
            continue
        rounded = next_multiple_of_100(b)
        if a > rounded:
            break

    complement = complement_to_next_hundred(b)
    rounded_result = a - rounded
    answer = a - b
    steps = [
        f"{b} rounds up to {rounded}.",
        f"{a} − {rounded} = {rounded_result}.",
        f"{b} is {complement} away from {rounded}.",
        f"{rounded_result} + {complement} = {answer}.",
    ]
    return build_question(
        MODULE_ID,
        f"{a} − {b}",
        [a, b],
        answer,
        "four_digit_minus_three_digit_complement",
        steps,
        "hard",
    )
