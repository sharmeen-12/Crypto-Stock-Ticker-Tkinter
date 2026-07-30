# ⚡ Real-Time Crypto & Stock Ticker Dashboard

A modern, responsive, and multi-threaded Python desktop application that tracks live cryptocurrency prices using the CoinGecko REST API and triggers automated price alerts. Built as part of the **M Tech Production & Marketing** Internship (Week 3 Assignment).

---

## 🌟 Key Features

- **Asynchronous Data Polling:** Uses Python's `threading` module to fetch live prices in the background without freezing or lagging the Tkinter GUI.
- **Thread-Safe Architecture:** Implements `queue.Queue` to safely pass data between the background API thread and the main GUI thread.
- **Custom Price Alert System:** Users can set target price thresholds for any coin; a visual popup and activity log notification are triggered when prices cross the set limits.
- **Resilient API Handling:** Handles API rate limits (`429 Too Many Requests`) gracefully with built-in retry backoff logic.
- **Modern Dark UI:** Responsive and sleek dark-themed interface built with Tkinter featuring live trend indicators (`▲` / `▼`) and a real-time activity log.

---

## 🛠️ Tech Stack & Requirements

- **Language:** Python 3.8+
- **GUI Framework:** Tkinter (Built-in)
- **Libraries Used:**
  - `requests` - For consuming REST API endpoints
  - `threading` - For background asynchronous execution
  - `queue` - For thread-safe inter-thread communication
  - `time` - For timestamp generation and rate limiting

---

## 🚀 Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/realtime-crypto-ticker-dashboard.git](https://github.com/YOUR_USERNAME/realtime-crypto-ticker-dashboard.git)
   cd realtime-crypto-ticker-dashboard

   Install Dependencies:

Bash
pip install requests
Run the Application:

Bash
python app.py

💻 How It Works

1. Start Polling: Click the ▶ Start Polling button to launch the background polling thread.

2. Set Alerts: Enter a threshold value in the ALERT THRESHOLD ($) box for any asset (e.g., set 80 for Solana if current price is $74.54).

3. Trigger Alert: Once the live price exceeds your defined limit, a pop-up alert (messagebox) will notify you instantly, and the event will be logged in the System Activity Log.

4. Stop Polling: Click ■ Stop Polling at any time to pause background API requests.
