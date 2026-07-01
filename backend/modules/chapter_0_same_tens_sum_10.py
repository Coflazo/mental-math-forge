import random


def generate_question():
    tens = random.randint(1, 9)
    ones_a = random.randint(1, 9)
    ones_b = 10 - ones_a
    number_1 = 10 * tens + ones_a
    number_2 = 10 * tens + ones_b
    prefix = tens * (tens + 1)
    suffix = ones_a * ones_b
    answer = int(f"{prefix}{suffix:02d}")

    assert number_1 // 10 == number_2 // 10
    assert number_1 % 10 + number_2 % 10 == 10
    assert 10 <= number_1 <= 99
    assert 10 <= number_2 <= 99
    assert answer == number_1 * number_2
    return {
        "prompt": f"{number_1} × {number_2}",
        "operands": [number_1, number_2],
        "answer": answer,
        "explanation": (
            f"{tens} × {tens + 1} = {prefix}. "
            f"{ones_a} × {ones_b} = {suffix:02d}. "
            f"Attach the two-digit ending: {answer}."
        ),
    }
