import random


def _nearest_hundred(value):
    return ((value + 50) // 100) * 100


def generate_question():
    while True:
        a = random.randint(1000, 9999)
        b = random.randint(301, 899)
        if b % 100 == 0:
            continue
        answer = a - b
        if answer >= 100:
            break

    rounded = _nearest_hundred(b)
    adjustment = rounded - b
    if adjustment >= 0:
        adjustment_text = f"add back {adjustment}"
        mental_answer = a - rounded + adjustment
    else:
        adjustment_text = f"subtract {abs(adjustment)} more"
        mental_answer = a - rounded - abs(adjustment)

    assert 1000 <= a <= 9999
    assert 100 <= b <= 999
    assert answer > 0
    assert answer == mental_answer
    return {
        "prompt": f"{a} − {b}",
        "operands": [a, b],
        "answer": answer,
        "explanation": (
            f"Round {b} to {rounded}. Compute {a} − {rounded} = {a - rounded}, "
            f"then {adjustment_text}. Answer: {answer}."
        ),
    }
