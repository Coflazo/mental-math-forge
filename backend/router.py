from urllib.parse import urlparse

from .errors import ApiError
from .services import answer_service, question_service, session_service, stats_service


def dispatch(method, raw_path, payload=None):
    path = urlparse(raw_path).path
    payload = payload or {}

    if method == "GET" and path == "/api/profile":
        return stats_service.get_profile()
    if method == "GET" and path == "/api/chapters":
        return stats_service.get_chapters()
    if method == "GET" and path.startswith("/api/chapters/") and path.endswith("/modules"):
        chapter_id = path.split("/")[3]
        return stats_service.get_modules(chapter_id)

    if method == "POST" and path == "/api/session/start":
        return session_service.start_session(payload)
    if method == "POST" and path == "/api/question/new":
        return question_service.create_question(payload)
    if method == "POST" and path == "/api/answer/check":
        return answer_service.check_answer(payload)
    if method == "POST" and path == "/api/session/end":
        return session_service.end_session(payload)

    if method == "GET" and path == "/api/stats/overview":
        return stats_service.get_overview()
    if method == "GET" and path.startswith("/api/stats/chapter/"):
        chapter_id = path.rsplit("/", 1)[-1]
        return stats_service.get_chapter_stats(chapter_id)
    if method == "GET" and path.startswith("/api/stats/module/"):
        module_id = path.rsplit("/", 1)[-1]
        data = stats_service.get_module_stats(module_id)
        if data is None:
            raise ApiError(404, "Module not found.")
        return data
    if method == "GET" and path == "/api/sessions":
        return stats_service.get_sessions()
    if method == "GET" and path.startswith("/api/sessions/"):
        session_id = path.rsplit("/", 1)[-1]
        data = stats_service.get_session_detail(session_id)
        if data is None:
            raise ApiError(404, "Session not found.")
        return data
    if method == "GET" and path == "/api/mistakes":
        return stats_service.get_mistakes()

    raise ApiError(404, "Endpoint not found.")
