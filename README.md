# Mental Math Forge

A free, local-first mental arithmetic practice app for training left-to-right calculation, complements, rounding, and quick mental math drills.

Mental Math Forge runs entirely on your machine. It uses a small Python standard-library HTTP server, browser-native HTML/CSS/JavaScript, and SQLite through Python's built-in `sqlite3` module.

## Chapters

- Chapter 0: Quick Tricks
- Chapter 1: A Little Give and Take

## Current Modules

Chapter 0 includes:

- Multiply by 11
- Squares ending in 5
- Same tens, ones sum to 10
- Big subtraction

Chapter 1 includes:

- Two-digit addition
- Three-digit addition
- Addition by rounding
- Three-digit plus four-digit addition
- Two-digit subtraction, no borrowing
- Two-digit subtraction, rounding up
- Three-digit subtraction, no borrowing
- Complements to 100
- Three-digit subtraction with complements
- Four-digit minus three-digit with complements

## Run Locally

```bash
python3 run.py
```

Then open:

```txt
http://127.0.0.1:8000
```

The server binds to `127.0.0.1` and is intended for local practice only.

## Data

Progress is saved locally in:

```txt
data/mental_math.db
```

The app tracks:

- profile for Cagan
- chapters and modules
- practice sessions
- generated questions
- answer attempts
- session accuracy
- average answer time
- best streaks
- mistake review
- method-specific Chapter 1 stats

## Independence Note

This project is an independent educational practice tool. It does not reproduce book text, scanned pages, or long explanations and is not affiliated with the authors or publisher of any referenced mental math book. It generates original arithmetic drills inspired by common mental math techniques.

## Constraints

This project intentionally uses:

- Python standard library only
- HTML
- CSS
- vanilla JavaScript
- SQLite via Python `sqlite3`

It intentionally avoids:

- Flask
- FastAPI
- React
- Tailwind
- npm
- cloud services
- external analytics
