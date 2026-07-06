"""
CheckMate v1.4.1 — Self-contained launcher
Bundles Flask app, opens browser automatically.
"""
import sys, os, threading, webbrowser, time

# When running as a PyInstaller bundle, _MEIPASS is the temp extraction dir
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
    BUNDLE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    BUNDLE_DIR = BASE_DIR

# Point Flask to the bundled templates/static
os.environ['CHECKMATE_BASE'] = BASE_DIR
os.environ['CHECKMATE_BUNDLE'] = BUNDLE_DIR

# Import and run the app
sys.path.insert(0, BUNDLE_DIR)
import app as checkmate_app

if __name__ == '__main__':
    checkmate_app.init_db()
    print(f"\n  CheckMate v1.4.1")
    print(f"  Running at  →  http://localhost:5000")
    print(f"  Database    →  {checkmate_app.DB_PATH}")
    print(f"  Press Ctrl+C to stop\n")
    threading.Timer(1.2, lambda: webbrowser.open("http://localhost:5000")).start()
    checkmate_app.app.run(debug=False, port=5000, use_reloader=False)
