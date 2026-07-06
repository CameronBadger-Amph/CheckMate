"""
CheckMate — Debug Seed Script
==============================
Populates checkmate.db with realistic test data spanning 6 months.
Wipes all checkouts first, keeps equipment table intact.

Run from inside the CheckMate folder:
    python seed_test_data.py
"""

import sqlite3, os, random
from datetime import datetime, timedelta

HERE    = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "checkmate.db")

STAFF = [
    ("Cameron Badger",    "c.badger@company.com"),
    ("Sarah Chen",        "s.chen@company.com"),
    ("Marcus Liu",        "m.liu@company.com"),
    ("Priya Sharma",      "p.sharma@company.com"),
    ("Tom Walsh",         "t.walsh@company.com"),
    ("Jordan Kelly",      "j.kelly@company.com"),
    ("Amelia Rodriguez",  "a.rodriguez@company.com"),
    ("Devon Park",        "d.park@company.com"),
    ("Fatima Osei",       "f.osei@company.com"),
    ("Liam Nguyen",       "l.nguyen@company.com"),
    ("Rachel Torres",     "r.torres@company.com"),
    ("Sam Whitfield",     "s.whitfield@company.com"),
]

NOTES = [
    "Q2 all-hands presentation",
    "Client demo — Board Room B",
    "Training session — Conference Room 1",
    "Site inspection photography",
    "Onboarding week — new hire cohort",
    "Safety review meeting",
    "Engineering standup — daily use",
    "Pressure vessel inspection documentation",
    "Vendor meeting — AV required",
    "Integrity management workshop",
    "Annual PI review",
    "Minor scuff on case noted on checkout",
    "Lens cap missing — flagged on return",
    "Used for field inspection in Tank Farm 3",
    "Remote site visit — Compressor Station 4",
    "ISO audit documentation",
    "Leadership offsite",
    "Contractor orientation session",
    "Emergency repair documentation",
    "", "", "",  # weight toward no notes
]

