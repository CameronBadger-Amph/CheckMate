# Building CheckMate.exe for Windows

The `CheckMate` binary in this package runs on **Linux**.  
To build a Windows `.exe`, follow these steps on a Windows machine:

## Requirements
- Python 3.10 or later: https://www.python.org/downloads/
  - ✅ Check "Add Python to PATH" during install

## Steps

1. Copy the entire `CheckMate/` folder to your Windows machine
2. Open Command Prompt (`Win+R` → type `cmd` → Enter)
3. Navigate to the CheckMate folder:
   ```
   cd C:\path\to\CheckMate
   ```
4. Run the build script:
   ```
   BUILD_WINDOWS_EXE.bat
   ```
5. When done, find `CheckMate.exe` inside `dist_windows\`

## What you get
- A single `CheckMate.exe` file (~20 MB)
- Double-click to run — no Python, no Flask, no dependencies needed
- A terminal window opens showing the URL (`http://localhost:5000`)
- Browser opens automatically

## Notes
- The database (`checkmate.db`) is created **next to the .exe** on first run
- To move the app, move both `CheckMate.exe` and `checkmate.db` together
- The `.exe` bundles Python 3, Flask, Werkzeug, Jinja2, and SQLite
