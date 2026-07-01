def split_tens_ones(n):
    return (n // 10) * 10, n % 10


def split_hundreds_tens_ones(n):
    hundreds = (n // 100) * 100
    tens = ((n % 100) // 10) * 10
    ones = n % 10
    return hundreds, tens, ones


def next_multiple_of_10(n):
    return ((n + 9) // 10) * 10


def next_multiple_of_100(n):
    return ((n + 99) // 100) * 100


def next_multiple_of_1000(n):
    return ((n + 999) // 1000) * 1000


def complement_to_100(n):
    return 100 - n


def complement_to_next_hundred(n):
    return next_multiple_of_100(n) - n


def build_question(module_id, prompt, operands, answer, method_id, steps, difficulty_level):
    return {
        "chapter_id": "chapter_1",
        "module_id": module_id,
        "prompt": prompt,
        "operands": operands,
        "answer": answer,
        "method_id": method_id,
        "steps": steps,
        "difficulty_level": difficulty_level,
        "explanation": " ".join([*steps, f"Answer: {answer}."]),
    }