def snap15(dt):
    m = (dt.minute // 15) * 15
    dt = dt.replace(minute=m, second=0, microsecond=0)
    if dt.hour < 6:  dt = dt.replace(hour=6, minute=0)
    if dt.hour >= 18: dt = dt.replace(hour=17, minute=45)
    return dt

def rand_dt(base, min_h=7, max_h=15):
    h = random.randint(min_h, max_h)
    m = random.choice([0, 15, 30, 45])
    return snap15(base.replace(hour=h, minute=m, second=0, microsecond=0))

def fmt(dt): return dt.strftime("%Y-%m-%d %H:%M")

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys=ON")

    # ── Reset checkouts ──────────────────────────────────────────
    conn.execute("DELETE FROM checkouts")
    conn.execute("DELETE FROM sqlite_sequence WHERE name='checkouts'")
    conn.execute("UPDATE equipment SET status='available'")
    conn.execute("UPDATE equipment SET status='broken'  WHERE eq_id='00008'")
    conn.execute("UPDATE equipment SET status='missing' WHERE eq_id='00010'")
    conn.commit()

    usable = conn.execute(
        "SELECT id, eq_id, name FROM equipment WHERE status NOT IN ('broken','missing')"
    ).fetchall()

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    log_num = 1
    rows = []

    # ── 1. Six months of historical completed checkouts ──────────
    cursor = today - timedelta(days=180)
    while cursor < today - timedelta(days=14):
        n = random.choices([0,1,2,3], weights=[20,40,30,10])[0] if cursor.weekday() < 5 else random.choices([0,1], weights=[85,15])[0]
        for eq in random.sample(usable, min(n, len(usable))):
            person = random.choice(STAFF)
            co_dt  = rand_dt(cursor)
            dur    = random.choices([1,2,4,8,24], weights=[25,25,25,15,10])[0]
            ci_dt  = snap15(co_dt + timedelta(hours=dur))
            if ci_dt.date() == co_dt.date():
                ci_dt = ci_dt.replace(hour=min(ci_dt.hour, 18), minute=0)
                if ci_dt <= co_dt: ci_dt = co_dt + timedelta(hours=1)
            rows.append((
                f"LOG-{log_num:04d}", eq[0], person[0], person[1],
                fmt(co_dt), fmt(ci_dt), fmt(ci_dt),
                0, "", "", random.choice(NOTES), "returned"
            ))
            log_num += 1
        cursor += timedelta(days=1)

    # ── 2. Last two weeks — mix of active & returned ─────────────
    cursor = today - timedelta(days=14)
    while cursor <= today:
        n = random.choices([0,1,2,3], weights=[15,35,35,15])[0] if cursor.weekday() < 5 else random.choices([0,1], weights=[75,25])[0]
        for eq in random.sample(usable, min(n, len(usable))):
            person = random.choice(STAFF)
            co_dt  = rand_dt(cursor, 7, 14)
            ci_dt  = snap15(co_dt + timedelta(hours=random.choice([1,2,4,8])))
            if ci_dt.date() == co_dt.date():
                ci_dt = ci_dt.replace(hour=min(ci_dt.hour, 18))
                if ci_dt <= co_dt: ci_dt = co_dt + timedelta(hours=1)
            is_today = cursor.date() == today.date()
            status   = "active" if is_today else "returned"
            actual   = "" if is_today else fmt(ci_dt)
            rows.append((
                f"LOG-{log_num:04d}", eq[0], person[0], person[1],
                fmt(co_dt), fmt(ci_dt), actual,
                0, "", "", random.choice(NOTES), status
            ))
            log_num += 1
        cursor += timedelta(days=1)

    # ── 3. Recurring bookings (expanded instances) ───────────────
    recurring = [
        ("Cameron Badger", "c.badger@company.com",  0, 9,  11, "weekly",         8, 4,  "Weekly PI review"),
        ("Sarah Chen",     "s.chen@company.com",     2, 8,  17, "daily_weekdays", 4, 2,  "Daily field doc — DSLR"),
        ("Jordan Kelly",   "j.kelly@company.com",    4, 10, 11, "weekly",         6, 3,  "Engineering standup"),
        ("Amelia Rodriguez","a.rodriguez@company.com",5, 8, 17, "weekly",         3, 2,  "Onboarding sessions"),
        ("Devon Park",     "d.park@company.com",     3, 7,  9,  "weekly",         5, 1,  "Morning inspection"),
    ]
    for (name, email, eq_idx, co_h, ci_h, pattern, wks_back, wks_fwd, note) in recurring:
        eq = usable[eq_idx % len(usable)]
        start = today - timedelta(weeks=wks_back)
        end   = today + timedelta(weeks=wks_fwd)
        step  = timedelta(days=1 if pattern == "daily_weekdays" else 7)
        cur   = start
        if pattern != "daily_weekdays":
            while cur.weekday() != 0: cur += timedelta(days=1)
        while cur <= end:
            if pattern == "daily_weekdays" and cur.weekday() >= 5:
                cur += step; continue
            co_dt = cur.replace(hour=co_h, minute=0, second=0, microsecond=0)
            ci_dt = cur.replace(hour=ci_h, minute=0, second=0, microsecond=0)
            if ci_dt <= co_dt: ci_dt = co_dt + timedelta(hours=1)
            is_future = cur.date() > today.date()
            is_today2 = cur.date() == today.date()
            status = "active" if (is_today2 or is_future) else "returned"
            actual = "" if status == "active" else fmt(ci_dt)
            rows.append((
                f"LOG-{log_num:04d}", eq[0], name, email,
                fmt(co_dt), fmt(ci_dt), actual,
                1, pattern, fmt(end),
                note, status
            ))
            log_num += 1
            cur += step

    # ── 4. Future reservations (next 4 weeks) ────────────────────
    cursor = today + timedelta(days=1)
    while cursor <= today + timedelta(days=28):
        n = random.choices([0,1,2], weights=[40,45,15])[0] if cursor.weekday() < 5 else 0
        for eq in random.sample(usable, min(n, len(usable))):
            person = random.choice(STAFF)
            co_dt  = rand_dt(cursor, 7, 14)
            ci_dt  = snap15(co_dt + timedelta(hours=random.choice([1,2,4,8])))
            if ci_dt.date() == co_dt.date():
                ci_dt = ci_dt.replace(hour=min(ci_dt.hour, 18))
                if ci_dt <= co_dt: ci_dt = co_dt + timedelta(hours=1)
            rows.append((
                f"LOG-{log_num:04d}", eq[0], person[0], person[1],
                fmt(co_dt), fmt(ci_dt), "",
                0, "", "", random.choice(NOTES), "active"
            ))
            log_num += 1
        cursor += timedelta(days=1)

    # ── Insert ───────────────────────────────────────────────────
    conn.executemany("""
        INSERT INTO checkouts
          (log_id, equipment_id, operator_name, email,
           checkout_time, checkin_time, actual_return,
           is_recurring, recur_pattern, recur_until,
           notes, status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)

    # Mark equipment checked out right now
    now = fmt(datetime.now())
    active_ids = conn.execute("""
        SELECT DISTINCT equipment_id FROM checkouts
        WHERE status='active' AND checkout_time <= ? AND checkin_time >= ?
    """, (now, now)).fetchall()
    for (eid,) in active_ids:
        conn.execute("UPDATE equipment SET status='checked_out' WHERE id=?", (eid,))

    conn.commit()

    total    = conn.execute("SELECT COUNT(*) FROM checkouts").fetchone()[0]
    returned = conn.execute("SELECT COUNT(*) FROM checkouts WHERE status='returned'").fetchone()[0]
    active   = conn.execute("SELECT COUNT(*) FROM checkouts WHERE status='active'").fetchone()[0]
    recur    = conn.execute("SELECT COUNT(*) FROM checkouts WHERE is_recurring=1").fetchone()[0]

    print(f"\n  CheckMate — seed complete")
    print(f"  {'─'*40}")
    print(f"  Total checkout records : {total}")
    print(f"  Returned               : {returned}")
    print(f"  Active / upcoming      : {active}")
    print(f"  Recurring instances    : {recur}")
    print(f"  Unique operators       : {len(STAFF)}")
    print(f"  Database               : {DB_PATH}\n")
    conn.close()

if __name__ == "__main__":
    main()
