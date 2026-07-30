"""
Real-Time Crypto Ticker Dashboard (Auto-Fit Responsive UI)
----------------------------------------------------------------
Student ID   : Mtech-PY26014
Student Name : Sharmeen Fatima

Requirements:
    pip install requests
"""

import queue
import threading
import time
import tkinter as tk
from tkinter import messagebox
import requests

# ---------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------
API_URL = "https://api.coingecko.com/api/v3/simple/price"
COINS = {
    "Bitcoin (BTC)": "bitcoin",
    "Ethereum (ETH)": "ethereum",
    "Solana (SOL)": "solana",
    "Dogecoin (DOGE)": "dogecoin",
}
VS_CURRENCY = "usd"
POLL_INTERVAL_SECONDS = 25
REQUEST_HEADERS = {"User-Agent": "Mozilla/5.0 (StockTickerApp/3.0)"}

# ---------------------------------------------------------------------
# COLOR THEME & FONTS
# ---------------------------------------------------------------------
BG_DARK = "#0f111a"
BG_CARD = "#181b26"
BG_ROW = "#1f2433"
BG_INPUT = "#282e40"
ACCENT_PURPLE = "#6c5ce7"
ACCENT_HOVER = "#5b4bc4"
GREEN_SUCCESS = "#00b894"
RED_DANGER = "#ff7675"
TEXT_PRIMARY = "#ffffff"
TEXT_SECONDARY = "#a0a5b5"

FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 9)
FONT_HEAD = ("Segoe UI", 9, "bold")
FONT_COIN = ("Segoe UI", 11, "bold")
FONT_PRICE = ("Consolas", 12, "bold")


class ModernTickerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Crypto Live Analytics Dashboard")

        # Set default window dimensions
        self.root.geometry("900x680")
        self.root.minsize(750, 550)
        self.root.configure(bg=BG_DARK)

        # Thread-safe Communication Channel
        self.data_queue = queue.Queue()
        self.polling_active = False
        self.poll_thread = None

        # Tracking Dictionaries
        self.price_labels = {}
        self.arrow_labels = {}
        self.alert_entries = {}
        self.last_prices = {}
        self.alert_triggered = {}

        self._build_gui()
        self.root.after(200, self._process_queue)

    # -------------------------------------------------------------
    # AUTO-FIT GUI BUILDER
    # -------------------------------------------------------------
    def _build_gui(self):
        # Configure Main Grid Weights
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # 1. HEADER SECTION
        header = tk.Frame(self.root, bg=BG_DARK, padx=20, pady=12)
        header.grid(row=0, column=0, sticky="ew")

        title_lbl = tk.Label(
            header,
            text="⚡ Real-Time Crypto Terminal",
            font=FONT_TITLE,
            bg=BG_DARK,
            fg=TEXT_PRIMARY,
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = tk.Label(
            header,
            text="Live market data feed & automated threshold alert system",
            font=FONT_SUBTITLE,
            bg=BG_DARK,
            fg=TEXT_SECONDARY,
        )
        subtitle_lbl.pack(anchor="w")

        # 2. CONTROLS & STATS BAR
        control_bar = tk.Frame(self.root, bg=BG_CARD, padx=15, pady=10)
        control_bar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        control_bar.grid_columnconfigure(3, weight=1)

        self.start_btn = tk.Button(
            control_bar,
            text="▶  Start Polling",
            font=("Segoe UI", 9, "bold"),
            bg=ACCENT_PURPLE,
            fg="white",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.start_polling,
        )
        self.start_btn.grid(row=0, column=0, padx=(0, 8))

        self.stop_btn = tk.Button(
            control_bar,
            text="■  Stop Polling",
            font=("Segoe UI", 9, "bold"),
            bg=BG_INPUT,
            fg=TEXT_SECONDARY,
            activebackground="#33394d",
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.stop_polling,
            state="disabled",
        )
        self.stop_btn.grid(row=0, column=1, padx=(0, 15))

        self.status_lbl = tk.Label(
            control_bar,
            text="● Status: Stopped",
            font=("Segoe UI", 9, "bold"),
            fg=RED_DANGER,
            bg=BG_CARD,
        )
        self.status_lbl.grid(row=0, column=2)

        self.last_update_lbl = tk.Label(
            control_bar,
            text="Last Update: --:--:--",
            font=FONT_SUBTITLE,
            fg=TEXT_SECONDARY,
            bg=BG_CARD,
        )
        self.last_update_lbl.grid(row=0, column=3, sticky="e")

        # 3. MAIN CONTENT CONTAINER
        content_frame = tk.Frame(self.root, bg=BG_DARK, padx=20)
        content_frame.grid(row=2, column=0, sticky="nsew")
        content_frame.grid_rowconfigure(0, weight=3)
        content_frame.grid_rowconfigure(1, weight=2)
        content_frame.grid_columnconfigure(0, weight=1)

        # --- Table Card ---
        table_card = tk.Frame(content_frame, bg=BG_CARD, padx=15, pady=12)
        table_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        table_card.grid_columnconfigure(1, weight=1)
        table_card.grid_columnconfigure(2, weight=1)

        # Headers
        headers = [
            ("ASSET NAME", 0, "w"),
            ("LIVE PRICE (USD)", 1, "w"),
            ("ALERT THRESHOLD ($)", 2, "e"),
        ]
        for title, col, align in headers:
            tk.Label(
                table_card,
                text=title,
                font=FONT_HEAD,
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
            ).grid(row=0, column=col, sticky=align, pady=(0, 6), padx=5)

        # Rows
        for idx, (name, coin_id) in enumerate(COINS.items(), start=1):
            row = tk.Frame(table_card, bg=BG_ROW, padx=10, pady=6)
            row.grid(row=idx, column=0, columnspan=3, sticky="ew", pady=3)
            row.grid_columnconfigure(1, weight=1)

            # Asset Name
            tk.Label(
                row,
                text=name,
                font=FONT_COIN,
                bg=BG_ROW,
                fg=TEXT_PRIMARY,
                width=16,
                anchor="w",
            ).grid(row=0, column=0, sticky="w")

            # Price Container
            price_wrap = tk.Frame(row, bg=BG_ROW)
            price_wrap.grid(row=0, column=1, sticky="w")

            arrow_lbl = tk.Label(
                price_wrap,
                text=" ",
                font=FONT_PRICE,
                bg=BG_ROW,
                fg=TEXT_SECONDARY,
                width=2,
            )
            arrow_lbl.pack(side="left")
            self.arrow_labels[coin_id] = arrow_lbl

            price_lbl = tk.Label(
                price_wrap,
                text="$ --.--",
                font=FONT_PRICE,
                bg=BG_ROW,
                fg=TEXT_PRIMARY,
            )
            price_lbl.pack(side="left")
            self.price_labels[coin_id] = price_lbl

            # Alert Entry Box
            entry = tk.Entry(
                row,
                width=12,
                bg=BG_INPUT,
                fg=TEXT_PRIMARY,
                insertbackground=TEXT_PRIMARY,
                relief="flat",
                font=("Segoe UI", 9, "bold"),
                justify="center",
            )
            entry.grid(row=0, column=2, sticky="e", ipady=3)
            self.alert_entries[coin_id] = entry

            self.last_prices[coin_id] = None
            self.alert_triggered[coin_id] = False

        # --- Activity Log Card ---
        log_card = tk.Frame(content_frame, bg=BG_CARD, padx=15, pady=10)
        log_card.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        log_card.grid_rowconfigure(1, weight=1)
        log_card.grid_columnconfigure(0, weight=1)

        tk.Label(
            log_card,
            text="SYSTEM ACTIVITY LOG",
            font=FONT_HEAD,
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.log_box = tk.Text(
            log_card,
            height=6,
            state="disabled",
            bg=BG_DARK,
            fg=TEXT_SECONDARY,
            relief="flat",
            font=("Consolas", 9),
            bd=0,
            wrap="word",
        )
        self.log_box.grid(row=1, column=0, sticky="nsew")

    # -------------------------------------------------------------
    # LOGGING HELPER
    # -------------------------------------------------------------
    def _log(self, message):
        self.log_box.config(state="normal")
        timestamp = time.strftime("%H:%M:%S")
        self.log_box.insert("end", f"[{timestamp}] {message}\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    # -------------------------------------------------------------
    # THREAD CONTROLS
    # -------------------------------------------------------------
    def start_polling(self):
        if self.polling_active:
            return
        self.polling_active = True
        self.start_btn.config(state="disabled", bg=BG_INPUT, fg=TEXT_SECONDARY)
        self.stop_btn.config(state="normal", bg=RED_DANGER, fg="white")
        self.status_lbl.config(text="● Status: Running", fg=GREEN_SUCCESS)
        self._log("Background live data polling initiated...")

        self.poll_thread = threading.Thread(
            target=self._poll_loop, daemon=True
        )
        self.poll_thread.start()

    def stop_polling(self):
        self.polling_active = False
        self.start_btn.config(state="normal", bg=ACCENT_PURPLE, fg="white")
        self.stop_btn.config(state="disabled", bg=BG_INPUT, fg=TEXT_SECONDARY)
        self.status_lbl.config(text="● Status: Stopped", fg=RED_DANGER)
        self._log("Polling safely suspended.")

    # -------------------------------------------------------------
    # BACKGROUND WORKER THREAD
    # -------------------------------------------------------------
    def _poll_loop(self):
        ids_param = ",".join(COINS.values())
        backoff = POLL_INTERVAL_SECONDS

        while self.polling_active:
            try:
                response = requests.get(
                    API_URL,
                    params={"ids": ids_param, "vs_currencies": VS_CURRENCY},
                    headers=REQUEST_HEADERS,
                    timeout=10,
                )

                if response.status_code == 429:
                    backoff = min(backoff * 2, 120)
                    self.data_queue.put(
                        (
                            "error",
                            f"Rate limit reached. Backing off for {backoff} seconds.",
                        )
                    )
                else:
                    response.raise_for_status()
                    data = response.json()
                    self.data_queue.put(("prices", data))
                    backoff = POLL_INTERVAL_SECONDS

            except requests.exceptions.RequestException as e:
                self.data_queue.put(("error", str(e)))

            for _ in range(int(backoff * 10)):
                if not self.polling_active:
                    break
                time.sleep(0.1)

    # -------------------------------------------------------------
    # QUEUE PROCESSOR & GUI UPDATER
    # -------------------------------------------------------------
    def _process_queue(self):
        try:
            while True:
                msg_type, payload = self.data_queue.get_nowait()
                if msg_type == "prices":
                    self._update_prices(payload)
                elif msg_type == "error":
                    self._log(f"⚠ {payload}")
        except queue.Empty:
            pass

        self.root.after(200, self._process_queue)

    def _update_prices(self, data):
        timestamp = time.strftime("%H:%M:%S")
        self.last_update_lbl.config(text=f"Last Update: {timestamp}")

        for coin_id, price_lbl in self.price_labels.items():
            if coin_id not in data:
                continue

            price = data[coin_id][VS_CURRENCY]
            old_price = self.last_prices[coin_id]
            arrow_lbl = self.arrow_labels[coin_id]

            if old_price is not None and price > old_price:
                color, arrow = GREEN_SUCCESS, "▲"
            elif old_price is not None and price < old_price:
                color, arrow = RED_DANGER, "▼"
            else:
                color, arrow = TEXT_PRIMARY, " "

            price_lbl.config(text=f"${price:,.2f}", fg=color)
            arrow_lbl.config(text=arrow, fg=color)
            self.last_prices[coin_id] = price

            self._check_alert(coin_id, price)

        self._log("Market data feed updated successfully.")

    # -------------------------------------------------------------
    # ALERT EVALUATOR
    # -------------------------------------------------------------
    def _check_alert(self, coin_id, price):
        entry_text = self.alert_entries[coin_id].get().strip()
        if not entry_text:
            self.alert_triggered[coin_id] = False
            return

        try:
            threshold = float(entry_text)
        except ValueError:
            return

        if price > threshold and not self.alert_triggered[coin_id]:
            self.alert_triggered[coin_id] = True
            coin_name = [n for n, cid in COINS.items() if cid == coin_id][0]

            self._log(
                f"🔔 ALERT: {coin_name} crossed threshold ${threshold:,.2f} (Current: ${price:,.2f})"
            )

            messagebox.showinfo(
                "Price Threshold Crossed",
                f"Asset: {coin_name}\n"
                f"Set Threshold: ${threshold:,.2f}\n"
                f"Current Price: ${price:,.2f}",
            )
        elif price <= threshold:
            self.alert_triggered[coin_id] = False


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernTickerApp(root)
    root.mainloop()