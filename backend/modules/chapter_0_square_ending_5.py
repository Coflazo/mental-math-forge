import random


def generate_question():
    n = random.choice(range(15, 100, 10))
    first_digit = n // 10
    prefix = first_digit * (first_digit + 1)
    answer = n * n

    assert n in {15, 25, 35, 45, 55, 65, 75, 85, 95}
    assert answer == n * n
    return {
        "prompt": f"{n}²",
        "operands": [n],
        "answer": answer,
        "explanation": (
            f"{first_digit} × {first_digit + 1} = {prefix}. "
            f"Attach 25. Answer: {answer}."
        ),
    }
