#!/usr/bin/env python3
"""
clip_picker.py — fenêtre de sélection dans l'historique du presse-papiers.

À lancer via un raccourci clavier personnalisé (ex: Super+V).
Recherche instantanée, épingle, suppression. Entrée/clic copie
l'élément sélectionné et ferme la fenêtre.
"""

import os
import sqlite3
import subprocess

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

DB_PATH = os.path.expanduser("~/.local/share/clip-history/history.db")


def is_wayland():
    return bool(os.environ.get("WAYLAND_DISPLAY"))


def set_clipboard(content):
    if is_wayland():
        subprocess.run(["wl-copy"], input=content.encode("utf-8"))
    else:
        subprocess.run(["xclip", "-selection", "clipboard"], input=content.encode("utf-8"))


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


class ClipPicker(Gtk.Window):
    def __init__(self):
        super().__init__(title="Historique du presse-papiers")
        self.set_default_size(480, 420)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_keep_above(True)
        self.connect("key-press-event", self.on_key_press)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        vbox.set_border_width(10)
        self.add(vbox)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Rechercher…")
        self.search_entry.connect("search-changed", self.on_search_changed)
        self.search_entry.connect("activate", self.on_search_activate)
        vbox.pack_start(self.search_entry, False, False, 0)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        vbox.pack_start(scrolled, True, True, 0)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.listbox.connect("row-activated", self.on_row_activated)
        scrolled.add(self.listbox)

        bottom = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        clear_btn = Gtk.Button(label="Vider l'historique")
        clear_btn.connect("clicked", self.on_clear_clicked)
        bottom.pack_end(clear_btn, False, False, 0)
        vbox.pack_start(bottom, False, False, 0)

        self.load_entries()
        self.search_entry.grab_focus()

    def load_entries(self, query=None):
        for child in self.listbox.get_children():
            self.listbox.remove(child)

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        if query:
            cur.execute(
                "SELECT id, content, pinned FROM history WHERE content LIKE ? "
                "ORDER BY pinned DESC, updated_at DESC LIMIT 200",
                (f"%{query}%",),
            )
        else:
            cur.execute(
                "SELECT id, content, pinned FROM history "
                "ORDER BY pinned DESC, updated_at DESC LIMIT 200"
            )
        rows = cur.fetchall()
        conn.close()

        for entry_id, content, pinned in rows:
            row = Gtk.ListBoxRow()
            row.entry_id = entry_id
            row.full_content = content

            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            hbox.set_border_width(6)

            preview = content.replace("\n", " ⏎ ").strip()
            if len(preview) > 90:
                preview = preview[:90] + "…"
            label = Gtk.Label(label=preview, xalign=0)
            label.set_line_wrap(False)
            hbox.pack_start(label, True, True, 0)

            pin_btn = Gtk.ToggleButton(label="📌")
            pin_btn.set_active(bool(pinned))
            pin_btn.connect("toggled", self.on_pin_toggled, entry_id)
            hbox.pack_start(pin_btn, False, False, 0)

            del_btn = Gtk.Button(label="🗑")
            del_btn.connect("clicked", self.on_delete_clicked, entry_id)
            hbox.pack_start(del_btn, False, False, 0)

            row.add(hbox)
            self.listbox.add(row)
        self.listbox.show_all()

    def on_search_changed(self, entry):
        self.load_entries(entry.get_text() or None)

    def on_search_activate(self, entry):
        first_row = self.listbox.get_row_at_index(0)
        if first_row:
            self.on_row_activated(self.listbox, first_row)

    def on_row_activated(self, listbox, row):
        set_clipboard(row.full_content)
        Gtk.main_quit()

    def on_pin_toggled(self, btn, entry_id):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("UPDATE history SET pinned = ? WHERE id = ?", (int(btn.get_active()), entry_id))
        conn.commit()
        conn.close()

    def on_delete_clicked(self, btn, entry_id):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM history WHERE id = ?", (entry_id,))
        conn.commit()
        conn.close()
        self.load_entries(self.search_entry.get_text() or None)

    def on_clear_clicked(self, btn):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM history WHERE pinned = 0")
        conn.commit()
        conn.close()
        self.load_entries()

    def on_key_press(self, widget, event):
        if event.keyval == Gdk.KEY_Escape:
            Gtk.main_quit()
        elif event.keyval == Gdk.KEY_Down:
            self.listbox.grab_focus()
        return False


def main():
    ensure_db()
    win = ClipPicker()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
