# UI Requirements

## Navigation

Desktop uses a left sidebar. Mobile uses a compact horizontal nav at the top.

Routes:

- `#/dashboard`
- `#/chapters`
- `#/chapter/chapter_0`
- `#/chapter/chapter_1`
- `#/practice/{chapter_id}/{module_id}`
- `#/profile`
- `#/sessions`
- `#/mistakes`

## Practice Modes

Practice only:

- Show correct or wrong after submission.

Show method after answer:

- Show user answer, correct answer, and method steps after submission.

Learn mode:

- Show a short hint before answering.
- Show user answer, correct answer, and method steps after submission.

## Session Behavior

A session starts when a practice page opens and ends when the user:

- clicks End Session
- navigates away
- switches module
- returns to dashboard
- closes the tab

## Local-Only Rules

- No login.
- No cloud.
- No analytics.
- No external dependencies.
- Progress stays in `data/mental_math.db`.
