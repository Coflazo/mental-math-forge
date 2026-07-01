import uuid

from .. import db
from ..errors import ApiError
from ..modules import (
    chapter_0_big_subtraction,
    chapter_0_multiply_by_11,
    chapter_0_same_tens_sum_10,
    chapter_0_square_ending_5,
    chapter_1_addition_rounding,
    chapter_1_complements_to_100,
    chapter_1_four_digit_minus_three_digit_complements,
    chapter_1_three_digit_addition,
    chapter_1_three_digit_subtraction_complements,
    chapter_1_three_digit_subtraction_no_borrow,
    chapter_1_three_to_four_digit_addition,
    chapter_1_two_digit_addition,
    chapter_1_two_digit_subtraction_no_borrow,
    chapter_1_two_digit_subtraction_rounding,
)
from ..validators import validate_chapter_module

GENERATORS = {
    "multiply_by_11": chapter_0_multiply_by_11.generate_question,
    "square_ending_5": chapter_0_square_ending_5.generate_question,
    "same_tens_sum_10": chapter_0_same_tens_sum_10.generate_question,
    "big_subtraction": chapter_0_big_subtraction.generate_question,
    "chapter_1_two_digit_addition": chapter_1_two_digit_addition.generate_question,
    "chapter_1_three_digit_addition": chapter_1_three_digit_addition.generate_question,
    "chapter_1_addition_rounding": chapter_1_addition_rounding.generate_question,
    "chapter_1_three_to_four_digit_addition": chapter_1_three_to_four_digit_addition.generate_question,
    "chapter_1_two_digit_subtraction_no_borrow": chapter_1_two_digit_subtraction_no_borrow.generate_question,
    "chapter_1_two_digit_subtraction_rounding": chapter_1_two_digit_subtraction_rounding.generate_question,
    "chapter_1_three_digit_subtraction_no_borrow": chapter_1_three_digit_subtraction_no_borrow.generate_question,
    "chapter_1_complements_to_100": chapter_1_complements_to_100.generate_question,
    "chapter_1_three_digit_subtraction_complements": chapter_1_three_digit_subtraction_complements.generate_question,
    "chapter_1_four_digit_minus_three_digit_complements": chapter_1_four_digit_minus_three_digit_complements.generate_question,
}


def create_question(payload):
    session_id = payload.get("session_id")
    chapter_id = payload.get("chapter_id")
    module_id = payload.get("module_id")
    validate_chapter_module(chapter_id, module_id)

    if not session_id:
        raise ApiError(400, "Missing session_id.")

    generator = GENERATORS.get(module_id)
    if generator is None:
        raise ApiError(404, "No generator found for module.")

    with db.connect() as conn:
        session = conn.execute(
            """
            SELECT id, ended_at
            FROM sessions
            WHERE id = ? AND chapter_id = ? AND module_id = ?
            """,
            (session_id, chapter_id, module_id),
        ).fetchone()
        if session is None:
            raise ApiError(404, "Session not found.")
        if session["ended_at"] is not None:
            raise ApiError(409, "Session has already ended.")

        generated = generator()
        method_id = generated.get("method_id", module_id)
        difficulty_level = generated.get("difficulty_level", "chapter_0_base")
        steps = generated.get("steps", [generated["explanation"]])
        question_id = str(uuid.uuid4())
        generated_at = db.now_iso()
        conn.execute(
            """
            INSERT INTO questions (
                id, session_id, chapter_id, module_id, prompt, operands_json,
                correct_answer, explanation, method_id, difficulty_level,
                steps_json, generated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                question_id,
                session_id,
                chapter_id,
                module_id,
                generated["prompt"],
                db.dumps_operands(generated["operands"]),
                generated["answer"],
                generated["explanation"],
                method_id,
                difficulty_level,
                db.dumps_json(steps),
                generated_at,
            ),
        )

    return {
        "question_id": question_id,
        "prompt": generated["prompt"],
        "chapter_id": chapter_id,
        "module_id": module_id,
        "method_id": method_id,
        "difficulty_level": difficulty_level,
        "started_at": generated_at,
    }
