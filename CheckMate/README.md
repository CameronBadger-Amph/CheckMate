# CheckMate — Equipment Reservation Tracker
Version 2  ·  2026-06-15

---

## Setup (one time)

```
pip install flask
```

## Run

```
python app.py
```

Browser opens automatically at http://localhost:5000

---

## File layout

```
CheckMate/
├── app.py                 ← Flask backend + all API routes
├── checkmate.db           ← SQLite database (auto-created on first run)
├── requirements.txt       ← Python dependencies
├── design_tokens.md       ← Full visual language reference
├── README.md              ← This file
├── templates/
│   └── index.html         ← Full web UI
└── static/
    └── favicon.svg        ← Rook chess piece favicon
```

All files stay in this folder.
Database path: same directory as app.py (checkmate.db)

---

## Color system

| Color   | Hex     | Meaning                              |
|---------|---------|--------------------------------------|
| Teal    | #437C90 | Accent, focus, info, histogram peak  |
| Red     | #A24936 | Active / checked out / unavailable   |
| Yellow  | #E1CE7A | Warnings / overdue / caution         |
| Green   | #6DA34D | Available / returned / confirmed     |
| Hatch   | grey diagonal | Broken / missing / OOS        |

---

## Backup

Copy `checkmate.db` to back up all data.
