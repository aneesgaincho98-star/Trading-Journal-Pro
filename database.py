import sqlite3
from datetime import datetime
import hashlib
import os
import base64
import shutil

DB_NAME = "trading_diary.db"

# ==========================
# CONNECTION
# ==========================

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

# ==========================
# SECURITY
# ==========================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def encrypt(text):
    if text is None:
        return ""
    return base64.b64encode(text.encode()).decode()

def decrypt(text):
    try:
        return base64.b64decode(text.encode()).decode()
    except:
        return ""

# ==========================
# CREATE TABLES
# ==========================

def create_tables():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        created_at TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS trades(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trade_id TEXT UNIQUE,
        trade_date TEXT,
        trade_time TEXT,
        asset TEXT,
        trade_type TEXT,
        entry_price REAL,
        exit_price REAL,
        profit_loss REAL,
        lot_size REAL,
        profit_pips REAL,
        loss_pips REAL,
        screenshot TEXT,
        notes TEXT,
        commission REAL DEFAULT 0,
        risk_reward REAL DEFAULT 0,
        setup_name TEXT,
        emotion TEXT,
        tags TEXT,
        broker TEXT,
        user_id INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS journal(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entry_date TEXT,
        entry_time TEXT,
        activity TEXT,
        emotion TEXT,
        lesson TEXT,
        rating INTEGER,
        user_id INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS brokers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        broker TEXT,
        api_key TEXT,
        secret TEXT,
        user_id INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS playbook(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        setup_name TEXT,
        entry_rules TEXT,
        exit_rules TEXT,
        risk_rules TEXT,
        notes TEXT,
        screenshot TEXT,
        user_id INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS goals(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        goal_name TEXT,
        target_value REAL,
        current_value REAL DEFAULT 0,
        deadline TEXT,
        status TEXT DEFAULT 'Active',
        user_id INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_name TEXT,
        report_date TEXT,
        report_type TEXT,
        user_id INTEGER
    )
    """)

    conn.commit()
    conn.close()

# ==========================
# USER
# ==========================

def create_user(username, password):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO users(username, password, created_at)
        VALUES(?,?,?)
        """, (
            username,
            hash_password(password),
            datetime.now().strftime("%Y-%m-%d")
        ))

        conn.commit()
        conn.close()
        return True

    except:
        return False


def verify_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM users
    WHERE username=? AND password=?
    """, (
        username,
        hash_password(password)
    ))

    data = cur.fetchone()
    conn.close()
    return data

# ==========================
# TRADE ENTRY
# ==========================

def add_trade(asset, trade_type, entry_price, exit_price,
              lot_size, profit_pips, loss_pips,
              screenshot, notes, commission, user_id,
              risk_reward=0, setup_name="", emotion="",
              tags="", broker=""):

    conn = get_connection()
    cur = conn.cursor()

    now = datetime.now()

    pnl = (exit_price - entry_price) if trade_type == "Buy" else (entry_price - exit_price)

    trade_id = f"T{int(now.timestamp())}"

    cur.execute("""
    INSERT INTO trades(
        trade_id, trade_date, trade_time,
        asset, trade_type, entry_price, exit_price,
        profit_loss, lot_size, profit_pips, loss_pips,
        screenshot, notes, commission, risk_reward,
        setup_name, emotion, tags, broker, user_id
    )
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        trade_id,
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M:%S"),
        asset,
        trade_type,
        entry_price,
        exit_price,
        pnl,
        lot_size,
        profit_pips,
        loss_pips,
        screenshot,
        notes,
        commission,
        risk_reward,
        setup_name,
        emotion,
        tags,
        broker,
        user_id
    ))

    conn.commit()
    conn.close()

# ==========================
# SAFE TRADES FETCH (FIXED)
# ==========================

