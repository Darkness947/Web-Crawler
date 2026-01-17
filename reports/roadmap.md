# Future Roadmap

This document outlines potential improvements for Version 3.0.

## 1. Scalability Upgrades

-   **Distributed Crawling**: Replace the in-memory `queue` (deque) with **Redis** or **RabbitMQ**. This would allow multiple `CrawlerEngine` instances to work on the same job in parallel.
-   **AsyncIO**: Refactor `Fetcher` and the main loop to use `aiohttp` and `asyncio`. This would increase throughput from ~1 request/sec to 100+ requests/sec on a single core.

## 2. Feature Enhancements

-   **Javascript Rendering**: Integrate `Playwright` or `Selenium` to crawl Single Page Applications (SPAs) that require JS execution.
-   **Content Extraction**: Add specific extractors for common data types (Products, Articles) using schema.org microdata or heuristics.
-   **Proxy Rotation**: Add support for a pool of proxies to avoid IP bans.

## 3. UI Improvements

-   **Crawl Visualization**: Use D3.js or Cytoscape.js to render the link graph visually in the browser.
-   **Export Tools**: Add buttons to export data to CSV/JSON directly from the GUI.
-   **Job History**: View past crawlstats in the Dashboard.

## 4. DevOps

-   **Docker**: Containerize the application (`Dockerfile` and `docker-compose.yml`).
-   **CI/CD**: Add GitHub Actions for automated unit testing (using `pytest`).
