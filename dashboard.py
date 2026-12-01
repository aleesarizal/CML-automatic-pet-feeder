import json
import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk
from urllib.request import Request, urlopen

# Leave empty for demo mode (no board needed).
# For a real ESP32, put its IP here, e.g. "http://192.168.1.50"
ESP32_URL = ""
COOLDOWN_SECONDS = 3  # demo mode only; the board enforces its own cooldown


class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pet Feeder Dashboard")
        self.geometry("380x420")
        self.resizable(False, False)

        self.count = 0
        self.last_demo_feed = None

        ttk.Label(self, text="Automatic Pet Feeder", font=("Segoe UI", 16, "bold")).pack(pady=(16, 4))
        mode = "Demo mode" if not ESP32_URL else "Connected to " + ESP32_URL
        ttk.Label(self, text=mode, foreground="gray").pack()

        self.feed_btn = tk.Button(
            self, text="Feed pet", font=("Segoe UI", 14, "bold"),
            bg="#2d7ff9", fg="white", activebackground="#1a5fd0",
            relief="flat", padx=20, pady=10, command=self.on_feed,
        )
        self.feed_btn.pack(pady=16)

        self.count_var = tk.StringVar(value="Fed 0 time(s)")
        self.last_var = tk.StringVar(value="Last fed: never")
        ttk.Label(self, textvariable=self.count_var, font=("Segoe UI", 12)).pack()
        ttk.Label(self, textvariable=self.last_var, font=("Segoe UI", 10)).pack(pady=(0, 10))

        ttk.Label(self, text="Activity log").pack(anchor="w", padx=16)
        self.log = tk.Listbox(self, height=10)
        self.log.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def on_feed(self):
        self.feed_btn.config(state="disabled")
        threading.Thread(target=self.do_feed, daemon=True).start()

    def do_feed(self):
        # Runs in a background thread so the window never freezes.
        try:
            if ESP32_URL:
                req = Request(ESP32_URL + "/feed", method="POST")
                with urlopen(req, timeout=3) as r:
                    data = json.loads(r.read().decode())
                ok, count = data["ok"], data["count"]
            else:
                now = datetime.now()
                ok = (self.last_demo_feed is None or
                      (now - self.last_demo_feed).total_seconds() >= COOLDOWN_SECONDS)
                if ok:
                    self.last_demo_feed = now
                    self.count += 1
                count = self.count
            self.after(0, self.show_result, ok, count, None)
        except Exception as e:
            self.after(0, self.show_result, False, None, str(e))

    def show_result(self, ok, count, error):
        stamp = datetime.now().strftime("%H:%M:%S")
        if error:
            self.add_log(stamp, "Error: " + error)
        elif ok:
            self.count_var.set("Fed {} time(s)".format(count))
            self.last_var.set("Last fed: " + stamp)
            self.add_log(stamp, "Food dispensed")
        else:
            self.add_log(stamp, "Too soon, please wait")
        self.after(1000, lambda: self.feed_btn.config(state="normal"))

    def add_log(self, stamp, text):
        self.log.insert(0, "{}  {}".format(stamp, text))


if __name__ == "__main__":
    Dashboard().mainloop()
