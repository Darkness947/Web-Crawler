# Vigilante Web Crawler

![Logo](static/icon.png)

A professional, generic, and aesthetic Web Crawler system built with **Python 3**.
Features a robust CLI for automation and a premium **Cyberpunk-themed Web GUI** for interactive use.

## 🌟 Features

*   **Dual Interface**:
    *   **CLI**: Standard command-line tool for scripting.
    *   **GUI**: Flask-based web interface with real-time log streaming and neon aesthetics.
*   **Solid Architecture**:
    *   **SQLAlchemy ORM**: Persist data to SQLite (extensible to Postgres).
    *   **Link Graph**: Maps the web by saving relationships between pages.
    *   **Politeness**: Respects `robots.txt` and supports Domain Locking to prevent scope creep.
*   **Observability**:
    *   Structured Logging (File + Console + WebSocket stream).
    *   Live Stats Dashboard.

## 🚀 Getting Started

### Prerequisites
*   Python 3.8+
*   pip

### Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## 🖥️ Usage: GUI (Recommended)

Experience the visualization in full GLOW mode.

1.  Start the application:
    ```bash
    python gui.py
    ```
2.  Open your browser to: `http://localhost:5000`
3.  Enter a target URL (e.g., `http://books.toscrape.com`) and hit **INITIATE CRAWL**.

## ⌨️ Usage: CLI

For headless servers or cron jobs.

```bash
# Basic usage
python main.py http://example.com

# Advanced usage
python main.py http://example.com --depth 3 --delay 0.5 --db my_data.db --verbose
```

### Arguments
*   `url`: The starting URL (Required).
*   `--depth`: Max crawl depth (Default: 2).
*   `--delay`: Seconds to wait between requests (Default: 1.0).
*   `--db`: Database filename (Default: data.db).
*   `--verbose`: Enable debug logs.

## 📂 Project Structure

```
├── crawler_engine/       # Core Logic
│   ├── crawler.py        # Main Engine Class
│   ├── database.py       # SQL Abstraction
│   ├── models.py         # DB Schema
│   ├── politeness.py     # Robots.txt & Domain Lock
│   ├── components.py     # Fetcher & Parser
│   └── normalization.py  # URL Utilities
├── static/               # GUI Assets (CSS, JS, Images)
├── templates/            # HTML Templates
├── reports/              # Architectural Documentation
├── main.py               # CLI Entry Point
├── gui.py                # Web Server Entry Point
└── requirements.txt      # Dependencies
```

## 🧪 Testing

Run the included unit tests:
```bash
python tests/test_db.py
```

---
*Created with ❤️ by Hussain Alhumaidi*