def get_all_trades(user_id):

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM trades
    WHERE user_id=?
    ORDER BY id DESC
    """, (user_id,))

    rows = cur.fetchall()
    conn.close()

    return [dict(row) for row in rows]

# ==========================
# DELETE TRADE
# ==========================

def delete_trade(trade_id, user_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    DELETE FROM trades
    WHERE id=? AND user_id=?
    """, (trade_id, user_id))

    conn.commit()
    conn.close()

# ==========================
# STATS (FIXED SAFE)
# ==========================

def get_stats(user_id):

    trades = get_all_trades(user_id)

    profits = [t["profit_loss"] or 0 for t in trades]

    total = len(profits)
    total_profit = sum(profits)

    wins = len([p for p in profits if p > 0])
    losses = len([p for p in profits if p < 0])

    win_rate = (wins / total * 100) if total else 0

    avg_win = sum([p for p in profits if p > 0]) / wins if wins else 0
    avg_loss = sum([p for p in profits if p < 0]) / losses if losses else 0

    return {
        "total_trades": total,
        "profit": round(total_profit, 2),
        "wins": wins,
        "losses": losses,
        "win_rate": round(win_rate, 2),
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2)
    }

# ==========================
# PROFIT FACTOR
# ==========================

def get_profit_factor(user_id):

    trades = get_all_trades(user_id)
    profits = [t["profit_loss"] or 0 for t in trades]

    gross_profit = sum([p for p in profits if p > 0])
    gross_loss = abs(sum([p for p in profits if p < 0]))

    if gross_loss == 0:
        return gross_profit

    return round(gross_profit / gross_loss, 2)

# ==========================
# DRAW DOWN (FIXED)
# ==========================

def get_drawdown(user_id):

    trades = get_all_trades(user_id)

    equity = 0
    peak = 0
    max_dd = 0

    for t in reversed(trades):
        equity += t["profit_loss"] or 0
        peak = max(peak, equity)
        max_dd = max(max_dd, peak - equity)

    return round(max_dd, 2)
# ==========================
# PLAYBOOK
# ==========================

def add_playbook(setup_name, entry_rules, exit_rules, risk_rules, notes, screenshot, user_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO playbook(
        setup_name,
        entry_rules,
        exit_rules,
        risk_rules,
        notes,
        screenshot,
        user_id
    )
    VALUES(?,?,?,?,?,?,?)
    """, (
        setup_name,
        entry_rules,
        exit_rules,
        risk_rules,
        notes,
        screenshot,
        user_id
    ))

    conn.commit()
    conn.close()
# ==========================
# OTHER TABLE FUNCTIONS (UNCHANGED)
# ==========================

def add_journal(activity, user_id, emotion="", lesson="", rating=0):
    conn = get_connection()
    cur = conn.cursor()

    now = datetime.now()

    cur.execute("""
    INSERT INTO journal(entry_date, entry_time, activity, emotion, lesson, rating, user_id)
    VALUES(?,?,?,?,?,?,?)
    """, (
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M:%S"),
        activity,
        emotion,
        lesson,
        rating,
        user_id
    ))

    conn.commit()
    conn.close()


def get_all_journal(user_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM journal WHERE user_id=? ORDER BY id DESC", (user_id,))
    data = cur.fetchall()

    conn.close()
    return data
# ==========================
# GOALS
# ==========================

def add_goal(goal_name, target_value, year, user_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO goals(
        goal_name,
        target_value,
        current_value,
        deadline,
        status,
        user_id
    )
    VALUES(?,?,?,?,?,?)
    """, (
        goal_name,
        target_value,
        0,
        year,
        "Active",
        user_id
    ))

    conn.commit()
    conn.close()


def get_goals(user_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM goals
    WHERE user_id=?
    ORDER BY id DESC
    """, (user_id,))

    data = cur.fetchall()

    conn.close()
    return data

# (Playbook, Goals, Brokers, Reports same safe - unchanged)
# ==========================

def backup_database():
    if os.path.exists(DB_NAME):
        backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy(DB_NAME, backup_name)
        return backup_name
    return None


# ==========================
# INIT
# ==========================

create_tables()