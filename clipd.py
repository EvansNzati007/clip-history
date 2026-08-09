#!/usr/bin/env python3
"""
clipd.py — démon de capture du presse-papiers.

Détecte automatiquement X11 (polling via xclip) ou Wayland
(événements via wl-paste --watch) et enregistre chaque nouvelle
entrée texte dans une base SQLite locale.
"""

import os
import sqlite3
import subprocess
import sys
import time
import hashlib

DB_PATH = os.path.expanduser("~/.local/share/clip-history/history.db")
MAX_ENTRIES = 200
MAX_CONTENT_SIZE = 200_000  # caractères ; on ignore les blobs énormes
POLL_INTERVAL = 0.5  # secondes, utilisé seulement en mode X11 (polling)


def is_wayland():
    return bool(os.environ.get("WAYLAND_DISPLAY"))


def ensure_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            content_hash TEXT UNIQUE NOT NULL,
            pinned INTEGER NOT NULL DEFAULT 0,
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def save_entry(conn, content):
    content = content.strip("\n")
    if not content or len(content) > MAX_CONTENT_SIZE:
        return
    h = hashlib.sha256(content.encode("utf-8", errors="ignore")).hexdigest()
    now = time.time()
    cur = conn.cursor()
    cur.execute("SELECT id FROM history WHERE content_hash = ?", (h,))
    row = cur.fetchone()
    if row:
        # Déjà présent : on remonte juste sa date pour le faire réapparaître en haut
        cur.execute("UPDATE history SET updated_at = ? WHERE id = ?", (now, row[0]))
    else:
        cur.execute(
            "INSERT INTO history (content, content_hash, pinned, created_at, updated_at) "
            "VALUES (?, ?, 0, ?, ?)",
            (content, h, now, now),
        )
    conn.commit()
    trim_history(conn)


def trim_history(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM history WHERE pinned = 0")
    count = cur.fetchone()[0]
    if count > MAX_ENTRIES:
        excess = count - MAX_ENTRIES
        cur.execute(
            """
            DELETE FROM history WHERE id IN (
                SELECT id FROM history WHERE pinned = 0
                ORDER BY updated_at ASC LIMIT ?
            )
            """,
            (excess,),
        )
        conn.commit()


def get_clipboard_x11():
    try:
        out = subprocess.run(
            ["xclip", "-selection", "clipboard", "-o"],
            capture_output=True,
            timeout=2,
        )
        if out.returncode != 0:
            return None
        return out.stdout.decode("utf-8", errors="replace")
    except FileNotFoundError:
        print("xclip introuvable. Installe-le : sudo apt install xclip", file=sys.stderr)
        sys.exit(1)
    except Exception:
        return None


def run_x11_poll(conn):
    last = None
    while True:
        content = get_clipboard_x11()
        if content is not None and content != last:
            save_entry(conn, content)
            last = content
        time.sleep(POLL_INTERVAL)


def run_wayland_watch():
    """Relance wl-paste --watch, qui exécute ce script en mode --watch-hook
    à chaque changement du presse-papiers (contenu reçu sur stdin)."""
    script_path = os.path.abspath(__file__)
    try:
        subprocess.run(
            ["wl-paste", "--type", "text", "--watch", sys.executable, script_path, "--watch-hook"]
        )
    except FileNotFoundError:
        print("wl-paste introuvable. Installe-le : sudo apt install wl-clipboard", file=sys.stderr)
        sys.exit(1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--watch-hook":
        # Appelé par wl-paste à chaque changement : le contenu arrive sur stdin
        conn = ensure_db()
        content = sys.stdin.read()
        save_entry(conn, content)
        return

    conn = ensure_db()
    if is_wayland():
        run_wayland_watch()
    else:
        run_x11_poll(conn)


if __name__ == "__main__":
    main()
