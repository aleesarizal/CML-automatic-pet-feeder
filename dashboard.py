# dashboard_live.py - Pet Feeder Dashboard (Tkinter, standard library only)
#
# Shows the feeding history that server.py saves in feeds.json.
# It asks the Flask server for GET /feeds every 2 seconds.
#
# Start order:  Wokwi  ->  python server.py  ->  python camera_listener.py
#               ->  python dashboard_live.py

import json
import os
import threading
import webbrowser
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from urllib.request import urlopen

SERVER_URL = "http://127.0.0.1:5000"   # where server.py is running
REFRESH_MS = 2000                      # ask the server every 2 seconds
BASE_DIR = Path(__file__).parent       # photos/ and videos/ are in this folder


class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pet Feeder Dashboard")
        self.geometry("640x460")
        self.minsize(560, 380)

        self.feeds = []   # the last list we got from the server

        ttk.Label(self, text="Automatic Pet Feeder",
                  font=("Segoe UI", 16, "bold")).pack(pady=(16, 2))

        self.status_var = tk.StringVar(value="Connecting to the server...")
        self.status_label = ttk.Label(self, textvariable=self.status_var, foreground="gray")
        self.status_label.pack()

        self.count_var = tk.StringVar(value="Fed 0 time(s)")
        self.last_var = tk.StringVar(value="Last fed: never")
        ttk.Label(self, textvariable=self.count_var, font=("Segoe UI", 12)).pack(pady=(10, 0))
        ttk.Label(self, textvariable=self.last_var, font=("Segoe UI", 10)).pack(pady=(0, 10))

        ttk.Label(self, text="Feeding history (newest first). "
                             "Double-click a row to open the photo.").pack(anchor="w", padx=16)

        # The history table
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=16, pady=(4, 8))
        columns = ("time", "photo", "video")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        self.table.heading("time", text="Time")
        self.table.heading("photo", text="Photo")
        self.table.heading("video", text="Video")
        self.table.column("time", width=150, anchor="w")
        self.table.column("photo", width=210, anchor="w")
        self.table.column("video", width=210, anchor="w")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<Double-1>", lambda event: self.open_selected("photo"))

        # Buttons
        buttons = ttk.Frame(self)
        buttons.pack(pady=(0, 16))
        ttk.Button(buttons, text="Open photo",
                   command=lambda: self.open_selected("photo")).pack(side="left", padx=6)
        ttk.Button(buttons, text="Open video",
                   command=lambda: self.open_selected("video")).pack(side="left", padx=6)

        self.refresh()

    # ---------- talking to the server ----------
    def refresh(self):
        # The request runs in a thread so the window never freezes.
        threading.Thread(target=self.fetch_feeds, daemon=True).start()
        self.after(REFRESH_MS, self.refresh)

    def fetch_feeds(self):
        try:
            with urlopen(SERVER_URL + "/feeds", timeout=3) as response:
                feeds = json.loads(response.read().decode("utf-8"))
            self.after(0, self.show_feeds, feeds, None)
        except Exception as error:
            self.after(0, self.show_feeds, None, str(error))

    # ---------- updating the window ----------
    def show_feeds(self, feeds, error):
        if error:
            self.status_var.set("Server not reachable. Is server.py running?")
            self.status_label.config(foreground="red")
            return

        self.status_var.set("Connected to " + SERVER_URL)
        self.status_label.config(foreground="green")

        if feeds == self.feeds:
            return   # nothing new, so keep the current selection
        self.feeds = feeds

        self.count_var.set("Fed {} time(s)".format(len(feeds)))
        self.last_var.set("Last fed: " + (feeds[-1]["time"] if feeds else "never"))

        self.table.delete(*self.table.get_children())
        for index in range(len(feeds) - 1, -1, -1):   # newest first
            entry = feeds[index]
            self.table.insert("", "end", iid=str(index),
                              values=(entry.get("time", ""),
                                      entry.get("photo", ""),
                                      entry.get("video", "")))

    # ---------- opening files ----------
    def open_selected(self, kind):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("Pet Feeder", "Please click a row first.")
            return
        entry = self.feeds[int(selected[0])]
        path = BASE_DIR / entry.get(kind, "")
        if not path.is_file():
            messagebox.showinfo(
                "Pet Feeder",
                "File not found yet:\n{}\n\nThe video is only complete about "
                "15 seconds after the feeding.".format(path))
            return
        if hasattr(os, "startfile"):      # Windows
            os.startfile(path)
        else:                             # macOS / Linux
            webbrowser.open(path.as_uri())


if __name__ == "__main__":
    Dashboard().mainloop()