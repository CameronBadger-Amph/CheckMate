"""
CheckMate — Equipment Reservation Tracker
==========================================
Database and all files stored at:
  J:/WRKGROUP/Mechanical Integrity/Cameron Badger/2026 Equipment Reservation/Version 2 (6-15-2026)/CheckMate/

Run:
    pip install flask
    python app.py

Opens automatically at http://localhost:5000
"""

import os, sqlite3, json, webbrowser, threading, time
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, render_template, g

# ── Paths — works both as script and as PyInstaller bundle ─────────────
import sys
if getattr(sys, 'frozen', False):
    # Running as PyInstaller bundle
    # DB next to the .exe; templates/static from the bundle
    HERE       = os.path.dirname(sys.executable)
    BUNDLE_DIR = sys._MEIPASS
else:
    HERE       = os.path.dirname(os.path.abspath(__file__))
    BUNDLE_DIR = HERE

DB_PATH = os.path.join(HERE, "checkmate.db")

app = Flask(__name__,
            template_folder=os.path.join(BUNDLE_DIR, "templates"),
            static_folder=os.path.join(BUNDLE_DIR, "static"))

# ── DB helpers ─────────────────────────────────────────────────────────
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS equipment (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        eq_id       TEXT    UNIQUE NOT NULL,
        name        TEXT    NOT NULL,
        type        TEXT    NOT NULL DEFAULT '',
        description TEXT    NOT NULL DEFAULT '',
        status      TEXT    NOT NULL DEFAULT 'available'
        -- status: available | checked_out | broken | missing
    );

    CREATE TABLE IF NOT EXISTS checkouts (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        log_id        TEXT    UNIQUE NOT NULL,
        equipment_id  INTEGER NOT NULL REFERENCES equipment(id),
        operator_name TEXT    NOT NULL,
        email         TEXT    NOT NULL DEFAULT '',
        checkout_time TEXT    NOT NULL,
        checkin_time  TEXT    NOT NULL,
        actual_return TEXT    NOT NULL DEFAULT '',
        is_recurring  INTEGER NOT NULL DEFAULT 0,
        recur_pattern TEXT    NOT NULL DEFAULT '',
        recur_until   TEXT    NOT NULL DEFAULT '',
        notes         TEXT    NOT NULL DEFAULT '',
        status        TEXT    NOT NULL DEFAULT 'active'
        -- status: active | returned | cancelled
    );
    """)
    conn.commit()

    # Seed equipment if empty
    if conn.execute("SELECT COUNT(*) FROM equipment").fetchone()[0] == 0:
        items = [
            ("00001", "Projector A",       "AV",        "Epson 4K, HDMI + VGA"),
            ("00002", "Projector B",       "AV",        "Epson 4K, HDMI + VGA"),
            ("00003", "Canon DSLR",        "Camera",    "EOS R50, kit lens"),
            ("00004", "Tripod Stand",      "Camera",    "Manfrotto 72-inch"),
            ("00005", "Conference Webcam", "AV",        "Logitech Brio 4K"),
            ("00006", "MacBook Loaner",    "Computing", "M3 Pro, 16 GB"),
            ("00007", "Whiteboard Kit",    "Office",    "Markers + eraser set"),
            ("00008", "Laser Pointer",     "AV",        "Logitech Spotlight"),
            ("00009", "HDMI Splitter",     "AV",        "4-port, 4K@60Hz"),
            ("00010", "iPad (Kiosk)",      "Computing", "iPad Pro 12.9, case"),
        ]
        conn.executemany(
            "INSERT INTO equipment (eq_id, name, type, description) VALUES (?,?,?,?)",
            items
        )
        conn.execute("UPDATE equipment SET status='broken'  WHERE eq_id='00008'")
        conn.execute("UPDATE equipment SET status='missing' WHERE eq_id='00010'")
        conn.commit()
    conn.close()

# ── Helpers ────────────────────────────────────────────────────────────
def rows_to_list(rows):
    return [dict(r) for r in rows]

def next_eq_id(db):
    row = db.execute("SELECT eq_id FROM equipment ORDER BY eq_id DESC LIMIT 1").fetchone()
    return "00001" if not row else str(int(row["eq_id"]) + 1).zfill(5)

def next_log_id(db):
    row = db.execute("SELECT log_id FROM checkouts ORDER BY log_id DESC LIMIT 1").fetchone()
    if not row:
        return "LOG-0001"
    n = int(row["log_id"].split("-")[1]) + 1
    return f"LOG-{n:04d}"

def snap_15(dt_str):
    """Snap datetime string to nearest 15-min boundary."""
    dt = datetime.fromisoformat(dt_str.replace("T", " "))
    m  = (dt.minute // 15) * 15
    return dt.replace(minute=m, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M")

# ── Pages ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

# ── API: Dashboard ─────────────────────────────────────────────────────
@app.route("/api/dashboard")
def api_dashboard():
    db  = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    total  = db.execute("SELECT COUNT(*) FROM equipment").fetchone()[0]
    oos    = db.execute(
        "SELECT COUNT(*) FROM equipment WHERE status IN ('broken','missing')"
    ).fetchone()[0]

    active = rows_to_list(db.execute("""
        SELECT c.log_id, e.eq_id, e.name, c.operator_name, c.email,
               c.checkout_time, c.checkin_time, c.is_recurring, c.recur_pattern, c.notes
        FROM   checkouts c JOIN equipment e ON c.equipment_id = e.id
        WHERE  c.status = 'active'
          AND  c.checkout_time <= ? AND c.checkin_time >= ?
        ORDER  BY c.checkin_time
    """, (now, now)).fetchall())

    checked_out_ids = {r["eq_id"] for r in active}
    available = total - len(checked_out_ids) - oos

    week_end = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
    upcoming = rows_to_list(db.execute("""
        SELECT c.log_id, e.eq_id, e.name, c.operator_name, c.email,
               c.checkout_time, c.checkin_time, c.is_recurring, c.recur_pattern, c.notes
        FROM   checkouts c JOIN equipment e ON c.equipment_id = e.id
        WHERE  c.status = 'active'
          AND  c.checkout_time > ?
          AND  c.checkout_time <= ?
        ORDER  BY c.checkout_time
    """, (now, week_end)).fetchall())

    return jsonify({
        "stats": {
            "total": total,
            "checked_out": len(checked_out_ids),
            "available":   available,
            "out_of_commission": oos
        },
        "active":   active,
        "upcoming": upcoming
    })

# ── API: Equipment ─────────────────────────────────────────────────────
@app.route("/api/equipment")
def api_equipment_list():
    db = get_db()
    q  = request.args.get("q", "").strip()
    if q:
        rows = db.execute("""
            SELECT * FROM equipment
            WHERE  status != 'retired'
              AND  (name LIKE ? OR type LIKE ? OR description LIKE ?)
            ORDER  BY name
        """, (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
    else:
        rows = db.execute("SELECT * FROM equipment WHERE status != 'retired' ORDER BY name").fetchall()
    return jsonify(rows_to_list(rows))

@app.route("/api/equipment", methods=["POST"])
def api_equipment_add():
    db   = get_db()
    data = request.json
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Name is required"}), 400
    eq_id = next_eq_id(db)
    db.execute(
        "INSERT INTO equipment (eq_id, name, type, description, status) VALUES (?,?,?,?,?)",
        (eq_id, name, data.get("type", ""), data.get("description", ""), "available")
    )
    db.commit()
    return jsonify({"eq_id": eq_id, "message": f"Equipment {eq_id} added"})

@app.route("/api/equipment/<int:eid>", methods=["PUT"])
def api_equipment_update(eid):
    db   = get_db()
    data = request.json
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Name is required"}), 400
    db.execute(
        "UPDATE equipment SET name=?, type=?, description=?, status=? WHERE id=?",
        (name, data.get("type", ""), data.get("description", ""),
         data.get("status", "available"), eid)
    )
    db.commit()
    return jsonify({"message": "Updated"})

@app.route("/api/equipment/available")
def api_equipment_available():
    db  = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows = db.execute("""
        SELECT e.id, e.eq_id, e.name FROM equipment e
        WHERE  e.status = 'available'
          AND  e.status != 'retired'
          AND  e.id NOT IN (
              SELECT equipment_id FROM checkouts
              WHERE  status = 'active'
                AND  checkout_time <= ? AND checkin_time >= ?
          )
        ORDER  BY e.eq_id
    """, (now, now)).fetchall()
    return jsonify(rows_to_list(rows))

# ── API: Checkouts ─────────────────────────────────────────────────────
@app.route("/api/checkouts", methods=["POST"])
def api_checkout_create():
    db   = get_db()
    data = request.json

    for f in ["equipment_id", "operator_name", "email", "checkout_time", "checkin_time"]:
        if not data.get(f):
            return jsonify({"error": f"{f} is required"}), 400

    co_time = snap_15(data["checkout_time"])
    ci_time = snap_15(data["checkin_time"])

    if ci_time <= co_time:
        return jsonify({"error": "Check-in must be after check-out"}), 400

    # Validate business hours (06:00–18:00) for same-day bookings
    co_hour = int(co_time[11:13])
    ci_hour = int(ci_time[11:13])
    if co_time[:10] == ci_time[:10]:
        if co_hour < 6 or ci_hour > 18:
            return jsonify({"error": "Times must be within 06:00–18:00"}), 400

    is_recurring   = bool(data.get("is_recurring"))
    recur_pattern  = data.get("recur_pattern", "")
    recur_until    = data.get("recur_until", "")

    # ── Build list of (co, ci) datetime pairs ─────────────────────────
    co_dt = datetime.strptime(co_time, "%Y-%m-%d %H:%M")
    ci_dt = datetime.strptime(ci_time, "%Y-%m-%d %H:%M")
    duration = ci_dt - co_dt  # preserve duration across recurrences

    slots = [(co_dt, ci_dt)]  # always at least the base slot

    if is_recurring and recur_until:
        try:
            until_dt = datetime.strptime(recur_until, "%Y-%m-%d").replace(
                hour=23, minute=59)
        except ValueError:
            return jsonify({"error": "Invalid recur_until date"}), 400

        if until_dt <= co_dt:
            return jsonify({"error": "Repeat until date must be after the check-out date"}), 400

        if recur_pattern == "daily_weekdays":
            step = timedelta(days=1)
        elif recur_pattern == "weekly":
            step = timedelta(weeks=1)
        elif recur_pattern == "biweekly":
            step = timedelta(weeks=2)
        else:
            return jsonify({"error": f"Unknown recurrence pattern: {recur_pattern}"}), 400

        cur = co_dt + step
        while cur <= until_dt:
            # Skip weekends for daily_weekdays
            if recur_pattern == "daily_weekdays" and cur.weekday() >= 5:
                cur += step
                continue
            slots.append((cur, cur + duration))
            cur += step

    # ── Conflict check across ALL instances ───────────────────────────
    all_conflicts = []
    for s_co, s_ci in slots:
        s_co_str = s_co.strftime("%Y-%m-%d %H:%M")
        s_ci_str = s_ci.strftime("%Y-%m-%d %H:%M")
        hits = rows_to_list(db.execute("""
            SELECT c.log_id, c.operator_name, c.checkout_time FROM checkouts c
            WHERE  c.equipment_id = ? AND c.status = 'active'
              AND  c.checkout_time < ? AND c.checkin_time > ?
        """, (data["equipment_id"], s_ci_str, s_co_str)).fetchall())
        all_conflicts.extend(hits)

    # Deduplicate conflicts by log_id
    seen = set()
    unique_conflicts = []
    for c in all_conflicts:
        if c["log_id"] not in seen:
            seen.add(c["log_id"])
            unique_conflicts.append(c)

    if unique_conflicts and not data.get("force"):
        return jsonify({
            "conflict":  True,
            "conflicts": unique_conflicts,
            "message":   f"{len(unique_conflicts)} conflict(s) found across {len(slots)} occurrence(s)"
        }), 409

    # ── Insert all occurrences ─────────────────────────────────────────
    first_log_id = None
    for s_co, s_ci in slots:
        log_id = next_log_id(db)
        if first_log_id is None:
            first_log_id = log_id
        db.execute("""
            INSERT INTO checkouts
              (log_id, equipment_id, operator_name, email,
               checkout_time, checkin_time, is_recurring,
               recur_pattern, recur_until, notes, status)
            VALUES (?,?,?,?,?,?,?,?,?,?,'active')
        """, (log_id, data["equipment_id"], data["operator_name"], data["email"],
              s_co.strftime("%Y-%m-%d %H:%M"),
              s_ci.strftime("%Y-%m-%d %H:%M"),
              1 if is_recurring else 0,
              recur_pattern, recur_until,
              data.get("notes", "")))

    db.execute("UPDATE equipment SET status='checked_out' WHERE id=?",
               (data["equipment_id"],))
    db.commit()

    n = len(slots)
    msg = f"Checkout confirmed — {n} occurrence{'s' if n > 1 else ''} booked" if is_recurring else "Checkout confirmed"
    return jsonify({"log_id": first_log_id, "message": msg, "occurrences": n})

@app.route("/api/checkouts/<string:log_id>/return", methods=["POST"])
def api_return(log_id):
    db  = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    row = db.execute(
        "SELECT equipment_id FROM checkouts WHERE log_id=? AND status='active'",
        (log_id,)
    ).fetchone()
    if not row:
        return jsonify({"error": "Active checkout not found"}), 404
    db.execute(
        "UPDATE checkouts SET status='returned', actual_return=?, checkin_time=? WHERE log_id=?",
        (now, now, log_id)
    )
    # Only set available if no other active checkout exists for this equipment
    other = db.execute("""
        SELECT 1 FROM checkouts
        WHERE  equipment_id=? AND status='active' AND log_id!=?
        LIMIT  1
    """, (row["equipment_id"], log_id)).fetchone()
    if not other:
        db.execute("UPDATE equipment SET status='available' WHERE id=?",
                   (row["equipment_id"],))
    db.commit()
    return jsonify({"message": "Marked as returned"})

# ── API: Availability ──────────────────────────────────────────────────
@app.route("/api/availability")
def api_availability():
    db       = get_db()
    view     = request.args.get("view", "hour")
    date_str = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))
    base     = datetime.strptime(date_str, "%Y-%m-%d")

    if view == "hour":
        # 06:00–18:00 in 15-min increments
        slots = []
        t = base.replace(hour=6, minute=0, second=0)
        end = base.replace(hour=18, minute=0, second=0)
        while t < end:
            nxt = t + timedelta(minutes=15)
            h12 = t.hour % 12 or 12
            ampm = "AM" if t.hour < 12 else "PM"
            label = f"{h12}:{t.minute:02d}"
            slots.append((label,
                          t.strftime("%Y-%m-%d %H:%M"),
                          nxt.strftime("%Y-%m-%d %H:%M")))
            t = nxt
    else:  # day — 7 days, each day is a single avail/out/oos block
        slots = []
        for d in range(7):
            day = base + timedelta(days=d)
            s   = day.replace(hour=6,  minute=0, second=0)
            e   = day.replace(hour=18, minute=0, second=0)
            slots.append((day.strftime("%a %-d"),
                          s.strftime("%Y-%m-%d %H:%M"),
                          e.strftime("%Y-%m-%d %H:%M")))

    equipment = rows_to_list(db.execute(
        "SELECT id, eq_id, name, status FROM equipment WHERE status != 'retired' ORDER BY name"
    ).fetchall())

    result = []
    for eq in equipment:
        row = {"eq_id": eq["eq_id"], "name": eq["name"],
               "base_status": eq["status"], "slots": []}
        for label, slot_s, slot_e in slots:
            if eq["status"] in ("broken", "missing"):
                state = "oos"
            else:
                hit = db.execute("""
                    SELECT 1 FROM checkouts
                    WHERE  equipment_id=? AND status='active'
                      AND  checkout_time < ? AND checkin_time > ?
                    LIMIT  1
                """, (eq["id"], slot_e, slot_s)).fetchone()
                state = "out" if hit else "avail"
            row["slots"].append({"label": label, "state": state})
        result.append(row)

    return jsonify({"slots": [s[0] for s in slots], "rows": result,
                    "view": view, "date": date_str})

# ── API: Utilization ────────────────────────────────────────────────────
@app.route("/api/utilization/<int:eq_id>")
def api_utilization(eq_id):
    """YTD utilization by hour-of-day or day-of-week.
    Utilization = slots where equipment was checked out / total possible slots.
    Working day = 06:00–18:00, 48 quarter-hour slots per day.
    """
    db   = get_db()
    mode = request.args.get("mode", "hour")  # hour | dow

    rows = db.execute("""
        SELECT checkout_time, checkin_time FROM checkouts
        WHERE  equipment_id=? AND status IN ('active','returned')
    """, (eq_id,)).fetchall()

    if mode == "hour":
        # For each 15-min slot in 06:00-18:00, count how many reservations covered it
        slot_counts   = [0] * 48  # 48 × 15-min = 12 hours
        slot_possible = [0] * 48
        # Count weeks since Jan 1 this year as denominator proxy
        now = datetime.now()
        year_start = now.replace(month=1, day=1, hour=0, minute=0, second=0)
        days_ytd = (now - year_start).days + 1
        weeks_ytd = max(days_ytd / 7, 1)
        for i in range(48): slot_possible[i] = int(weeks_ytd * 5)  # weekdays only proxy

        for r in rows:
            try:
                co = datetime.strptime(r["checkout_time"], "%Y-%m-%d %H:%M")
                ci = datetime.strptime(r["checkin_time"],  "%Y-%m-%d %H:%M")
                # Walk 15-min slots within 06:00-18:00
                t = co.replace(minute=(co.minute // 15) * 15, second=0)
                while t < ci:
                    if 6 <= t.hour < 18:
                        idx = (t.hour - 6) * 4 + t.minute // 15
                        if 0 <= idx < 48:
                            slot_counts[idx] += 1
                    t += timedelta(minutes=15)
            except Exception:
                pass

        labels = []
        for i in range(48):
            h = 6 + i // 4
            m = (i % 4) * 15
            h12 = h % 12 or 12
            ampm = "AM" if h < 12 else "PM"
            labels.append(f"{h12}:{m:02d} {ampm}")

        utilization = [round(slot_counts[i] / max(slot_possible[i], 1) * 100, 1) for i in range(48)]
        return jsonify({"labels": labels, "counts": slot_counts,
                        "utilization": utilization, "mode": "hour"})

    else:  # dow
        dow_counts   = [0] * 7
        dow_possible = [0] * 7  # times each weekday has appeared YTD
        now = datetime.now()
        year_start = now.replace(month=1, day=1, hour=0, minute=0)
        d = year_start
        while d <= now:
            dow_possible[d.weekday()] += 1
            d += timedelta(days=1)

        for r in rows:
            try:
                dt = datetime.strptime(r["checkout_time"], "%Y-%m-%d %H:%M")
                dow_counts[dt.weekday()] += 1
            except Exception:
                pass

        labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        utilization = [round(dow_counts[i] / max(dow_possible[i], 1) * 100, 1) for i in range(7)]
        return jsonify({"labels": labels, "counts": dow_counts,
                        "utilization": utilization, "mode": "dow"})

# ── API: Weekly utilization summary ────────────────────────────────────
@app.route("/api/utilization_summary")
def api_utilization_summary():
    """Weekly utilization % for each equipment item.
    = (hours checked out in past 7 days) / (7 × 12 available hours) × 100
    """
    db  = get_db()
    now = datetime.now()
    week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
    now_str  = now.strftime("%Y-%m-%d %H:%M")
    total_slots = 7 * 48  # 7 days × 48 quarter-hour slots

    equip = rows_to_list(db.execute(
        "SELECT id, eq_id, name FROM equipment ORDER BY name"
    ).fetchall())

    result = []
    for eq in equip:
        rows = db.execute("""
            SELECT checkout_time, checkin_time FROM checkouts
            WHERE  equipment_id=? AND status IN ('active','returned')
              AND  checkin_time >= ? AND checkout_time <= ?
        """, (eq["id"], week_ago, now_str)).fetchall()

        occupied = 0
        for r in rows:
            try:
                co = datetime.strptime(max(r["checkout_time"], week_ago), "%Y-%m-%d %H:%M")
                ci = datetime.strptime(min(r["checkin_time"],  now_str),  "%Y-%m-%d %H:%M")
                t = co.replace(minute=(co.minute // 15) * 15, second=0)
                while t < ci:
                    if 6 <= t.hour < 18:
                        occupied += 1
                    t += timedelta(minutes=15)
            except Exception:
                pass

        pct = round(occupied / total_slots * 100, 1)
        result.append({"eq_id": eq["eq_id"], "name": eq["name"], "utilization_pct": pct, "slots": occupied})

    return jsonify(result)

@app.route("/api/histogram/<int:eq_id>")
def api_histogram(eq_id):
    db   = get_db()
    mode = request.args.get("mode", "dow")  # dow | hour | month

    rows = db.execute("""
        SELECT checkout_time, checkin_time FROM checkouts
        WHERE  equipment_id=? AND status IN ('active','returned')
    """, (eq_id,)).fetchall()

    if mode == "dow":
        counts = [0]*7
        labels = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
        for r in rows:
            try:
                dt = datetime.strptime(r["checkout_time"], "%Y-%m-%d %H:%M")
                counts[dt.weekday()] += 1
            except Exception:
                pass
    elif mode == "hour":
        counts = [0]*13   # 06–18
        labels = [f"{h:02d}:00" for h in range(6, 19)]
        for r in rows:
            try:
                dt = datetime.strptime(r["checkout_time"], "%Y-%m-%d %H:%M")
                if 6 <= dt.hour <= 18:
                    counts[dt.hour - 6] += 1
            except Exception:
                pass
    else:  # month
        counts = [0]*12
        labels = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"]
        for r in rows:
            try:
                dt = datetime.strptime(r["checkout_time"], "%Y-%m-%d %H:%M")
                counts[dt.month - 1] += 1
            except Exception:
                pass

    return jsonify({"labels": labels, "counts": counts})

# ── API: Log ───────────────────────────────────────────────────────────
@app.route("/api/log")
def api_log():
    db    = get_db()
    q     = request.args.get("q", "").strip()
    eq_f  = request.args.get("equipment", "").strip()
    stat_f = request.args.get("status", "").strip()
    limit = min(int(request.args.get("limit", 500)), 2000)

    filters = ["1=1"]
    params  = []
    if q:
        filters.append(
            "(c.operator_name LIKE ? OR e.name LIKE ? OR c.email LIKE ? OR c.log_id LIKE ?)"
        )
        params += [f"%{q}%"] * 4
    if eq_f:
        filters.append("e.eq_id=?")
        params.append(eq_f)
    if stat_f:
        filters.append("c.status=?")
        params.append(stat_f)

    rows = db.execute(f"""
        SELECT c.log_id, e.eq_id, e.name, c.operator_name, c.email,
               c.checkout_time, c.checkin_time, c.actual_return,
               c.is_recurring, c.recur_pattern, c.status, c.notes
        FROM   checkouts c JOIN equipment e ON c.equipment_id = e.id
        WHERE  {" AND ".join(filters)}
        ORDER  BY c.id DESC
        LIMIT  {limit}
    """, params).fetchall()
    return jsonify(rows_to_list(rows))

# ── Launch ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        from waitress import serve
        import socket

        init_db()

        # Find an available port starting at 5000
        port = None
        for candidate in range(5000, 5011):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s.bind(("127.0.0.1", candidate))
                port = candidate
                break
            except OSError:
                print(f"  Port {candidate} unavailable, trying next…")

        if port is None:
            print("\n  ERROR: Could not find an available port (tried 5000–5010).")
            print("  Close other applications and try again.\n")
            input("Press Enter to exit…")
            raise SystemExit(1)

        url = f"http://localhost:{port}"
        print(f"\n  CheckMate v1.6.3 running  →  {url}")
        print(f"  Database                  →  {DB_PATH}")
        print(f"  Server                    →  Waitress (8 threads)\n")
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
        serve(app, host="127.0.0.1", port=port, threads=8)

    except Exception as e:
        import traceback
        print("\n" + "="*60)
        print("  CheckMate failed to start — error details below:")
        print("="*60)
        traceback.print_exc()
        print("="*60)
        print("\nPlease screenshot this window and send to your administrator.")
        input("\nPress Enter to close…")
