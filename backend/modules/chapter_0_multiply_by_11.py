import random


def generate_question():
    a = random.randint(10, 99)
    answer = a * 11
    tens, ones = divmod(a, 10)
    middle_sum = tens + ones

    if middle_sum < 10:
        explanation = (
            f"{tens} + {ones} = {middle_sum}. "
            f"Place {middle_sum} between {tens} and {ones}. Answer: {answer}."
        )
    else:
        carry, middle = divmod(middle_sum, 10)
        explanation = (
            f"{tens} + {ones} = {middle_sum}. "
            f"Put {middle} between {tens} and {ones}, carry {carry} into {tens}. "
            f"Answer: {answer}."
        )

    assert 10 <= a <= 99
    assert answer == a * 11
    return {
        "prompt": f"{a} × 11",
        "operands": [a, 11],
        "answer": answer,
        "explanation": explanation,
    }
