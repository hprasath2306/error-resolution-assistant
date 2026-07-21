import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS solutions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            error_message TEXT NOT NULL,
            root_cause TEXT NOT NULL,
            solution TEXT NOT NULL,
            keywords TEXT NOT NULL DEFAULT '[]',
            notes TEXT DEFAULT '',
            code_snippet TEXT DEFAULT '',
            documentation_links TEXT DEFAULT '[]',
            category TEXT DEFAULT 'general',
            language TEXT DEFAULT '',
            framework TEXT DEFAULT '',
            embedding TEXT DEFAULT '[]',
            upvotes INTEGER DEFAULT 0,
            downvotes INTEGER DEFAULT 0,
            times_recommended INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            solution_id INTEGER NOT NULL,
            helpful INTEGER NOT NULL,
            feedback TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (solution_id) REFERENCES solutions(id)
        );

        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            results_count INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        );
    """)
    conn.commit()
    conn.close()


def insert_solution(data):
    conn = get_db()
    now = datetime.utcnow().isoformat()
    cursor = conn.execute(
        """INSERT INTO solutions 
           (error_message, root_cause, solution, keywords, notes, code_snippet,
            documentation_links, category, language, framework, embedding, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["error_message"],
            data["root_cause"],
            data["solution"],
            json.dumps(data.get("keywords", [])),
            data.get("notes", ""),
            data.get("code_snippet", ""),
            json.dumps(data.get("documentation_links", [])),
            data.get("category", "general"),
            data.get("language", ""),
            data.get("framework", ""),
            json.dumps(data.get("embedding", [])),
            now,
            now,
        ),
    )
    conn.commit()
    solution_id = cursor.lastrowid
    conn.close()
    return solution_id


def get_all_solutions():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM solutions ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_solution_by_id(solution_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM solutions WHERE id = ?", (solution_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_solution(solution_id, data):
    conn = get_db()
    now = datetime.utcnow().isoformat()
    fields = []
    values = []
    for key in ["error_message", "root_cause", "solution", "notes", "code_snippet", "category", "language", "framework"]:
        if key in data:
            fields.append(f"{key} = ?")
            values.append(data[key])
    if "keywords" in data:
        fields.append("keywords = ?")
        values.append(json.dumps(data["keywords"]))
    if "documentation_links" in data:
        fields.append("documentation_links = ?")
        values.append(json.dumps(data["documentation_links"]))
    if "embedding" in data:
        fields.append("embedding = ?")
        values.append(json.dumps(data["embedding"]))

    fields.append("updated_at = ?")
    values.append(now)
    values.append(solution_id)

    conn.execute(
        f"UPDATE solutions SET {', '.join(fields)} WHERE id = ?", values
    )
    conn.commit()
    conn.close()


def rate_solution(solution_id, helpful, feedback=""):
    conn = get_db()
    now = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO ratings (solution_id, helpful, feedback, created_at) VALUES (?, ?, ?, ?)",
        (solution_id, helpful, feedback, now),
    )
    if helpful:
        conn.execute("UPDATE solutions SET upvotes = upvotes + 1 WHERE id = ?", (solution_id,))
    else:
        conn.execute("UPDATE solutions SET downvotes = downvotes + 1 WHERE id = ?", (solution_id,))
    conn.commit()
    conn.close()


def increment_recommended(solution_id):
    conn = get_db()
    conn.execute(
        "UPDATE solutions SET times_recommended = times_recommended + 1 WHERE id = ?",
        (solution_id,),
    )
    conn.commit()
    conn.close()


def log_search(query, results_count):
    conn = get_db()
    now = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO search_history (query, results_count, created_at) VALUES (?, ?, ?)",
        (query, results_count, now),
    )
    conn.commit()
    conn.close()


def get_stats():
    conn = get_db()
    total_solutions = conn.execute("SELECT COUNT(*) FROM solutions").fetchone()[0]
    total_searches = conn.execute("SELECT COUNT(*) FROM search_history").fetchone()[0]
    total_ratings = conn.execute("SELECT COUNT(*) FROM ratings").fetchone()[0]
    avg_helpfulness = conn.execute(
        "SELECT AVG(helpful) FROM ratings"
    ).fetchone()[0]
    top_categories = conn.execute(
        "SELECT category, COUNT(*) as cnt FROM solutions GROUP BY category ORDER BY cnt DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return {
        "total_solutions": total_solutions,
        "total_searches": total_searches,
        "total_ratings": total_ratings,
        "avg_helpfulness": round(avg_helpfulness * 100, 1) if avg_helpfulness else 0,
        "top_categories": [{"category": r[0], "count": r[1]} for r in top_categories],
    }
