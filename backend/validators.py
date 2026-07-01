from .errors import ApiError
from .models import MODULES

MODULE_IDS = {module["id"] for module in MODULES}
CHAPTER_IDS = {module["chapter_id"] for module in MODULES}


def require_fields(payload, fields):
    missing = [field for field in fields if field not in payload]
    if missing:
        raise ApiError(400, f"Missing required field: {', '.join(missing)}")


def validate_chapter_module(chapter_id, module_id):
    if chapter_id not in CHAPTER_IDS:
        raise ApiError(404, "Unknown chapter.")
    if module_id not in MODULE_IDS:
        raise ApiError(404, "Unknown module.")
    for module in MODULES:
        if module["id"] == module_id and module["chapter_id"] == chapter_id:
            return
    raise ApiError(400, "Module does not belong to chapter.")


def parse_user_answer(value):
    if value is None:
        raise ApiError(400, "Please enter a number.")

    text = str(value).strip()
    if not text or "," in text:
        raise ApiError(400, "Please enter a number.")

    try:
        if "." in text:
            numeric = float(text)
            if not numeric.is_integer():
                raise ValueError
            answer = int(numeric)
        else:
            answer = int(text)
    except ValueError as exc:
        raise ApiError(400, "Please enter a number.") from exc

    if answer < 0:
        raise ApiError(400, "Please enter a positive number.")
    return answer


def parse_time_ms(value):
    try:
        time_ms = int(value)
    except (TypeError, ValueError) as exc:
        raise ApiError(400, "Invalid answer time.") from exc
    return max(0, time_ms)
