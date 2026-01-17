# System Architecture Report

## 1. High-Level Design

The **Vigilante Crawler** utilizes a Layered Architecture, separating core crawling logic from data persistence and user interfaces.

### Layers

1.  **Presentation Layer (GUI)**
    *   **Frontend**: HTML5, CSS3 (Neon Theme), JavaScript (SSE).
    *   **Backend Interface**: Flask web server (`gui.py`).
    *   **Communication**: Server-Sent Events (SSE) for real-time logs, REST API for control.

2.  **Application Layer (Engine)**
    *   **`CrawlerEngine`**: The central orchestrator. Manages the crawl loop, queue (Frontier), and logic flow.
    *   **`PolitenessPolicy`**: Enforces rules (Domain locking, Robots.txt).

3.  **Data Access Layer (Storage)**
    *   **`StorageManager`**: Abstraction over SQLAlchemy. Handles sessions and transactions.
    *   **`models.py`**: ORM definitions (`Page`, `Link`, `CrawlSession`).

4.  **Utility Layer**
    *   **`Fetcher`**: Wrapper around `requests`.
    *   **`Parser`**: Wrapper around `BeautifulSoup`.
    *   **`normalization`**: URL cleaning logic.

## 2. Component Diagram

```mermaid
graph TD
    User[User] -->|Browser| Gui[Flask GUI]
    User -->|Terminal| Cli[CLI Main]
    
    Gui --> Engine[CrawlerEngine]
    Cli --> Engine
    
    Engine --> Politeness[PolitenessPolicy]
    Engine --> Fetcher[Fetcher]
    Engine --> Parser[Parser]
    Engine --> Storage[StorageManager]
    
    Storage --> DB[(SQLite DB)]
    Engine --> Logs[Logging Queue]
    Logs --> Gui
```

## 3. Design Decisions

### Why Threading?
Python's `threading` is used in the GUI to prevent blocking the Flask server loop while the crawler runs. This is sufficient for I/O bound tasks like crawling.

### Why SQLite?
Zero-config persistence. Easy to migrate to PostgreSQL by changing the connection string in `StorageManager`.

### Why Server-Sent Events (SSE)?
SSE is lighter than WebSockets for uni-directional data flow (Server logs -> Client). It follows standard HTTP and is firewall-friendly.
